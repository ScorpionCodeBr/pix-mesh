#!/usr/bin/env python3
"""Pix Mesh emulation demo. Deterministic (fixed seeds), stdlib only.

Run:  python3 demo.py
Everything printed here is EMULATION with stated assumptions -- no real
money, no radio, no production cryptography. See RESULTS.md / SPEC.md.
"""

from pix_mesh import Mesh, MerchantAcceptor, OfflineWallet, Rejected, lora
from pix_mesh.wallet import MAX_PAYEE_DAY_CENTS, MAX_PAYER_DAY_CENTS


def mode_a() -> None:
    print("=" * 68)
    print("MODE A -- mesh transport to a gateway (100 POS + 60 phones,")
    print("1 km x 1 km, 130 m radio range, 15% link loss, 300 envelopes)")
    print("=" * 68)
    scenarios = [
        ("Normal outage (2 of 4 gateways online)", Mesh(seed=42)),
        ("Partition, gateway only on one side",
         Mesh(seed=42, partition_x=500, online_gateways=1)),
        ("Severe (only 1 gateway online)", Mesh(seed=42, online_gateways=1)),
        ("No gateway online (total isolation)", Mesh(seed=42, online_gateways=0)),
    ]
    for name, mesh in scenarios:
        r = mesh.run(n_envelopes=300, ttl_seconds=120)
        latency = (f"median {r.median_latency:.1f}s, "
                   f"p95 {r.percentile(95):.1f}s" if r.latencies
                   else "no deliveries")
        print(f"{name}: delivered {r.delivered}/{r.injected} "
              f"({r.delivery_rate:.1%}), expired w/o debit {r.expired}, "
              f"{latency}, forwards {r.forwards}")


def abuse() -> None:
    print()
    print("=" * 68)
    print("ABUSE -- 3,000 junk envelopes flooding the same mesh")
    print("=" * 68)
    unchecked = Mesh(seed=7).run(n_envelopes=300, junk_envelopes=3000,
                                 relay_signature_check=False)
    checked = Mesh(seed=7).run(n_envelopes=300, junk_envelopes=3000,
                               relay_signature_check=True)
    print(f"Relays forward anything: legit delivered {unchecked.delivered}/300, "
          f"total forwards {unchecked.forwards} (mesh airtime/battery burned)")
    print(f"SPEC rule (relays only forward validly signed envelopes, dedup "
          f"by id): legit delivered {checked.delivered}/300, "
          f"total forwards {checked.forwards}")
    print("Junk dies at the first relay; quota per payer identity bounds")
    print("even validly-signed spam (see SPEC.md section 6).")


def mode_b() -> None:
    print()
    print("=" * 68)
    print("MODE B -- pre-funded offline microvalue (total isolation)")
    print("=" * 68)
    key = b"emulation-key-not-production"
    wallet = OfflineWallet("payer-1", key)
    wallet.load(20_000)  # R$ 200.00 loaded while online
    merchant = MerchantAcceptor("merchant-1", {"payer-1": key})
    now = 1_000_000.0

    env = wallet.pay("merchant-1", 2_500, now)  # R$ 25.00, the P2B median
    merchant.accept(env, now + 60)
    print(f"Honest R$ 25.00 payment accepted; wallet balance now "
          f"R$ {wallet.balance_cents / 100:.2f}")

    attacks = []
    try:
        merchant.accept(env, now + 120)
        attacks.append("replay ACCEPTED (BUG)")
    except Rejected as e:
        attacks.append(f"replay rejected ({e})")

    # Double spend: same counter, different envelope (cloned device state).
    from pix_mesh import Envelope
    clone = Envelope("payer-1", "merchant-1", 2_500, counter=env.counter,
                     issued_at=now, expires_at=now + 3600, mode="B").sign(key)
    try:
        merchant.accept(clone, now + 120)
        attacks.append("double spend ACCEPTED (BUG)")
    except Rejected as e:
        attacks.append(f"double spend rejected ({e})")

    env2 = wallet.pay("merchant-1", 1_000, now)
    try:
        merchant.accept(env2, now + 5 * 3600)  # after 4 h TTL
        attacks.append("expired envelope ACCEPTED (BUG)")
    except Rejected as e:
        attacks.append(f"expired envelope rejected ({e})")

    for line in attacks:
        print(" -", line)

    try:
        wallet.pay("merchant-1", 5_001, now)
        print(" - over-cap payment created (BUG)")
    except Rejected as e:
        print(f" - R$ 50.01 payment refused at wallet ({e})")
    try:
        wallet.pay("merchant-1", 5_000, now)
        wallet.pay("merchant-1", 5_000, now)
        wallet.pay("merchant-1", 5_000, now)
        wallet.pay("merchant-1", 5_000, now)  # exceeds balance/day cap
        print(" - spending beyond pre-funded balance allowed (BUG)")
    except Rejected as e:
        print(f" - spending beyond pre-funded balance/caps refused ({e})")

    print(f"Bounded loss if a payer device were fully compromised: at most "
          f"R$ {MAX_PAYER_DAY_CENTS / 100:.2f} per payer identity per day at "
          f"one merchant, and R$ {MAX_PAYEE_DAY_CENTS / 100:.2f} per merchant "
          f"per day across all payers (caps enforced at acceptance).")
    print(f"Audit log entries (hash-chained): {len(merchant.audit_log)}")


def lora_bridge() -> None:
    print()
    print("=" * 68)
    print("LORA BRIDGE -- honest capacity (256-byte envelope, assumed")
    print("1% duty cycle; arithmetic, not radio measurement)")
    print("=" * 68)
    for row in lora.capacity_table():
        print(f"{row['spreading_factor']}: {row['rate_bps']} bit/s, "
              f"airtime {row['airtime_s']}s/envelope, "
              f"~{row['envelopes_per_hour_1ch']} envelopes/hour/channel, "
              f"~{row['envelopes_per_hour_8ch']}/hour on 8 channels")
    print("Conclusion: LoRa drains prioritized essentials out of an isolated")
    print("area. It does not carry a city's normal payment volume.")


if __name__ == "__main__":
    mode_a()
    abuse()
    mode_b()
    lora_bridge()
    print()
    print("Emulation only: no real money, no hardware, no production crypto.")
