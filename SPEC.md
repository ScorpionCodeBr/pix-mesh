# Pix Mesh — Specification (draft v0.2, concept)

Status: **draft for study**. This document postulates a contingency
concept. It is a design statement, not an implementation: this
repository contains no code. Nothing here is production payment
infrastructure, and nothing here is affiliated with or endorsed by the
Banco Central do Brasil (BCB) or any public agency. "Pix" names the
instant-payment system created and operated by the BCB; this project uses
the word descriptively, to say which system's continuity it studies.

## 1. Problem and modes

Brazil's dominant payment rail depends on connectivity at the point of
sale, while cash has receded too far to serve as an instant fallback at
national scale (see README for figures and sources). Pix Mesh defines a
planned degraded mode in three tiers:

- **Mode A — mesh transport.** Signed, end-to-end-encrypted payment
  envelopes hop POS→POS, POS→smartphone, smartphone→smartphone, or via a
  LoRa gateway until reaching connectivity, then settle normally through
  the existing instant-payment infrastructure (SPI). Relays are blind:
  they cannot read, alter, or approve a payment. If no path exists, the
  envelope expires and **nothing is debited**.
- **Mode B — pre-funded offline microvalue.** In total isolation, a
  merchant may accept a claim only against value loaded *while online*
  into the payer device's secure element and decremented atomically at
  payment time. Never a promise against an account balance. Settlement
  is deferred until connectivity returns.
- **Mode C — essentials priority.** In prolonged disaster/attack, only
  essential categories and short coordination messages are carried, with
  smaller caps and strict priority queues.

Failure classes are distinct: access failure (Mode A), telecom failure
(Modes A/B/C), and **core failure** — if the central settlement system
itself is down, the mesh cannot settle; it transports, queues with
integrity, and Mode B carries microvalues until restoration.

## 2. Envelope format

| Field | Meaning |
|---|---|
| `envelope_id` | Unique idempotency identifier (UUID); dedup key everywhere |
| `payer_id` | Pseudonymous payer-device identifier (rotating in production) |
| `payee_id` | Merchant/receiver identifier |
| `amount_cents` | Integer centavos; no floating-point money |
| `counter` | Monotonic counter of the payer device; never reused |
| `issued_at`, `expires_at` | Trusted-time timestamps; short validity |
| `mode` | `A` transport-to-settlement, `B` offline claim |
| `priority` | `0` essential/emergency, `1` normal |
| `signature` | Signature by a key provisioned by the payer's institution |

Production requirements: asymmetric signatures verifiable offline against
the institution's public key, certificate chain, dated revocation lists,
binary encoding with a ~256-byte budget, end-to-end encryption of the
payload to the receiving institution, metadata minimization, rotating
temporary identifiers.

## 3. Relay rules (Mode A)

1. **Blind transport.** Relays forward opaque envelopes; they hold no key
   to read payer, payee, or amount.
2. **Signed-only forwarding.** A relay forwards only envelopes carrying a
   valid institution signature. Unsigned junk dies at the first relay —
   this, plus dedup, is the primary flood defence.
3. **Deduplication.** Each node forwards a given `envelope_id` at most
   once.
4. **Expiry.** Envelopes past `expires_at` are dropped, never settled.
5. **Quotas.** Per-payer-identity and per-node forwarding quotas bound
   even validly-signed spam; essentials (priority 0) preempt normal
   traffic.
6. **Voluntary phone relays.** Smartphone participation is opt-in, with
   battery/data limits. POS terminals, shop routers and fixed gateways
   are the backbone; phones are a complement, because mobile OSes limit
   background BLE/Wi-Fi operation.
7. **Acknowledgement path.** Settlement confirmation returns through the
   mesh when possible; absence of ACK within validity means "not
   settled", never "maybe debited".

## 4. Mode B rules (offline microvalue)

1. **Pre-funded only.** Balance increases only while online; each payment
   decrements it atomically and increments the device counter.
2. **Caps (study values):** R$ 50.00 per transaction (the 2025 median
   person-to-business Pix was R$ 25), R$ 200.00 per payer per day,
   R$ 2,000.00 per merchant per day. Caps are enforced at the wallet
   *and* at merchant acceptance, so a compromised payer device has
   bounded blast radius.
3. **Short expiry:** 4 hours in this draft. Expired claims are refused.
4. **Replay/double-spend refusal:** merchant rejects an already-accepted
   `envelope_id` and any counter ≤ the last counter seen from that payer.
   Cross-merchant double-spend of a cloned device is bounded by caps and
   detected at deferred settlement; it cannot be fully prevented offline
   without hardware attestation — stated plainly.
