"""Executable reference prototype for Pix-Mesh offline contingency envelopes.

Models pre-funded offline microvalue & signed payment-intent envelopes relayed
POS-to-POS / phone-to-phone / LoRa with:
  - strict integer-cent accounting (zero floating point),
  - domain-separated canonical digests (`PIX_MESH_ENVELOPE_V1`),
  - monotonic per-payer sequence numbers & replay protection,
  - hop-count TTL caps and adversarial double-spend detection on reconciliation.
"""

from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass, replace

DOMAIN_TAG = b"PIX_MESH_ENVELOPE_V1|"


class EnvelopeError(ValueError):
    """Raised when an offline Pix-Mesh envelope violates protocol invariants."""


@dataclass(frozen=True)
class MeshEnvelope:
    """Signed offline Pix payment-intent envelope suitable for mesh relay."""

    envelope_id: str
    payer_id: str
    payee_id: str
    amount_cents: int
    seq: int
    max_hops: int
    hops_taken: int
    mac_hex: str

    def canonical_bytes(self) -> bytes:
        parts = (
            self.envelope_id,
            self.payer_id,
            self.payee_id,
            str(self.amount_cents),
            str(self.seq),
            str(self.max_hops),
        )
        encoded = "|".join(f"{len(p)}:{p}" for p in parts).encode("utf-8")
        return DOMAIN_TAG + encoded

    def relay_hop(self) -> MeshEnvelope:
        """Return a forwarded copy with incremented hop count, failing closed at TTL."""
        if self.hops_taken >= self.max_hops:
            raise EnvelopeError("hop limit exhausted; envelope dropped")
        return replace(self, hops_taken=self.hops_taken + 1)


def create_signed_envelope(
    *,
    envelope_id: str,
    payer_id: str,
    payee_id: str,
    amount_cents: int,
    seq: int,
    secret_key: bytes,
    max_hops: int = 8,
) -> MeshEnvelope:
    """Construct and authenticate an offline Pix-Mesh envelope."""
    if not envelope_id or not payer_id or not payee_id:
        raise EnvelopeError("identifiers must be non-empty")
    if payer_id == payee_id:
        raise EnvelopeError("self-payment envelopes are invalid")
    if isinstance(amount_cents, bool) or not isinstance(amount_cents, int) or amount_cents <= 0:
        raise EnvelopeError("amount_cents must be a positive integer")
    if isinstance(seq, bool) or not isinstance(seq, int) or seq <= 0:
        raise EnvelopeError("seq must be a positive integer")
    if isinstance(max_hops, bool) or not isinstance(max_hops, int) or max_hops < 1:
        raise EnvelopeError("max_hops must be >= 1")

    draft = MeshEnvelope(
        envelope_id=envelope_id,
        payer_id=payer_id,
        payee_id=payee_id,
        amount_cents=amount_cents,
        seq=seq,
        max_hops=max_hops,
        hops_taken=0,
        mac_hex="",
    )
    mac = hmac.new(secret_key, draft.canonical_bytes(), hashlib.sha256).hexdigest()
    return replace(draft, mac_hex=mac)


def verify_envelope_signature(envelope: MeshEnvelope, secret_key: bytes) -> bool:
    """Constant-time MAC verification over immutable canonical envelope fields."""
    expected = hmac.new(secret_key, envelope.canonical_bytes(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, envelope.mac_hex)


class OfflineLedger:
    """Deterministic reconciliation ledger with replay and double-spend guards."""

    def __init__(self, prefunded_balances_cents: dict[str, int], keys: dict[str, bytes]) -> None:
        for acct, bal in prefunded_balances_cents.items():
            if isinstance(bal, bool) or not isinstance(bal, int) or bal < 0:
                raise EnvelopeError(f"invalid balance for {acct!r}")
        self.balances: dict[str, int] = dict(prefunded_balances_cents)
        self._keys: dict[str, bytes] = dict(keys)
        self.seen_envelope_ids: set[str] = set()
        self.last_seq_by_payer: dict[str, int] = {}

    def reconcile(self, envelope: MeshEnvelope) -> None:
        """Verify and settle a relayed envelope, failing closed on any violation."""
        if envelope.hops_taken > envelope.max_hops:
            raise EnvelopeError("envelope exceeded max_hops")
        if envelope.envelope_id in self.seen_envelope_ids:
            raise EnvelopeError(f"replay detected: duplicate envelope_id {envelope.envelope_id!r}")
        key = self._keys.get(envelope.payer_id)
        if key is None:
            raise EnvelopeError(f"unknown payer {envelope.payer_id!r}")
        if not verify_envelope_signature(envelope, key):
            raise EnvelopeError("invalid envelope signature")

        prev_seq = self.last_seq_by_payer.get(envelope.payer_id, 0)
        if envelope.seq <= prev_seq:
            raise EnvelopeError(
                f"non-monotonic sequence for {envelope.payer_id!r}: {envelope.seq} <= {prev_seq}"
            )

        payer_bal = self.balances.get(envelope.payer_id, 0)
        if payer_bal < envelope.amount_cents:
            raise EnvelopeError(
                f"insufficient pre-funded balance for {envelope.payer_id!r}: "
                f"{payer_bal} < {envelope.amount_cents}"
            )

        # Atomic conservation-preserving settlement
        self.balances[envelope.payer_id] = payer_bal - envelope.amount_cents
        self.balances[envelope.payee_id] = self.balances.get(envelope.payee_id, 0) + envelope.amount_cents
        self.seen_envelope_ids.add(envelope.envelope_id)
        self.last_seq_by_payer[envelope.payer_id] = envelope.seq
