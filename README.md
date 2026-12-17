# Pix Mesh — a hybrid mesh contingency network for payments

*Português: [README.pt-BR.md](README.pt-BR.md)*

**What happens to a country that pays by phone when the network goes
down?** This project studies a planned degraded mode for instant
payments: signed payment envelopes carried hop by hop through a mesh of
POS terminals, volunteer smartphones and LoRa gateways until they reach
connectivity — and, in total isolation, pre-funded offline microvalues
with bounded risk and deferred settlement.

> **Honest status:** this is an open concept study — a postulated design,
> not an implementation. No code, no real money, no hardware, no
> affiliation with or endorsement by the Banco Central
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
institutions connected to the Pix ecosystem were reported in 2025–2026.
Meanwhile the offline substitute is not in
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
(ABIN) in December 2026; this repository is the public statement of the concept.

## The three modes

- **Mode A — mesh transport.** Zero counterparty risk only if goods
  are released on settlement confirmation; release on acceptance is
  priced merchant risk, labelled at the terminal (SPEC §11). The payment
  order, signed by the payer device and encrypted end to end, hops
  POS→POS, POS→smartphone, smartphone→smartphone, or via LoRa to a
  gateway with connectivity, then settles normally. Relays cannot read amount, payer or payee, alter, or approve; they do see where and when a payment entered the mesh (SPEC §19.7). If the envelope never reaches
  settlement in time, nothing is debited — but no acknowledgement
  locally means state **unknown, not unsettled** (SPEC §3.7):
  settlement may have happened and the ACK been lost, and
  reconciliation by envelope id, with at-most-once settlement,
  resolves it.
- **Mode B — pre-funded offline microvalue (total isolation).** Payment
  is accepted only against value loaded while online and spent under
  hardware enforcement — a card/SIM applet that decrements atomically, or
  single-use hardware keys where a phone proves them (SPEC §20; an
  ordinary phone keystore signs, it does not run a purse). Never a
  promise against an account balance. Study values (SPEC §10, §15.4):
  R$ 50/transaction, purse capped at R$ 200 with a R$ 100 default
  auto-top-up target, cumulative offline allowance reset only online,
  category-based merchant limits, deferred settlement, hash-chained
  audit log.
- **Mode C — essentials priority.** In prolonged disaster or attack,
  only essential categories and short coordination messages move, with
  smaller caps and strict priority.

Full design, envelope format, relay rules, LoRa capacity math and
threat model: [SPEC.md](SPEC.md).

## Honest limits

- **The simple card wins most scenarios** (SPEC §22): offline chip cards
  on issuer credit, cash and hardened points should be built first. The
  mesh is the incremental layer for sprinkled connectivity, priced as
  insurance, and in a normal year it probably does not pay for itself in
  rescued retail value.
- **LoRa is a narrow bridge**, not a city network: 276-byte envelope
  (288-byte budget), SF11/SF12 unusable at 125 kHz under Brazil's 400 ms
  dwell, ~1,900 round trips/hour per SF7 gateway area at the low end —
  never a capital (SPEC §5, §18.1, §19.6).
- **If the settlement core is down, the mesh cannot settle.** It queues
  with integrity while Mode B carries microvalues.
- **Concept only:** no radio propagation, commercial terminal, or
  mobile-OS behaviour is measured here. Cross-merchant double-spend by
  a cloned device would be bounded by caps and detected at settlement,
  not eliminated offline.
- **Regulation is the hard part:** risk allocation, consumer
  communication, terminal certification and spectrum rules are policy
  decisions for the regulator, not for this concept.

## Adaptable to any country

Nothing in this concept is Brazil-specific except the numbers. Any
country whose payments depend on a single instant system and on
connectivity can adapt the design to its own reality: its own
settlement core, currency, caps, radio bands and spectrum rules,
terminal fleet, languages and regulator. The three modes — mesh
transport to normal settlement, pre-funded offline microvalue, and
essentials priority — are a pattern, not a product. Take the concept,
rename it, resize the limits to your median transaction, and fit it to
your institutions. That adaptation is welcome and needs no permission.

This is not a hypothetical pattern. Dependence on one instant rail is
already the norm elsewhere: India's UPI processed about 241.6 billion
payments in FY2025-26, Thailand's PromptPay and the United Kingdom's
Faster Payments carry national retail volume, and instant credit
transfers reached about 25% of euro-area retail credit transfers in
late 2025. Offline fallbacks are likewise being built country by
country, each fitted to local reality: Sweden enabled offline chip-card
payment for essential goods during disruptions of up to seven days from
July 2026 and legislated cash acceptance at staffed grocery and
pharmacy tills; the Bahamas' Sand Dollar allows a pre-set value to be
spent while island connectivity is down, reconciling later; Ghana
piloted offline stored-value payments on cards and terminals; and the
planned digital euro includes an offline, cash-like modality. The
common lesson is that resilience is designed locally, around each
country's rail, currency, geography and institutions — which is exactly
the adaptation this concept invites.

