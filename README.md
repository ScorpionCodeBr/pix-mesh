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
  gateway with connectivity, then settles normally. Relays are blind:
  they cannot read, alter, or approve. If the envelope never reaches
  settlement in time, nothing is debited — but no acknowledgement
  locally means state **unknown, not unsettled** (SPEC §3.7):
  settlement may have happened and the ACK been lost, and
  reconciliation by envelope id, with at-most-once settlement,
  resolves it.
- **Mode B — pre-funded offline microvalue (total isolation).** Payment
  is accepted only against value loaded while online into a secure
  element and decremented atomically — digital cash, never a promise
  against an account balance. Study values (SPEC §10, §15.4):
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

- **LoRa is a narrow bridge**, not a city network: the honest envelope
  budget is 288 bytes (SPEC §10), long-range airtime is seconds per
  envelope, and even aggregated gateway areas drain a prioritized
  subset — never a capital, at any essential fraction (SPEC §18.1).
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

## Where v0.3 stands, honestly (SPEC v0.3, Dec 2026)

The specification carries quantitative sizing (essential peak
~260/hour for a 10k neighbourhood, ~129,000/hour for a 5M capital),
specified cryptography with a real byte budget (288 bytes universal;
256 does not close for every hardware profile), secure-element tiers,
a deferred-settlement protocol with invariants and a guarantee-fund
loss model, governance/activation decisions, and a comparison against
the world state of the art (Swedish offline cards, digital euro
offline, e-CNY dual-offline, UPI Lite X, Sand Dollar, Ukraine Power
Banking). The differential — transporting the payment order through
blind relays to live settlement — is architecturally real and
operationally unproven; it pays only when the merchant is offline,
some node nearby is online, and the core is up.

v0.3 answers the two objections v0.2 left unanswered to the standard
a concept can reach, with declared residuals (SPEC §19, known open
items), and corrects itself. **Who pays, named** (SPEC §15): the operator from seigniorage,
participants through a volume-proportional resilience levy, a
pre-funded risk-adjusted guarantee fund, the state for gateways and
inclusion cards, no citizen fee and no merchant surcharge — rejected
alternatives on the record. Central hypothesis: ~R$ 1.28 per
inhabitant/year for the system, **~R$ 4.10 all-in once the float is
counted**, because pre-funded purses are citizens' money sitting still
and that dominates; hence a R$ 100 default auto-top-up target under a
R$ 200 cap, consented, never credit, idle value returned. These are
labelled hypotheses with public anchors, not a budget. **Jamming**
(§16): link budgets, geometry, optical/NFC last metre, band diversity
and physical carriage — and no radio answer under dense military
jamming, declared; offline acceptance survives, mesh liveness does
not. **Energy and mobile OS** (§17): listening is the cost, ~2–8% of
battery per crisis day if filtered and duty-cycled, and background
policy, not energy, is the binding constraint. **Sensitivity** (§18):
the essential fraction is not decisive; participation × range is. An
earlier comfort — "1% of POS terminals is enough" — is refuted by
percolation (mean degree ~0.4 vs ~4.5 needed): break-even is roughly
3–7% of phones effectively relaying at ~100 m, or ~10–20% of
terminals, before clustering derating. A pre-registered neighbourhood
exercise that would replace these hypotheses with measurements is
specified. Nothing here has been measured in the field, and this
repository does not claim otherwise. Full design: [SPEC.md](SPEC.md)
§9–18.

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