5. **Audit log:** each acceptance appends a hash-chained record
   (CronoHash-style), so deferred settlement is auditable without
   trusting either party's word.
6. **Risk allocation** (guarantee fund / participant loss-sharing,
   consumer communication that offline acceptance is conditional) is a
   regulatory design question, out of scope for this concept.

## 5. LoRa bridge capacity (honest math)

Assumptions: 256-byte binary envelope; indicative rates at 125 kHz
bandwidth; **assumed** 1% duty cycle for planning (actual limits depend
on Anatel rules for 915–928 MHz, dwell-time rules, and channel plan).

| Spreading factor | Rate | Airtime/envelope | Envelopes/hour/channel | 8 channels |
|---|---|---|---|---|
| SF7 (short range) | 5,470 bit/s | 0.37 s | ~96 | ~769 |
| SF9 (medium range) | 1,760 bit/s | 1.16 s | ~31 | ~248 |
| SF12 (long range) | 293 bit/s | 6.99 s | ~5 | ~41 |

Conclusion: LoRa drains prioritized essentials out of an isolated area.
It does **not** carry a city's normal payment volume. Wi-Fi/BLE form the
dense local mesh; LoRa is the long, narrow bridge. Urban range is far
below rural range; no radio propagation is measured here.

## 6. Threat model

| Threat | Defence in this design | Residual risk |
|---|---|---|
| Double spend (cloned device) | Atomic decrement, monotonic counter, caps, settlement detection | Bounded loss until settlement; needs hardware attestation to eliminate |
| Replay | Idempotency id + counter checks at acceptance | Cross-merchant replay bounded by caps |
| Forged envelopes | Institution-provisioned keys, offline verification | Key compromise bounded by caps + revocation freshness |
| Flood / Sybil relays | Signed-only forwarding, dedup, per-identity quotas, expiry | Valid-credential spam bounded by quota; RF jamming out of scope |
| Metadata surveillance | E2E encryption, rotating ids, minimal routing metadata | Traffic analysis by a local observer remains possible |
| Clock manipulation | Trusted time source (Farol layer), short expiry, counters | A device with no trusted time must refuse Mode B |
| Core (SPI) outage | Queue with integrity; Mode B microvalues | No settlement until restoration — by design, stated openly |
| AI-accelerated attack | Degraded-mode operation as a requirement, not an afterthought | Attacker adaptation is continuous; exercises must recur |
| RF jamming | Contact/NFC, card and cash fallback; essentials priority | **Not answered** — a determined jammer kills the mesh first |
| Compromised POS / colluding merchant | Caps, counters, audit chain, snapshot-age good faith, aggregate fund limits | Bounded and attributable, not prevented; fund farming scales with fake identities |
| Relay withholding / eclipse | Many egress points, dedup, expiry, ACK-or-not-settled | A fully eclipsed area degrades to Mode B; liveness is not guaranteed |
| Revocation staleness | Snapshot-age cap decay, purse cap, suspension policy | Exposure window = snapshot age + envelope TTL, bounded by caps |

## 7. Relation to sibling projects

- **ResilientMesh** — the general-purpose emergency mesh transport
  (Wi-Fi/Bluetooth/LoRa). Pix Mesh is a separate, payments-specific
  project; it borrows the transport concept and its adversarial-review
  lessons (forgeable fragments/ACKs, unsigned flood, LoRa duty-cycle
  limits become requirements here), without depending on its code.
- **Farol** — resilient terrestrial positioning and trusted national
  time without GNSS/internet. Mode B expiry is only as honest as the
  clock; Farol's time layer is the proposed answer to "what time is it,
  really?" during an outage.
- **CronoHash** — signed, hash-anchored auditable records. Mode B
  acceptance logs follow the same pattern for deferred settlement.

## 7.1 Adaptation to other countries

The design is jurisdiction-neutral. A country adapting it substitutes
its own settlement core, currency and caps (sized to its median retail
transaction), radio bands and spectrum rules (LoRa frequency plans
differ by region), terminal certification, consumer-protection and
risk-allocation rules, and language. What transfers unchanged is the
pattern: blind mesh transport to normal settlement, pre-funded offline
microvalue with bounded loss, and essentials priority under prolonged
failure.

