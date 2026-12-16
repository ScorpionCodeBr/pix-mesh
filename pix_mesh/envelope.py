"""Signed payment envelopes.

EMULATION NOTE: signatures here are HMAC-SHA256 from the Python standard
library, standing in for a key held in a secure element / trusted execution
environment and provisioned by the payer's institution. This is NOT
production cryptography for payments: a real deployment needs asymmetric
signatures verifiable offline by any terminal, certificate chains, and
hardware-backed keys. The emulation preserves the *protocol* properties we
want to measure (tamper evidence, replay detection, expiry), not the
cryptographic ones.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import uuid
from dataclasses import dataclass, field


def _canonical(payload: dict) -> bytes:
    """Deterministic byte encoding of the signed fields."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()


@dataclass
class Envelope:
    """A signed payment order / offline claim.

    Fields follow SPEC.md section 2. Amounts are integer cents (centavos)
    to avoid floating-point money bugs.
    """

    payer_id: str            # pseudonymous payer device identifier
    payee_id: str            # merchant / receiver identifier
    amount_cents: int        # amount in centavos (R$ 50.00 == 5000)
    counter: int             # monotonic counter of the payer device
    issued_at: float         # seconds, trusted-time source (see Farol)
    expires_at: float        # seconds; short validity window
    mode: str = "A"          # "A" mesh transport, "B" offline microvalue
    priority: int = 1        # 0 = essential/emergency, 1 = normal
    envelope_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    signature: str = ""

    def signed_payload(self) -> dict:
        return {
            "envelope_id": self.envelope_id,
            "payer_id": self.payer_id,
            "payee_id": self.payee_id,
            "amount_cents": self.amount_cents,
            "counter": self.counter,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
            "mode": self.mode,
            "priority": self.priority,
        }

    def sign(self, key: bytes) -> "Envelope":
        mac = hmac.new(key, _canonical(self.signed_payload()), hashlib.sha256)
        self.signature = mac.hexdigest()
        return self

    def verify(self, key: bytes) -> bool:
        if not self.signature:
            return False
        mac = hmac.new(key, _canonical(self.signed_payload()), hashlib.sha256)
        return hmac.compare_digest(mac.hexdigest(), self.signature)

    def is_expired(self, now: float) -> bool:
        return now > self.expires_at

    def approx_wire_bytes(self) -> int:
        """Approximate compact wire size used for LoRa capacity math.

        A production encoding would be binary (CBOR/protobuf-like), not
        JSON. SPEC.md assumes ~256 bytes; we report both.
        """
        return len(_canonical(self.signed_payload())) + 32  # + signature
