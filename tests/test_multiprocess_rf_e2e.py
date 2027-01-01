"""End-to-end multi-process virtual AU915 RF tests (zero hardware required)."""

from __future__ import annotations

import pytest

from pix_mesh.envelope import EnvelopeError, create_signed_envelope
from pix_mesh.virtual_rf import (
    RFChannelConfig,
    encode_frame,
    run_multiprocess_rf_session,
)

PAYER_KEY = b"pix-mesh-e2e-payer-secret-key-32b"


def _make_envelopes(count: int, amount_cents: int = 1250):
    return [
        create_signed_envelope(
            envelope_id=f"e{i}",
            payer_id="payer1",
            payee_id="loja1",
            amount_cents=amount_cents,
            seq=i,
            secret_key=PAYER_KEY,
        )
        for i in range(1, count + 1)
    ]


def test_multiprocess_au915_clean_settlement() -> None:
    envs = _make_envelopes(5, amount_cents=1000)
    res = run_multiprocess_rf_session(
        envs,
        {"payer1": 10_000, "loja1": 0},
        {"payer1": PAYER_KEY},
        RFChannelConfig(freq_mhz=916.8, sf=10, distance_m=450.0),
    )
    assert res["rf"]["dropped_rf"] == 0
    assert res["rf"]["margin_db"] > 0
    assert res["merchant"]["settled"] == 5
    assert res["merchant"]["rejected"] == 0
    assert res["merchant"]["balances"] == {"payer1": 5000, "loja1": 5000}


def test_multiprocess_au915_replay_burst_blocked() -> None:
    envs = _make_envelopes(2, amount_cents=1500)
    res = run_multiprocess_rf_session(
        envs,
        {"payer1": 10_000, "loja1": 0},
        {"payer1": PAYER_KEY},
        RFChannelConfig(freq_mhz=916.8, sf=10, distance_m=300.0, replay_burst_factor=3),
    )
    # 2 frames duplicated 3x = 6 frames over UDP -> only 2 settled, 4 replays rejected!
    assert res["rf"]["forwarded"] == 6
    assert res["merchant"]["settled"] == 2
    assert res["merchant"]["rejected"] == 4
    assert res["merchant"]["balances"] == {"payer1": 7000, "loja1": 3000}


def test_multiprocess_au915_bitflip_corruption_rejected() -> None:
    envs = _make_envelopes(2, amount_cents=2000)
    res = run_multiprocess_rf_session(
        envs,
        {"payer1": 10_000, "loja1": 0},
        {"payer1": PAYER_KEY},
        RFChannelConfig(freq_mhz=916.8, sf=10, distance_m=300.0, corrupt_first_frame=True),
    )
    # First frame corrupted on air -> rejected; second valid frame settles cleanly
    assert res["merchant"]["settled"] == 1
    assert res["merchant"]["rejected"] == 1
    assert res["merchant"]["balances"] == {"payer1": 8000, "loja1": 2000}


def test_multiprocess_au915_out_of_range_dropped_by_physics() -> None:
    envs = _make_envelopes(2, amount_cents=500)
    res = run_multiprocess_rf_session(
        envs,
        {"payer1": 5000, "loja1": 0},
        {"payer1": PAYER_KEY},
        RFChannelConfig(freq_mhz=916.8, sf=7, distance_m=30_000.0),
    )
    assert res["rf"]["margin_db"] < 0
    assert res["rf"]["dropped_rf"] == 2
    assert res["merchant"]["settled"] == 0
    assert res["merchant"]["balances"] == {"payer1": 5000, "loja1": 0}


def test_oversized_frame_refused_before_tx() -> None:
    big = create_signed_envelope(
        envelope_id="x" * 180,
        payer_id="payer1",
        payee_id="loja1",
        amount_cents=100,
        seq=1,
        secret_key=PAYER_KEY,
    )
    with pytest.raises(EnvelopeError, match="LoRa MTU"):
        encode_frame(big)


def test_decode_malformed_wire_frame_raises_envelope_error() -> None:
    from pix_mesh.virtual_rf import decode_frame
    with pytest.raises(EnvelopeError, match="malformed LoRa frame|exceeds LoRa MTU"):
        decode_frame(b"not-a-valid-json-payload")
    with pytest.raises(EnvelopeError, match="exceeds LoRa MTU"):
        decode_frame(b"x" * 300)
