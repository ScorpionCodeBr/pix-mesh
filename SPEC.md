# Pix Mesh — Specification (draft v0.4, concept)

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
  the existing instant-payment infrastructure (SPI). Relays cannot read amount, payer or payee, alter, or approve a payment; they do see where and when it entered the mesh (§19.7). If the envelope never
  reaches settlement in time, nothing is debited — but locally, no
  acknowledgement does not prove that happened: the state is then
  **unknown, not unsettled** (§3.7).
- **Mode B — pre-funded offline microvalue.** In total isolation, a
  merchant may accept a claim only against value loaded *while online*
  and spent under a hardware-enforced rule: an atomic decrement inside
  a card/SIM/embedded-secure-element applet, or a single-use hardware
  key on a phone that supports limited-use keys (§20 — the ordinary
  phone keystore holds a signing key, it does **not** run a purse, and
  v0.3 was wrong to imply otherwise). Never a promise against an
  account balance. Settlement is deferred until connectivity returns.
- **Mode C — essentials priority.** In prolonged disaster/attack, only
  essential categories and short coordination messages are carried, with
  smaller caps and strict priority queues.

**Order of construction, revised in v0.4 (§22).** Quantified on the
same denominators, the simpler rival — offline chip cards on issuer
credit, the Swedish/Nordic pattern, plus cash and hardened points —
wins or ties most scenarios and should be built first wherever cards
and terminals already exist. Pix Mesh is therefore re-scoped as the
*incremental* layer above that baseline: Mode A where connectivity
survives in sprinkles, Mode B where pre-funding or a card purse beats
issuer credit, and nothing where the card already does the job. A
concept that cannot say when its rival wins is advertising.

Failure classes are distinct: access failure (Mode A), telecom failure
(Modes A/B/C), and **core failure** — if the central settlement system
itself is down, the mesh cannot settle; it transports, queues with
integrity, and Mode B carries microvalues until restoration.


## 2. Envelope format

Field-by-field formats, byte lengths, fragmentation and the merchant's
verification procedure are specified in §19. Summary, with the exact
sizes §19 derives (the first draft's 256-byte budget and v0.3's
approximate sizes are superseded):

| Object | Size | What it is |
|---|---|---|
| Mode A envelope | **276 B** | Outer header signed by the accepting terminal (relays verify it against a district certificate cache, §19.2) around an inner payer instruction encrypted to the payer's institution (HPKE, X25519). Relays see envelope id, destination institution, originating-terminal pseudonym, times and priority — not payer, payee or amount (§19.7) |
| Mode A acknowledgement | **149 B** | Institution-signed result, encrypted to the terminal |
| Mode B claim, applet profile (card/SIM/eSE) | **139 B** | Signed claim with monotonic counter and balance-after |
| Mode B claim, limited-use-key profile (phone) | **241 B** | Single-use hardware key plus its issuer token certificate (§20) |
| Credential / terminal certificate | **137–142 B** | Presented at first contact and cached; never relayed per payment |
| Merchant invoice | **115 B** | Terminal-signed amount, payee and challenge, shown before the payer signs |

**Universal relay budget: 288 bytes** (276 B actual worst case, headroom
declared). Binary, big-endian, no optional fields, no floating-point
money (integer centavos), idempotency by envelope id (Mode A) or by
(credential, epoch, counter) (Mode B). Certificate chains and
post-quantum signatures do not fit and are not smuggled in (§10).
Last-metre transfer: one static optical code for the 139-byte claim,
animated/multi-frame codes for first-contact bundles, NFC/contact (§16.2).

## 3. Relay rules (Mode A)

1. **Opaque transport.** Relays forward envelopes they hold no key to read
   payer, payee, or amount from; the metadata they do see is named in §19.7.
2. **Signed-only forwarding, as it can actually work (§19.2).** A relay
   cannot fetch a payer's certificate offline, so v0.3's "valid
   institution signature" was unimplementable as written. The accepting
   terminal verifies the payer locally, then signs the outer header with
   its own certified key; relays verify that signature against a district
   terminal-certificate cache synchronised in peacetime (~370 KB for a
   10k neighbourhood, §19.2). Envelopes from terminals outside the cache
   are carried only under strict unknown-origin quota. Unsigned junk dies
   at the first relay — this, plus dedup and per-terminal quotas, is the
   primary flood defence.
3. **Deduplication.** Each node forwards a given `envelope_id` at most
   once.
4. **Expiry.** Envelopes past `expires_at` are dropped, never settled.
5. **Quotas.** Per-payer-identity and per-node forwarding quotas bound
   even validly-signed spam; essentials (priority 0) preempt normal
   traffic.
6. **Voluntary phone relays.** Smartphone participation is opt-in, with
   battery/data limits; once opted in, relaying is default-on within
   those gates, with no per-envelope re-consent (§18.5). POS terminals,
   shop routers and fixed gateways are the backbone and phones add
   density and physical carriage, because mobile OSes limit background
   BLE/Wi-Fi operation (§17). §18.2 quantifies how much of each is
   actually needed — neither "phones will do it" nor "1% of terminals"
   survives percolation.
7. **Acknowledgement path.** Settlement confirmation returns through the
   mesh when possible. Absence of ACK within validity means **state
   unknown, not unsettled**. It does not mean "not settled": settlement
   may have occurred and the ACK been lost or delayed on the way back,
   and a copy of the envelope may reach the settlement system before
   `expires_at` — or close enough to it that processing and clock skew
   decide the race — while the merchant has heard nothing. An envelope
   first presented after expiry, by the settlement system's trusted
   time, must be rejected; local expiry without an ACK proves no such
   thing, because it does not show the envelope was not presented in
   time. Only a settlement confirmation, or an authoritative status
   query / reconciliation by `envelope_id`, establishes the outcome.
   Releasing goods without an ACK is therefore the merchant's decision
   under named uncertainty — priced merchant risk (§11), labelled as
   unknown at the terminal, never as paid and never as certainly
   unpaid. Reconciliation resolves the state afterwards, and
   idempotency by `envelope_id` bounds the ambiguity: duplicate
   deliveries and retries of the same envelope settle at most once and
   return the original outcome, so "unknown" can never become "debited
   twice".

## 4. Mode B rules (offline microvalue)

1. **Pre-funded only, hardware-enforced (§20).** Value increases only
   while online; each payment either decrements an applet balance
   atomically and increments its counter (T2), or consumes a single-use
   hardware key (T1). A signing key alone (T0) is not a purse.
2. **Caps (study values, revised in §10):** R$ 50.00 per transaction
   (the 2025 median person-to-business Pix was R$ 25), a loaded purse
   capped at R$ 200.00 with a R$ 100 default target (§15.4 — the float
   is citizens' money sitting still, §15.2, so the default is
   deliberately not the maximum), a cumulative offline allowance reset
   only online, and category/turnover-based merchant limits. The first
   draft's R$ 200/payer/day and flat R$ 2,000/merchant/day are
   superseded, for the reasons §10 gives. Caps are enforced at the
   wallet *and* at merchant acceptance, so a compromised payer device
   has bounded blast radius.
3. **Three clocks, not one expiry (§9, §11):** transport validity,
   checkout decision deadline, and Mode B acceptance window vs
   presentment deadline. The first draft's single 4-hour expiry
   conflated them. Expired claims are refused.
4. **Replay/double-spend refusal:** merchant rejects an already-accepted
   `envelope_id` and any counter ≤ the last counter seen from that payer.
   Cross-merchant double-spend of a cloned device is bounded by caps and
   detected at deferred settlement; it cannot be fully prevented offline
   without hardware attestation — stated plainly.
5. **Audit log:** each acceptance appends a hash-chained record
   (CronoHash-style), so deferred settlement is auditable without
   trusting either party's word.
6. **Risk allocation** is specified at concept level in §11 (loss
   model, good faith, conditional acceptance) and §15.3 (pre-funded,
   risk-adjusted guarantee fund; issuer bears its provisioning risk);
   its legal form remains a regulatory decision (§15.8).


## 5. LoRa bridge capacity (honest math)

Full derivation in §19.6: the radio manufacturer's published airtime
formula (AN1200.13), 125 kHz, coding rate 4/5, 8-symbol preamble,
explicit header, CRC on, under Brazil's restricted-radiation rules for
915–928 MHz frequency hopping (average occupancy of any frequency at most
0.4 s in 14 s below 250 kHz channel width, at least 35 hop channels —
Anatel Ato 14448/2017, item 10.2.5; §24). Two corrections to earlier
drafts: the binding limit is **dwell per hop, not a 1% duty cycle** (that
figure was imported from another region's rules), and **SF11 and SF12 at
125 kHz cannot be used at all** under a 400 ms dwell — at SF12 the
preamble alone is 401 ms, at SF11 even a 1-byte payload needs ~414 ms.
Every SF12 capacity figure in v0.1–v0.3 was for a radio setting this
jurisdiction does not allow.

Maximum payload per frame under 400 ms, and the fragmented Mode A round
trip (276 B envelope + 149 B acknowledgement, 13-byte fragment header),
per 8-channel gateway area at a declared hypothesis of 5–10% useful
channel occupancy (ALOHA, before loss):

| SF | Max frame | Envelope fragments | Round-trip airtime | Envelopes/hour/area |
|---|---|---|---|---|
| SF7 | 255 B (399.6 ms) | 2 | 0.75 s | ~1,900–3,800 |
| SF8 | 138 B | 3 | 1.50 s | ~960–1,900 |
| SF9 | 66 B | 6 | 3.29 s | ~440–880 |
| SF10 | 24 B | 26 | 14.7 s | ~100–200 |
| SF11/SF12 | — | not usable under 400 ms dwell at 125 kHz | — | — |

Selective-repeat retransmission at a hypothesised 10% fragment loss
derates these by a further ~10%; whole-envelope retry would derate SF9 by
~45% and SF10 to almost nothing (§19.6). Conclusion, stronger than before:
LoRa drains prioritised essentials — one SF7 area covers a 10k
neighbourhood's essential peak several times over, a 500k city needs
roughly seven SF7 areas at the low end, and a capital does not close
(§18.1). It does **not** carry a city's normal payment volume. Wi-Fi/BLE
form the dense local mesh; LoRa is the long, narrow bridge. Urban range is
far below rural range; no radio propagation is measured here.

## 6. Threat model

| Threat | Defence in this design | Residual risk |
|---|---|---|
| Double spend (cloned device) | Atomic decrement, monotonic counter, caps, settlement detection | Bounded loss until settlement; needs hardware attestation to eliminate |
| Replay | Idempotency id + counter checks at acceptance | Cross-merchant replay bounded by caps |
| Forged envelopes | Institution-provisioned keys, offline verification | Key compromise bounded by caps + revocation freshness |
| Flood / Sybil relays | Signed-only forwarding, dedup, per-identity quotas, expiry | Valid-credential spam bounded by quota; RF jamming in §16 |
| Metadata surveillance | E2E encryption, rotating ids, minimal routing metadata | Traffic analysis by a local observer remains possible |
| Clock manipulation | Trusted time source (Farol layer), short expiry, counters | A device with no trusted time must refuse Mode B |
| Core (SPI) outage | Queue with integrity; Mode B microvalues | No settlement until restoration — by design, stated openly |
| AI-accelerated attack | Degraded-mode operation as a requirement, not an afterthought | Attacker adaptation is continuous; exercises must recur |
| RF jamming | Geometry (1 m links), optical/NFC/contact last metre, band diversity, physical carriage, detection with backoff (§16) | **No radio answer under dense military jamming** — only optical, NFC/contact, carriage and cash; Mode B acceptance survives, Mode A liveness does not |
| Compromised POS / colluding merchant | Caps, counters, audit chain, snapshot-age good faith, aggregate fund limits | Bounded and attributable, not prevented; fund farming scales with fake identities |
| Relay withholding / eclipse | Many egress points, dedup, expiry, state-unknown rule (§3.7), reconciliation | A fully eclipsed area degrades to Mode B; liveness is not guaranteed |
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
pattern: mesh transport to normal settlement, pre-funded offline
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
resistance, mobile-OS background relay viability in the field, or
regulatory acceptance. Cost is modelled with public anchors and
labelled hypotheses (§15), not measured: the operator and participants
hold the real unit costs, and §15.7 names the missing ones. §18.4
specifies the pre-registered exercise that would replace the critical
hypotheses with distributions. Those remain open questions for whoever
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
35%; a hypothesis, not a measurement — no public series splits Pix
person-to-business count by essential category, §24, and §18.1 shows
the conclusions across f = 0.10–1.00) and peak hour at twice the
12-hour average, essential peak demand is approximately:

| Area | Essential peak |
|---|---|
| Neighbourhood, 10k inhabitants | ~260/hour |
| City, 500k inhabitants | ~12,900/hour (3.6/second) |
| Capital, 5M inhabitants | ~129,000/hour (36/second) |

Local mesh capacity is not the bottleneck. A derated planning figure
for Wi-Fi multi-hop is 50–300 envelopes/second per cell and for BLE
5–40/second per cell (276-byte envelopes, declared assumptions, §24);
one neighbourhood's entire essential peak is ~0.07/second. What does
not close is naive flooding (cost grows with node count) and a single
egress funnel for a city: directed routing to many egress points is a
requirement, not an optimization.

LoRa: §5 and §19.6 carry the corrected, reproducible arithmetic —
dwell per hop (400 ms), not a 1% duty cycle; SF11/SF12 unusable at
125 kHz under that dwell; fragmentation and the acknowledgement
included; selective repeat specified. Per 8-channel gateway area at
5–10% useful occupancy (H): SF7 ~1,900–3,800 Mode A round trips/hour,
SF9 ~440–880, SF10 ~100–200, before a ~10% retransmission derating at
10% fragment loss (H). A neighbourhood closes with one SF7 area with
margin, and with one SF9 area only up to f ≈ 0.60 (§18.1); a 500k city
needs roughly seven SF7 areas at the low end; a capital does not close
over LoRa — one SF7 area carries roughly **1.5–3.0%** of its essential
peak (1,900–3,800 of ~128,333/hour). LoRa drains a prioritised subset;
total-isolation volume belongs to Mode B and to the offline card (§22).

Fleet: 55.6 million POS terminals were reported in Brazil in Q2 2026
(central-bank statistics, with double counting across acquirers). Density, corrected in v0.3: an earlier draft
took comfort from "even 1% usable = ~26 relay nodes in a 10k
neighbourhood". Percolation refutes it. Over a hypothesised 2 km² at
100 m effective range, 26 nodes give mean degree π·λ·r² ≈ 0.4 against
≈4.5 needed for a giant component — an order of magnitude short.
Break-even (§18.2): roughly 3–7% of phones effectively relaying at
~100 m, or ~10–20% of POS terminals enabled and powered, or a mix,
before clustering derating, which can double it; at 50 m effective
range ~14.6% of phones for bare percolation and ~25.9% for robust
mean degree, likewise before clustering (§18.2 table); at 30 m a phone
mesh does not close at all.
Urban node density *is* a binding constraint, together with
distribution, power and permission; a sparse fixed long-link backbone
plus phone density at the edges is a requirement, not a preference.
In 2024, 88.9% of Brazilians aged 10+ had a mobile phone for personal
use (167.5 million people, i.e. ~79% of the whole population — the
denominator §18.2 now uses, correcting v0.3's application of an aged-10+
share to all inhabitants) and 89.1% of those aged 10+ used the internet
(IBGE PNAD Contínua 2024, §24). No auditable public series was found for
NFC capability in the active Brazilian phone base, so v0.3's NFC
percentage is withdrawn (§24): QR/BLE must be a first-class path, NFC an
accelerator, and the capability census is an operator measurement (§20).

Latency: Mode A local mesh 0.3–2 s, planning p95 5–30 s, so a 15–30
minute transport validity is coherent; via LoRa the queue dominates.
Three clocks must not be conflated (parameter change adopted here):
**transport validity** (Mode A, minutes to a few hours; expiry bounds
first presentment at the settlement system, but no ACK by expiry means
state unknown locally, not proof of never debited — §3.7),
**checkout decision deadline** (30–120 s;
the merchant cannot wait for a LoRa ACK), and **acceptance vs
presentment** in Mode B (acceptance window in hours, presentment for
settlement in days — §11). Mode B decision is local, under ~2–5 s.

## 10. Cryptography, secure element, keys (specified)

Signing profiles, because hardware decides. Profile **E**: Ed25519
(64 B signature). Profile **P**: ECDSA P-256 (raw 64 B), because the
documented discrete-secure-element-class mobile keystores and the
closed platform's secure enclave do P-256 and not Curve25519 (§20,
§24). Encryption is **not** split by profile, correcting v0.3: the
ephemeral HPKE key is generated in software and never needs the secure
element, so both profiles use DHKEM(X25519) with a 32-byte encapsulated
key (RFC 9180) instead of the 65-byte P-256 encapsulation. Mode A is
two-layer: an outer header signed by the accepting terminal, which
relays can verify against a district cache (§19.2), around an inner
payer instruction encrypted to the payer's institution and bound to the
terminal-signed invoice by hash. Mode B is a signed claim readable by
the accepting merchant locally.

Exact sizes (§19): Mode A **276 B** in both profiles, acknowledgement
149 B, Mode B applet claim 139 B, Mode B limited-use-key claim 241 B,
certificates 137–142 B presented at first contact and cached, never
relayed per payment. **Universal relay budget: 288 bytes.** Certificate
chains and post-quantum signatures (ML-DSA-44 alone is 2,420 B) are out
by a wide margin; post-quantum migration is a version change with a new
budget and new radio arithmetic, not a silent upgrade.

