"""Tests for Pix-Mesh Brazilian-band LoRa physical channel & partition simulator."""

from __future__ import annotations

import pytest

from pix_mesh import EnvelopeError, OfflineLedger, create_signed_envelope
from pix_mesh.lora_sim import (
    lora_time_on_air_ms,
    simulate_lora_partition_and_heal,
    validate_brazil_ism_mhz,
)


def test_brazil_anatel_frequency_guard_rejects_eu868():
    validate_brazil_ism_mhz(905.0)
    validate_brazil_ism_mhz(915.2)
    with pytest.raises(EnvelopeError, match="outside Brazilian ISM bands"):
        validate_brazil_ism_mhz(868.1)


def test_lora_airtime_scales_monotonically_with_sf():
    t7 = lora_time_on_air_ms(120, sf=7)
    t9 = lora_time_on_air_ms(120, sf=9)
    t12 = lora_time_on_air_ms(120, sf=12)
    assert 0 < t7 < t9 < t12


def test_partition_heal_reconciles_valid_and_blocks_double_spend():
    key = b"payer-secret-key-brazil-915"
    ledger = OfflineLedger({"alice": 5_000, "loja": 0, "mallory": 0}, {"alice": key})
    e1 = create_signed_envelope(
        envelope_id="LORA-1", payer_id="alice", payee_id="loja", amount_cents=3_000, seq=1, secret_key=key
    )
    e2_double_spend = create_signed_envelope(
        envelope_id="LORA-2", payer_id="alice", payee_id="mallory", amount_cents=3_000, seq=2, secret_key=key
    )
    report = simulate_lora_partition_and_heal(
        [e1, e2_double_spend], ledger, freq_mhz=915.2, sf=9, hops=3, packet_loss_prob=0.15, seed=7
    )
    assert report.delivered == 2
    assert report.reconciled == 1
    assert report.rejected_adversarial == 1
    assert report.total_airtime_ms > 0
    assert ledger.balances == {"alice": 2_000, "loja": 3_000, "mallory": 0}
