# Pix Mesh — a hybrid mesh contingency network for payments

*Português: [README.pt-BR.md](README.pt-BR.md)*

**What happens to a country that pays by phone when the network goes
down?** This project studies a planned degraded mode for instant
payments: signed payment envelopes carried hop by hop through a mesh of
POS terminals, volunteer smartphones and LoRa gateways until they reach
connectivity — and, in total isolation, pre-funded offline microvalues
with bounded risk and deferred settlement.

> **Honest status:** this is an open design study plus a deterministic
> Python emulation. No real money, no hardware, no production
> cryptography, no affiliation with or endorsement by the Banco Central
> do Brasil (BCB) or any public agency. "Pix" is the instant-payment
> system created and operated by the BCB; the name is used here only
> descriptively, to identify the system whose continuity is studied.
> No official logos are used.

## Why

Pix became essential infrastructure in Brazil. Figures published by the
BCB in November 2026: **154 million individual users (~89% of the adult
population)**, 14 million active companies, over 1 billion registered
keys, and in 2025 **almost 80 billion transactions moving over
R$ 35 trillion**. In the second half of 2025 Pix accounted for **54.7%
of all payment transactions** in the country, while cash fell to about
**12% of in-store purchase value** — the lowest share in Latin America.
The median person-to-business Pix in 2025 was **R$ 25**.

That success concentrates risk. Partial unavailability episodes were
confirmed by the BCB in November–December 2026, attacks on companies and
institutions connected to the Pix ecosystem were reported in 2025–2026,
and sector reports point to AI-enabled attacks on financial services
growing ~89% year over year. Meanwhile the offline substitute is not in
production: the BCB's announced offline proximity Pix (November 2026)
has no public launch date, rule, or limits, and only waives the payer's
connection; the Drex retail pilot was shut down in November 2025 and
redirected to institutional infrastructure.

Sources: BCB, "Pix celebra 6 anos…" (16 Nov 2026) and Pix Management
Report / Retail Payment Statistics (2025–2026), https://www.bcb.gov.br;
Global Payments Report 2026 (cash share); financial-threat sector
reports 2025–2026 (AI-enabled attacks, DDoS, ransomware); public news
on 2026 partial-unavailability episodes. A technical note developing
this proposal was sent to the BCB and to Brazil's intelligence agency
(ABIN) in December 2026; this repository is the runnable companion.

## The three modes

- **Mode A — mesh transport (zero counterparty risk).** The payment
  order, signed by the payer device and encrypted end to end, hops
  POS→POS, POS→smartphone, smartphone→smartphone, or via LoRa to a
  gateway with connectivity, then settles normally. Relays are blind:
  they cannot read, alter, or approve. No path ⇒ envelope expires ⇒
  nothing is debited.
- **Mode B — pre-funded offline microvalue (total isolation).** Payment
  is accepted only against value loaded while online into a secure
  element and decremented atomically — digital cash, never a promise
  against an account balance. Study caps: R$ 50/transaction,
  R$ 200/payer/day, R$ 2,000/merchant/day, 4-hour expiry, deferred
  settlement, hash-chained audit log.
- **Mode C — essentials priority.** In prolonged disaster or attack,
  only essential categories and short coordination messages move, with
  smaller caps and strict priority.

Full design, envelope format, relay rules, LoRa capacity math and
threat model: [SPEC.md](SPEC.md). Measured emulation numbers:
[RESULTS.md](RESULTS.md).

## Honest limits

- **LoRa is a narrow bridge**, not a city network: at long range a
  256-byte envelope takes ~7 s of airtime; even at short range and an
  assumed 1% duty cycle, one channel drains ~96 envelopes/hour. It
  carries prioritized essentials, not normal volume.
- **If the settlement core is down, the mesh cannot settle.** It queues
  with integrity while Mode B carries microvalues.
- **Emulation only:** HMAC signatures stand in for secure-element keys;
  no radio propagation, commercial terminal, or mobile-OS behaviour is
  measured. Cross-merchant double-spend by a cloned device is bounded
  by caps and detected at settlement, not eliminated offline.
- **Regulation is the hard part:** risk allocation, consumer
  communication, terminal certification and spectrum rules are policy
  decisions this code cannot make.

## Run it

Python 3.10+, standard library only.

```bash
python3 demo.py                      # scenarios + measured numbers
python3 -m unittest discover -s tests -v
```

## Layout

```
pix_mesh/envelope.py   signed envelope (HMAC emulation, labelled)
pix_mesh/wallet.py     Mode B pre-funded wallet + merchant acceptance
pix_mesh/network.py    Mode A mesh flooding emulation (seeded)
pix_mesh/lora.py       LoRa capacity arithmetic
demo.py                runnable scenarios
tests/                 unittest suite
SPEC.md  RESULTS.md    design + measured numbers
```

## Sibling projects

ResilientMesh (emergency mesh transport), Farol (resilient terrestrial
positioning and trusted time without GNSS), CronoHash (signed,
hash-anchored audit records). Pix Mesh is separate and
payments-specific: ResilientMesh transports, Farol anchors time,
CronoHash proves what was accepted in isolation.

## Contribute

Ideas, criticism and better numbers are welcome — especially from
people who run payment infrastructure, radio networks, or secure
elements. Open an issue with the scenario you think breaks the design;
adversarial review is the point. By ScorpionCodeBr. MIT license.