Resilience in hybrid war is the core issue. Countries facing imminent
or ongoing war are the primary adaptation case: where payment communications may be attacked systematically —
denial-of-service against banks, strikes on the power system, severed
undersea cables, navigation interference — the degraded mode must be
planned, capped, exercised and legally allocated in peacetime. Ukraine
engineered payment continuity under invasion and blackouts, Taiwan
debates dual-offline money against financial war, and northern-European
states now treat payment continuity as civil preparedness after Baltic
cable damage. The concept's three modes map directly onto that need:
no single link to cut, bounded offline value, essentials first.

## 8. What this concept does not prove

Real radio propagation, commercial POS behaviour, secure-element tamper
resistance, mobile-OS background relay viability, regulatory acceptance,
or economic viability. Those remain open questions for whoever
builds and regulates it, labelled as such.

## 9. Quantitative sizing (2026-12-17 refinement)

Baseline, grounded: almost 80 billion Pix transactions in 2025 over a
population of ~213 million is ~1.03 transactions per inhabitant per
day, all types; person-to-business is ~43% of count, ~0.44 per
inhabitant per day. The daily record of 4 Dec 2026 was 330.5 million
transactions (~3,825/second averaged over the day; central-bank figures
reported Dec 2026).

Degraded demand is the essential slice, not normal volume. With
essentials at a declared hypothesis of 20–50% of P2B count (central
35%, grounded in supermarket share of retail revenue and household
food budget share, 2024–2025 statistics) and peak hour at twice the
12-hour average, essential peak demand is approximately:

| Area | Essential peak |
|---|---|
| Neighbourhood, 10k inhabitants | ~260/hour |
| City, 500k inhabitants | ~12,900/hour (3.6/second) |
| Capital, 5M inhabitants | ~129,000/hour (36/second) |

Local mesh capacity is not the bottleneck. A derated planning figure
for Wi-Fi multi-hop is 50–300 envelopes/second per cell and for BLE
5–40/second per cell (256–288-byte envelopes, declared assumptions);
one neighbourhood's entire essential peak is ~0.07/second. What does
not close is naive flooding (cost grows with node count) and a single
egress funnel for a city: directed routing to many egress points is a
requirement, not an optimization.

LoRa, corrected: the table in §5 is a per-transmitter duty-cycle
reading, not a channel limit. In the Brazilian 915–928 MHz plan the
binding rule is a 400 ms dwell time, so a 256–288-byte envelope at
SF9/SF12 does not fit one uplink and needs fragmentation or SF7; the
radio FIFO also caps one frame at 255 bytes. Aggregated planning
(ALOHA, 5–10% occupancy, declared hypothesis): SF7 ~3,900–7,800
envelopes/hour per 8-channel gateway area, SF9 ~1,240–2,480, SF12
~210–410. A neighbourhood closes with one SF7/SF9 area; a 500k city
needs several; a capital does not close over LoRa — one SF7 gateway
carries roughly 0.6–6% of its essential peak. LoRa drains a
prioritized subset; total-isolation volume belongs to Mode B.

Fleet: 55.6 million POS terminals were reported in Brazil in Q2 2026
(central-bank statistics, with double counting across acquirers;
14.3 million shared). Even at a declared 1% usable as relays, a 10k
neighbourhood has ~26 relay nodes. Urban node density is not the
bottleneck; distribution, power and permission are. Smartphone
internet use reached 84% of the population aged 10+ in 2024 and NFC
payment use ~64% of smartphone owners in Nov 2025, unevenly across
platforms — QR/BLE must be a first-class path, NFC an accelerator.

Latency: Mode A local mesh 0.3–2 s, planning p95 5–30 s, so a 15–30
minute transport validity is coherent; via LoRa the queue dominates.
Three clocks must not be conflated (parameter change adopted here):
**transport validity** (Mode A, minutes to a few hours; expired means
never debited, absolutely), **checkout decision deadline** (30–120 s;
the merchant cannot wait for a LoRa ACK), and **acceptance vs
presentment** in Mode B (acceptance window in hours, presentment for
settlement in days — §11). Mode B decision is local, under ~2–5 s.

## 10. Cryptography, secure element, keys (specified)

Two profiles, because hardware decides. Profile **E**: Ed25519
signatures (64 B) with X25519/HPKE encryption. Profile **P**: ECDSA
P-256 with deterministic nonces (raw 64 B signature) and ECDH
P-256/HPKE, because documented mobile StrongBox-class keystores do
P-256, not Ed25519/X25519. Mode A is two-layer, resolving an earlier
contradiction: an outer signed header relays can verify (signed-only
forwarding) around an inner instruction encrypted to the payer's
institution, with a merchant invoice challenge binding the amount.
Mode B is a signed claim readable by the accepting merchant locally
and re-encrypted when forwarded.

