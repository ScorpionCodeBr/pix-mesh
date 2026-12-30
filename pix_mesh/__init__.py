"""Reference offline contingency envelope & replay-protection module for Pix-Mesh."""

from .envelope import (
    EnvelopeError,
    MeshEnvelope,
    OfflineLedger,
    create_signed_envelope,
    verify_envelope_signature,
)

__all__ = [
    "EnvelopeError",
    "MeshEnvelope",
    "OfflineLedger",
    "create_signed_envelope",
    "verify_envelope_signature",
]