Assurance tiers follow what the hardware can be made to *enforce*, not
what chip is present (§20 is the full map, and it demotes most phones):
**T2 applet** (card, SIM/eSIM or embedded secure element running a
scheme applet that decrements atomically) carries full Mode B caps;
**T1 limited-use keys** (phone hardware keystore that enforces a
usage-count limit in hardware, attested as such) carries full caps in
single-use tokens, with the denomination friction §20 names; **T0
signing key only** (the ordinary TEE/secure-enclave keystore, including
the closed platform) gets **no pre-funded Mode B at all**, because a key
that will sign any claim the app presents bounds nothing — those phones
do Mode A, and their owners use the offline card (§22) or a purse card
in total isolation. Software-only wallets likewise get no Mode B. Attestation happens at provisioning (challenge,
certificate chain, security level), never per payment. The loaded
purse itself is capped — **R$ 200 study value, R$ 100 default target
(§15.4; the float dominates total social cost, §15.2)** — closing a
hole in
v0.1, which capped spending but not loading; load epochs are
monotonic against rollback, credential rotation (90-day study value)
never resets caps. Revocation freshness is the real exposure window:
a compromised key mints fresh claims, so acceptance decays with
snapshot age (≤24 h full caps, 24–72 h half, >72 h essentials only;
no snapshot or no trusted time means Mode B refuses).

Caps, revised: R$ 50/transaction and R$ 200 loaded purse stand as
study values; the per-day payer cap becomes a **cumulative offline
allowance** reset only online (a calendar-day cap is unenforceable
across offline merchants and depends on a trusted clock; in the applet
profile the loaded balance *is* that allowance, so §19 carries one
balance-after field, not two numbers that can disagree); the flat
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
exposure). In plain units those scenarios are 40, 1,800 and 38,000 excess
full purses respectively (excess ÷ R$ 200) — chosen stress levels, not
observed compromise rates, and a real operator must replace them with
its own fraud data. Systemic compromise is not fund-coverable; the answer is
cap decay and Mode B suspension, declared openly. Scenarios must also
include the jamming-assisted staleness window (§16, §18.5):
interference that forces an area into Mode B simultaneously ages its
revocation snapshots, so clone exposure and snapshot age rise
together. Fund target, contributions and payer: §15.3 (hypothesis 1.5%
of loaded value). Note the float arithmetic behind that base: the
R$ 200 figure above is the purse *cap* and therefore the per-credential
blast radius; the §15.2 central float assumes R$ 100 *average* loaded,
so loss scenarios are cap-based while cost is average-based — the
conservative direction in both cases, stated so the two numbers are
not read as a contradiction.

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
accounting is required. Privacy by design: relays unable to read amount, payer or payee (§19.7), no
category code in the envelope (a pharmacy category would leak
sensitive data), linkability only within a load epoch and declared,
minimum retention.

## 13. World state of the art, compared

Offline payment is being built everywhere, in three machines (sources
and the wallet-limit/offline-limit distinction in §24):
deferred authorization on issuer credit (Swedish offline chip cards
from 1 July 2026: physical card plus PIN, floor limit at least
SEK 2,000 per transaction at essential outlets, accumulated chip limit
of about one week of essential purchases, 7-day terminal storage;
Norway 6 hours by default and up to 7 days for essential retailers;
Denmark's national card up to DKK 20,000 accumulated, with a
contingency measure covering most supermarket chains for at least a
week; Estonia exercised offline card payment live in June 2026 and the
customers who could not pay were the phone-only ones), pre-funded
stored value (digital euro offline on a secure chip, pilot from
H2 2027 — the ~€3,000 figure in discussion is a *holding* limit, not an
offline limit; e-CNY dual-offline NFC hard wallets — the published
¥2,000/¥5,000/¥10,000 figures are anonymous-wallet tier limits, not
offline limits; UPI Lite X NFC, ₹500/transaction, ₹2,000 wallet,
₹4,000/day, merchant reconnects within 4 days; Sand Dollar preset-value
offline payments — B$500/B$8,000 are wallet holding tiers; Ghana's
offline eCedi pilot, small and not launched at scale), and hardened
physical points (Ukraine Power Banking: about 2,400 branches with
alternative power, backup communications and enhanced cash). v0.3
quoted several holding limits as if they were offline limits; they are
not, and no comparison in this document may use them as such.

Verdict on the differential: architecturally real, operationally
unproven. No production or pilot system above transports the payment
**order** through relays that cannot read amount, payer or payee to live settlement; they authorize at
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
- **RF jammer:** answered to the standard physics allows, in §16 —
  link budgets with named break points, geometry, optical/NFC last
  metre, band diversity, physical carriage, detection with backoff.
  **No answer, declared:** an area under dense multi-band military
  jamming has no radio continuity; only optical, NFC/contact,
  carriage and cash. Mode B acceptance is a local act and survives;
  Mode A liveness does not.
- **Batteries and mobile OS:** specified in §17, measured only by the
  §18.4 exercise. Listening, not forwarding, is the energy problem; a
  filtered, duty-cycled phone relay is ~2–8% of battery per crisis day
  under stated hypotheses, a naive one kills the phone. The binding
  constraint is background-execution policy on the two dominant mobile
  systems, so planning uses *effective* participation, foreground
  crisis mode is first-class, and the OS-cooperation dependency is
  named with its owner. Declared limit: beyond ~2–3 days without any
  power this is a cash-and-rationing problem, not a communications one.
- **Cost and who pays:** allocated in §15 with public anchors, labelled
  hypotheses and a named payer per line — operator from seigniorage,
  volume-proportional resilience levy on participants, pre-funded
  risk-adjusted guarantee fund, state for gateways and inclusion
  cards, no citizen fee and no merchant surcharge; rejected
  alternatives on the record. Central hypothesis ~R$ 1.28 per
  inhabitant/year for the system, and ~R$ 4.10 all-in once the float's
  opportunity cost is counted, which dominates. Not a budget: §15.7
  names the operator-held numbers still missing.
- **Adoption before the crisis:** pre-funding is still the weak point,
  and §15.4–§15.6 specify the design against it — consented auto-top-up
  (R$ 100 default, R$ 200 cap, never credit, idle value returned),
  inclusion card, peacetime no-signal use, published readiness metrics
  with fixed denominators. Sweden requires zero user action because it
  lends; Sand Dollar documents the offline function without evidence of
  use. Residual, declared: a person with no money has an empty purse in
  any pre-funded design.
- **Privacy:** relay metadata plus deferred-settlement linkage means
  this is not cash-like privacy. Minimization is specified; the
  residual is declared.
- **Core returns, envelopes expired:** the three-clock separation in
  §9/§11 is the answer; v0.1's single 4-hour expiry conflated them.

Hybrid-war lessons as requirements: continuity engineered in
peacetime (Ukraine), power as first dependency, rerouting absorbs
cable damage while exercises expose human failure (Baltic/northern
Europe), strategic agreement is not deployment (Taiwan: dual-offline money
argued in the financial-war debate, while the central bank's April 2026
report saw no urgent need to issue a retail CBDC and kept research and
pilots, §24). Planned, capped, exercised and
legally allocated in peacetime — in wartime there is no time to
invent it.

## 15. Cost, who pays, and adoption before the crisis

A degraded mode that nobody is assigned to pay for is a wish. This
section allocates the cost by actor, names the payer, rejects the
alternatives on the record, and specifies pre-funding so that the purse
is loaded *before* the crisis without depending on anyone remembering.

### 15.1 Public anchors (what is actually known)

