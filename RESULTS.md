# Results — emulation run of 2026-12-16

**Everything below is emulation** with stated assumptions and fixed
seeds: no real money, no radio hardware, no production cryptography
(HMAC stands in for secure-element signatures). Reproduce with
`python3 demo.py` and `python3 -m unittest discover -s tests`
(18 tests, all passing at the time of this run).

## Assumptions

Neighborhood 1 km × 1 km; 100 POS terminals + 60 volunteer phone relays
at seeded random positions; 4 corner gateways; 130 m radio range; 15%
per-link loss; mean 0.35 s delay per hop; 300 envelopes injected from
random POS terminals over 30 s; 120 s envelope TTL; flooding with
deduplication by envelope id.

## Mode A — mesh transport

| Scenario | Delivered | Expired w/o debit | Median latency | p95 latency |
|---|---|---|---|---|
| Normal outage (2 of 4 gateways online) | 299/300 (99.7%) | 1 | 0.7 s | 1.6 s |
| Partition, gateway only on one side | 166/300 (55.3%) | 134 | 0.5 s | 1.4 s |
| Severe (only 1 gateway online) | 300/300 (100%) | 0 | 1.0 s | 2.5 s |
| No gateway online (total isolation) | 0/300 (0%) | 300 | — | — |

Reading: in a dense neighborhood mesh, reaching *some* gateway is easy;
the binding constraint is whether any gateway has connectivity and
whether a partition separates payers from it. Envelopes that never
arrive expire with no debit — the failure mode is "payment did not
happen", never "money vanished". Latencies are optimistic because the
emulated mesh is dense and contention-free; treat them as a lower bound
under these assumptions, not a field prediction.

## Abuse — flood containment

3,000 unsigned junk envelopes injected alongside 300 legitimate ones:

| Relay policy | Legit delivered | Total forwards |
|---|---|---|
| Forward anything | 300/300 | 539,441 |
| SPEC rule: forward only validly signed, dedup by id | 300/300 | 48,806 |

Junk dies at the first relay; mesh airtime/battery burn falls ~11×.
Per-payer-identity quotas (SPEC §3/§6) bound even validly-signed spam;
that path is specified but not separately measured here.

## Mode B — pre-funded offline microvalue

Verified by demo and tests: honest R$ 25.00 payment accepted with atomic
decrement; **replay rejected**; **double spend (reused counter)
rejected**; **expired envelope rejected**; R$ 50.01 refused at the
wallet (per-transaction cap); spending beyond the pre-funded balance or
daily caps refused. Even with a fully compromised payer key, acceptance
caps bound loss to **R$ 200/payer identity/day** at one merchant and
**R$ 2,000/merchant/day** across all payers. Each acceptance appends a
hash-chained audit record for deferred settlement.

## LoRa bridge capacity (arithmetic, assumed 1% duty cycle)

| Spreading factor | Airtime / 256-byte envelope | Envelopes/hour/channel | 8 channels |
|---|---|---|---|
| SF7 (short range) | 0.37 s | ~96 | ~769 |
| SF9 (medium range) | 1.16 s | ~31 | ~248 |
| SF12 (long range) | 6.99 s | ~5 | ~41 |

LoRa drains prioritized essentials out of an isolated area. It does not
carry a city's normal payment volume — by orders of magnitude.

## What this does not prove

- Real radio propagation, interference, or urban range.
- Commercial POS or smartphone behaviour (OS background limits, battery).
- Secure-element tamper resistance or production cryptography.
- Cross-merchant double-spend elimination (bounded by caps, detected at
  deferred settlement — not eliminated offline).
- Regulatory, economic, or institutional viability.

Those remain open limits for a real pilot, exactly as stated in the
technical note this project accompanies.