Byte budget with real sizes: Mode A profile E ≈240 B encoded, Mode B
≈155 B. A universal 256-byte budget does **not** close for profile P
(~273 B) or first-contact self-contained credentials (~267 B);
certificate chains and post-quantum signatures (ML-DSA-44 alone is
2,420 B) are out by a wide margin. **Honest universal budget: 288
bytes**, fragmented over LoRa. Airtime recalculated with preamble/FEC
at 1% assumed per-transmitter duty: ~94/30/4 envelopes/hour
(SF7/SF9/SF12) for Mode A-E, ~73/23/3 fragmented at 288 B. The §5
conclusion stands and strengthens.

Assurance tiers follow hardware, not hope (declared hypothesis):
SE-2 (embedded secure element, SIM, card, StrongBox-class) carries
full Mode B caps; SE-1 (TEE) half caps; software-only wallets get
**no Mode B**. Attestation happens at provisioning (challenge,
certificate chain, security level), never per payment. The loaded
purse itself is capped — **R$ 200 study value** — closing a hole in
v0.1, which capped spending but not loading; load epochs are
monotonic against rollback, credential rotation (90-day study value)
never resets caps. Revocation freshness is the real exposure window:
a compromised key mints fresh claims, so acceptance decays with
snapshot age (≤24 h full caps, 24–72 h half, >72 h essentials only;
no snapshot or no trusted time means Mode B refuses).

Caps, revised: R$ 50/transaction and R$ 200 loaded purse stand as
study values; the per-day payer cap becomes a **cumulative offline
allowance** reset only online (a calendar-day cap is unenforceable
across offline merchants and depends on a trusted clock); the flat
R$ 2,000/merchant/day cap (~80 median transactions — a supermarket
exhausts it in the morning, a fake identity finds it generous) becomes
category/turnover-based, with aggregate guarantee-fund limits per
event/region/cluster.

## 11. Deferred settlement without a hole

Protocol: (1) acceptance checks — signature, caps, counter, snapshot
age, per-payer-per-merchant limit; (2) hash-chained audit record;
(3) presentment within 72 h of reconnection, 30-day absolute cap
(study values; compare UPI Lite X reconnection within 4 days and
Swedish 7-day terminal storage); (4) deduplication by envelope id and
(credential, epoch, counter); (5) **ordering by counter, not
arrival** — a clone fork shows the same counter twice, one claim is
honoured from the purse, the excess goes to the guarantee fund;
(6) cap re-check at clearing; (7) settlement over normal rails;
(8) release/refund to the payer after the deadline; disputes are
decided on the signed claim plus audit chain, with merchant good
faith judged by the snapshot age recorded at acceptance. A merchant
who disappears leaves the payer refunded at the deadline; a payer who
disappears still settles from the pre-funded purse.

Invariants: honoured value never exceeds loaded value per epoch;
single honour per counter; no debit without a valid signature;
bounded blast radius per credential; payer loss capped at loaded
value; honest expiry. Liveness: eventual settlement or reasoned
rejection, eventual release, no "maybe debited" state. Declared
impossibility: cross-merchant double-spend of a cloned secure element
cannot be prevented offline — only bounded and detected.

Loss model (declared scenarios, excess = compromised credentials ×
(clone factor − 1) × R$ 200 purse): neighbourhood episode excess
~R$ 8k, guarantee fund ~R$ 24k; city ~R$ 360k, fund ~R$ 1.08M;
regional ~R$ 7.6M, fund ~R$ 15.2M (roughly 0.8–1.9% of gross capped
exposure). Systemic compromise is not fund-coverable; the answer is
cap decay and Mode B suspension, declared openly.

Goods-release rule, named: Mode A is zero-counterparty-risk **only**
if goods are released on settlement ACK. Release on acceptance is
priced merchant risk and must be labelled as such at the terminal.
Conditional acceptance is communicated before, at the terminal, and
after — never an unqualified "approved".

## 12. Governance and activation

