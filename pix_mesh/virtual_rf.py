"""Multi-process virtual ANATEL AU915 LoRa RF medium for zero-hardware E2E testing.

Spawns independent OS processes (Payer POS, Merchant POS, and a Virtual AU915
RF Medium over local UDP sockets) to test Pix-Mesh offline envelopes end-to-end
under realistic Brazil 915-928 MHz link budgets, 222-byte MTU caps, RF replay
bursts, and bit-flip corruption without requiring physical LoRa boards.
"""

from __future__ import annotations

import json
import math
import multiprocessing as mp
import socket
import time
from dataclasses import dataclass

from .envelope import EnvelopeError, MeshEnvelope, OfflineLedger
from .lora_sim import LORA_MAX_PAYLOAD_BYTES, validate_brazil_ism_mhz

SF_SENSITIVITY_DBM: dict[int, float] = {
    7: -123.0,
    8: -126.0,
    9: -129.0,
    10: -132.0,
    11: -134.5,
    12: -137.0,
}


@dataclass(frozen=True)
class RFChannelConfig:
    freq_mhz: float = 916.8
    sf: int = 10
    tx_dbm: float = 14.0
    distance_m: float = 450.0
    urban_clutter_db: float = 18.0
    replay_burst_factor: int = 1
    corrupt_first_frame: bool = False


def au915_rssi_dbm(
    distance_m: float,
    *,
    freq_mhz: float = 916.8,
    tx_dbm: float = 14.0,
    urban_clutter_db: float = 18.0,
) -> float:
    """Compute received signal strength (dBm) over Brazilian AU915 urban path."""
    validate_brazil_ism_mhz(freq_mhz)
    if distance_m <= 0:
        raise EnvelopeError("distance_m must be > 0")
    fspl = 20.0 * math.log10(distance_m / 1000.0) + 20.0 * math.log10(freq_mhz) + 32.44
    return round(tx_dbm - fspl - urban_clutter_db, 2)


def link_margin_db(cfg: RFChannelConfig) -> float:
    if cfg.sf not in SF_SENSITIVITY_DBM:
        raise EnvelopeError(f"unsupported SF{cfg.sf}")
    rssi = au915_rssi_dbm(
        cfg.distance_m,
        freq_mhz=cfg.freq_mhz,
        tx_dbm=cfg.tx_dbm,
        urban_clutter_db=cfg.urban_clutter_db,
    )
    return round(rssi - SF_SENSITIVITY_DBM[cfg.sf], 2)


def encode_frame(env: MeshEnvelope) -> bytes:
    """Encode a MeshEnvelope into compact UTF-8 JSON bounded by 222-byte LoRa MTU."""
    compact = {
        "i": env.envelope_id,
        "p": env.payer_id,
        "r": env.payee_id,
        "a": env.amount_cents,
        "s": env.seq,
        "m": env.max_hops,
        "h": env.hops_taken,
        "k": env.mac_hex,
    }
    raw = json.dumps(compact, separators=(",", ":")).encode("utf-8")
    if len(raw) > LORA_MAX_PAYLOAD_BYTES:
        raise EnvelopeError(f"encoded frame {len(raw)}B exceeds LoRa MTU {LORA_MAX_PAYLOAD_BYTES}B")
    return raw


def decode_frame(raw: bytes) -> MeshEnvelope:
    """Decode compact wire bytes back into a MeshEnvelope, failing closed."""
    if len(raw) > LORA_MAX_PAYLOAD_BYTES:
        raise EnvelopeError("received frame exceeds LoRa MTU")
    try:
        d = json.loads(raw.decode("utf-8"))
        return MeshEnvelope(
            envelope_id=str(d["i"]),
            payer_id=str(d["p"]),
            payee_id=str(d["r"]),
            amount_cents=int(d["a"]),
            seq=int(d["s"]),
            max_hops=int(d["m"]),
            hops_taken=int(d["h"]),
            mac_hex=str(d["k"]),
        )
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise EnvelopeError(f"malformed LoRa frame: {exc}") from exc


