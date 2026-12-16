"""Mode B: pre-funded offline microvalue.

Core rule (SPEC.md section 4): an offline payment is only ever accepted
against value that was loaded *while online* into the payer device and is
decremented atomically at payment time -- digital cash, never a promise
against an account balance that may not exist when connectivity returns.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .envelope import Envelope

# Caps suggested in the proposal for study; all amounts in centavos.
MAX_TX_CENTS = 5_000          # R$ 50.00 per transaction
MAX_PAYER_DAY_CENTS = 20_000  # R$ 200.00 per payer per day (offline)
MAX_PAYEE_DAY_CENTS = 200_000  # R$ 2,000.00 per merchant per day (offline)
ENVELOPE_TTL_SECONDS = 4 * 3600  # short validity: 4 hours


class Rejected(Exception):
    """Raised when a wallet or merchant refuses an operation."""


@dataclass
class OfflineWallet:
    """Emulation of a secure-element offline balance.

    In production the balance, counter and key live in hardware and the
    decrement is atomic. Here a plain object models the same rules so the
    protocol can be tested; it does not model hardware tamper resistance.
    """

    payer_id: str
    key: bytes
    balance_cents: int = 0
    counter: int = 0
    spent_today_cents: int = 0

    def load(self, amount_cents: int) -> None:
        """Load value while online (the only way balance increases)."""
        if amount_cents <= 0:
            raise Rejected("load amount must be positive")
        self.balance_cents += amount_cents

    def pay(self, payee_id: str, amount_cents: int, now: float,
            priority: int = 1) -> Envelope:
        """Atomically decrement and emit a signed Mode B envelope."""
        if amount_cents <= 0:
            raise Rejected("amount must be positive")
        if amount_cents > MAX_TX_CENTS:
            raise Rejected("amount above per-transaction cap")
        if amount_cents > self.balance_cents:
            raise Rejected("insufficient pre-funded offline balance")
        if self.spent_today_cents + amount_cents > MAX_PAYER_DAY_CENTS:
            raise Rejected("payer daily offline cap reached")
        # Atomic decrement + counter increment (single step in emulation).
        self.balance_cents -= amount_cents
        self.spent_today_cents += amount_cents
        self.counter += 1
        env = Envelope(
            payer_id=self.payer_id,
            payee_id=payee_id,
            amount_cents=amount_cents,
            counter=self.counter,
            issued_at=now,
            expires_at=now + ENVELOPE_TTL_SECONDS,
            mode="B",
            priority=priority,
        )
        return env.sign(self.key)


@dataclass
class MerchantAcceptor:
    """Offline acceptance checks run by a merchant terminal.

    `payer_keys` emulates the offline-verifiable certificate chain: in
    production the terminal verifies an asymmetric signature against the
    payer institution's public key plus a dated revocation list.
    """

    payee_id: str
    payer_keys: dict[str, bytes]
    accepted_ids: set[str] = field(default_factory=set)
    last_counter: dict[str, int] = field(default_factory=dict)
    payer_day_cents: dict[str, int] = field(default_factory=dict)
    accepted_today_cents: int = 0
    audit_log: list[str] = field(default_factory=list)  # hash-chained, see below
    _last_hash: str = "0" * 64

    def accept(self, env: Envelope, now: float) -> None:
        """Accept an offline claim or raise Rejected with the reason."""
        import hashlib

        if env.mode != "B":
            raise Rejected("not an offline (Mode B) envelope")
        if env.payee_id != self.payee_id:
            raise Rejected("envelope addressed to another payee")
        key = self.payer_keys.get(env.payer_id)
        if key is None or not env.verify(key):
            raise Rejected("invalid signature")
        if env.is_expired(now):
            raise Rejected("envelope expired")
        if env.amount_cents > MAX_TX_CENTS:
            raise Rejected("amount above per-transaction cap")
        if env.envelope_id in self.accepted_ids:
            raise Rejected("replay: envelope already accepted")
        if env.counter <= self.last_counter.get(env.payer_id, 0):
            raise Rejected("double spend: counter already used")
        if (self.payer_day_cents.get(env.payer_id, 0) + env.amount_cents
                > MAX_PAYER_DAY_CENTS):
            raise Rejected("payer daily offline cap reached")
        if self.accepted_today_cents + env.amount_cents > MAX_PAYEE_DAY_CENTS:
            raise Rejected("merchant daily offline cap reached")

        self.accepted_ids.add(env.envelope_id)
        self.last_counter[env.payer_id] = env.counter
        self.payer_day_cents[env.payer_id] = (
            self.payer_day_cents.get(env.payer_id, 0) + env.amount_cents)
        self.accepted_today_cents += env.amount_cents
        # Hash-chained audit record (CronoHash-style): each acceptance is
        # bound to the previous one, so deferred settlement is auditable
        # without trusting merchant or payer word alone.
        record = f"{self._last_hash}:{env.envelope_id}:{env.amount_cents}"
        self._last_hash = hashlib.sha256(record.encode()).hexdigest()
        self.audit_log.append(self._last_hash)
