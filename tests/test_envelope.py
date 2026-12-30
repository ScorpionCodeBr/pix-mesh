"""Adversarial & conformance unit tests for Pix-Mesh offline contingency envelopes."""

from __future__ import annotations

from dataclasses import replace

import pytest

from pix_mesh import EnvelopeError, OfflineLedger, create_signed_envelope


def test_multi_hop_offline_relay_and_reconciliation_conserves_value():
    alice_key = b"alice-offline-vault-key-v1"
    ledger = OfflineLedger(
        prefunded_balances_cents={"alice": 10_000, "padaria": 500},
        keys={"alice": alice_key},
    )
    env = create_signed_envelope(
        envelope_id="ENV-001",
        payer_id="alice",
        payee_id="padaria",
        amount_cents=2_500,
        seq=1,
        secret_key=alice_key,
        max_hops=4,
    )
    # Relay across 3 intermediate mesh peers (POS -> phone -> LoRa gateway)
    relayed = env.relay_hop().relay_hop().relay_hop()
    assert relayed.hops_taken == 3

    ledger.reconcile(relayed)
    assert ledger.balances["alice"] == 7_500
    assert ledger.balances["padaria"] == 3_000
    assert sum(ledger.balances.values()) == 10_500


def test_replay_and_partition_double_spend_are_blocked():
    alice_key = b"alice-offline-vault-key-v1"
    ledger = OfflineLedger(
        prefunded_balances_cents={"alice": 5_000, "mercantil_a": 0, "mercantil_b": 0},
        keys={"alice": alice_key},
    )
    env1 = create_signed_envelope(
        envelope_id="ENV-A",
        payer_id="alice",
        payee_id="mercantil_a",
        amount_cents=4_000,
        seq=1,
        secret_key=alice_key,
    )
    # Adversarial offline double-spend on a partitioned relay reusing seq=1 or overdrawing
    env_same_seq = create_signed_envelope(
        envelope_id="ENV-B",
        payer_id="alice",
        payee_id="mercantil_b",
        amount_cents=500,
        seq=1,
        secret_key=alice_key,
    )
    env_overdraw = create_signed_envelope(
        envelope_id="ENV-C",
        payer_id="alice",
        payee_id="mercantil_b",
        amount_cents=2_000,
        seq=2,
        secret_key=alice_key,
    )

    ledger.reconcile(env1)
    with pytest.raises(EnvelopeError, match="replay detected"):
        ledger.reconcile(env1)
    with pytest.raises(EnvelopeError, match="non-monotonic sequence"):
        ledger.reconcile(env_same_seq)
    with pytest.raises(EnvelopeError, match="insufficient pre-funded balance"):
        ledger.reconcile(env_overdraw)

    assert ledger.balances["alice"] == 1_000
    assert ledger.balances["mercantil_a"] == 4_000
    assert ledger.balances["mercantil_b"] == 0


def test_tampering_and_hop_ttl_exhaustion_fail_closed():
    alice_key = b"alice-offline-vault-key-v1"
    ledger = OfflineLedger(
        prefunded_balances_cents={"alice": 10_000, "bob": 0, "mallory": 0},
        keys={"alice": alice_key},
    )
    env = create_signed_envelope(
        envelope_id="ENV-TTL",
        payer_id="alice",
        payee_id="bob",
        amount_cents=1_000,
        seq=1,
        secret_key=alice_key,
        max_hops=2,
    )
    tampered = replace(env, payee_id="mallory")
    with pytest.raises(EnvelopeError, match="invalid envelope signature"):
        ledger.reconcile(tampered)

    hop2 = env.relay_hop().relay_hop()
    with pytest.raises(EnvelopeError, match="hop limit exhausted"):
        hop2.relay_hop()
