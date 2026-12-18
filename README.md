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
> affiliation with or endorsement by the Banco Central do Brasil (BCB)
> or any public agency. "Pix" is the instant-payment system created and
> operated by the BCB; the name is used here only descriptively, to
> identify the system whose continuity is studied. No official logos
> are used. Nothing here declares a state of the art.

## Why

Pix became essential infrastructure in Brazil. In **October 2026** it had
**154 million individual users (~89% of the adult population)**, 14
million active companies and over 1 billion registered keys (BCB note of
16 Nov 2026, via secondary reproduction:
https://www.ipe.jor.br/noticia/18613/economia/pix-celebra-6-anos-como-motor-de-inclusao-e-eficiencia-financeira-em-todo-o-brasil.html).
In 2025 there were almost 80 billion transactions moving over R$ 35
trillion, and the median person-to-business Pix was **R$ 25** (mean about
R$ 115; 76% up to R$ 60) — BCB Pix management report:
https://www.bcb.gov.br/content/estabilidadefinanceira/pix/relatorio_de_gestao_pix/relatorio_gestao_pix_2026.pdf .
In the second half of 2025 Pix was **54.7% of the retail payment
transactions tracked by the BCB** (cash is not in that denominator;
secondary: https://www.celcoin.com.br/news/pix-segue-como-principal-instrumento-de-pagamento/),
while a commercial modeled estimate puts cash at about **12% of
point-of-sale value in 2025, the lowest among the Latin American markets
covered** (https://www.bnamericas.com/en/features/latin-americas-digital-payments-ecosystem-us335bn-in-opportunity-by-2030).

That success concentrates risk, and the offline substitute is not in
production: the BCB's announced offline proximity Pix (November 2026)
has no public date, rule or limits; reporting describes a payer-offline
direction, not a published design. The Drex blockchain-based platform
was discontinued in November 2025 and the work redirected to
institutional/credit-guarantee infrastructure (secondary reporting:
https://destaquedigital.com/pix-e-drex/). Earlier drafts cited partial
unavailability and attack episodes without dated URLs; v0.7 does not
repeat claims it cannot source.

A technical note developing this proposal was sent to the BCB and to
Brazil's intelligence agency (ABIN) in December 2026, as a statement by
the author. No reply is implied, awaited, or needed for this concept
(SPEC §26). This repository is the public statement of the concept.

## The three modes

- **Mode A — mesh transport.** Zero counterparty risk only if goods are
  released on settlement confirmation; release on acceptance is priced
  merchant risk, labeled at the terminal (SPEC §11). The payer signs the
  instruction, the accepting terminal verifies it in clear at the till,
  seals it to the payer's institution and signs the outside — a
  **334-byte envelope**. It hops POS→POS, POS→smartphone,
  smartphone→smartphone, or via LoRa to a gateway with connectivity,
  routed by a signed gradient and a copy budget, never by flooding
  (§19.11), then settles normally. Relays cannot read amount, payer or
  payee, alter, or approve; they do see a stable terminal id and where
  and when a payment entered the mesh (§19.7). No acknowledgment locally
  means state **unknown, not unsettled** (§3.7); settlement idempotency
  is by credential and counter, so unknown can never become debited twice.
- **Mode B — pre-funded offline microvalue (total isolation).** Payment
  is accepted only against value loaded while online and spent under
  hardware enforcement — a card/SIM applet that decrements atomically
  (139-byte claim), or single-use hardware keys where a phone proves
  them (241 bytes; SPEC §20 — an ordinary phone keystore signs, it does
  not run a purse). Never a promise against an account balance. Study
  values (§10, §15.4): R$ 50/transaction, purse capped at R$ 200 with a
  R$ 100 default auto-top-up target, cumulative offline allowance reset
  only online, deferred settlement with a written loss order (§11),
  hash-chained audit log.
- **Mode C — essentials, specified (§27).** In prolonged disaster or
  attack, transport and guarantee are rationed for certified essential
  outlets — one eligibility bit, no category code, no record of what was
  bought — plus short coded coordination messages and signed directives.
  Not smaller transaction caps: bytes do not depend on value, and halving
  a basket does not halve a cloned purse.

Full design: [SPEC.md](SPEC.md).

## Honest limits

- **The simple cards win most scenarios** (SPEC §22), and there are two
  of them. Denmark's deferred authorization — terminal stores, issuer
  decides later, all already-issued cards and card-based mobile wallets
  work, no accumulated chip cap — should be switched on first where
  terminals allow it, with cash and hardened points; local chip limits
  (Sweden, Estonia) converge through natural reissue. The mesh is the
  incremental layer for sprinkled connectivity, priced as insurance, and
  in a normal year it probably does not pay for itself in rescued retail
  value.
- **LoRa is a narrow bridge**, not a city network: 334-byte envelope and
  145-byte acknowledgment, SF11/SF12 unusable at 125 kHz under Brazil's
  400 ms dwell, SF10 not Mode A transport at all. Net capacity per
  8-channel area at 5% useful occupancy (hypothesis, unmeasured):
  **~1,268 round trips/hour at SF7, ~266 at SF9** — one SF9 area does not
  close a neighborhood with margin, a 500k city needs 11 SF7 areas, and
  a capital does not close. Eight channels are defensible only as a
  hybrid system, not pure frequency hopping; certification decides the
  power spectral density (§5, §19.6).
- **Latency is by topology, not by hope.** A powered fixed backbone
  answers inside a checkout; background phones at 10–15 hops often do
  not. The fixed backbone is therefore a requirement where Mode A is
  claimed, and §15 prices it **with its denominator**: bought points cover
  named districts, firmware-enabled nodes are unclaimed until counted.
- **If the settlement core is down, the mesh cannot settle.** It queues
  with integrity while Mode B carries microvalues. A purse is empty in
  week three of a long episode; beyond caps and storage the answer is
  cash, hardened points, rationing and restoration.
- **Concept only:** no radio propagation, occupancy, commercial terminal
  or mobile-OS behavior is measured here. Cross-merchant double-spend by
  a cloned device is bounded and detected, not eliminated offline. The
  systemic residual has no owner until legislation assigns it (§11.1).
- **Regulation is the hard part:** risk allocation, consumer
  communication, terminal certification and spectrum rules are policy
  decisions, not for this concept. None of that is a gate on the concept
  itself (§26).

## Adaptable to any country

Nothing in this concept is Brazil-specific except the numbers. Any
country whose payments depend on a single instant system and on
connectivity can adapt the design to its own reality: its own settlement
core, currency, caps, radio bands and spectrum rules, terminal fleet,
languages and regulator. The three modes are a pattern, not a product.
Take the concept, rename it, resize the limits to your median
transaction, and fit it to your institutions. That adaptation is welcome
and needs no permission.

Dependence on one instant rail is already the norm elsewhere: India's
UPI processed about 241.6 billion payments in FY2025-26 (fiscal year
April–March; Ministry of Finance figures via secondary:
https://journalisttoday.com/stories/upi-fy2026-scale), Thailand's
PromptPay and the United Kingdom's Faster Payments carry national retail
volume (unquantified here), and instant payments were 25% by number and
8% by value of credit transfers processed by euro-area retail payment
systems in H2 2025 (ECB, primary:
http://www.ecb.europa.eu/press/stats/paysec/html/ecb.pis2025h2~23986fb4a6.en.html).
Offline fallbacks are being built country by country: Sweden enabled
local offline chip-card payment for essential goods, physical card plus
PIN, during disruptions of up to seven days from 1 July 2026 (Riksbank,
primary: https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/press-releases/2026/offline-card-payments--the-options-are-now-expanding)
and legislated cash acceptance at staffed grocery and pharmacy tills,
with caps and exceptions (detail secondary); **Denmark chose deferred
authorization for its contingency, so already-issued cards and mobile
wallets work, with merchant risk and no accumulated chip cap** (SPEC
§13); the Bahamas' Sand Dollar documents a pre-set offline value, without
evidenced field use in sources found; Ghana piloted offline cards, with
no launch found; the digital euro plans a pilot in the second half of
2027 and is not yet law (ECB, 2 Dec 2026:
http://www.ecb.europa.eu/pub/pdf/other/ecb.mepletter261209_Lalucq~43152009db.en.pdf).
India's offline framework allows UPI Lite ₹1,000 per transaction and
₹5,000 in total (Reserve Bank of India, primary:
https://m.rbi.org.in/scripts/RTGS_Notification.aspx?Id=12215).

The core issue is **resilience in hybrid war**. The need is sharpest
where war is imminent or already under way and the communications under
payments can be attacked systematically — cyberattack, sabotage, cable
cuts, navigation interference and strikes on power, aimed at making
daily life stop working. Ukraine engineered continuity under fire:
backup communications and a nationwide network of bank branches with
alternative power and enhanced cash so people could keep paying through
blackouts (backup links and cash are the documented machine; earlier
drafts' "offline transaction capacity" was not established and is
withdrawn). In Taiwan, dual-offline money against financial war is a debate,
not a program: its central bank in April 2026 saw no urgent need for a
retail CBDC and found offline payment tested but not yet mature (SPEC
§14, §24). In northern Europe, cable damage pushed payment continuity
into civil preparedness — Nordic countries and Estonia planned an offline
card system after cable damage, and Eesti Pank requires alternatives if
cables are damaged (SPEC §24). For such
countries a degraded mode must be planned in peacetime, because in
wartime there is no time to invent it.

Sources: BCB Pix management report and 16 Nov 2026 note (October 2026
user cut, secondary reproduction); BCB retail payment statistics H2 2025
(tracked retail transactions, cash excluded); a commercial global
payments report 2026 (modeled cash share, covered markets only); ECB
payments statistics H2 2025; India Ministry of Finance FY2025-26 UPI
figures; Reserve Bank of India offline framework; Riksbank, Danmarks
Nationalbank, Norges Bank and Eesti Pank contingency material 2025–2026.
Full table, dates and "not published" cells: SPEC §13/§24.

## Where v0.7 stands, honestly (SPEC v0.7, 2026-12-17)

v0.5 corrected v0.4 harder than v0.4 corrected v0.3, and capacities fell
by roughly a third. Then an independent adversarial verification of v0.5
reproduced its arithmetic and broke its text — a retry strangled by its
own deduplication, object types that did not exist, `flags` defined three
times, and a fixed backbone priced without a coverage denominator. v0.6
corrected those in place; then the same independent method was run on
v0.6, reproduced its arithmetic, and broke three more things — the
directive queue claimable by signed coordination or a beacon, a profile
bit that meant the signer in one section and the subject in another, and
a Mode C transition cause promised with no field to hold it — with an
unauthenticated duplicate path and a retry that could deterministically
return to the same sinkhole behind them. v0.7 is that closed list applied
and nothing else: no byte total, capacity, cap or price changed (SPEC §25
lists the breaks). It does not certify itself: that verification method
has not yet been run on v0.7 by anyone independent of its editing.

- **Both card rivals, priced (§13, §22).** Local chip authorization is
  about R$ 0.90 per inhabitant/year (hypothesis, central); deferred
  authorization about **R$ 0.81 (hypothesis, central)**, cheaper to build
  and with a far worse ceiling because nothing tallies accumulated
  spending; Pix Mesh about R$ 1.39 per inhabitant/year for national
  components plus a **named-district** fixed backbone (20,000 purchased
  gap-filling points, ~714–1,250 km² bought at the SPEC's density — not
  national coverage), and **R$ 4.21 all-in once the pre-funded float is
  counted (hypothesis, central)**. Purchased backbone coverage of
  10,000 km² instead would be about R$ 2.30, or R$ 5.12 with the float
  (hypothesis, a floor; SPEC §15.2 prices the square kilometer). The
  incremental mesh in named districts (~R$ 121 M/yr, hypothesis central)
  needs on the order of 100–630 rescued city-days a year, in the districts
  that were bought, to equal its cost on retail value alone; it is
  insurance. **Recommended order: first, deferred
  authorization where terminals allow it plus cash and hardened points,
  with local chip limits converging through natural reissue; second,
  prepaid inclusion; third, the mesh only where measurement closes it.**
- **Protocol corrected field by field (§19):** 334-byte envelope (the
  terminal verifies the payer-signed instruction in clear, then seals),
  145-byte routable acknowledgment, stable terminal id with declared
  leakage, manifest fragmentation, institution verification with a
  counter window, counters that never reset, terminal-attested time for
  a card with no clock, linkability corrected, and routing by signed
  gradient, reverse state and an unsigned copy budget whose honest bounds
  are named — no flooding. v0.6 adds one type space for every object, one
  `flags` definition, a retry deduplication must not strangle, the
  126-byte audit record, and the spectrum act as amended in 2025. v0.7
  derives the queue from object type first, encodes the Mode C transition
  cause in the audit record's existing bytes, and answers a duplicate only
  after recomputing its id and opening its seal.
- **Settlement, Mode C and the objects around them (§11, §27–§29):** fork
  accounting that never claws back a good-faith merchant, delayed release
  only for defined risk patterns, a loss order ending in a systemic
  residual assigned to legislation, sunset that does not kill an
  isolated area, policy bundle and revocation snapshot field by field,
  stolen devices, coercion, attestation and the egress door.
- **The differential, with its method (§13.1).** Searching English and
  Portuguese central-bank, operator, academic and open-project sources
  on 2026-12-17, with stated query families and inclusion rules, we did
  not find a production or regulator-piloted system relaying opaque
  retail payment orders through third-party terminals and phones to live
  settlement on a national instant rail as its planned degraded mode.
  The mechanism exists in open cryptoasset relays, simulated instant-rail
  demos, a POS-mesh defensive publication and hackathon prototypes, all
  named in the SPEC. That is a negative search result with a method, not
  a claim of absolute novelty, and it expires the day a better search or
  a real pilot appears.
- **Coverage and measurement are post-concept limits, never gates
  (§26).** Real Brazilian platform and fleet coverage is not public and
  no percentage is claimed; the measurement is specified so it cannot be
  fudged, and the concept plans on the pessimistic reading either way.
  Occupancy S is unmeasured, power spectral density is a certification
  fact, the fragment manifest is unauthenticated, and no independent
  cryptographic review exists.

Nothing here has been measured in the field, and this repository does
not claim otherwise. Full design: [SPEC.md](SPEC.md).

## Sibling projects

ResilientMesh (emergency mesh transport), Farol (resilient terrestrial
positioning and trusted time without GNSS), CronoHash (signed,
hash-anchored audit records). Pix Mesh is separate and
payments-specific: ResilientMesh transports, Farol anchors time,
CronoHash proves what was accepted in isolation.

## Contribute

Ideas, criticism and better numbers are welcome — especially from people
who run payment infrastructure, radio networks, or secure elements.
Open an issue with the scenario you think breaks the design; adversarial
review is the point. By ScorpionCodeBr. MIT license.