The core issue is **resilience in hybrid war**. The need is sharpest
where war is imminent or already under way and the communications
under payments can be attacked systematically, not just fail —
cyberattack, sabotage, cable cuts, navigation interference and
strikes on power, below or alongside open war, aimed at making daily
life stop working. Ukraine is the proof: denial-of-service attacks on banks
preceded and accompanied the 2022 invasion, missile campaigns then hit
the electricity system the payment network runs on, and continuity had
to be engineered under fire — backup cloud systems, a 24/7 electronic
payment system, and a nationwide network of bank branches retrofitted
with alternative power, satellite links, secure cash and offline
transaction capacity so people could keep paying through blackouts.
Taiwan's financial-resilience debate makes the same point before the
fact: a dual-offline digital currency is discussed precisely so
payments survive cyberattack and financial war. In northern Europe,
repeated damage to undersea power and telecommunications cables in the
Baltic since 2023-2024, satellite-navigation interference and sabotage
cases have pushed Finland, Sweden and their neighbours to treat
payment continuity as civil preparedness, not a banking convenience.
For such countries the adaptation is not optional polish: mesh
transport that needs no single link, pre-funded offline value with
bounded loss, and essentials priority are a degraded mode planned in
peacetime, because in wartime there is no time to invent it.

Sources for this section: Government of India / NPCI figures for UPI
FY2025-26; Pay.UK Faster Payments statistics 2025; European Central
Bank instant-payments reporting, H2 2025; Sveriges Riksbank payments
and offline-card contingency material, 2025-2026; Central Bank of The
Bahamas Sand Dollar material; Bank of Ghana eCedi pilot reporting;
European Central Bank digital-euro preparation material; National Bank
of Ukraine wartime continuity and Power Banking reporting, 2022-2025;
Taiwan financial-resilience and dual-offline CBDC debate, 2022-2026;
Finnish and Baltic hybrid-threat and undersea-cable reporting,
2023-2026.

## Where v0.4 stands, honestly (SPEC v0.4, Dec 2026)

v0.3 sized the problem, priced it (~R$ 1.28 per inhabitant/year for the
system, **~R$ 4.10 all-in once the pre-funded float is counted**, central
hypothesis), named who pays, and did the jamming, energy and percolation
arithmetic — including refuting its own earlier comfort that 1% of POS
terminals would be enough. v0.4 closes the items v0.3 declared open, and
corrects itself again, harder:

- **The simpler alternative, quantified (§22) — and it wins most of the
  table.** Offline chip cards on issuer credit (the Swedish/Nordic
  pattern: card plus PIN, floor and accumulated limits, 7-day terminal
  storage), costed on the same denominators, are ~R$ 0.90 per
  inhabitant/year central against ~R$ 4.10 for the full mesh with float,
  carry more accumulated value with no preload, need no participation
  rate, and win total isolation, core failure, jamming and rural rows.
  Cash wins power failure. The mesh wins one topology outright —
  merchant offline, connectivity sprinkled nearby, core up — plus
  phone-only customers conditionally. The incremental mesh (~R$ 98 M/yr
  central) probably does not pay in a normal year on rescued retail value
  alone; it is insurance a country buys if it expects systematic attack.
  **Recommended order: cards, cash and hardened points first; prepaid
  inclusion card second; mesh third, only where measurement closes it.**
- **Field-by-field protocol (§19):** 276-byte Mode A envelope, 149-byte
  acknowledgement, 139/241-byte Mode B claims, certificates, invoice,
  fragmentation with selective repeat, merchant verification step by
  step. Corrections found by writing it: relays cannot verify a payer's
  institution signature offline, so the accepting terminal signs the
  outside; relays do see where and when a payment entered the mesh, so
  "blind" is qualified; SF11/SF12 at 125 kHz are not usable under
  Brazil's 400 ms dwell, and LoRa capacities now include fragmentation
  and acknowledgements.
- **Secure elements per platform (§20):** an ordinary phone keystore
  holds a signing key, it does not run a purse. Full Mode B needs a
  card/SIM/embedded applet; phones get single-use-key tokens where
  hardware proves them, or no purse at all. Real Brazilian coverage is
  **not public** and no percentage is claimed — the census that would
  measure it is specified, and that slice stays open.
- **Rural, accessibility, fake merchant, organised fraud, fake egress
  (§21):** below small-town density there is no phone mesh at any
  participation rate; the card-plus-PIN path must be complete without a
  phone; fraud is bounded and attributable, never zero.
- **Gateway governance (§23) and auditable sources (§24),** including a
  list of claims withdrawn in v0.4 — an untraced NFC percentage, holding
  limits quoted as offline limits, a 1% duty cycle imported from another
  region, and more.

Nothing here has been measured in the field, the platform census has not
run, and this repository does not claim otherwise (§26). Full design:
[SPEC.md](SPEC.md).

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