1. **The central rail is cheap; the edges are not.** The central bank's
   SPI cost-recovery fee is R$ 0.01 per ten settled Pix transactions,
   charged to the receiving direct participant, plus R$ 3.00 per MB of
   account-statement requests (BCB, *Instant Payments System Annual
   Report 2024*,
   https://www.bcb.gov.br/content/financialstability/spi_annual_reports/SPI_2024.pdf).
   Over the ~80 billion transactions of 2025 (§9) that is
   80×10⁹ × R$ 0.001 = **~R$ 80 million/year** of central IT cost
   recovery for the whole national rail. Any degraded-mode estimate in
   which the centre dominates is probably wrong; any estimate that
   ignores participant and terminal integration is certainly wrong.
2. **A full retail CBDC is the upper-bound comparator, not the
   estimate.** For the digital euro, the Eurosystem estimated in
   October–November 2025 about €1.3 billion of central infrastructure
   development until first issuance (expected 2029, "less than €4 per
   euro area citizen", borne by the Eurosystem as with banknotes and
   compensated by seigniorage) and €4–5.8 billion of bank investment
   over four years, about 3.4% of significant banks' annual IT upgrade
   budgets, *after* accounting for synergies and cost mutualisation; an
   earlier industry study without those synergies reached €18 billion
   (ECB, *A view on recent assessments of digital euro investment
   costs*, 10 Oct 2025,
   http://www.ecb.int/euro/digital_euro/timeline/profuse/shared/pdf/ecb.deprep251010_a_view_on_recent_assessments_of_digital_euro_investment_costs_for_the_euro_area_banking_sector.hu.pdf;
   ECB Eurogroup stocktake, 12 Nov 2025,
   https://www.ecb.europa.eu/euro/digital_euro/timeline/profuse/shared/pdf/ecb.dep251218_Eurogroup_meeting_Digital_euro_stocktake.en.pdf).
   Three lessons transfer: participant cost is a multiple of central
   cost; mutualisation (shared providers, build once per technology
   stack, not once per licence) moves the total by a factor of three or
   more; and a central bank paying its own share from seigniorage, as
   with banknotes, is established practice. Pix Mesh is far smaller in
   scope — no new money, no new accounts, no acceptance mandate for
   e-commerce — so these figures bound, they do not scale linearly.
3. **Offline on existing hardware can be near-marginal — when the
   hardware already does it.** Sweden's expanded offline chip-card
   payments for essentials, agreed in October 2025 and in force from
   1 July 2026, rest on existing card-chip offline authorisation; the
   central bank stated it did not expect extensive costs for networks,
   issuers or merchants, while noting recoding or card replacement in
   some cases, and credit losses on offline purchases fall on the card
   issuer under the agreement (Sveriges Riksbank, memo of 3 Oct 2025,
   https://www.riksbank.se/globalassets/media/nyheter--pressmeddelanden/pressmeddelanden/2025/251003/memo---increased-possibilities-to-make-offline-card-payments-in-sweden.pdf;
   press release of 1 July 2026,
   https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/press-releases/2026/offline-card-payments--the-options-are-now-expanding;
   cost statement reported Oct 2025,
   https://swedenherald.com/article/offline-contactless-payments-coming-by-next-summer).
   Honest reading: Sweden bought *deferred authorisation on issuer
   credit* with machinery already in the chip. Pix Mesh Mode B
   (pre-funded value under hardware enforcement, §20) and Mode A (mesh
   transport) are new software on both ends. Sweden proves the
   governance pattern — central bank convenes, market builds, issuer
   bears its risk — not that Pix Mesh is free.
4. **"Free" instant payments are paid by someone, visibly or not.**
   India kept merchant fees at zero on its instant rail and paid an
   explicit public incentive instead: an estimated ₹1,500 crore
   (₹15 billion) for FY 2024–25, 0.15% of value on person-to-merchant
   transactions up to ₹2,000 at small merchants, with part of the
   payment conditional on uptime and technical-decline performance
   (Government of India press release, Mar 2025,
   https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=2114335&lang=2&reg=48).
   The transferable point is not the amount; it is that an unfunded
   zero-price mandate degrades investment, and a named, conditional
   funding line is the honest alternative.
5. **Cash is not the free fallback either.** Sweden's central bank
   estimated the total social cost of payments at 0.93% of GDP in 2021,
   with cash at SEK 13.4 of social cost per transaction against SEK 4.4
   for card and mobile payments, while explicitly noting that the study
   measures costs, not resilience or inclusion benefits (Sveriges
   Riksbank, *Cost of payments in Sweden*, 23 Mar 2023,
   https://www.riksbank.se/globalassets/media/rapporter/riksbanksstudie/engelska/2023/riksbanksstudie-cost-of-payments-in-sweden.pdf).
   Keeping a full cash chain alive purely as insurance is a real,
   recurring, largely fixed cost; a degraded digital mode should be
   compared against that insurance premium, not against zero.
6. **Pre-funded, risk-proportional guarantee funds already exist in
   Brazilian law.** The deposit-guarantee fund is financed by a monthly
   ordinary contribution of 0.01% of the balances of guaranteed
   instruments (0.12%/year), with an additional contribution for
   riskier funding profiles and a liquidity target of 2.5% of covered
   balances (CMN Resolution 4,222/2013 as amended, including
   Resolution 4,653 of 26 Apr 2018,
   https://www.bcb.gov.br/content/estabilidadefinanceira/especialnor/Resolucao4653.pdf;
   consolidated text,
   https://normativos.bcb.gov.br/Lists/Normativos/Attachments/48942/Res_4222_v18_P.pdf).
   §15.3 copies this pattern at microvalue scale rather than inventing
   a mechanism.
7. **Outage losses are large and mostly not payment losses.** Estimates
   for the Iberian blackout of 28 Apr 2025 range from about €0.4 billion
   to over €1.6 billion of direct impact for roughly a day (summary of
   estimates, Aug 2025,
   https://pism.pl/webroot/upload/files/Biuletyn/PISM%20Bulletin%20no%2093%20(2594)%2025%20August%202025.pdf),
   and card spending fell ~41–42% (§14). Most of that loss is power,
   industry and spoilage. **This specification does not claim Pix Mesh
   would have saved any named fraction of it.** The benefit claimed is
   narrower: essential retail trade continues where goods, people and
   some battery power exist but connectivity does not.
8. **Inclusion baseline.** Account ownership in Brazil was 86.4% of
   people aged 15+ in 2024, and 78.1% in the poorest 40% (World Bank
   Global Findex 2025, 2024 survey round, as tabulated at
   https://www.finobservatory.org/inclusion/BRA); the central bank's
   own administrative count is higher, which is expected, since
   administrative counts include dormant relationships. Either way,
   a phone-and-account-only design excludes tens of millions,
   disproportionately the poorest — hence the card in §15.5, not as an
   afterthought.
9. **Certification fees are small; certification labour is not.**
   Published fee schedules for payment-terminal security programmes
   list submission and listing fees in the low thousands of US dollars
   per device model (published fee schedule of a payment-terminal
   security programme, accessed Dec 2026,
   https://www.pcisecuritystandards.org/program_training_and_qualification/fees/).
   The real cost is engineering, laboratory time, re-testing after
   firmware change, and doing it again per model and per acquirer
   stack. No authoritative public price exists for that labour in
   Brazil; it is a hypothesis below, declared as such.

### 15.2 Cost model by actor (hypotheses, with basis)

Design decisions that decide the cost, stated first, because each one
is a refusal to buy the expensive version:

- **No forced terminal replacement.** Brazil reported 55.6 million POS
  terminals in Q2 2026, with double counting (§9). Replacing even 1%
  of that fleet — 556,000 terminals at a **hypothesis** of R$ 400–1,200
  installed — is R$ 222–667 million before logistics, and would fall
  hardest on small merchants. Requirement instead: degraded mode is a
  firmware/software capability on terminals that can take it, a
  certification requirement for *new* models, and the fleet converges
  through its normal refresh cycle. A terminal that cannot do it
  simply does not relay or accept offline. Honest constraint from
  §18.2: 1% usable relays does **not** suffice — percolation at
  ~100 m effective range needs roughly 10–20% of POS terminals
  enabled and powered, or 3–7% of phones effectively relaying, or a
  mix, before clustering derating. So firmware convergence through
  the refresh cycle must actually reach that share, in the places
  that matter, or Mode A is re-scoped there to fixed backbone,
  carriage and Mode B (§18.4). "No forced replacement" is a cost
  decision with a coverage price, declared.
- **No new secure element in phones.** Mode B uses only hardware that
  can enforce it — card/SIM/embedded applet (T2) or attested limited-use
  keys (T1), §20; an ordinary TEE or secure-enclave signing key (T0) and
  software-only wallets get no Mode B, which is one reason §22 puts the
  card first. Buying hardware for the
  population is the CBDC-card bill this design declines.
- **Build once per technology stack, not once per participant.** Pix
  ended 2025 with 926 participating institutions (BCB Pix management
  report 2023–2025, Aug 2026, as reported at
  https://takter.com.br/en/insights/2026-11-infraestrutura-publica-digital),
  many of them on shared service providers. The ECB's factor-of-three
  mutualisation lesson (§15.1.2) is adopted as a requirement: a
  reference implementation of the envelope, policy-bundle and
  deferred-clearing logic, a public conformance test harness, and
  certification of stacks, with participants configuring rather than
  re-inventing.
- **LoRa gateways are sparse public furniture, not a network build.**
  §9 showed a capital does not close over LoRa. Gateways belong at
  civil-defence, health and municipal points in isolation-prone areas,
  in the thousands, not on every street. (§18.3's 50–100 egress points
  for a 500k city are mostly *surviving* connectivity — fibre,
  satellite, another carrier — not purchased gateways; confusing the
  two would inflate this line by an order of magnitude, and an outage
  with no surviving egress is exactly the clean-circle case §18.3
  assigns to Mode B, carriage and LoRa trickle.)

One-off build, **hypothesis, central scenario** (basis in parentheses):

| Actor | What is actually bought | Central (R$ M) |
|---|---|---|
| Central bank / scheme operator | Scheme rules, policy-bundle PKI and signing ceremony, deferred-clearing and guarantee-fund module beside the existing rail, conformance harness, exercise programme design (basis: a module beside a rail whose whole central IT cost recovery is ~R$ 80 M/yr, §15.1.1; far below a full-CBDC centre, §15.1.2) | 80 |
| Participants (mutualised) | Wallet/purse provisioning, attestation, auto-top-up, offline verification, deferred presentment, fraud and dispute handling, app UX. Hypothesis: 50–150 distinct stacks × R$ 1–4 M, plus configuration/testing across ~900 participants | 350 |
| Acquirers / terminal estate | Relay and offline-acceptance firmware per model/stack, laboratory certification and re-test, over-the-air rollout. Hypothesis: 20–60 stacks × R$ 0.5–2 M. No hardware | 60 |
| Public gateways | Hypothesis: 2,000–10,000 LoRa/fixed gateways × R$ 2,000–8,000 installed with backup power | 30 |
| Inclusion cards | Hypothesis: 10 million offline cards × R$ 20 delivered (chip card, personalisation, distribution and enrolment dominate; the plastic is the cheap part). Riding existing benefit/social cards lowers this. 10 million is a first tranche, not the whole excluded population of §15.1.8; mass issue is in the high scenario | 200 |
| Communication, training, audit | Merchant and citizen communication that acceptance is conditional (§11), support scripts, independent security review, first exercises | 60 |
| **Total one-off** | over a 3–4 year build | **~780** |

Recurring, **hypothesis, central scenario**: central operation, PKI,
policy bundles and exercises R$ 25 M/yr; participant maintenance,
support and fraud operations R$ 70 M/yr (~20% of their build);
terminal firmware and re-certification R$ 20 M/yr; gateway maintenance
and connectivity R$ 10 M/yr; card replacement 10 M cards / 5 years ×
R$ 20 = R$ 40 M/yr; exercises, audit and communication R$ 20 M/yr;
guarantee-fund administration and expected ordinary losses R$ 10 M/yr
(capital is separate, §15.3). **Total ~R$ 195 M/yr**, plus the build
amortised over ten years (R$ 78 M/yr) = **~R$ 273 M/yr all-in**.

Sensitivity, same arithmetic, only the hypotheses moved:

| Scenario | One-off | Recurring/yr | All-in/yr (build/10 + recurring) | Per inhabitant/yr (213 M, §9) | Per Pix transaction (80 bn, §9) |
|---|---|---|---|---|---|
| Low: high mutualisation, cards ride existing programmes, few gateways | R$ 350 M | R$ 90 M | R$ 125 M | **R$ 0.59** | 0.16 centavo |
| Central | R$ 780 M | R$ 195 M | R$ 273 M | **R$ 1.28** | 0.34 centavo |
| High: weak mutualisation, mass card issue, partial terminal remediation, heavier support | R$ 2,000 M | R$ 450 M | R$ 650 M | **R$ 3.05** | 0.81 centavo |

Read against the anchor: the central scenario costs about 3.4× the
central rail's own cost-recovery fee per transaction (0.34 vs 0.10
centavo), which is the correct order of magnitude for "the edges are
where the money is", and about R$ 1.28 per inhabitant per year. These
are planning hypotheses with a stated basis, not measurements; the
high scenario exists precisely because participant integration
estimates in every comparable programme (§15.1.2) have been the
contested number.

**The largest cost is not in that table, and hiding it would be
dishonest: the float.** Pre-funded purses are citizens' money sitting
still. Central hypothesis: 60 million loaded purses × R$ 100 average =
R$ 6 billion loaded. At a **hypothesis** of 10%/year opportunity cost
(declared, not a forecast of any policy rate), that is **R$ 600
M/yr — more than twice the entire system cost** — R$ 2.82 per
inhabitant per year, borne by purse holders. Low case (40 M × R$ 50 ×
8%) is R$ 160 M/yr; high case (100 M × R$ 150 × 12%) is R$ 1.8
billion/yr. Total social cost, central: R$ 273 M + R$ 600 M =
**~R$ 873 M/yr, ~R$ 4.10 per inhabitant per year**. This is exactly
the cost of cash in a wallet, made visible. Consequences adopted in
§15.4: a low default target, no encouragement to load the maximum,
instant unload while online, automatic return of idle value, and the
float held so that its seigniorage funds the scheme rather than
becoming an unpriced gift to intermediaries. Any version of this
concept that quotes only the R$ 1.28 is advertising, not engineering.

### 15.3 Who pays (named, with the rejected alternatives)

Payment continuity in a crisis is a public good with private
beneficiaries who can be identified: the institutions whose customers
keep transacting, and the state, whose essential commerce keeps
functioning. Allocation:

1. **Centre: the operator, from seigniorage and its own budget**, as
   with banknotes (§15.1.2). Scheme rules, PKI, deferred clearing,
   conformance, exercises. Loaded purse funds are segregated; where
   the legal design places them at the central bank, the seigniorage
   on the float is the natural, declared funding source for the
   centre — the same economics as cash in circulation, and it must be
   published, not pocketed silently.
2. **Participant and terminal share: a resilience levy proportional to
   settled instant-payment volume**, collected with the existing
   cost-recovery fee, audited against declared scheme costs, and
   capped. Arithmetic: 0.30 centavo per transaction × 80 billion =
   R$ 240 M/yr, which covers the central scenario's participant-facing
   share with margin; the levy is set from audited cost, not from this
   paragraph, and falls as volume grows. Proportionality to volume is
   the defensible base: who benefits most from the rail's continuity
   pays most, a small participant pays little, and no one can free-ride
   on competitors' resilience. Acquirer firmware and certification are
   credited against the levy so the terminal estate is not billed
   twice.
3. **Guarantee fund: pre-funded by participants in proportion to the
   exposure they create**, copying the deposit-guarantee pattern
   (§15.1.6): contribution proportional to loaded purse value, risk-
   adjusted by assurance tier (§10) and by measured offline fraud, so
   an institution that provisions weak devices pays more. Sizing from
   §11: a regional episode needs ~R$ 15.2 M; a national fund must cover
   simultaneous regions and replenishment lag, not systemic compromise
   (which §11 already declares not fund-coverable). Hypothesis target:
   **1.5% of loaded value** — R$ 90 M on the central R$ 6 billion
   float, against the deposit fund's 2.5% target on a far riskier
   promise — with per-event/region/cluster aggregate limits (§10),
   automatic replenishment levy after a draw, and public post-episode
   accounting (§12). Fund scenarios must include the jamming-assisted
   staleness window of §11/§16: interference that forces Mode B also
   ages revocation snapshots, so clone exposure and snapshot age rise
   together, not independently.
4. **Gateways and inclusion cards: the state**, through civil defence
   and social-policy budgets. A gateway in an isolation-prone
   municipality and a card for a person without a smartphone are
   preparedness and inclusion, not payment-industry costs; funding
   them from a per-transaction levy would be a hidden, regressive tax
   on small payments.
5. **Citizen: no fee, ever, for a contingency transaction**, and no
   charge for loading, unloading or holding the purse. The citizen's
   real contribution is the float's opportunity cost and, for
   voluntary relays, battery — both declared in §15.2, both capped by
   design. **Merchant: no contingency surcharge and no forced terminal
   purchase**; the merchant's contribution is accepting conditional,
   capped, deferred settlement and keeping a terminal powered.

Rejected, with reasons:

- **Per-offline-transaction fee.** Pro-cyclical and perverse: it taxes
  people precisely during the disaster, deters acceptance when
  acceptance is the whole point, and raises almost nothing, because
  degraded volume is a small slice of normal volume (§9).
- **Merchant discount rate on contingency payments.** Same defect,
  plus it gives the merchant a priced reason to refuse the instrument
  or surcharge essentials.
- **Voluntary participant funding.** Resilience is a network good with
  a textbook free-rider problem; Sweden's agreement worked under a
  central bank with a statutory preparedness mandate and regulations
  covering the systemic actors (§15.1.3), which is not voluntarism.
- **General taxation for everything.** Defensible for gateways and
  inclusion, wrong for participant integration: it socialises the cost
  of continuity for a profitable, volume-proportional industry and
  removes the risk-adjusted price signal on weak provisioning.
- **The central bank absorbs all offline losses.** Moral hazard in its
  purest form: provisioning quality would fall to the level the fund
  tolerates. The issuer bears its provisioning risk (Sweden, §15.1.3);
  the mutual fund covers bounded, good-faith excess only.
- **Citizen insurance premium or paid "premium purse".** Regressive,
  and it selects exactly backwards: those most exposed to isolation
  are least able to pay.
- **Monetising relay metadata.** Prohibited outright; §12 privacy is
  not a revenue line.

### 15.4 Auto-top-up: the purse loads itself in peacetime

Pre-funding is the weak point of every stored-value scheme (§14):
Sweden requires zero user action because it lends; a pre-funded purse
must earn the same zero action by automation, within consent.

**Consent.** Explicit opt-in, once, in plain language, separate from
account opening boilerplate: what the purse is, that the money leaves
the spendable account balance, that it earns nothing (§15.2 float,
stated to the user, not only here), the caps, and how to unload. No
silent enrolment, no pre-ticked box, no dark pattern; but the offer is
made at moments of attention — app update, first payment in a
low-signal area, civil-defence exercise campaigns — not buried in a
menu. Opt-out and pause are one action, effective immediately online.

**Parameters (study values, user-adjustable within scheme caps).**
Target balance: user chooses R$ 50 / **R$ 100 default** / R$ 200 (the
§10 loaded-purse cap; R$ 100 is four median person-to-business
payments, §9, and deliberately not the maximum, because of the float).
Trigger: purse below 50% of target, checked when the device is online
and the institution can attest it — at most daily, never in a burst.
Load amount: up to target, never above cap, with a per-day load limit
equal to the cap. Heightened-alert raise: on a signed policy bundle
(§12) or an official severe-weather/preparedness notice, a user who
pre-consented to it is topped to the cap while connectivity still
exists, and returned to the normal target afterwards. This is the
honest compromise between float cost and readiness: low by default,
full when a named risk is forecast, and useless against the unforecast
attack — which is why the default is R$ 100 and not R$ 0.

**Hard rules.**

1. **Never credit, never overdraft.** A load happens only against
   cleared account balance above a user-set buffer (study default:
   leave at least R$ 100 in the account). Insufficient balance means
   no load, no fee, no nagging beyond one plain notice; the purse
   simply stays where it is. A contingency purse that pushes a poor
   household into overdraft fees in peacetime has failed before the
   crisis.
2. **Load only to the attested device.** Top-up value can only enter
   the applet or attested limited-use-key store provisioned for that credential (§20)
   (§10). There is no "top up to a new phone" path without full
   re-provisioning, a cooling period (study value 24 h before the new
   credential can hold more than R$ 50), and revocation of the old.
3. **No reload on an unreconciled purse.** After offline spending, the
   device must sync counters and present or account for its claims
   before the allowance resets (§10 cumulative allowance, §11
   ordering). Auto-top-up must never launder a forked counter into a
   fresh allowance.
4. **One primary purse per person per scheme**, declared at
   provisioning, with additional credentials (card plus phone) sharing
   the person's caps where the registry can see them. Honest tension:
   a person-level registry is a privacy and exclusion risk (§12), and
   a purely per-credential cap multiplies blast radius by the number
   of institutions a person joins. Study position: per-credential caps
   enforced in hardware, person-level limit enforced at provisioning
   through the existing account-holder identification the rail already
   has, no new central database of purses, and the residual
   multiplication declared as a fund-sizing input, not denied.
5. **Expiry rotates credentials, never confiscates money.** Load
   epochs and 90-day credential rotation (§10) renew automatically
   while online. Value on an expired credential is not lost: after the
   presentment deadline (§11) it returns to the account. A device
   offline past its credential life refuses Mode B (§10 snapshot
   decay) — the money survives, the offline capability does not, and
   the user is told this at opt-in.
6. **Idle value comes home.** If the purse is untouched and the device
   is regularly online for a long period (study value: 180 days), the
   institution asks once; on no answer it unloads to the account and
   pauses auto-top-up. Readiness metrics (§15.6) count this honestly
   as attrition, not as coverage.
7. **Not a deposit product.** The purse pays no interest, is not
   marketed as savings, cannot be pledged, does not accept third-party
   loads except the inclusion-card cash-in of §15.5, and its cap is a
   payments cap, not a holding limit to be lobbied upward. Where the
   underlying segregated funds earn anything, §15.3.1 decides whose it
   is, in public.
8. **Every load is visible.** Notification, statement line in plain
   words ("reserva para pagamento sem internet" in the Portuguese
   interface, not a code), current purse balance shown next to the
   account balance, never merged into it. Surprise is the enemy of
   consent; a user who discovers the purse during a crisis will not
   trust it during the crisis.

**Without balance, without a phone, without an account.** No balance:
the purse is empty and the design says so — Mode A still transports a
normal payment if any path to connectivity exists, and cash and
offline cards remain complements (§14). This concept does not lend,
and pretending otherwise would be the false promise §2 refuses. The
policy answer, if a country wants one, is outside the payment scheme:
a social-policy load onto the inclusion card, decided and funded as
social policy (§15.3.4), not smuggled into scheme rules.

### 15.5 Adoption without a crisis

A capability used only in disasters will not work in disasters:
credentials stale, merchants untrained, terminals unpatched. Adoption
is therefore built on peacetime usefulness, in this order:

1. **Places with no signal are the everyday case.** Rural commerce,
   highways, ferries, mines, festivals, stadiums, underground
   transport, buildings where signal dies. Mode A (transport to
   settlement) and capped Mode B are simply "payment works here",
   marketed as convenience, exercised daily by reality. This is also
   the measurement programme: real relay density, real acceptance,
   real deferred-settlement loss rates, in peacetime, before anyone
   claims wartime readiness.
2. **The inclusion card.** A chip card with the purse in the card's
   secure element, PIN, loadable with cash at banking agents and
   lottery/postal-style correspondent networks, at benefit payment,
   or from an account; no smartphone, no data plan, no literacy in
   apps assumed. Same caps, same conditional acceptance, printed
   plainly on the card carrier. Lost card: value at risk is capped at
   the loaded amount, like cash, and reissue revokes the credential
   for the next snapshot — stated, not softened.
3. **Merchants first in essentials.** Food, pharmacy, fuel and
   transport acceptance is the preparedness target (Sweden's scope,
   §15.1.3); general retail follows through terminal refresh. The
   merchant proposition is not patriotism: it is selling on the day
   the competitor's terminal says no, with a guarantee fund behind
   good-faith acceptance and no surcharge.
4. **Exercises people can feel.** Beyond the §12 tabletop/live/national
   cycle: municipal "payment without internet" days in which
   volunteers and essential merchants transact real microvalues
   offline and settlement is published afterwards. An exercise that
   never touches a citizen tests only the organigram.
5. **No adoption subsidy that can be farmed.** No cashback per offline
   transaction, no bonus for loading (it would buy float and fraud,
   not readiness). Public money goes to gateways, cards and exercises
   (§15.3.4); if an incentive is ever used, India's pattern is the
   ceiling of good practice — small, capped, to small merchants,
   conditional on measured performance (§15.1.4).

### 15.6 Readiness metrics (measurable, published, with denominators)

Readiness is a number or it is a slogan. Published quarterly by the
operator, by region, never only as a national average:

- **Loaded coverage:** share of adults with a purse loaded to at least
  R$ 50 and a credential inside its validity, split phone/card, and
  the same for the poorest income band the statistics allow.
- **Acceptance coverage:** share of essential merchants whose terminal
  accepted a test offline claim in the last quarter, and median
  revocation-snapshot age across those terminals (§10 decay makes
  staleness a readiness variable, not a detail).
- **Relay reality:** measured relay-capable nodes per 10,000
  inhabitants in sampled areas, and Mode A delivery rate and latency
  in exercises against §9 planning figures — the measurements §13
  named as capable of refuting Mode A.
- **Settlement integrity:** deferred claims honoured, rejected with
  reason, fund draws, and loss per R$ 1 million of offline value, in
  peacetime use and per episode.
- **Time to essentials:** in live exercises, minutes from simulated
  connectivity loss to the first accepted essential payment in the
  area, and share of essential merchants transacting within one hour.
- **Attrition and exclusion:** purses unloaded for idleness, opt-outs,
  failed loads for insufficient balance (a poverty signal, published
  in aggregate), cards issued vs cards active.

A scheme that will not publish these is asking to be believed. The
denominators are fixed in scheme regulation so the percentages cannot
be improved by redefinition.

### 15.7 Adversarial pass on this section

- **"Your central scenario is invented."** Partly true, and labelled:
  the anchors are public (§15.1), the unit costs are hypotheses with
  bases, and the range is a factor of five. What the section claims is
  the *structure* — edges dominate, mutualisation decides, float
  dominates everything, per-transaction levy arithmetic closes — and
  that structure survives the high scenario. A real budget requires
  numbers only the operator and participants hold: actual stack count
  and integration cost, terminal fleet updatability by model,
  secure-element penetration in the active phone base, support cost
  per dispute. Named here as missing, not estimated into existence.
- **Hidden costs.** Support and dispute handling after a real episode
  (thousands of conditional acceptances explained one by one),
  merchant training churn, re-certification after every security
  incident, legal work for loss allocation, and the opportunity cost
  of participant engineering queues. The high scenario is the only
  honest container for these; if they exceed it, the levy formula in
  §15.3 still closes arithmetically (0.81 centavo/transaction), but
  the political claim "cheap" weakens and should be dropped.
- **Regressive subsidy.** A per-transaction levy on all instant
  payments is paid, ultimately, by everyone who uses the rail,
  including the poor, while purse readiness benefits first those with
  balance to load. Mitigations in the design: levy proportional to
  participant volume and audited, no fee at the point of use, state
  funding for inclusion, low default float. Residual, declared: the
  float's opportunity cost is proportionally heavier for a poor
  household, and R$ 100 still is real money. The card plus social-
  policy load (§15.4) is the only non-cosmetic answer, and it is a
  political decision this concept cannot take.
- **Moral hazard of the fund.** A guarantee fund invites weak
  provisioning and generous acceptance. Defences: risk-adjusted
  contributions, issuer bears its provisioning risk first, good faith
  judged by snapshot age (§11), aggregate per-event/region/cluster
  limits, public accounting, and fund draws feeding the next
  contribution round. Residual: fund farming through fake identities
  (§14) scales with identity quality, which the scheme inherits and
  cannot fix.
- **Auto-top-up as a fraud and drainage vector.** Malware or a stolen
  unlocked phone wants the purse full and then spent offline where no
  one can stop it. Bounds: cap R$ 200, load only to the attested
  device, daily load limit, cooling period on new credentials, no
  reload before reconciliation, buffer rule, visible notifications,
  and offline spending still needs the device's own authentication.
  Worst case per victim is the loaded cap plus what the attacker can
  do to the account itself — auto-top-up must never become a faster
  path out of the account than the account's own limits, and scheme
  rules should state that as an invariant. Social-engineering
  ("load your emergency purse now") is answered by design: the scheme
  never asks by message, link or call; loading happens inside the
  institution's app or at an agent, and campaigns say so.
- **Exclusion.** Phone-only would exclude the people §15.1.8 counts;
  card, cash-in, PIN and agent networks are therefore core, and
  readiness is published by income band and region (§15.6) so
  exclusion cannot hide inside an average. Residual: a person with no
  money has an empty purse in any pre-funded design. Sweden's issuer-
  credit answer covers that person if they have a card and a credit
  assessment; this design's honest position is complementarity
  (§14), not superiority on every axis.
- **"The float makes it not worth it."** The strongest objection, and
  it is quantitative: ~R$ 4.10 per inhabitant per year all-in,
  central scenario, for insurance against episodes whose frequency
  nobody can state honestly. Against it: cash insurance also costs
  (§15.1.5), the peacetime no-signal use (§15.5.1) returns value
  daily, and the default target can be lowered if a society prices
  the insurance differently. This specification does not prove the
  premium is worth paying; it makes the premium visible, which is the
  precondition for a democratic decision about it.

### 15.8 What this closes, and what stays open

Closed at concept level: cost allocated by actor with public anchors
and labelled hypotheses; a named payer for every line, with rejected
alternatives; cost per inhabitant and per transaction with
sensitivity, float included; auto-top-up specified with consent,
triggers, caps, insufficient-balance behaviour, expiry and idle
return; inclusion by card; peacetime adoption and published readiness
metrics. §14 points here for both objections, with the residuals
below declared rather than closed by assertion.

Still open, because only the operator, participants and a legislature
hold the answers: real integration and fleet-updatability costs;
secure-element penetration; the legal form of the levy, the segregated
float and its seigniorage; whether a social-policy card load exists;
and the political decision that the insurance premium in §15.7 is
worth paying. None of these is a reason to leave the concept's own
arithmetic undone, and none is claimed as done here.

## 16. RF jamming: honest physics and layered mitigation

### 16.1 What the attacker can buy, and what physics does with it

Public listings (vendor claims, unverified, used only as order-of-
magnitude evidence that such devices are cheap and available) describe
handheld multi-band jammers of 6–12 W total — e.g. 3–4 W (35–36 dBm) in
the 2.4 GHz band, claimed radius 5–40/50 m, 2–3 h internal battery —
and desktop/vehicle units of ~100–600 W total across bands, e.g. 10 W
at 2.4 GHz and 25 W at 920–965 MHz in one 105 W desktop unit, claimed
radius up to 100 m; 400–600 W vehicle units claim 80–500 m (listings
accessed 2026-12-17; see Sources). Claimed radii are marketing; the
link budget below is the check.

Method (reproducible): free-space path loss
`FSPL(dB) = 32.44 + 20·log10(f_MHz) + 20·log10(d_km)`. Urban/indoor loss
is larger for **both** signal and jammer, so free space is the right
first model for the *ratio* when both paths are similar; walls help
whoever is on the same side as the receiver. A barrage jammer spreads
its power over the whole band, so only the slice inside the victim
channel counts: `P_eff = P_total − 10·log10(B_band/B_channel)`.

**BLE (2.4 GHz).** Handheld jammer, 35 dBm over 100 MHz; in a 2 MHz BLE
channel: 35 − 17 = **+18 dBm effective**. Phone BLE transmit power
hypothesis (H) 0 dBm.

| Receiver sees | Signal | Jammer (+18 dBm eff.) | Verdict |
|---|---|---|---|
| Link 10 m (−60 dBm), jammer 20 m | −60 | −48 | S/J ≈ −12 dB: **dead** |
| Link 5 m (−54), jammer 50 m | −54 | −56 | S/J ≈ +2 dB: marginal |
| Link 2 m (−46), jammer 20 m | −46 | −48 | S/J ≈ +2 dB: marginal |
| Link 1 m (−40), jammer 20 m | −40 | −48 | S/J ≈ +8 dB: **works** |
| Link 30 m (−70), jammer 100 m | −70 | −62 | **dead** |

(FSPL at 2.4 GHz: 40.0 dB @1 m, 54.0 @5 m, 60.0 @10 m, 66.1 @20 m,
74.0 @50 m, 80.0 @100 m. BLE needs roughly S/(J+N) ≥ ~8–12 dB for
reliable reception (H, typical GFSK); "+2 dB marginal" above is
generous — in practice retransmission-scraping at best.)

Reading: **distance is the defence, in both directions.** A handheld
jammer reliably denies normal mesh hop lengths (10–30 m) within a few
tens of metres — one shop, one queue, one street corner. It does not
reliably deny a deliberate 1 m transfer, and it does nothing at all
beyond a few hundred metres or through several walls. Raising BLE
transmit power to +8 dBm where hardware/regulation allow buys 8 dB,
i.e. it moves the boundary, it does not remove it.

**Wi-Fi (2.4/5 GHz).** Worse, because the channel is wide: the same
35 dBm jammer puts 35 − 7 = **+28 dBm** into a 20 MHz channel. A
+15 dBm (H) Wi-Fi link at 30 m arrives at −55 dBm; the jammer at 50 m
arrives at −46 dBm. Normal Wi-Fi mesh hops die first and at the largest
radius. 5 GHz helps only against a jammer that did not buy the 5 GHz
band — the listings above include it for a few hundred dollars. Narrow
channels (5/10 MHz where supported) and low-rate robust modes recover
several dB; again, boundary-moving, not immunity.

**LoRa 915–928 MHz.** The one radio with real processing gain: each
spreading-factor step buys roughly 2.5–3 dB, and at SF12 a receiver
decodes around 20 dB below the noise floor, at the price of roughly
doubling airtime per step; thermal floor for 125 kHz ≈ −123 dBm before
noise figure (IN Electronics, Nov/Dec 2026). Desktop jammer example:
25 W = 44 dBm over 45 MHz → per 125 kHz channel 44 − 25.6 ≈
**+18 dBm effective**. Against a +14 dBm (H, conservative) LoRa
transmitter, a barrage jammer at the same distance as the transmitter
is only ~4 dB above the signal — inside SF9–SF10 tolerance in this jurisdiction (SF11/SF12 are not usable at 125 kHz under the 400 ms dwell, §5 — the jamming margin v0.3 claimed from them does not exist here)
(≈ −12.5 to −15 dB S/N by the 2.5 dB/step rule), outside SF7 comfort
(≈ −7.5 dB). But geometry again: a gateway 2 km from the node and
200 m from the jammer sees the jammer 20 dB stronger by distance alone,
and no spreading factor survives that. And barrage is the *dumb*
attack: selective jamming with commodity hardware — listen, then
transmit a colliding LoRa frame timed to the victim — jammed
98.7–99.9% of packets across SF7–SF12 in published experiments,
exploiting long airtime (Aras et al., MobiQuitous 2017). Cheap
sweeping commercial jammers vary greatly in effect with sweep period,
and some LoRa channels are much less affected than others (Sensors,
2022-07-02) — which is an argument for channel diversity, not for
complacency. LR-FHSS (rapid hopping over narrow sub-carriers, 1.523 MHz
operating bandwidth in the 902–928 MHz plan, 162–325 bit/s, payloads
50/125 bytes, link budget comparable to SF11/12, compliant with 400 ms
dwell; survey 2026-10-26, urban measurement 2025 showing up to 20%
better packet reception and −138 dBm minimum RSSI vs −120 dBm) is the
strongest sub-GHz option against narrowband/selective jamming, at
brutal data rate: a 276-byte envelope needs ≥3 fragments at 125 bytes
and ~7–14 s of airtime at 162–325 bit/s before overhead (H arithmetic:
276×8/325 ≈ 6.8 s). It is an essentials trickle under fire, never
volume.

**Military density.** Vehicle/airborne electronic warfare is a
different regime: hundreds of watts to kilowatts, directional antennas,
protocol-aware and adaptive. Public lessons from Ukraine are consistent
and humbling: jamming of navigation and communications is widespread
and continuous, adaptation cycles run in days, and the durable answers
have been to **leave the radio spectrum** — fibre-optic-controlled
drones, onboard optical guidance — or to accept degraded operation and
practise it (USNI Proceedings, Dec 2026; Ifri study reported Feb 2026).
A payments concept that promises radio continuity under dense military
jamming is lying. This one does not: see §16.3.

### 16.2 Mitigations by layer (what is actually specified)

1. **Shrink the link (geometry).** Degraded-mode UX must include a
   "bring devices close" transfer: at 1 m, BLE beats a handheld jammer
   20 m away on the numbers above. Proximity is a specified mode, not a
   user improvisation.
2. **Leave radio for the last metre.** Optical QR: a 276-byte envelope
   fits (QR maximum ~2,953 bytes; ~300 bytes practical on a phone
   screen is the right planning figure, H — so the 139-byte applet claim
   is one static code, the 241-byte phone claim is at the edge, and
   first-contact bundles with a certificate need animated/multi-frame
   codes, §19.5). NFC at 13.56 MHz, ≤~4 cm inductive coupling
   (ISO/IEC 14443): jamming a 4 cm inductive link from metres away
   requires field strengths that are impractical for a handheld device
   and conspicuous for anyone else. Contact chip and cash remain.
   **Mode B therefore survives jamming**: pre-funded acceptance is a
   local, last-metre act. What jamming kills is Mode A transport and
   ACKs — i.e. liveness, not the offline purse.
3. **Radio/frequency diversity.** 2.4 GHz BLE, 5 GHz Wi-Fi where
   present, 915–928 MHz LoRa/LR-FHSS, 13.56 MHz NFC, optical. A jammer
   must buy, power and position every band; each added band costs the
   attacker watts and visibility. Channel agility inside bands
   (BLE already hops; LoRa channel plan + SF adaptation; LR-FHSS where
   hardware allows).
4. **Store-carry-forward (physical layer = people).** Envelopes are
   small, signed and delay-tolerant within their validity clocks (§9).
   A phone or POS that physically leaves the jammed area — a bus, a
   delivery rider, a merchant walking two blocks — is a relay no jammer
   can follow everywhere. Specified: opportunistic carriage with the
   same opaque-relay rules, priority-0 first, expiry respected. This is
   the payments analogue of the Ukraine lesson: when radio is denied,
   move matter, not waves. Latency is minutes to hours; the three-clock
   design (§9/§11) already separates checkout decision from transport,
   which is exactly what makes carriage useful rather than absurd.
5. **Detection and graceful degradation.** Specified indicators:
   noise floor / RSSI rising while SNR and packet success fall, across
   channels and neighbours at once (the pattern named in the 2026
   LoRaWAN hostile-spectrum guidance); preamble-directed jamming is
   detectable before full link loss in the literature (Sensors,
   2026-09-27). On detection: stop burning battery on retries
   (exponential backoff with jitter), switch UX to proximity/QR/NFC,
   tighten to Mode B + carriage, log a signed interference report for
   later presentment (evidence for authorities and for the guarantee
   fund's view of the episode). Detection is for adaptation and
   evidence, **not** for "anti-jamming" claims.
6. **What is deliberately not specified:** spread-spectrum secrecy,
   power escalation beyond regulation, jammer localisation by citizens,
   or any counter-emission. A civilian payment system does not fight
   electronic warfare; it routes around its edges and degrades honestly
   inside it.

### 16.3 What has no answer (declared)

- An area under dense, multi-band military jamming: **only optical,
  NFC/contact, physical carriage and cash**. Mode A liveness there is
  zero until something or someone physically exits. No parameter in
  this document changes that.
- A jammer inside the room, metres from the till, also defeats the 1 m
  BLE trick (S/J inverts); QR/NFC still work. If the attacker can also
  deny sight and touch, that is no longer a communications problem.
- Selective/protocol-aware jamming of LoRa gateways is cheap and
  published (2017); gateway diversity and LR-FHSS raise cost, they do
  not close it.
- Jamming is also a **battery attack**: naive retries let a jammer drain
  every relay in range. Backoff-on-detection (§16.2.5) is a requirement,
  and its absence in v0.2 of this specification was a real hole.

---

## 17. Energy and the mobile operating systems

### 17.1 Measured radio costs (and why old numbers mislead)

- **BLE advertising, phone:** at 1 s interval, ~0.2–0.5 mA additional
  current; 100 ms, ~2–4 mA; 20 ms, ~8–12 mA (flagship-class
  measurements reported 2026; CPU idle, screen off). Chip-level
  measurements agree on shape: ~15–16 µJ per advertising event at
  0 dBm (measured Aug 2026), i.e. the radio event is nearly free; the
  phone's platform overhead is the cost.
- **BLE scanning, phone:** the spread is the story. A 2014 measurement
  found 268 mA (low-power scan) to 454 mA (low-latency) total drain —
  CPU kept awake by callbacks in a beacon-dense lab. A 2026 report of
  hardware-assisted filtered scanning on a modern phone measured ~0.8%
  battery/hour continuous (≈32 mA on a 4,000 mAh battery). Both can be
  true: **scan cost is dominated by wakeups and filtering, not by the
  radio.** Design consequence: hardware filters (service UUID), batched
  callbacks, no wakeup per advertisement — or the energy budget below
  is void.
- **Wi-Fi Aware / NAN discovery:** synchronised discovery windows of
  ~16 ms every ~524 ms ≈ **3.1% radio duty cycle** (protocol
  descriptions, 2025–2026). At a hypothesised 200 mW radio-on receive
  (H), discovery ≈ 6 mW average plus platform overhead — cheap *if*
  the chipset supports it and the OS exposes it, which is exactly where
  it fails as a universal path (§17.3). Wi-Fi Direct/classic P2P keeps
  radios associated and awake; planning figure (H) 100–300 mW sustained
  — acceptable for a plugged-in POS, not for a pocket phone all day.
- **Transfers are negligible.** A 276-byte envelope, even at a wasteful
  1 s of 100 mW radio+CPU (H), is 0.1 J. One thousand relays = 100 J =
  0.18% of a 15.4 Wh battery. **Listening is the entire energy problem;
  forwarding is free.** Any design that rations forwards to save battery
  has optimised the wrong term.

### 17.2 Crisis-day budget (arithmetic shown)

Reference phone (H): 4,000 mAh × 3.85 V = **15.4 Wh**; cheap phone (H):
5,000 mAh nominal but aged/cold effective 3,500 mAh ≈ 13.5 Wh, slower
CPU, worse radio. Crisis day = 16 h relaying + 8 h night low-duty.

| Profile (H, from §17.1) | Avg. extra power | 16 h | % of 15.4 Wh |
|---|---|---|---|
| BLE filtered scan, 10% duty (e.g. 2 s / 20 s), adv 1 s | ~15 mW | 0.24 Wh | **~2%** |
| BLE filtered scan continuous (0.8%/h report) | ~123 mW | 1.97 Wh | **~13%** |
| NAN discovery + BLE, duty-cycled | ~25 mW | 0.40 Wh | **~3%** |
| Naive unfiltered scan, callback storm (2014-class) | ~1,000 mW | 16 Wh | **>100%: dead by evening** |
| Wi-Fi Direct associated all day | ~200 mW | 3.2 Wh | **~21%** |

Plus the phone's own idle/screen use, which in a crisis (torch,
messages, anxiety) will exceed the relay budget of any sane profile.
Specified duty-cycle design: adaptive — scan duty scales with observed
neighbour density and queue depth (dense area: most nodes sleep, a
rotating subset listens; sparse: listen more), battery-state gates
(relay freely >50%, essentials-only 20–50%, own payments only <20% —
study values), night profile, jammer backoff (§16.2.5), and
plugged-in detection (charging = backbone node, full duty). With that,
**2–8% per crisis day** is the honest planning band for a phone relay;
without filtering and duty cycling, the same feature kills the phone.
The difference is implementation discipline, which a concept can
specify but cannot prove.

**POS terminals.** Mains-powered POS/routers/gateways are the backbone
precisely because they do not have this problem — until the power fails,
which in the hybrid-war scenario is the same event (§14: power and
connectivity fail together). Battery POS hypothesis (H): 7.4 V ×
2.6 Ah ≈ 19 Wh; at 2 W average (screen, printer idle, radios) ≈ 9–10 h;
at a specified crisis profile of 0.5 W (screen dim/off, no printing,
BLE+LoRa duty-cycled) ≈ 38 h. Specified: crisis power profile is part
of the degraded-mode policy bundle (§12), printer off by default
(receipt = screen/QR), and merchant guidance that the terminal is now a
community relay with a finite tank. Fixed gateways need their own
backup power sized in days, or they are decoration.

### 17.3 OS background policy: the real constraint

Facts as of late 2026 documentation and practitioner reports (Sources):

- **The more open of the two dominant systems:** background BLE is
  possible but layered — scan-start throttling (>5 starts/30 s silently
  refused), long scans downgraded (~30 min), unfiltered scans stopped
  with screen off, idle/doze deferral, foreground service with declared
  type required for sustained operation (typed services mandatory in
  recent versions; background start of foreground services restricted
  since the 2021 release), runtime nearby-device permissions. On top,
  several large vendors add aggressive battery managers that kill or
  freeze background apps; one 2026 practitioner dataset reports 60+
  minute background-scan success of 94% on stock devices vs 48–61% on
  two large vendors' devices. Wi-Fi Aware requires chipset/firmware
  support that many low-end and mid-range devices lack.
- **The more restrictive system:** no foreground-service equivalent;
  background Bluetooth requires declared modes, wakes the app for
  roughly 10 s per event, coalesces repeated discoveries, lengthens
  scan intervals when all scanners are backgrounded, strips background
  advertising payloads, and may terminate suspended apps; force-quit by
  the user ends restoration. Peer-to-peer Wi-Fi exposure to third
  parties has historically been absent/asymmetric and remains
  version-dependent. A continuous pocket relay on this platform is
  **not implementable by an ordinary third-party app**; foreground,
  user-present relaying ("keep the app open at the till / while you
  walk") is.

Design consequences, specified rather than wished away:

1. **Phone relay is opportunistic and asymmetric.** Planning must assume
   only a fraction of enrolled phones are relaying at any minute
   (platform mix × vendor killers × battery gates × user behaviour).
   §18 therefore treats *effective* participation, not enrolment, and
   the exercise (§18.4) measures the conversion factor.
2. **Foreground crisis mode is a first-class path:** one tap, screen-dim,
   "your phone is helping payments in your street", with the battery
   cost shown honestly. In a real crisis people do open the app; the
   design should harvest that instead of pretending background is free.
3. **POS/fixed backbone carries the guarantee-shaped part** (to the
   extent anything here guarantees); phones add density and carriage.
4. **What requires OS/operator cooperation, named:** a system-level
   emergency-relay entitlement (like exposure-notification or
   emergency-alert frameworks), vendor battery-manager allowlisting for
   the scheme app, and enrolment at scale in banking apps — prominent
   opt-in, then default-on relaying within battery gates (§3.6). Silent
   enrolment is refused for money in §15.4 and is not smuggled back in
   for battery; if a legislature ever chose default enrolment with
   opt-out, that would be its named political decision, not this
   design's assumption. Without
   at least the first two, phone participation stays in the low single
   digits of percent *effective* — which §18 shows is exactly the
   decisive range. This is a policy dependency, declared as such; it is
   not a reason to wait for any agency, it is a parameter with a named
   owner.

---

## 18. Closed sensitivity analysis

Three hypotheses had no public data: essential fraction, relay
participation, minimum topology. Below each is varied across its
plausible range against the §9 scenarios, and the break-even is named.
Base rates from §9: 0.44 person-to-business transactions per inhabitant
per day; peak hour = 2× the 12-hour average, so
`peak/hour = population × 0.44 × f / 6`, f = essential fraction.

### 18.1 Essential fraction f: linear, and mostly not decisive

| f | Neighbourhood 10k | City 500k | Capital 5M |
|---|---|---|---|
| 0.10 | 73/h | 3,667/h | 36,667/h |
| 0.20 | 147 | 7,333 | 73,333 |
| **0.35 (central)** | **257** | **12,833** | **128,333** |
| 0.50 | 367 | 18,333 | 183,333 |
| 0.80 | 587 | 29,333 | 293,333 |
| 1.00 (no triage at all) | 733 | 36,667 | 366,667 |

Against capacities from §9/§19.6 (local mesh derated 50–300 envelopes/s
per Wi-Fi cell = 180,000–1,080,000/h, H; LoRa Mode A round trips per
8-channel area at 5% useful occupancy, fragmentation and acknowledgement
included: SF7 ~1,900/h, SF9 ~440/h, SF10 ~100/h; a further ~10%
retransmission derating at 10% fragment loss, H, is not in the counts
below, so they are lower bounds by that much):

- **Local mesh never breaks on f.** Even f = 1.0, a neighbourhood peak
  is 0.2 envelopes/s. f is irrelevant to local capacity by two to three
  orders of magnitude. (Flooding/routing discipline, §9, is the real
  local constraint, not demand.)
- **LoRa neighbourhood: safe at SF7, conditional at SF9.** One SF7 area
  (1,900/h) covers f up to 1,900×6/(10,000×0.44) ≈ **2.6** — all
  person-to-business traffic and more. One SF9 area (440/h) covers only
  f ≤ **0.60**: enough for the central hypothesis, not for untriaged
  volume. v0.3's "never breaks" rested on capacities without
  fragmentation or acknowledgements and is withdrawn.
- **LoRa city 500k: a gateway-count decision, and a bigger one.** At
  central f = 0.35 (12,833/h) the city needs ~6.7 SF7 areas or ~29 SF9
  areas at the low end; at f = 0.5, ~9.6 SF7; at f = 1.0, ~19 SF7.
  Feasible as fixed public furniture in isolation-prone districts,
  not as an afterthought, and the plan must state its f and its SF.
- **Capital 5M: broken at every f.** Central f needs ~67 SF7 areas
  under ALOHA assumptions that dense urban deployment will not honour
  (co-channel interference between areas). LoRa drains a prioritised
  subset of a capital; volume belongs to the offline card (§22), Mode B
  and whatever egress survives.

Verdict: **f is still the least critical hypothesis, but the radio
setting is not.** f moves counts linearly; SF7 versus SF9 moves them by
a factor of four, and SF11/SF12 — the long-range settings a planner
would reach for — are not legally available at 125 kHz here (§5).
Range must therefore be bought with antenna height, siting and more
gateways, not with spreading factor.

### 18.2 Relay participation × range: the critical product

Continuum percolation (Gilbert/Booth et al.; Dousse et al.): a random
2-D network forms a giant connected component when mean degree
`π·λ·r² ≳ 4.5`, λ = nodes/km², r = effective radio range. Percolation
is the bare minimum (a fragile giant component, many nodes still
outside it); mean degree ~8 is used here as "robust" (H). Required
density:

| Effective range r | Nodes/km² (percolation, 4.5) | Nodes/km² (robust, 8) |
|---|---|---|
| 30 m (BLE indoor, body, walls) | 1,592 | 2,829 |
| 50 m | 573 | 1,019 |
| 80 m | 224 | 398 |
| 100 m (Wi-Fi/BLE street, optimistic-urban) | 143 | 255 |
| 150 m | 64 | 113 |
| 300 m (elevated fixed nodes) | 16 | 28 |
| 1,000 m (LoRa urban, H) | 1.4 | 2.5 |

Supply, neighbourhood 10k (H area 2 km², i.e. 5,000 inhab/km²; varied
below): POS ≈ 55.6M/213M ≈ 0.26 per inhabitant (§9, with double
counting) ≈ 2,610 terminals; mobile phones for personal use ≈ 167.5 million
people in 2024 (§9), i.e. ~7,900 per 10,000 inhabitants — not the 8,400
v0.3 obtained by applying an aged-10+ share to everyone. Both
denominators remain optimistic: the POS count double-counts terminals
(so the share of *real, distinct* terminals required is higher than
stated), and a phone for personal use is not necessarily a smartphone
that can relay.

| Scenario (2 km²) | Nodes needed | % of POS | % of phones |
|---|---|---|---|
| r=50 m, percolation | 1,146 | 44% | 14.6% |
| r=100 m, percolation | 286 | 11% | **3.6%** |
| r=100 m, robust (8) | 509 | 20% | **6.5%** |
| r=150 m, percolation | 127 | 4.9% | 1.6% |
| r=30 m, percolation | 3,183 | 122% (impossible) | 40% |

Area sensitivity at r=100 m, percolation: 1 km² (dense) needs 143 nodes
(5.5% POS / 1.8% phones); 4 km² (sprawling) needs 573 (22% / 7.3%).
And three derating factors, each real: nodes are clustered in shops and
homes, not Poisson (H factor 1.5–3× more nodes for the same coverage);
indoor-to-street range is a fraction of street range; participation
varies by hour (night: shops shut, phones charging — which helps if
charging = backbone, §17.2 — but people are home, clustered).

**Break-even statement.** Mode A local mesh in a typical neighbourhood
closes if and only if roughly **3–7% of phones are effectively relaying
at ~100 m effective range, or ~10–20% of POS terminals are enabled and
powered, or a mix** — before clustering derating, which can double it.
At 50 m effective range it needs ~14.6% of phones for bare percolation
(1,146 of ~7,900, table above) and ~25.9% for robust mean degree
(1,019 nodes/km² × 2 km² ≈ 2,038), before clustering derating:
possible only with
enrolment at scale and OS cooperation (§17.3), which opt-in alone may
never deliver — declared, not assumed away. At 30 m it does not
close as a phone mesh at all and the design falls back to POS-to-POS
fixed links, LoRa, carriage and Mode B. **An earlier draft's "1% of POS = 26 nodes" comfort
(mean degree at 100 m over 2 km²: π×13×0.01 ≈ 0.4, vs 4.5 needed) was
an order of magnitude short; §9 is corrected accordingly.**
Conversely, LoRa-range fixed nodes change everything: 16–28 nodes/km²
at 300 m, ~2/km² at 1 km — a sparse fixed backbone plus phone density
at the edges is far more robust than either alone. That hybrid is now a
specified requirement, not a preference.

### 18.3 Minimum topology: egress, not just connectivity

A percolating mesh with nowhere to go is a queue. City 500k (H 100 km²
at 5,000/km²), egress points = nodes with surviving connectivity
(fibre, satellite, another carrier, LoRa gateway with backhaul).
Effective hop progress (H) 70 m at r=100 m:

| Egress points | Spacing | Worst-case distance | Hops (H) | Load each @ f=0.35 |
|---|---|---|---|---|
| 5 | 4.5 km | 3.2 km | ~45 | 2,567/h |
| 20 | 2.2 km | 1.6 km | ~23 | 642/h |
| 100 | 1.0 km | 0.7 km | ~10 | 128/h |
| 500 | 0.45 km | 0.3 km | ~5 | 26/h |

Bandwidth per egress is trivial at every row (2,567 × 276 B ≈ 0.71
MB/h). **Hops are the constraint**: at 45 hops, per-hop success must be
≥99.8% for 90% end-to-end (0.998^45 ≈ 0.91), latency and churn compound,
and directed routing state is stale on arrival. Planning rule derived:
**≤~10–15 hops to egress** (H), i.e. ≥~50–100 egress points in a 500k
city, or LoRa/fixed long links to collapse distance. Note what this
means: Mode A's middle topology (§13) is quantified — it pays when
surviving connectivity is *sprinkled* (a shop with fibre here, a
satellite terminal there), and it stops paying when the outage is a
clean circle kilometres wide with nothing inside. In the clean-circle
case the honest modes are B, carriage to the rim, and LoRa trickle.
Minimum viable topology, stated: (i) giant component (degree ≥4.5,
target 8) **or** fixed backbone at ≥300 m links; (ii) egress within
~10–15 hops / ~1 km; (iii) at least two independent egress types per
district; (iv) carriage paths (transit, delivery) mapped in peacetime.

### 18.4 Which hypotheses are critical, and the exercise that resolves them

Critical, in order: **(1) effective radio range in real streets/homes
(r enters squared); (2) effective relay participation (enrolment × OS ×
vendor × battery × behaviour); (3) egress sprinkle in real incidents;
(4) clustering derating.** Not critical: essential fraction f (linear,
§18.1), envelope size within 139–276 B, local mesh bandwidth.

Exercise design (no agency dependency; a scheme operator, a university,
or volunteers can run it): one neighbourhood, one weekend, consented
participants. Measure, pre-registered: (a) BLE/Wi-Fi effective range
distributions street-to-street, home-to-street, shop-to-shop (the r
distribution, not a point); (b) background-relay survival by platform
and vendor over 16 h (the enrolment→effective conversion); (c) battery
cost of the §17.2 profiles on cheap phones; (d) giant-component fraction
and hops-to-egress at 1/3/7/15% participation (seeded by switching
subsets on); (e) checkout UX under QR/NFC-only and carriage-only rules;
(f) a lawful, shielded-environment interference test (or tabletop with
the §16 budgets) — never unlicensed jamming in public. Success criteria
fixed in advance: e.g. ≥80% of tills reach egress in ≤15 hops at ≤7%
effective phone participation, else Mode A is re-scoped to fixed
backbone + carriage in that urban form. Cost is a weekend and borrowed
phones; the absence of this measurement, not any equation, is what
keeps Mode A "operationally unproven" (§13).

### 18.5 Adversarial pass on jamming, energy and sensitivity

- **Cheap jammer in a supermarket queue.** Handheld 6 W, 2.4+5 GHz:
  mesh hops and Wi-Fi in that store die; 1 m BLE is marginal-to-dead if
  the jammer is in the queue. Answer: till UX detects interference
  (§16.2.5), switches to QR/NFC Mode B acceptance — the queue keeps
  moving on pre-funded microvalue; envelopes leave by carriage or when
  the jammer's 2–3 h battery dies. Residual: Mode A ACKs and anything
  above Mode B caps stop in that store. The attacker has spent a
  conspicuous, illegal, battery-limited act to downgrade one shop to
  capped offline — which is the design working, stated without
  triumphalism: a determined attacker with mains power and several
  units downgrades a district the same way.
- **Batteries dead at 48 h without power.** Phones: 2–8%/day relay is
  not what kills them; normal crisis use and no charging is. By 48 h,
  assume (H) most phones dead or hoarded at <20% (own-payments-only
  gate). POS battery at crisis profile ~38 h (H) — also dying.
  Answer, partial: battery gates stretch the tail, charging points
  (generators, vehicles, solar) become natural backbone nodes and
  carriage hubs, fixed gateways sized in days, Mode C essentials-only
  cuts duty further, cash and paper ledger are the floor. **Declared
  limit: beyond ~2–3 days without any power, this is no longer a
  payments-communications design; it is a cash-and-rationing problem.**
  Any concept claiming otherwise is selling something.
- **OS kills the background.** Already assumed (§17.3): effective
  participation, not enrolment, is the planning variable; foreground
  crisis mode; POS/fixed backbone; named OS-cooperation dependency.
  Residual: if both platforms tighten further and no emergency
  entitlement exists, phone mesh density may fall below percolation in
  sprawling areas — §18.2 says exactly where, and the fallback is fixed
  backbone + carriage + Mode B, not collapse of the whole concept.
- **Selfish relay / free-riding.** Forwarding costs ~0.1 J/envelope
  (§17.1); listening is the cost, and a node that listens for its own
  payments has already paid it. Specified: once a user has opted in to relaying (§3.6), it
  is default-on within battery gates — no per-envelope or per-crisis
  re-consent — no per-envelope payment (which would create
  fraud and metadata), reciprocity only as soft local priority (H,
  optional), and public recognition in exercises. Residual: a
  neighbourhood where everyone opts out gets Mode B — a social fact the
  design can price in (§18) but not repeal. Sybil/flood defences are
  §3/§6; selfishness is bounded by the backbone.
- **Jammer + flood + clone, combined.** Interference forces Mode B;
  clones spend against caps; detection logs are signed and presented
  later. Loss stays inside the §11 model because caps, not connectivity,
  bound it. The combined attack buys the attacker capped microvalue at
  the price of conspicuous emissions. Residual: guarantee-fund sizing
  must assume jamming-assisted clone windows (snapshot staleness grows)
  — a concrete input added to §11's scenarios and §15.3's fund sizing.
- **"Your percolation model is a toy."** Correct, and used as one:
  Poisson discs, single r, no mobility. Mobility/carriage helps
  connectivity over time; clustering and walls hurt it; the exercise
  (§18.4) replaces the toy with a distribution. The toy's job was to
  kill the 1%-of-POS comfort and name break-evens, which it does with
  margin to spare.

### 18.6 Sources for §16–§18 (accessed 2026-12-17 unless dated)

- Handheld jammer listing, 6 W, 3 W @2.4 GHz, 5–40 m claim: https://www.globalsources.com/Wireless-signal/Cell-Phone-Jammer-1199862307p.htm?source=SEO_Land_pg_to_PP
- Handheld 12 W, 4 W/band, 5–50 m (2025-11-12): https://www.made-in-china.com/product/3-Bands-High-Power-Handheld-WiFi-Sig-Nal-Blocker-Jamming-WiFi-2-4G-5-2g-5-8g-Sig-Nals-Multi-Band-WiFi-Bluetooth-Camera-Sig-Nal-Blocker-spyrqjYGZJhv.html
- Desktop 105 W, 10 W Wi-Fi, 25 W 920–965 MHz, ≤100 m: https://www.endoacustica.com/high-power-desktop-jammer-for-gsm-3g-4g-wifi-networks.php
- Vehicle 400 W, 80–300 m claim: https://www.alasartech-security.com/showroom/2-4ghz-wi-fi-wlan-jamming-portable-wifi-inhibitor-10-m-jamming-bluetooth-signal-wifi-device-blocker.html
- LoRa selective jamming 98.7–99.9%, Aras et al. 2017: https://arxiv.org/pdf/1712.02141
- LoRa vs sweeping commercial jammers, Sensors 2022-07-02: https://pmc.ncbi.nlm.nih.gov/articles/PMC9269689/
- Hostile-spectrum LoRaWAN guidance, IN Electronics Nov/Dec 2026: https://www.inelectronics.co.uk/designing-lorawan-networks-that-keep-working-when-the-spectrum-turn-hostile/
- Preamble jamming detection, Sensors 2026-09-27: https://pmc.ncbi.nlm.nih.gov/articles/PMC13667516/
- LR-FHSS survey (accepted 2026-10-26): https://pmc.ncbi.nlm.nih.gov/articles/PMC13766159/
- LR-FHSS urban measurement 2025: https://arxiv.org/html/2510.23152v1/
- Ukraine EW lessons, USNI Proceedings Dec 2026: https://www.usni.org/magazines/proceedings/2026/december/information-superiority-vital-it-never-given
- EW adaptation/Ifri Feb 2026 report: https://thegmosaic.com/electronic-warfare-software-race/
- BLE advertising current by interval (2026): https://bleadvertiserapp.medium.com/ble-power-consumption-on-android-how-your-advertising-interval-is-silently-draining-batteries-5b7687270d58
- BLE advertising energy/event, measured Aug 2026: https://novelbits.io/bluetooth-le-advertising-energy-four-decisions/
- BLE scan drain 2014 (268/454 mA): http://developer.radiusnetworks.com/2014/10/28/android-5.0-scanning.html
- Vendor battery managers / 0.8%/h scan / success rates (2026): https://bleadvertiserapp.medium.com/oem-ble-hell-why-samsung-xiaomi-oneplus-break-your-app-dbb5e5da4167
- Background BLE limits stack (2026-11-29): https://alexmitrovic.com/blog/android-ble-background-scanning
- Background BLE mechanisms, docs as of Oct 2026: https://www.offlineprotocol.com/learning/bluetooth-le/can-a-ble-app-run-in-the-background-on-android
- Cross-platform background limits (2026): http://launchapp.dev/guides/ble-reliability-in-react-native-apps
- Wi-Fi Aware discovery windows 16/524 ms: https://infishark.com/blogs/learn/wifi-aware-nan-explained
- NFC ≤4 cm / QR capacity (2026): https://www.wellnesswaves.co.uk/nfc-vs-qr-vs-rfid-vs-bluetooth/ ; https://qrocket.io/blog/nfc-vs-qr-codes/
- Percolation threshold πλr²≈4.5: https://www.researchgate.net/publication/37408521_The_Costly_Path_from_Percolation_to_Full_Connectivity

## 19. Field-by-field protocol

Concept-level wire format, complete enough to cost, to argue with and to
find holes in. It is not an implementation and this repository contains
no code; a real scheme would freeze these formats only after
interoperability testing and independent cryptographic review.

### 19.1 Encoding rules (all objects)

Binary, big-endian, fixed length per version, no optional fields, no
type-length-value, no text. Money is integer centavos in 3 bytes
(maximum R$ 167,772.15, far above every cap here, so overflow is a
format error, not a policy question). Times are unsigned 32-bit Unix
seconds. Identifiers are opaque and carry no personal data: a
credential id is 128 random bits assigned at provisioning, a payee id
is the scheme's merchant identifier, never a tax id, phone number or
account number. `version_type` is 4 bits version, 4 bits object type;
an unknown version or type is dropped, never best-effort parsed.
`flags` carries signing profile (E/P, §10), priority (0 essential,
1 normal) and reserved bits that must be zero. Signatures are 64 bytes
in both profiles (Ed25519, or ECDSA P-256 as raw r‖s with low-s
required) and cover every preceding byte of the object plus a
domain-separation string naming the object type, so a claim can never
be replayed as an invoice or an acknowledgement. The one mutable field
in the whole design is Mode A `ttl`, which is therefore **outside** the
signature and trusted for nothing except stopping loops (§19.2).

### 19.2 Mode A envelope, 276 bytes — and who signs the outside

The payer does not emit a relayable envelope. The terminal does, after
checking the payer at the till. That is the correction that makes
signed-only forwarding implementable: relays verify a terminal they
can have a certificate for, not a citizen they cannot.

Outer header, 43 B + 64 B terminal signature:

| Field | B | Meaning |
|---|---|---|
| `version_type` | 1 | version, Mode A |
| `flags` | 1 | profile, priority |
| `envelope_id` | 16 | random, generated by the terminal; idempotency and dedup key everywhere |
| `destination_institution` | 4 | payer's institution, for egress routing |
| `terminal_id` | 8 | rotating terminal pseudonym (§19.7) |
| `issued_at` / `expires_at` | 4+4 | terminal trusted time; transport validity (§9) |
| `policy_id` | 2 | policy bundle in force (§12) |
| `ttl` | 1 | hops remaining, mutable, unsigned |
| `length` | 2 | total object length |
| `terminal_signature` | 64 | over header (except `ttl`) and ciphertext |

Inner instruction, HPKE to the payer's institution: 32 B encapsulated
key + 121 B plaintext + 16 B tag = 169 B. Plaintext: `version_type` 1,
`credential_id` 16, `counter` 4, `payee_id` 16, `amount_cents` 3,
`invoice_hash` 16 (truncated SHA-256 of the terminal-signed invoice,
which binds amount, payee, challenge and times), `flags` 1,
`payer_signature` 64. The outer header is the HPKE associated data, so
ciphertext cannot be moved to another envelope. Total
43 + 64 + 169 = **276 B**, identical in both signing profiles.

District certificate cache, sized: at §9 density a 10k neighbourhood
has ~2,610 reported terminals (double-counted, so an upper bound);
2,610 × 142 B ≈ **370 KB**. A 500k city is ~19 MB, which a terminal or
gateway can hold and a phone should not be asked to: phones cache their
district, gateways cache their city, and an envelope whose terminal is
in no local cache is carried only under the strict unknown-origin quota
of §19.4. Caches and revocation snapshots synchronise in peacetime and
are themselves signed, dated objects; a cache older than the policy
bundle allows downgrades the node to carriage-only.

Counter: the Mode A counter is separate from any purse counter and is
checked by the institution at settlement, where balance, limits and
revocation are live facts. A compromised app that can get signatures
is bounded there, by the account's own limits and by per-signature user
authentication — Mode A never claims offline enforcement it does not
need, because nothing is debited until the institution decides.

### 19.3 Invoice, acknowledgement, certificates

**Invoice, 115 B** (terminal to payer, before the payer signs):
`version_type` 1, `flags` 1, `payee_id` 16, `terminal_id` 8,
`amount_cents` 3, `challenge` 12 (random, single use), `issued_at` 4,
`expires_at` 4, `policy_id` 2, `terminal_signature` 64. The payer's
device displays amount and merchant name from the terminal certificate,
not from unauthenticated text beside a code. A printed or stuck-on code
cannot produce a valid invoice, which is the answer to the substituted-
code fraud that static codes invite (§21.3).

**Acknowledgement, 149 B**: outer `version_type` 1, `flags` 1,
`envelope_id` 16, `expires_at` 4, `length` 2; HPKE to the terminal,
32 B encapsulated key + 77 B plaintext (`result` 1 — settled, rejected,
already settled with the original outcome, expired before presentment;
`settled_at` 4; `amount_cents` 3; `institution_id` 4; `reason` 1;
`institution_signature` 64) + 16 B tag. Relays learn that an envelope
was answered and when, not the answer. Absence of an acknowledgement
still means state unknown (§3.7); no format can fix that, and this one
does not pretend to.

**Credential certificate, 137–138 B**: `version_type` 1, `flags` 1,
`scheme_id` 2, `issuer_id` 4, `credential_id` 16, public key 32 (E) or
33 (P, compressed), `assurance_tier` 1, `caps_code` 1, `valid_from` 4,
`valid_until` 4, `purse_cap_cents` 3, `issuer_key_id` 4,
`issuer_signature` 64. **Terminal certificate, 141–142 B**: the same
shape with `acquirer_id` 4, `terminal_id` 8, `payee_id` 16 and an
essentials-eligibility code instead of a purse cap. Issuer and acquirer
public keys are in the signed policy bundle (§12), which is why no chain
travels per payment: one signature to a key the terminal already holds.
The cost of that choice is named: the policy bundle becomes a
high-value object, its signing ceremony and rollover are scheme-critical
(§23.4), and a participant joining between bundles waits for the next
one.

### 19.4 Relay procedure

In order, cheapest first, drop on first failure and count the reason:
(1) length and version; (2) expiry against local trusted time, with the
policy clock-skew allowance; (3) dedup by `envelope_id` in a bounded
seen-set whose retention is at least the maximum transport validity;
(4) terminal in cache and not revoked in the current snapshot, else
unknown-origin quota; (5) signature; (6) per-terminal and per-neighbour
quota, priority 0 preempting priority 1; (7) `ttl` decrement, drop at
zero. A relay never modifies anything else, never originates an
acknowledgement, and never holds an envelope past expiry to "help":
late presentment is rejected by the settlement system (§3.7), so hoarding
only manufactures ambiguity. Seen-set sizing is not free: a gateway
seeing 2,000 envelopes/hour for a 4-hour validity holds 8,000 ids
(~128 KB plus overhead); a city egress seeing 13,000/hour holds ~52,000.
Trivial for fixed nodes, a real budget line for cheap terminals, and the
reason validity windows are hours, not days.

### 19.5 Mode B claims and the merchant's verification procedure

**Applet profile, 139 B**: `version_type` 1, `flags` 1, `scheme_id` 2,
`issuer_id` 4, `credential_id` 16, `load_epoch` 2, `counter` 4,
`amount_cents` 3, `balance_after_cents` 3, `payee_id` 16,
`invoice_challenge` 12, `issued_at` 4, `accept_until` 4, `policy_id` 2,
`assurance_caps_code` 1, `signature` 64. No envelope id field: the id is
derived from (credential, epoch, counter), so a clone fork collides by
construction instead of by luck (§11). `balance_after` is what makes a
fork visible at clearing even when counters were manipulated.

**Limited-use-key profile, 241 B**: token certificate 134 B
(`version_type` 1, `flags` 1, `scheme_id` 2, `issuer_id` 4, `token_id`
16, public key 33, `max_amount_cents` 3, `expires_at` 4, `load_epoch` 2,
`issuer_key_id` 4, `issuer_signature` 64) plus claim 107 B
(`version_type` 1, `flags` 1, `payee_id` 16, `amount_cents` 3,
`invoice_challenge` 12, `issued_at` 4, `accept_until` 4, `policy_id` 2,
`signature` 64, by the single-use key). One token, one payment, amount
at most the token maximum; the unspent remainder is locked until
presentment or expiry and then returned. Denominations and their friction
are §20.3.

First contact adds the credential certificate (139 + 138 = 277 B applet
bundle), which is why §16.2 specifies multi-frame optical codes or NFC
for first contact and one static code thereafter.

Merchant verification, in order, with the failure action named. The
terminal, not the shopkeeper, does this; the shopkeeper sees one of
three outcomes in plain words.

| # | Check | On failure |
|---|---|---|
| 1 | Terminal has trusted time, a valid policy bundle and a revocation snapshot inside the decay table (§10) | Refuse Mode B entirely; offer card/cash. No snapshot, no purse |
| 2 | Format, version, lengths, reserved bits | Refuse, log |
| 3 | Certificate signature to a policy-bundle key; validity window; assurance tier allows Mode B | Refuse |
| 4 | Credential/token not in revocation snapshot | Refuse, log signed evidence |
| 5 | Claim signature; challenge equals the invoice this terminal just issued, unused | Refuse — this is the replay and substituted-code check |
| 6 | `payee_id` is this merchant; amount equals the invoice; amount within per-transaction cap for tier and snapshot age | Refuse |
| 7 | Times: issued within skew, `accept_until` not passed, credential not expired | Refuse |
| 8 | Counter greater than the last counter seen from this credential at this terminal; claim id not already accepted | Refuse, log signed evidence (possible clone) |
| 9 | Balance-after consistent with cap and amount; per-payer-per-merchant and merchant category/turnover limits (§10, §21.4) | Refuse or accept a smaller basket, never split to evade a cap |
| 10 | Append hash-chained audit record with snapshot age (§11), store claim, mark challenge used | If storage fails, refuse: an unrecorded acceptance is unpayable |
| 11 | Display **conditional** acceptance with the amount and the words the scheme mandates | Never an unqualified "approved" (§11) |

Storage, sized: 10,000 stored claims with audit records at ~300 B is
~3 MB. A supermarket accepting a 500k city's share of essentials for a
week is a terminal-storage non-problem and a presentment-queue problem;
§11's deadlines, not memory, are the constraint. Revocation snapshots
are the larger object: 100,000 revoked credentials at 16 B is 1.6 MB,
1 million is 16 MB, before signatures and deltas — so snapshots are
delta-encoded, regional where the scheme can defend it, and their size
is a published readiness metric (§15.6), not a surprise.

### 19.6 Fragmentation, reassembly and the quantified derating

Fragment header, 13 B: `version_type` 1, `object_digest` 8 (truncated
SHA-256 of the whole object), `index` 1, `count` 1, `total_length` 2.
Reassembly state per digest is bounded (policy: at most N concurrent
objects per neighbour, expiry with the object, at most two candidate
payloads per index). Fragments are unauthenticated until the object is
whole — an attacker who copies a digest can inject junk fragments — so
the digest is checked on completion, candidates are capped, and a
neighbour whose fragments repeatedly fail digest or signature is
quota-cut. That bounds the attack to wasted airtime; it does not
eliminate it, and §25 keeps it on the list. Retransmission is
**selective repeat**: the receiver asks for missing indexes with a
bitmap (13 B header + up to 4 B bitmap), never whole-envelope retry.

Airtime by the manufacturer's published formula (AN1200.13: symbol time
2^SF/BW, preamble 8 + 4.25 symbols, coded payload blocks; 125 kHz,
4/5, explicit header, CRC on), maximum frame under the 400 ms dwell,
and capacity per 8-channel area at 5% useful occupancy (H):

| SF | Max frame | 276 B envelope | 139 B claim | Mode A round trip | Round trips/h |
|---|---|---|---|---|---|
| SF7 | 255 B | 2 frags, 0.49 s | 1 frag, 0.25 s | 0.75 s | ~1,900 |
| SF8 | 138 B | 3 frags, 0.95 s | 2 frags, 0.52 s | 1.50 s | ~960 |
| SF9 | 66 B | 6 frags, 2.16 s | 3 frags, 1.09 s | 3.29 s | ~440 |
| SF10 | 24 B | 26 frags, 9.56 s | 13 frags, 4.82 s | 14.7 s | ~100 |
| SF11 | 0 B usable | 1 B payload ≈ 414 ms | — | — | — |
| SF12 | 0 B usable | preamble alone 401 ms | — | — | — |

Derating, now calculable: at a hypothesised 10% fragment loss,
selective repeat costs ~11% more airtime at every SF; whole-envelope
retry would succeed first-try with probability 0.81 at SF7, 0.53 at SF9
and 0.065 at SF10, which is the quantitative reason selective repeat is
specified and SF10 is an essentials trickle, not a transport. Wider
channels change the table (500 kHz quarters symbol time and loses
sensitivity and channel count); a deployment must publish its own table
from the same formula rather than inherit this one. Legal note, stated
as a reading and not as advice: the 400 ms figure is the average
occupancy of any one frequency in the hopping rules cited in §24, with
at least 35 hop channels below 250 kHz; equipment certification decides
what a given radio may do, and §23 assigns that duty.

### 19.7 What the formats leak

Mode A relays learn envelope id, destination institution, originating
terminal pseudonym, priority, times and size, and that an
acknowledgement returned. With a district cache, a local observer can
often map a pseudonym to a shop even if it rotates daily, because the
set of shops is small and traffic patterns are distinctive. So the
honest privacy claim is: **amount, payer and payee are hidden from
relays; where and when a payment entered the mesh, and which institution
it was for, are not.** v0.3's "relays are blind" survives only in that
qualified form, and the README now says so. Mode B claims are readable by
the accepting merchant by design and linkable within a load epoch (§12);
the limited-use-key profile is better here, because each token is a
fresh key, and worse everywhere else (§20.3). Priority 0 itself leaks
that a payment was essential; no category code travels (§12), and in
Mode C everything carried is essential, which is the only real fix.
## 20. Secure element per platform — and the coverage nobody publishes

### 20.1 The distinction v0.3 missed

A hardware keystore and a purse are different machines. The public
mobile keystore APIs generate a non-extractable key and sign what the
app presents, under access rules (user authentication, validity,
sometimes a usage count). They do not hold a balance, do not know what a
centavo is, and will sign the hundredth claim as happily as the first.
Atomic decrement requires *code the scheme controls* running inside the
tamper-resistant boundary — an applet on a card, a SIM/eSIM or an
embedded secure element — and access to that boundary belongs to whoever
issued the chip. Published platform documentation (§24) is consistent:
the open platform's discrete-secure-element keystore class mandates
P-256 and does not support Curve25519; its trusted environment supports
more curves; secure-element applets are reached through an access-control
layer whose rules are stored on the element itself and set by its issuer,
so a payment scheme needs the chip issuer's cooperation or a trusted
service manager, per issuer; the closed platform's secure enclave
exposes P-256 keys to apps and no third-party code or applet path is
documented. None of that is a defect in those platforms. It is a defect
in any concept that writes "decremented atomically in the phone's secure
element" as if the API existed.

### 20.2 The map

| Platform | What can be enforced | Tier (§10) | Who must cooperate |
|---|---|---|---|
| Chip card (scheme or inclusion card) | Applet balance, counter, caps, PIN | **T2, full caps** | Card issuer and personalisation bureau; ordinary procurement |
| Existing bank chip card | Offline authorization parameters already in the chip — issuer credit, not a purse (§22) | Baseline, not Mode B | Issuers, acquirers, card schemes |
| SIM / eSIM applet | Applet balance and counter, if the operator provisions it | **T2** | Each mobile operator; eSIM profile politics included |
| Embedded secure element applet | Applet balance and counter | **T2** | Each device maker / chip issuer, or a trusted service manager |
| Open-platform phone, hardware keystore with hardware-enforced usage-count limit | Single-use keys: the key dies after one signature | **T1, token profile** | Nobody, if attestation proves hardware enforcement on that device |
| Open-platform phone, TEE or secure-element keystore without that limit | Signing only | **T0: Mode A, no purse** | — |
| Closed-platform phone | P-256 signing key in the secure enclave; no documented applet or limited-use path | **T0: Mode A, no purse** | The platform owner, if it ever offers an entitlement |
| POS terminal | Certified terminal key, storage, clock; acceptance and relay, not citizen value | Backbone | Acquirers and terminal certification |
| Software wallet, rooted or unattested device | Nothing | **No Mode B** | — |

Attestation at provisioning decides the tier, per device, and must check
the *enforcement*, not the request: on the open platform a usage-count
limit may be enforced in hardware, only for a count of one, or in
software, depending on the device (§24), and a software-enforced limit
is T0 wearing a T1 costume. Scheme rules: tier from attested evidence,
re-attestation on credential rotation, and a device that cannot prove
its tier is T0.

### 20.3 Living with tokens (T1)

A R$ 200 purse as single-use tokens needs denominations, for example
2 × R$ 50 + 2 × R$ 25 + 5 × R$ 10 = 9 tokens (study values). Consequences,
declared rather than discovered by users: at most nine offline payments
however small; a R$ 31 basket consumes a R$ 50 token and locks R$ 19
until presentment or expiry; auto-top-up (§15.4) becomes token
replenishment and must never reissue against an unreconciled epoch; and
the user interface must show tokens, not a fake balance that implies
divisibility. In exchange, each payment uses a fresh key, so claims are
not linkable by credential at the merchant. This is a workable phone
purse with cash-like friction. It is not the smooth balance v0.3
described, and for many people the card in §22 will simply be better.

### 20.4 Coverage: bounds, and the missing denominator

What is public: 167.5 million Brazilians aged 10+ had a mobile phone for
personal use in 2024 (§9); mobile web traffic in Brazil was roughly
four-fifths open-platform and one-fifth closed-platform in late 2026
(page views, not devices, §24); a 2026 peer-reviewed study of Android
key storage, citing 2023 estimates, puts some form of secure element in
about 45% of Android devices and 96% of the closed platform's phones
globally — presence of a chip, not scheme access to it, and not Brazil;
477 million active cards were reported at the end of 2025 (253.8 million
credit, 159.7 million debit, 63.6 million prepaid; cards, not people,
§24). What is **not** public, and was not found in any auditable source:
the share of the active Brazilian phone base with hardware-enforced
limited-use keys, with an accessible embedded secure element, with NFC,
or by keystore security level; the share of Brazilian chip cards whose
offline parameters are enabled rather than online-only; and terminal
updatability by model. Those numbers live with operators, issuers,
acquirers and device makers.

Therefore this document does **not** claim a Mode B coverage percentage,
and the slice "secure element per platform and real coverage" stays
open in §26: the map is done, the real coverage is a measurement only
the industry can run. The measurement is specified so it cannot be
fudged: a provisioning census in the institutions' own apps (attested
tier, platform, NFC, OS version, by region and income band, aggregate
only), an issuer census of chip offline parameters, and an acquirer
census of terminal models, all published with denominators before any
launch claim. Planning until then uses the pessimistic reading: **the
card is the universal offline instrument; the phone purse is a bonus
for the subset that can prove T1 or T2.**

## 21. Unmodelled settings and adversaries, modelled

### 21.1 Rural and low density: the mesh mostly does not exist there

12.6% of Brazilians lived in rural areas in the 2022 census (25.6
million people), and in 2024 only 65.8% of rural households had a mobile
network for internet or telephony, against 95.3% urban (§24) — so rural
is both where connectivity fails most and where a mesh has least to work
with. Percolation (§18.2) at rural densities, nodes needed per km² as a
share of inhabitants:

| Density | r = 100 m | r = 300 m | r = 1 km | r = 3 km |
|---|---|---|---|---|
| 5/km² | 2,865% | 318% | 29% | 3% |
| 20/km² | 716% | 80% | 7% | 1% |
| 100/km² (small town) | 143% | 16% | 1.4% | 0.2% |
| 5,000/km² (urban, §18) | 3% | 0.3% | — | — |

Reading: below small-town density there is no phone mesh at any
participation rate, and pretending otherwise would spend rural money on
an urban toy. The rural design is therefore different in kind, not in
parameters: **(i)** the offline card and purse card first (§22), because
acceptance is local and needs no neighbour; **(ii)** fixed long links
between known points — merchant, cooperative, health post, municipal
building, tower site — where 1–3 km hops with height and directional
antennas are engineering, not percolation, and where SF9/SF10 trickle
(§19.6) matches rural essential volume (a 2,000-person settlement's
central essential peak is ~51/hour, inside one SF10 area); **(iii)**
scheduled carriage, because rural life already has it — the bus, the
milk route, the agent who goes to town — with envelopes and stored claims
moving on timetables the scheme maps in peacetime (§18.3); **(iv)**
longer acceptance windows and presentment deadlines by policy bundle for
declared isolation-prone areas, priced in the guarantee fund instead of
denied; **(v)** power as the first dependency: a gateway or terminal
without days of backup power is decoration (§17, §23). Satellite backhaul
at a municipal point, where a country chooses to pay for it, beats any
amount of mesh cleverness at 5 people per km², and §22 says so in the
comparison.

### 21.2 Accessibility and people who cannot use a smartphone flow

14.4 million Brazilians aged 2+ had a disability in the 2022 census
(7.3%; 27.5% among those 70+), illiteracy was 7.0% at 15+ and 20.3% at
65+, and 19.1 million people aged 10+ had no mobile phone in 2025, most
commonly because they did not know how to use one (§24). A contingency
instrument that requires reading a phone screen under stress excludes
exactly the people a crisis hits hardest. Requirements, not aspirations:
the card-plus-PIN path is complete on its own, with no phone, no app and
no literacy in menus; terminals with tactile keys and a marked 5, audio
confirmation of amount and outcome through a headphone or speaker at the
user's choice, high contrast and large type, following Brazil's inclusion
law (Law 13,146/2015) and the bank-terminal accessibility standard
ABNT NBR 15250 (§24); amount spoken **before** PIN entry, because a PIN
entered against an unseen amount is the classic fraud against blind
customers; no time-limited code as the only path; plain-language
conditional-acceptance wording tested with users, including older and
low-literacy users, in exercises (§15.5); a human agent path for loading,
unloading and disputes; and readiness metrics (§15.6) split so exclusion
cannot hide in an average. Biometrics may be offered, never required:
fingers, faces and sensors fail in rain, age, manual work and disaster.

### 21.3 The fake merchant

Three different animals. **(a) Substituted code / impostor till:** solved
in the format — the invoice is terminal-signed and the payer's device or
card terminal shows the certified merchant name and amount (§19.3); a
sticker cannot sign. Residual: a payer who does not look, which is why
the amount is also spoken (§21.2). **(b) Real terminal, fake business:**
a merchant enrolled to harvest offline claims for goods that do not
exist. Offline, no one can distinguish a sale from a story; the defences
are enrolment quality, category/turnover limits (§10) set from peacetime
turnover rather than declarations, per-payer-per-merchant limits,
aggregate fund limits per event/region/cluster, delayed and partial
release for merchants whose offline volume is wildly above their
peacetime baseline, and personal liability of the enrolled merchant and
its acquirer (§23.3). Sizing the temptation: a fake essential merchant
capped at, say, R$ 20,000 of offline acceptance per episode (H) needs 400
maximum claims or 100 colluding purses at R$ 200 to reach it — possible
for organised fraud, expensive in identities, and visible at clearing as
a cluster. **(c) Stolen terminal:** terminal keys in certified hardware,
PIN or operator authentication to open offline acceptance, revocation in
the next snapshot, and caps that assume the snapshot is stale. Declared
residual: offline acceptance always pays some fraud; the design goal is
that it is bounded, attributable and priced, never zero.

### 21.4 Organised fraud at scale

The unit of fraud is the identity, not the envelope. Caps per credential
are only as strong as provisioning: if one person can obtain many
credentials across institutions, blast radius multiplies (§15.4 named
the tension and chose per-credential hardware caps plus person-level
limits at provisioning, residual declared). Attack arithmetic, with
hypotheses labelled: 10,000 fraudulently obtained purses at R$ 200 is
R$ 2 million of loaded value — but loaded value is the fraudster's own
money unless the load itself was fraudulent, which is the deep advantage
of pre-funding over issuer credit (§22): stealing a purse requires
stealing the load, the device or the identity *with* balance. The
profitable attacks are therefore (i) fraudulent loads from compromised
accounts, bounded by account limits, cooling periods and attested-device
rules (§15.4); (ii) clone forks, bounded by caps and detected at clearing
(§11); (iii) colluding merchant clusters (§21.3); (iv) crisis-timed
social engineering, answered by the rule that the scheme never asks by
message, link or call (§15.7); and (v) insider or issuer-side
provisioning fraud, which no envelope format fixes and which belongs to
supervision, audit and risk-adjusted fund contributions (§15.3).
Systemic secure-element compromise remains not fund-coverable: cap decay,
Mode B suspension by signed policy, and the card baseline (§11, §22).
A scheme that cannot suspend its own purse in a day should not issue one.

### 21.5 The fake egress point

A node that advertises connectivity it does not have — to harvest
envelopes, to black-hole a district, or to learn metadata. Defences:
egress is a *role with a certificate*, not a claim (§23); envelopes are
encrypted to the institution, so harvesting yields metadata and delay,
not money; nodes keep copies until acknowledgement or expiry and send by
more than one path where quota allows, because idempotency makes
duplicate delivery safe (§3.7) — the cheapest anti-black-hole measure in
the design; egress reputation is measured in peacetime exercises and in
acknowledgement rates, and a gateway whose acknowledgements stop is
routed around automatically; acknowledgements are institution-signed, so
a fake egress cannot forge success, only silence; and silence already has
a defined meaning — state unknown, goods release is priced merchant risk
(§3.7). Residual: a fake egress in a clean-circle outage (§18.3) can
still waste the checkout deadline and collect metadata about a district.
That is a reason for certified gateways and short decision deadlines, not
a solvable cryptographic problem.

### 21.6 Settings still not modelled, declared

Islands and riverine communities with boat timetables, mining and
offshore sites, prisons, hospitals under evacuation, cross-border
shopping, and a currency or redenomination change during an episode.
Each changes deadlines, caps or carriage, none changes the formats; they
are policy-bundle profiles a real operator would write with the people
who live there, and this concept does not fake that knowledge.
## 22. The simpler alternative, quantified — and where it wins

This is the section the concept most owed. The strongest rival is not
another mesh. It is the card already in people's wallets, configured to
approve offline within limits, as Sweden, Norway, Denmark and Estonia
have now done in production or live exercise (§13, §24). v0.3 even
mislabelled it "pre-funded cards": the Nordic pattern is **deferred
authorization on issuer credit** — the chip and terminal decide locally
under a floor limit and accumulated chip limits, the issuer learns later
and bears the risk. That difference is the whole comparison.

### 22.1 The rivals, specified on the same denominators

Same country, same denominators as §9/§15/§18: 213 million inhabitants,
~80 billion Pix transactions in 2025, person-to-business ~0.44 per
inhabitant per day, median person-to-business Pix R$ 25, 76% of
person-to-business Pix up to R$ 60 in 2025 (§24), essential fraction
f = 0.35 central (H), essential peaks 257/hour (10k), 12,833/hour (500k),
128,333/hour (5M).

- **S-Credit (the Nordic pattern, Brazilian study values).** Physical
  chip card plus PIN at essential merchants; floor limit **R$ 100 per
  transaction** (H: above the R$ 60 that already covers 76% of
  person-to-business Pix, below a weekly shop for a large household);
  accumulated offline chip limit **R$ 300** since the last online
  transaction (H: twelve median transactions, the local analogue of
  Sweden's "one week of essential purchases"); terminal storage 7 days;
  issuer bears offline credit losses within the rules; contactless not
  assumed, because the exercised systems required card plus PIN;
  inclusion prepaid card tranche as in §15.5 for people no issuer will
  assess. No mesh, no purse, no float, no new citizen behaviour beyond
  carrying the card and remembering the PIN.
- **S-Prepaid.** The Mode B purse card of §19/§20, terminals that accept
  it, deferred clearing and guarantee fund — and no mesh at all.
- **Pix Mesh full.** §15 as costed: Mode A + Mode B + Mode C, gateways,
  inclusion cards.
- **Mode A incremental.** S-Credit as the offline baseline, plus only
  mesh transport to live settlement. This is the honest price of the
  differential §13 claimed, separated from the purse.

Cash acceptance and hardened physical points (Ukraine, §13) belong under
all four and are not in the table; §15.1.5 already showed cash insurance
is not free, and no option here survives a long power failure without it.

### 22.2 Cost, same arithmetic as §15.2

Hypotheses with bases, central scenario; the ranges matter more than the
points. S-Credit build: scheme/operator R$ 40 M (rules, certification,
exercises — no new clearing module, card clearing exists), issuers
R$ 150 M (chip parameters, issuer scripts, risk and dispute handling
across stacks), acquirers/terminals R$ 60 M (the same firmware line as
§15.2), accelerated card reissue 5 million × R$ 20 = R$ 100 M (H: most
cards converge through natural reissue; the high scenario is where that
assumption dies), inclusion cards R$ 200 M (identical tranche to §15.2,
so inclusion is not used to rig the comparison), communication and
exercises R$ 60 M. Recurring R$ 130 M/yr including expected ordinary
offline losses and administration (H).

| Option | One-off | Recurring/yr | System all-in/yr | Float cost/yr | Total social/yr | Per inhabitant/yr |
|---|---|---|---|---|---|---|
| S-Credit, low | R$ 240 M | R$ 60 M | R$ 84 M | 0 | R$ 84 M | **R$ 0.39** |
| **S-Credit, central** | **R$ 610 M** | **R$ 130 M** | **R$ 191 M** | **0** | **R$ 191 M** | **R$ 0.90** |
| S-Credit, high | R$ 2,000 M | R$ 300 M | R$ 500 M | 0 | R$ 500 M | R$ 2.35 |
| S-Prepaid, central | R$ 670 M | R$ 175 M | R$ 242 M | R$ 600 M | R$ 842 M | R$ 3.95 |
| Pix Mesh full, central (§15) | R$ 780 M | R$ 195 M | R$ 273 M | R$ 600 M | R$ 873 M | R$ 4.10 |
| Mode A incremental over S-Credit | R$ 280 M | R$ 70 M | R$ 98 M | 0 | R$ 98 M | R$ 0.46 |

S-Prepaid central is §15.2 without gateways and mesh transport
(centre R$ 70 M, participants R$ 280 M, terminals R$ 60 M, inclusion
cards R$ 200 M, communication R$ 60 M; recurring R$ 175 M/yr). Mode A
incremental is transport only (centre R$ 40 M, participants R$ 150 M,
terminal relay firmware R$ 40 M, gateways R$ 30 M, communication
R$ 20 M; recurring R$ 70 M/yr) — no purse, no float, no guarantee fund
for offline value, because the card baseline already carries that risk.

The high S-Credit scenario is not decoration: if most Brazilian chip
cards are configured online-only and parameters cannot be changed by
issuer script, accelerated reissue of 50 million cards at the §15.2
hypothesis of R$ 20 delivered is R$ 1 billion on its own, and nobody
publishes the enabled share (§20.4). Sweden expected no extensive costs
because its chips already did this (§15.1.3); Brazil cannot borrow that
sentence until its issuers answer the census in §20.4. Even so, the
structural result survives every scenario: **the float is the
difference.** A pre-funded purse for 60 million people costs about
R$ 600 M/yr of citizens' money sitting still (H, §15.2); issuer credit
costs the citizen nothing in peacetime and bills the issuer for the
episodes that actually happen.

### 22.3 Service, caps and loss on the same episodes

Caps against real baskets: R$ 100 per transaction covers at least the
76% of person-to-business Pix that are up to R$ 60, and more; the purse's
R$ 50 cap covers somewhere between 50% and 76% (the public distribution
does not give the exact share, §24). Accumulated value: R$ 300 of chip
credit is twelve median transactions, against four for the R$ 100
default purse and eight at the R$ 200 cap — and the card refills itself
at the next online transaction, with no auto-top-up, no consent flow and
no empty-purse failure for a person who had no balance on the wrong day.
Duration: both are bounded by accumulated caps and 7-day-class storage,
not by communications; neither is a second week of normal life.

Exposure is where pre-funding answers back. S-Credit's gross ceiling, at
a hypothesised 80 million eligible holders × R$ 300, is **R$ 24 billion**
of issuer credit that can be spent with no live balance check — a ceiling,
not an expected loss. Episode arithmetic keeps it honest: a 500k city
for 7 days at f = 0.35 is ~539,000 essential transactions, R$ 13.5 M at
the R$ 25 median or R$ 27 M at a hypothesised R$ 50 average essential
basket; uncollectible shares of 0.5% / 2% / 5% (H) are R$ 0.07–0.13 M /
R$ 0.27–0.54 M / R$ 0.67–1.35 M for that city-week. A 5M capital for a
week is ten times that. Those are insurable, priceable losses — unless
fraud organises against the ceiling rather than the episode, which is
why accumulated chip limits, PIN, essential-merchant scope and issuer
risk ownership are not optional details. The purse's corresponding
ceiling is the R$ 6 billion float (H), which is the holders' own money;
its fraud problem is smaller and its peacetime cost is larger. That
trade, stated plainly, is the decision a society is actually making.

Capacity: S-Credit and S-Prepaid have no transport capacity problem at
all. Acceptance is local, storage is megabytes (§19.5), and the essential
peak of a capital is absorbed by its tills in parallel. Every percolation
table, gateway count and jamming budget in this document is a cost the
simple alternative does not pay. What it cannot do is settle: the
merchant holds claims, the citizen's accumulated limit only shrinks, and
nobody learns anything until connectivity returns.

### 22.4 Scenario verdicts

| Scenario | Winner | Why |
|---|---|---|
| Merchant offline, connectivity sprinkled nearby, core up | **Mode A** | Live settlement, account limits instead of offline caps, acknowledgement, limits refill. The one topology the mesh was invented for (§13, §18.3) |
| Total isolation, urban, 1–7 days | **S-Credit** | Bigger accumulated value, no preload, card plus PIN, no participation rate to pray for |
| Settlement core down | **S-Credit** | The mesh queues with integrity and settles nothing; the card was never going to settle live anyway |
| Power failure | **Cash**, then whoever has batteries | Terminals die for everyone (§17); the Iberian blackout cut in-person card spending ~41–42% with cores alive (§24) |
| Dense jamming / hybrid war, radio denied | **S-Credit / contact card** | A contact chip has no radio to jam (§16.3). Mode B acceptance also survives; Mode A liveness does not |
| Rural, chronic no signal | **Card + scheduled carriage**, fixed links where volume justifies | No phone mesh exists at rural density (§21.1) |
| Prolonged, beyond caps and storage | **Neither** | Cash, hardened points, rationing, restoration. Any other claim is sales |
| Phone-only customer, no card carried | **Mode A**, if sprinkled | Estonia's exercise found exactly these people unable to pay (§13); in total isolation they still cannot, unless T1/T2 (§20) |
| No credit assessment, no account, benefit recipient | **Prepaid / inclusion card** | Issuer credit excludes by design; pre-funding with a social-policy load does not (§15.4) |
| Organised fraud against the ceiling | **Prepaid** | Own money, bounded load; credit must defend R$ 24 billion of ceiling (H) |
| Peacetime no-signal commerce | **Card**, mostly | It already works at the till; Mode A adds live settlement where a neighbour has signal |

Score, without flinching: the simple alternative wins or ties most of
the table, including the war rows this concept was born from. The mesh
wins one topology outright and one customer segment conditionally.

### 22.5 Does the incremental mesh pay? Break-even, honestly

Mode A incremental over S-Credit is ~R$ 98 M/yr central (H). What it can
rescue is not all essential trade — the card already carries most of it —
but the slice the card cannot: transactions above floor or accumulated
limits, phone-only customers, exhausted chips, merchants who need
settlement certainty to release goods. Hypothesise that slice at 10–30%
of essential value in sprinkled-connectivity outages (H, unmeasured; the
§18.4 exercise and real incident data are how a country would learn it).
A 500k city-day of essentials is R$ 1.9–3.9 M gross (§22.3 arithmetic),
so the rescued slice is roughly R$ 0.2–1.2 M per city-day. Equalling
R$ 98 M/yr then needs on the order of **80–500 such city-days a year** —
and gross trade is not social benefit: much of it is delayed rather than
destroyed, and the benefit is the avoided loss, the medicine obtained,
the queue that did not become a crowd. **On expected retail value in a
normal year, the incremental mesh probably does not pay.** It pays, if it
pays, as insurance priced by a country that expects systematic attack on
payment communications, frequent partial outages, or a phone-only
population it refuses to abandon — and as peacetime infrastructure in
no-signal places only where the card demonstrably falls short. A country
with rare outages, high card carrying and no war on its horizon should
build S-Credit, keep cash alive, and stop.

### 22.6 Thesis, adjusted

1. **First, everywhere:** offline chip cards on issuer credit for
   essentials, cash acceptance, hardened points, exercises. This concept
   now recommends its rival as step one, and the README says so.
2. **Second, for inclusion and bounded loss:** the prepaid purse card
   (T2), social-policy load decided as social policy, phone tokens (T1)
   where devices prove them.
3. **Third, only where the topology and the threat justify it:** Mode A
   mesh transport, beginning with the §18.4 measurement exercise and a
   fixed backbone in isolation-prone districts, re-scoped or abandoned
   in urban forms where participation × range does not close.
4. **Never:** a phone purse promised on a signing key (§20), a mesh sold
   as a substitute for cards and cash, or coverage percentages nobody
   measured.

What remains distinctive is narrower and, for that reason, defensible:
no production system in §13 transports the payment order through relays that cannot read it to live settlement as the planned degraded mode of a national
instant rail. Narrower is not nothing. In hybrid war, partial
connectivity is not a corner case — it is what systematic attack
produces, district by district, day after day — but that sentence is a
threat assessment a country must make for itself, not a number this
document can supply.
## 23. Governance of the gateway layer

### 23.1 Three kinds of node, three legal shapes

**Voluntary relays** (phones, shop routers) forward opaque envelopes
under scheme rules and the owner's consent; they hold no citizen value,
make no acceptance decision and must have a statutory safe harbour for
good-faith forwarding, or no sane person or shop will relay. **Accepting
terminals** are already regulated through acquirers and terminal
certification; offline acceptance is an acquirer obligation with merchant
liability as in §21.3. **Fixed gateways and egress points** are the new
object: certified, identified, sited, powered, audited — public
furniture with a named operator, never an anonymous box that claims to
have connectivity (§21.5). A country that will not legislate the safe
harbour and the gateway duty should build §22's card and stop there.

### 23.2 Who may run a gateway, and under what duties

Eligible operators, in order of preference: civil defence and
municipalities at public points; participants and acquirers under scheme
obligation in isolation-prone districts; cooperatives, universities and
essential retailers under contract; private volunteers only as relays,
never as certified egress. Duties: certified equipment and antenna as
homologated (in Brazil, restricted-radiation equipment needs
certification, has no right to protection from interference and may not
cause it — Anatel Resolution 680/2017 and Ato 14448/2017, §24; a gateway
is therefore a guest in unlicensed spectrum and must be engineered like
one, with channel agility and no assumption of a quiet band); backup
power sized in days with tested fuel or battery rotation; trusted time;
signed software and policy bundles only; no logging of envelope contents
and minimum metadata retention (§12), with the metadata that does exist
(§19.7) treated as personal data under the applicable privacy law;
physical security proportionate to a device whose theft yields metadata
and denial, not money; published availability; and participation in
exercises. Consumer protection is mostly negative and must be explicit:
a gateway never charges a citizen, never displays an outcome, never
holds value and never becomes the address for a dispute — the
institution and the scheme are.

### 23.3 Authentication, audit, removal, liability

Each gateway holds a scheme certificate in certified hardware, short-lived
and renewed online; egress advertisements are signed and dated, and nodes
prefer gateways whose acknowledgements actually return (§21.5). Audit is
continuous and boring: signed counters of envelopes received, forwarded,
expired and dropped by reason, clock quality, snapshot and cache age,
power state — presented when connectivity allows and compared against
neighbours' counters, because a black hole is visible in arithmetic
before it is visible in complaints. Removal has three speeds: automatic
routing-around on failed acknowledgements, scheme suspension by signed
policy for misbehaviour or stale state, and revocation in the next
snapshot for compromise; reinstatement requires re-attestation, not an
apology. Liability follows control: the operator answers for availability
and metadata duties it contracted for, with service credits and removal
rather than open-ended payment liability it cannot price; the scheme and
participants answer for settlement, caps and the guarantee fund (§15.3);
nobody may contract out of the state-unknown rule (§3.7) by calling a
queued envelope paid.

### 23.4 Keys, bundles and the peacetime bill

The policy bundle (§12, §19.3) carries participant keys, caps, decay
tables and activation triggers, so its signing is a ceremony with
multiple custodians, offline root material, published hashes and a
rollover rehearsed before it is needed; a bundle that cannot be verified
offline by a cheap terminal is a press release. Gateway operation in
peacetime is paid as §15.3.4 decided — the state, through civil defence
and municipal budgets, with participant obligation where the scheme
imposes it — at the §15.2 scale of thousands of gateways, not a national
network build. The honest peacetime problem is not money, it is attention:
batteries, antennas, certificates and siting permissions decay quietly,
so readiness (§15.6) publishes gateway availability by district and an
exercise that finds a dead gateway is a success, not an embarrassment to
be edited out.

## 24. Auditable sources for §9–§14 and §19–§23

Every number in those sections is one of three things: sourced below,
arithmetic shown in place from sourced inputs, or a declared hypothesis
(H). Claims that could not be traced were withdrawn or demoted, and are
listed at the end so the correction is auditable too. Accessed
2026-12-17 unless dated.

**Brazil, payments and population**

- Pix 2025: 79.8 billion transactions, R$ 35.36 trillion, 43%
  person-to-business, medians R$ 50 person-to-person and R$ 25
  person-to-business, 926 participants, 76% of person-to-business up to
  R$ 60 — BCB Pix management report and payment statistics as reported:
  https://www.fintechbits.net/pix-instant-payments-six-years ;
  https://tranzify.tech/en/payment-methods/pix/br/ ;
  https://thedecisionpattern.com/market/digital-payments-brazil
- Daily record 330.5 million transactions, 4 Dec 2026, BCB figures:
  https://borainvestir.b3.com.br/noticias/pix-bate-recorde-e-supera-330-milhoes-de-transacoes-em-um-dia/
- Retail payments H2 2025: Pix 54.7% of transactions; active cards
  253.8 M credit, 159.7 M debit, 63.6 M prepaid; BCB statistics:
  https://finsidersbrasil.com.br/pagamentos/pix-domina-pagamentos-no-2o-semestre-de-2025-ted-e-cartoes-tambem-avancam/
- 55.6 million POS terminals Q2 2026, BCB open data as compiled Nov 2026:
  https://filemanager-cdn.mziq.com/published/fd2370f5-c12d-4b94-ad5c-9fde3c8c1944/0d01a125-71ab-409f-a1f7-e43a1579d4ac
- IBGE PNAD Contínua 2024: 88.9% of those 10+ with a mobile phone
  (167.5 M), 89.1% internet use 10+, rural households 65.8% with mobile
  network vs 95.3% urban:
  https://educa.ibge.gov.br/jovens/materias-especiais/23125-quase-90-dos-brasileiros-acima-dos-10-anos-possuem-celular.html ;
  https://agenciadenoticias.ibge.gov.br/en/agencia-news/2184-news-agency/news/44050-internet-is-present-in-74-9-million-households-in-brazil ;
  2025 update, 19.1 M aged 10+ without a phone:
  https://teletime.com.br/02/07/2026/usuarios-internet-brasil-ultrapassa-90/
- Census 2022: rural 25.6 M (12.6%); disability 14.4 M aged 2+ (7.3%):
  https://www.ipeadata.gov.br/series/POPRU ;
  https://agenciadenoticias.ibge.gov.br/agencia-noticias/2012-agencia-de-noticias/noticias/48091-desigualdades-afetam-acesso-a-espacos-participacao-e-direitos-das-pessoas-com-deficiencia
- Inclusion law and terminal accessibility standard (Law 13,146/2015;
  ABNT NBR 15250:2005):
  https://www2.cnmp.mp.br/portal/images/Comissoes/DireitosFundamentais/Acessibilidade/NBR_15250-2005_Caixa_Auto_Atendimento.pdf
- Spectrum: Anatel Ato 14448/2017 (915–928 MHz hopping, 0.4 s average
  occupancy, 35 channels below 250 kHz) and Resolution 680/2017
  (restricted radiation, certification, no interference protection):
  https://informacoes.anatel.gov.br/legislacao/atos-de-certificacao-de-produtos/2017/1139-ato-14448 ;
  https://informacoes.anatel.gov.br/legislacao/resolucoes/2017/936-resolucao-680

**Cryptography, radios, platforms**

- HPKE, RFC 9180 (X25519 encapsulation 32 B, P-256 65 B, tags 16 B):
  https://www.rfc-editor.org/rfc/rfc9180.txt
- LoRa airtime formula, AN1200.13 / radio datasheet equations:
  https://www.avionicstoolbox.com/tools/lora-airtime ;
  https://www.meshsonar.com/how-we-ping
- Open-platform keystore: discrete secure element mandates P-256, no
  Curve25519; trusted environment curves; usage-count limits may be
  hardware, single-use only, or software enforced:
  https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/main/security/keymint/aidl/android/hardware/security/keymint/IKeyMintDevice.aidl ;
  https://learn.microsoft.com/en-us/dotnet/api/android.security.keystore.keygenparameterspec.builder.setmaxusagecount?view=net-android-35.0
- Secure-element applet access is controlled by rules on the element,
  set by its issuer; trusted service management:
  https://www.switchesim.com/blogs/switch-esim-adapter-blog/omapi-telephony-api-and-card-readers-how-esim-adapters-talk-to-your-phone ;
  http://github.com:443/BSI-Bund/TSMS
- Closed-platform secure enclave: P-256 keys only, generated inside,
  no import: https://developer.apple.com/documentation/security/protecting-keys-with-the-secure-enclave
- Secure-element presence estimates and key-storage study (2026,
  citing 2023): https://crysp.petsymposium.org/popets/2026/popets-2026-0079.pdf
- Brazil mobile OS web-traffic share, late 2026 (page views, not devices):
  https://appy.to/blog/iphone-android-huawei-share-by-country
- Offline CBDC security literature (secure hardware against
  double-spending, wallet integrity): https://arxiv.org/html/2512.10636 ;
  https://lars.hupel.info/pub/offline.pdf
- EMV offline authorization: floor limit, velocity, accumulated limits,
  offline PIN: https://www.offlineprotocol.com/learning/offline-auth/how-do-offline-payments-work

**World comparison (§13) and episodes**

- Sweden: Riksbank memo 3 Oct 2025 and 1 July 2026 press release
  (SEK 2,000 floor, one-week accumulated chip limit, 7-day storage,
  card plus PIN): https://www.riksbank.se/globalassets/media/nyheter--pressmeddelanden/pressmeddelanden/2025/251003/memo---increased-possibilities-to-make-offline-card-payments-in-sweden.pdf ;
  https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/press-releases/2026/offline-card-payments--the-options-are-now-expanding
- Norway 6 h / 7 days, Denmark DKK 20,000 accumulated and week-long
  contingency: https://www.nationalbanken.dk/media/gdlhtpyk/payments-in-the-nordics.pdf ;
  https://www.nationalbanken.dk/en/news-and-knowledge/publications-and-speeches/other-publications/2026/status-of-the-card-payment-contingency-measure-in-denmark
- Estonia live exercise, June 2026, phone-only customers unable to pay:
  https://www.eestipank.ee/en/press/eesti-pank-and-large-supermarket-chains-ran-exercise-making-card-payments-when-there-no-network-11062026
- Digital euro: offline secure chip, pilot H2 2027, ~€3,000 holding
  limit in discussion: https://www.fintechpro.com/news/eu-digital-euro-agreement-december-2026
- e-CNY wallet tiers (not offline limits), dual-offline hard wallets:
  https://www.ie.ufrj.br/images/IE/TDS/2025/TD_IE_002_2025_TIGRE_PAULA.pdf
- UPI Lite X ₹500 / ₹2,000 / ₹4,000, reconnect within 4 days:
  https://www.ujjivansfb.bank.in/banking-blogs/banking-services/upi-lite-litex-vs-regular-upi-guide
- Sand Dollar holding tiers B$500/B$8,000, preset-value offline:
  https://thedocs.worldbank.org/en/doc/5dc5a8437b29d0b76590104bdd163127-0280032025/original/John-Kiff-Retail-CBDC-Landscape-MENA-Conference.pdf
- Ukraine Power Banking, ~2,400 branches: http://constituency2016.bank.gov.ua/en/news/all/mapa-viddilen-mereji-power-banking-teper-u-diyi
- Iberian blackout 28 Apr 2025, in-person card spending −41–42%, ECB
  Economic Bulletin 6/2025:
  https://www.ecb.europa.eu/press/economic-bulletin/articles/2025/html/ecb.ebart202506_02~1a773e2ca3.en.html
- Taiwan: financial-war dual-offline debate; central bank April 2026,
  no urgent retail CBDC: https://service.tabf.org.tw/TTB/Article/ArticleEn?aID=590 ;
  https://www.legal500.com/guides/chapter/taiwan-blockchain-crypto-assets/?export-pdf

**Hypotheses, labelled in place and collected here:** essential fraction
f and peak shape (§9, §18.1); local mesh derated capacity (§9); LoRa
useful occupancy 5–10% and fragment loss 10% (§19.6); neighbourhood area,
effective ranges, clustering derating, robust mean degree 8, hop progress
(§18); caps, decay tables, deadlines and study values (§10–§12, §19,
§22.1); loss-model compromise scenarios (§11) and uncollectible shares
(§22.3); all unit costs, stack counts, float size and opportunity cost
(§15, §22.2); eligible card holders 80 M and rescued slice 10–30%
(§22.3, §22.5); fake-merchant cap example (§21.3). A hypothesis with a
stated basis is an invitation to measure; none may be quoted as a finding.

**Withdrawn or corrected in v0.4:** NFC use ~64% of smartphone owners (no
auditable series found); smartphone internet 84% applied to all
inhabitants (replaced by IBGE denominators, §9); essential fraction
"grounded" in retail shares (it is a hypothesis); 1% LoRa duty cycle and
all SF11/SF12 capacities at 125 kHz in this jurisdiction (§5); LoRa
capacities without fragmentation or acknowledgements (§18.1); holding
limits quoted as offline limits for the digital euro, e-CNY and Sand
Dollar (§13); Ghana pilot participant count (not traced to an auditable
source); "14.3 million shared terminals" (not traced); atomic purse
decrement in an ordinary phone secure element (§20); relay verification
of payer institution signatures (§19.2); unqualified "relays are blind"
(§19.7); "state-unknown rule (§3.7), reconciliation" in the threat table, which contradicted
§3.7; Sweden described as pre-funded in the v0.3 open items (§22).

## 25. Adversarial pass on v0.4

- **"You have talked yourself out of your own project."** Partly, and on
  purpose. What survives is a narrower claim with a named topology, a
  price and a measurement that could kill it (§18.4, §22.5). A concept
  repository that only ever confirms itself is worth less than one that
  publishes the comparison it loses.
- **"The card census could destroy S-Credit's central scenario."** Yes:
  online-only chips, terminals that cannot store and forward, or card
  scheme rules that will not move could push Brazil to the high scenario
  or beyond, and the prepaid card then becomes the baseline. That is an
  argument for running the §20.4 census first, not for assuming either
  answer.
- **"Terminal-signed outer headers make the terminal a censor."** A
  terminal can refuse to emit, delay, or learn metadata about its own
  customers — as it already can in normal payments. It cannot alter the
  payer instruction, forge an acknowledgement or debit anyone. The
  residual is local denial and metadata, mitigated by many terminals,
  carriage and the card.
- **"Fragment injection wastes the narrow bridge."** True and bounded
  only by candidate caps, quotas and neighbour reputation (§19.6).
  Authenticated fragments would cost bytes the SF9 frame does not have;
  a deployment under real attack may choose fewer, larger, signed
  objects at SF7 and abandon SF9 volume. Declared, not solved.
- **"Tokens are a user-experience failure."** Often, yes (§20.3). They
  are specified because they are what phone hardware can enforce, not
  because anyone should prefer them to a card.
- **"Your costs are still invented."** The unit costs are hypotheses and
  the ranges span a factor of five (§15.7, §22.2). The conclusions used
  are structural — float dominates, acceptance is parallel, transport is
  the scarce thing — and each is stated with the scenario that would
  break it.
- **"Hybrid war makes the normal-year break-even irrelevant."** It makes
  it a political insurance decision, which §22.5 says. It does not repeal
  jamming physics, rural density or the fact that the contact card works
  when radio does not. War argues for layers, in the order §22.6 gives.

## 26. Known open items in v0.4

Closed at concept level in v0.4: field-by-field protocol with
fragmentation and merchant verification (§19); rural, accessibility,
fake merchant, organised fraud and fake egress (§21); the simpler
alternative quantified on the same denominators, with the thesis adjusted
(§22); gateway governance (§23); auditable sources and withdrawn claims
(§24); editorial consistency of the early sections with the corrected
sizes, radio arithmetic and denominators (§2, §5, §9, §10, §13, §18).

Still open, declared:

1. **Real platform and fleet coverage (§20.4).** The map is done; the
   Brazilian denominators — hardware-enforced limited-use keys, accessible
   secure elements, NFC, chip offline parameters, terminal updatability —
   are not public. Until the specified census runs, no coverage
   percentage in this document may be claimed, and this slice is not
   closed.
2. **Measurement.** Radio range distributions, background-relay survival,
   egress sprinkle in real incidents, rescued slice (§22.5): the §18.4
   exercise and incident data, not more arithmetic.
3. **Operator-held numbers.** Integration costs, stack counts, support
   costs, card reissue reality (§15.7, §22.2).
4. **Legal form.** Levy, segregated float, loss allocation, relay safe
   harbour, gateway duties and consumer wording are specified as
   requirements (§15, §23); enacting them is a legislature's and a
   regulator's work.
5. **Independent review.** Cryptographic review of §19, accessibility
   testing with users (§21.2), and a red team that is not the author.
6. **The decision itself.** Whether the insurance premium is worth
   paying, and for which layers (§22.6), is democratic and national.
   This document makes the premium and the limits visible; it does not
   cast the vote.