def _rf_medium_worker(
    rx_port: int,
    merchant_port: int,
    cfg: RFChannelConfig,
    expected_frames: int,
    stats_queue: mp.Queue,
) -> None:
    """Independent OS process emulating the physical ANATEL AU915 air interface."""
    margin = link_margin_db(cfg)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", rx_port))
    sock.settimeout(5.0)
    forwarded = 0
    dropped_rf = 0
    seen = 0
    try:
        while seen < expected_frames:
            try:
                payload, _ = sock.recvfrom(4096)
            except TimeoutError:
                break
            seen += 1
            if len(payload) > LORA_MAX_PAYLOAD_BYTES or margin < 0.0:
                dropped_rf += 1
                continue
            wire = payload
            if cfg.corrupt_first_frame and seen == 1 and len(wire) > 4:
                # Flip 1 byte in MAC/payload to emulate unrecovered RF noise
                arr = bytearray(wire)
                arr[-3] ^= 0x01
                wire = bytes(arr)
            for _ in range(max(1, cfg.replay_burst_factor)):
                sock.sendto(wire, ("127.0.0.1", merchant_port))
                forwarded += 1
        # Signal end-of-session sentinel to merchant
        sock.sendto(b"__EOF__", ("127.0.0.1", merchant_port))
    finally:
        sock.close()
        stats_queue.put({"forwarded": forwarded, "dropped_rf": dropped_rf, "margin_db": margin})


def _merchant_pos_worker(
    listen_port: int,
    prefunded_balances: dict[str, int],
    keys: dict[str, bytes],
    result_queue: mp.Queue,
) -> None:
    """Independent OS process emulating an offline Merchant POS terminal."""
    ledger = OfflineLedger(prefunded_balances, keys)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", listen_port))
    sock.settimeout(5.0)
    settled = 0
    rejected = 0
    errors: list[str] = []
    try:
        while True:
            try:
                raw, _ = sock.recvfrom(4096)
            except TimeoutError:
                break
            if raw == b"__EOF__":
                break
            try:
                env = decode_frame(raw)
                ledger.reconcile(env.relay_hop())
                settled += 1
            except EnvelopeError as exc:
                rejected += 1
                errors.append(str(exc))
    finally:
        sock.close()
        result_queue.put(
            {
                "settled": settled,
                "rejected": rejected,
                "errors": errors,
                "balances": dict(ledger.balances),
            }
        )


def _payer_pos_worker(medium_port: int, frames: list[bytes]) -> None:
    """Independent OS process emulating an offline Payer POS terminal."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        for frame in frames:
            sock.sendto(frame, ("127.0.0.1", medium_port))
            time.sleep(0.005)
    finally:
        sock.close()


def _reserve_udp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def run_multiprocess_rf_session(
    envelopes: list[MeshEnvelope],
    prefunded_balances: dict[str, int],
    keys: dict[str, bytes],
    cfg: RFChannelConfig,
) -> dict[str, object]:
    """Execute a real 3-process (Payer -> Virtual AU915 Medium -> Merchant) test."""
    frames = [encode_frame(e) for e in envelopes]
    medium_port = _reserve_udp_port()
    merchant_port = _reserve_udp_port()

    ctx = mp.get_context("spawn")
    rf_q: mp.Queue = ctx.Queue()
    merch_q: mp.Queue = ctx.Queue()

    p_merch = ctx.Process(
        target=_merchant_pos_worker,
        args=(merchant_port, prefunded_balances, keys, merch_q),
    )
    p_rf = ctx.Process(
        target=_rf_medium_worker,
        args=(medium_port, merchant_port, cfg, len(frames), rf_q),
    )
    p_payer = ctx.Process(target=_payer_pos_worker, args=(medium_port, frames))

    p_merch.start()
    p_rf.start()
    time.sleep(0.08)
    p_payer.start()

    p_payer.join(timeout=10)
    p_rf.join(timeout=10)
    p_merch.join(timeout=10)

    rf_stats = rf_q.get(timeout=5)
    merch_stats = merch_q.get(timeout=5)
    return {"rf": rf_stats, "merchant": merch_stats}
