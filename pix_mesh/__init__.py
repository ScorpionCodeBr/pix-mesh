"""Pix Mesh -- hybrid mesh contingency network for payments (emulation).

Separate project; relates to ResilientMesh (transport), Farol (trusted
time) and CronoHash (audit log) without depending on their code.
No real money, no production cryptography, no hardware: see SPEC.md.
"""

from .envelope import Envelope
from .wallet import MerchantAcceptor, OfflineWallet, Rejected
from .network import Mesh, SimResult
from . import lora

__all__ = ["Envelope", "MerchantAcceptor", "OfflineWallet", "Rejected",
           "Mesh", "SimResult", "lora"]
