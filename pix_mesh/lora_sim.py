"""Deterministic Brazilian-band LoRa (SX1262) physical channel & partition simulator.

Models Semtech LoRa Time-on-Air (SF7..SF12, 125 kHz BW), enforces Brazilian
ANATEL ISM segments (902.0-907.5 MHz and 915.0-928.0 MHz; rejects EU 868 MHz),
and simulates multi-hop POS -> Phone -> LoRa gateway relay with partition heal.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from .envelope import EnvelopeError, MeshEnvelope, OfflineLedger

LORA_MAX_PAYLOAD_BYTES = 222


def validate_brazil_ism_mhz(freq_mhz: float) -> None:
    """Fail closed if frequency is outside ANATEL restricted-radiation bands."""
    in_lower = 902.0 <= freq_mhz <= 907.5
    in_upper = 915.0 <= freq_mhz <= 928.0
    if not (in_lower or in_upper):
        raise EnvelopeError(
            f"frequency {freq_mhz} MHz outside Brazilian ISM bands (902-907.5 / 915-928 MHz)"
        )


def lora_time_on_air_ms(
    payload_bytes: int,
    *,
    sf: int = 9,
    bw_hz: int = 125_000,
    cr: int = 1,
    preamble_symbols: int = 8,
) -> float:
    """Semtech SX126x exact LoRa Time-on-Air formula in milliseconds."""
    if not (1 <= payload_bytes <= LORA_MAX_PAYLOAD_BYTES):
        raise EnvelopeError(f"payload_bytes {payload_bytes} exceeds LoRa MTU ({LORA_MAX_PAYLOAD_BYTES})")
    if sf not in (7, 8, 9, 10, 11, 12):
        raise EnvelopeError(f"unsupported spreading factor SF{sf}")
    if bw_hz not in (125_000, 250_000, 500_000):
        raise EnvelopeError(f"unsupported bandwidth {bw_hz} Hz")
    if cr not in (1, 2, 3, 4):
        raise EnvelopeError(f"unsupported coding rate 4/{4 + cr}")

    t_sym_ms = ((1 << sf) / bw_hz) * 1000.0
    t_preamble_ms = (preamble_symbols + 4.25) * t_sym_ms
    de = 1 if (sf >= 11 and bw_hz == 125_000) else 0
    num = 8 * payload_bytes - 4 * sf + 28 + 16  # explicit header + CRC
    den = 4 * (sf - 2 * de)
    payload_symb = 8 + max(math.ceil(num / den) * (cr + 4), 0)
    return round(t_preamble_ms + payload_symb * t_sym_ms, 2)


@dataclass(frozen=True)
class RelaySimulationReport:
    delivered: int
    dropped_retransmitted: int
    reconciled: int
    rejected_adversarial: int
    total_airtime_ms: float


def simulate_lora_partition_and_heal(
    envelopes: list[MeshEnvelope],
    ledger: OfflineLedger,
    *,
    freq_mhz: float = 915.2,
    sf: int = 9,
    hops: int = 3,
    packet_loss_prob: float = 0.2,
    max_retries: int = 5,
    seed: int = 20261230,
) -> RelaySimulationReport:
    """Simulate queued offline Pix-Mesh envelopes relayed over lossy LoRa hops
    after a network partition heals, then reconciled atomically on the ledger.
    """
    validate_brazil_ism_mhz(freq_mhz)
    rng = random.Random(seed)
    delivered = 0
    dropped = 0
    reconciled = 0
    rejected = 0
    total_airtime = 0.0

    for env in envelopes:
        payload_len = min(LORA_MAX_PAYLOAD_BYTES, len(env.canonical_bytes()) + 32)
        toa = lora_time_on_air_ms(payload_len, sf=sf)
        cur = env
        ok = True
        for _ in range(hops):
            hop_sent = False
            for _attempt in range(max_retries):
                total_airtime += toa
                if rng.random() >= packet_loss_prob:
                    cur = cur.relay_hop()
                    hop_sent = True
                    break
                dropped += 1
            if not hop_sent:
                ok = False
                break
        if ok:
            delivered += 1
            try:
                ledger.reconcile(cur)
                reconciled += 1
            except EnvelopeError:
                rejected += 1

    return RelaySimulationReport(
        delivered=delivered,
        dropped_retransmitted=dropped,
        reconciled=reconciled,
        rejected_adversarial=rejected,
        total_airtime_ms=round(total_airtime, 2),
    )
