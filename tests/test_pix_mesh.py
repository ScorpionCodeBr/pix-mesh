"""Tests for Pix Mesh emulation. Run: python3 -m unittest discover -s tests"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pix_mesh import Envelope, Mesh, MerchantAcceptor, OfflineWallet, Rejected, lora
from pix_mesh.wallet import MAX_PAYEE_DAY_CENTS, MAX_TX_CENTS

KEY = b"test-key-emulation-only"
NOW = 1_000_000.0


def make_wallet(balance=20_000):
    w = OfflineWallet("payer-1", KEY)
    w.load(balance)
    return w


def make_merchant():
    return MerchantAcceptor("merchant-1", {"payer-1": KEY})


class TestEnvelope(unittest.TestCase):
    def test_signature_roundtrip_and_tamper(self):
        env = Envelope("payer-1", "merchant-1", 2500, 1, NOW, NOW + 3600,
                       mode="B").sign(KEY)
        self.assertTrue(env.verify(KEY))
        env.amount_cents = 9999  # tamper after signing
        self.assertFalse(env.verify(KEY))

    def test_expiry(self):
        env = Envelope("payer-1", "merchant-1", 100, 1, NOW, NOW + 10)
        self.assertFalse(env.is_expired(NOW + 5))
        self.assertTrue(env.is_expired(NOW + 11))


class TestModeB(unittest.TestCase):
    def test_honest_payment_decrements_balance(self):
        w, m = make_wallet(), make_merchant()
        env = w.pay("merchant-1", 2500, NOW)
        m.accept(env, NOW + 60)
        self.assertEqual(w.balance_cents, 20_000 - 2500)
        self.assertEqual(m.accepted_today_cents, 2500)
        self.assertEqual(len(m.audit_log), 1)

    def test_replay_rejected(self):
        w, m = make_wallet(), make_merchant()
        env = w.pay("merchant-1", 2500, NOW)
        m.accept(env, NOW + 60)
        with self.assertRaises(Rejected):
            m.accept(env, NOW + 120)

    def test_double_spend_same_counter_rejected(self):
        w, m = make_wallet(), make_merchant()
        env = w.pay("merchant-1", 2500, NOW)
        m.accept(env, NOW + 60)
        clone = Envelope("payer-1", "merchant-1", 2500, counter=env.counter,
                         issued_at=NOW, expires_at=NOW + 3600,
                         mode="B").sign(KEY)
        with self.assertRaises(Rejected):
            m.accept(clone, NOW + 120)

    def test_expired_envelope_rejected(self):
        w, m = make_wallet(), make_merchant()
        env = w.pay("merchant-1", 1000, NOW)
        with self.assertRaises(Rejected):
            m.accept(env, NOW + 5 * 3600)

    def test_per_transaction_cap(self):
        w = make_wallet(100_000)
        with self.assertRaises(Rejected):
            w.pay("merchant-1", MAX_TX_CENTS + 1, NOW)

    def test_cannot_spend_beyond_prefunded_balance(self):
        w = make_wallet(3_000)  # only R$ 30.00 loaded
        w.pay("merchant-1", 3_000, NOW)
        with self.assertRaises(Rejected):
            w.pay("merchant-1", 100, NOW)

    def test_payer_daily_cap(self):
        w = make_wallet(100_000)
        for _ in range(4):  # 4 x R$ 50 = R$ 200 daily cap
            w.pay("merchant-1", MAX_TX_CENTS, NOW)
        with self.assertRaises(Rejected):
            w.pay("merchant-1", 100, NOW)

    def test_merchant_daily_cap_bounds_loss(self):
        m = make_merchant()
        # Forged-but-validly-signed claims (compromised payer key) are
        # still bounded by the merchant daily cap.
        accepted = 0
        for counter in range(1, 200):
            env = Envelope("payer-1", "merchant-1", MAX_TX_CENTS, counter,
                           NOW, NOW + 3600, mode="B").sign(KEY)
            try:
                m.accept(env, NOW + 60)
                accepted += MAX_TX_CENTS
            except Rejected:
                break
        self.assertLessEqual(accepted, MAX_PAYEE_DAY_CENTS)

    def test_wrong_payee_and_bad_signature_rejected(self):
        w, m = make_wallet(), make_merchant()
        env = w.pay("other-merchant", 1000, NOW)
        with self.assertRaises(Rejected):
            m.accept(env, NOW + 60)
        env2 = Envelope("payer-1", "merchant-1", 1000, 99, NOW,
                        NOW + 3600, mode="B").sign(b"wrong-key")
        with self.assertRaises(Rejected):
            m.accept(env2, NOW + 60)


class TestModeA(unittest.TestCase):
    def test_delivery_in_normal_outage(self):
        r = Mesh(seed=42).run(n_envelopes=300)
        self.assertGreater(r.delivery_rate, 0.8)
        self.assertLess(r.percentile(95), 120)  # within TTL

    def test_partition_reduces_but_does_not_zero_delivery(self):
        normal = Mesh(seed=42).run(n_envelopes=300)
        # Split neighborhood, surviving gateway only on one side: the
        # other side's envelopes expire without debit (Mode B territory).
        split = Mesh(seed=42, partition_x=500,
                     online_gateways=1).run(n_envelopes=300)
        self.assertLess(split.delivery_rate, normal.delivery_rate)
        self.assertGreater(split.delivery_rate, 0.3)
        self.assertLess(split.delivery_rate, 0.75)

    def test_no_gateway_no_delivery_no_debit(self):
        r = Mesh(seed=42, online_gateways=0).run(n_envelopes=100)
        self.assertEqual(r.delivered, 0)
        self.assertEqual(r.expired, 100)

    def test_deterministic_seed(self):
        a = Mesh(seed=123).run(n_envelopes=100)
        b = Mesh(seed=123).run(n_envelopes=100)
        self.assertEqual(a.delivered, b.delivered)
        self.assertEqual(a.latencies, b.latencies)

    def test_signature_check_contains_flood(self):
        unchecked = Mesh(seed=7).run(n_envelopes=300, junk_envelopes=3000,
                                     relay_signature_check=False)
        checked = Mesh(seed=7).run(n_envelopes=300, junk_envelopes=3000,
                                   relay_signature_check=True)
        self.assertGreater(checked.delivery_rate, 0.9)
        # Junk no longer burns mesh airtime: forwards collapse.
        self.assertLess(checked.forwards, unchecked.forwards // 4)


class TestLoRa(unittest.TestCase):
    def test_airtime_math(self):
        self.assertAlmostEqual(lora.airtime_seconds(256, 5120), 0.4, places=6)
        self.assertGreater(lora.airtime_seconds(256, 293), 6.0)

    def test_capacity_is_essentials_only(self):
        rows = {r["spreading_factor"]: r for r in lora.capacity_table()}
        sf12 = rows["SF12 (long range)"]["envelopes_per_hour_1ch"]
        sf7 = rows["SF7 (short range)"]["envelopes_per_hour_1ch"]
        self.assertLess(sf12, 20)      # a trickle at long range
        self.assertGreater(sf7, sf12)  # faster only at short range


if __name__ == "__main__":
    unittest.main()