Named decisions: the scheme operator declares degraded mode — a
participant does not self-declare. Because a declaration cannot reach
an already-isolated area, activation is pre-delegated through a
pre-signed policy bundle verifiable offline, with objective triggers
(study values: ≥30 min without connectivity, valid bundle, trusted
time, revocation snapshot within the decay table), automatic 72-hour
sunset, renewal, and anti-flapping hysteresis. Civil defence owns the
essentials list; the operator owns caps, queues and settlement. Mode
B suspension authority travels as signed priority-0 policy. Exercises
are part of the design: quarterly tabletop, semiannual live, annual
national with a clone-and-core-failure red team — a degraded mode
never exercised does not exist. Loss allocation belongs in scheme
regulation, never in a consumer click-through; post-episode public
accounting is required. Privacy by design: relays near-blind, no
category code in the envelope (a pharmacy category would leak
sensitive data), linkability only within a load epoch and declared,
minimum retention.

## 13. World state of the art, compared

Offline payment is being built everywhere, in three machines:
deferred authorization on issuer credit (Swedish offline chip cards:
floor limit at least SEK 2,000, one-week cumulative chip limit, 7-day
terminal storage, essentials for up to seven days from July 2026;
Norway 6 h/7-day windows; Denmark DKK 20,000 accumulated; Estonia
exercised offline card payment live in June 2026 and phone-only
customers could not pay), pre-funded stored value (digital euro
offline on a secure chip, pilot from H2 2027, holding cap under
discussion around €3,000; e-CNY dual-offline NFC, anonymous wallet
¥2,000/transaction, ¥5,000/day, ¥10,000 balance; UPI Lite X NFC,
₹500/transaction, ₹2,000 wallet, ₹4,000/day, merchant reconnects
within 4 days; Sand Dollar tiered B$500/B$8,000; Ghana eCedi offline
pilot ~173 participants, launch postponed), and hardened physical
points (Ukraine Power Banking: branches with alternative power,
satellite links, secure cash, offline capacity).

Verdict on the differential: architecturally real, operationally
unproven. No production or pilot system above transports the payment
**order** through blind relays to live settlement; they authorize at
the edge, transfer pre-funded value, or harden physical points. The
mechanism exists as prior art in open cryptoasset experiments
(signed transactions over Bluetooth/LoRa mesh to a gateway), so it is
not novel in the abstract; the novelty would be integrating it as
the planned degraded mode of a national instant rail. It pays only
in the middle topology — merchant offline, some node a few hops away
online, core up. Total isolation falls back to Mode B/card/cash;
core down queues, never settles. Measurements that would refute
Mode A are named: rarity of partial connectivity in real incidents,
real relay density and background-relay viability, merchants
refusing release without ACK.

## 14. Objections, answered — including the unanswered

- **Cash / offline cards / satellite:** complements, not substitutes.
  Cash acceptance and circulation have receded; card floor limits are
  issuer credit with their own caps and terminal storage; satellite
  backhaul hardens points, not every till. The Iberian blackout of
  28 Apr 2025 cut card payments ~41–42% — power and connectivity fail
  together.
- **Compromised POS / colluding merchant:** bounded and attributable
  (caps, counters, audit chain, snapshot-age good faith), not
  prevented. Fund farming multiplies with fake identities; aggregate
  per-event/region fund limits are required.
- **RF jammer:** **not answered.** A determined jammer kills the mesh
  first; fallback is contact/NFC, card and cash. Stated plainly.
- **Batteries and mobile OS:** partial. POS/fixed nodes are the
  backbone; phone relay needs an energy budget, minimum topology and
  default-on opt-in design not yet specified to measurement.
- **Cost and who pays:** **not answered.** Cost lines and candidate
  payers are listed in the study notes; an illustrative 0.1 centavo
  per transaction over ~80 billion/year (~R$ 80M/year) shows
  feasibility scale, not allocation. Nobody is named as payer yet.
- **Adoption before the crisis:** pre-funding is the weak point.
  Sweden requires zero user action; Sand Dollar documents the offline
  function without evidence of use. Auto-top-up of the purse while
  online is a requirement, not a feature.
- **Privacy:** relay metadata plus deferred-settlement linkage means
  this is not cash-like privacy. Minimization is specified; the
  residual is declared.
- **Core returns, envelopes expired:** the three-clock separation in
  §9/§11 is the answer; v0.1's single 4-hour expiry conflated them.

Hybrid-war lessons as requirements: continuity engineered in
peacetime (Ukraine), power as first dependency, rerouting absorbs
cable damage while exercises expose human failure (Baltic/northern
Europe), strategic agreement is not deployment (Taiwan, offline
reported not mature in Apr 2026). Planned, capped, exercised and
legally allocated in peacetime — in wartime there is no time to
invent it.
