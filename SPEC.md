# Pix Mesh — Specification (draft v0.7, concept)

Version v0.7, 2026-12-17. Changelog: v0.7 is the short correction
iteration an independent adversarial verification of v0.6 left behind
(§25), and nothing more. The queue is derived from object type first, so
signed coordination or a beacon can no longer claim the directive queue
by its bits; `flags` bit 3 says whose profile it is in certificates; the
cause of a Mode C transition is encoded in the audit record's existing
16-byte `claim_hash` slot; an institution answers a duplicate only after
recomputing `envelope_id` and opening the seal, with `ack_key` taken from
the resent envelope; replay of a genuine retry and sinkhole convergence
on retry are ruled or declared; and the manifest and the emergency
notice are declared counted-length exceptions. No byte total, capacity,
cap or price changed, and no new number entered. v0.7 itself has not yet
been independently verified, and this document does not certify itself.

Earlier version: v0.6, 2026-12-17. Its changelog: v0.6 is an integration and
correction pass over v0.5, not a new design and not a self-certification.
It gives every object a type in a 6-bit type space and `flags` exactly one
definition (§19.1); makes retry survive deduplication, bounds the unsigned
copy budget honestly, and specifies the 126-byte audit record, the gateway
certificate and the missing acknowledgment results (§19.3–§19.5, §19.11);
fixes the counter window's forward jump, the re-sealed-instruction outcome
and the lost-manifest case (§19.6, §19.8); removes inherited phrases that
contradicted §11, §19.2, §19.10 and §19.11; states that a passive card does
not authenticate a terminal (§29.1); cites the spectrum act as amended in
2025 and sources the Baltic case (§5, §19.6, §24); and — the correction
with money in it — gives the fixed backbone a coverage denominator: the
central scenario buys gap-filling points for named districts, not national
coverage, and purchased coverage at larger scale is priced per square
kilometer as a hypothesis (§15.2, §22). No capacity, cap or byte total of a
payment object changed; what changed is that the text no longer claims more
coverage, authentication or routing than its own formats deliver.

Earlier version: v0.5, 2026-12-17. Its changelog: v0.5 corrects the protocol field by field (334-byte envelope, terminal seals after verifying in clear, routable acknowledgment, stable terminal id, manifest fragmentation, SF10 out of Mode A), adds routing without flooding (§19.11), institution verification, counters, clocks and linkability (§19.8–§19.10), rewrites settlement and loss (§11), specifies Mode C, policy bundle, revocation, stolen devices, coercion, attestation and egress (§27–§29), separates local chip authorization from deferred authorization and prices both (§13, §22), reprices gateways and the fixed backbone (§15), and removes every census, field test, law or official reply as a gate on the concept (§26). Capacities fell by roughly a third against v0.4; that is the correction, not a footnote.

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
national scale, unplanned; planned cash still wins power failure (§22) (see README for figures and sources). Pix Mesh defines a
planned degraded mode in three tiers:

- **Mode A — mesh transport.** Signed, end-to-end-encrypted payment
  envelopes hop POS→POS, POS→smartphone, smartphone→smartphone, or via a
  LoRa gateway until reaching connectivity, then settle normally through
  the existing instant-payment infrastructure (SPI). Relays cannot read amount, payer or payee, alter, or approve a payment; they do see where and when it entered the mesh (§19.7). If the envelope never
  reaches settlement in time, nothing is debited — but locally, no
  acknowledgment does not prove that happened: the state is then
  **unknown, not unsettled** (§3.7).
- **Mode B — pre-funded offline microvalue.** In total isolation, a
  merchant may accept a claim only against value loaded *while online*
  and spent under a hardware-enforced rule: an atomic decrement inside
  a card/SIM/embedded-secure-element applet, or a single-use hardware
  key on a phone that supports limited-use keys (§20 — the ordinary
  phone keystore holds a signing key, it does **not** run a purse, and
  v0.3 was wrong to imply otherwise). Never a promise against an
  account balance. Settlement is deferred until connectivity returns.
- **Mode C — essentials priority.** In prolonged disaster/attack, transport and guarantee are rationed for certified essential outlets and short coded coordination messages, with strict queues and quotas — not smaller transaction caps, for the reasons §27 gives.

**Order of construction, revised in v0.5 and unchanged since (§22).** The Nordic pattern is two patterns: Sweden and Estonia chose local chip authorization; Denmark chose deferred authorization for its contingency, precisely so already-issued cards and card-based mobile wallets work, accepting merchant risk and no accumulated chip cap. Quantified on the same denominators, the card rivals plus cash and hardened points win or tie most scenarios: first, deferred authorization switched on where terminals allow it plus cash and hardened points, with local chip limits converging through natural reissue; second, prepaid inclusion; third, the mesh only where measurement closes it. Pix Mesh is therefore re-scoped as the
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
| Mode A envelope | **334 B** | Outer header signed by the accepting terminal, after it verified the payer-signed instruction in clear at the till (§19.2), around that instruction encrypted to the payer's institution (HPKE, §19.1). Relays see envelope id, destination institution, stable terminal id, times and queue — not payer, payee or amount (§19.7) |
| Mode A acknowledgment | **145 B** | Institution-signed on the outside, so relays can authenticate and route it; result encrypted under a per-envelope return key only the terminal and the institution hold (§19.3) |
| Mode B claim, applet profile (card/SIM/eSE) | **139 B** | Signed claim with monotonic counter and balance-after |
| Mode B claim, limited-use-key profile (phone) | **241 B** | Single-use hardware key plus its issuer token certificate (§20) |
| Credential certificate | **137–138 B** | Presented at first contact and cached; never relayed per payment |
| Terminal certificate | **177–178 B** | Includes the 32-byte merchant display name the payer confirms; cached by district (§19.2) |
| Merchant invoice | **117 B** | Terminal-signed amount, payee and challenge, shown before the payer signs |
| Gradient beacon | **126 B** | Signed egress gradient with hash-chain distance (§19.11) |
| Audit record | **126 B** | Hash-chained acceptance record; the good-faith evidence of §11.1, field by field in §19.5. Never relayed per payment |
| Acceptance receipt | **97 B** | Terminal-signed local receipt or binding waiver (§11.3); never relayed |
| Gateway certificate | **125–126 B** | Certified egress identity, cached in peacetime or presented on contact before any gradient is believed (§19.11) |
| Relay certificate | **121–122 B** | Short-lived, for a phone or node that may originate a gradient; never per payment (§19.11) |
| Coordination / directive | **105 / 107 B** | Coded Mode C coordination; signed directive (§27) |
| Emergency revocation notice | **89 B + entries (≤217 / ≤329 B)** | Additive only (§27.5) |
| Link header | **6 B per hop** | Unsigned, local links only; not part of the object (§19.11) |

**Universal relay budget: 334 bytes**, the exact worst case, with no
declared headroom: lengths are fixed per version and type, so headroom
would only hide an unpriced field. v0.4's 276-byte envelope was smaller
because it was wrong in ways an independent audit named: the terminal
signed ciphertext it could not have verified, the acknowledgment had no
routable destination, no TTL and no key a real terminal held, and the
terminal certificate carried no merchant name for the payer to confirm.
Honest bytes cost 58 bytes of envelope; §5 and §19.6 pay for them in
airtime rather than pretending they are free. Binary, big-endian, no
optional fields, no floating-point money (integer centavos). Transport
idempotency is by `envelope_id`, which is a hash of the envelope itself;
settlement idempotency is by `(credential_id, counter)` in Mode A and by
`(credential, counter)` in Mode B (§19.2). Certificate chains and
post-quantum signatures do not fit and are not smuggled in (§10).
Last-meter transfer: one static optical code for the 139-byte claim; the 334-byte envelope exceeds the ~300-byte planning figure (H) and needs two frames, as do first-contact bundles (295/283 B); NFC/contact (§16.2).

## 3. Relay rules (Mode A)

1. **Opaque transport.** Relays forward envelopes they hold no key to read
   payer, payee, or amount from; the metadata they do see is named in §19.7.
2. **Signed-only forwarding, as it can actually work (§19.2).** A relay
   cannot fetch a payer's certificate offline. The accepting terminal
   verifies the payer-signed instruction in clear at the till, seals it to
   the payer's institution, and signs the outer header with its own
   certified key — attesting exactly the checklist in §19.2 and nothing
   about balance, account standing or settlement. Relays verify that
   signature against a district terminal-certificate cache synchronized in
   peacetime (~465 KB for a 10k neighborhood, §19.2). Envelopes from
   terminals outside the cache cannot be signature-checked at all, and
   this document no longer implies otherwise: they are carried only under
   one strict **aggregate** unknown-origin quota (§19.4). Unsigned junk
   from a cached terminal dies at the first relay.
3. **Deduplication after authentication, never before.** A relay inserts
   `(object_type, envelope_id)` into its seen-set only after recomputing
   the hash-derived id and verifying the signature (§19.4), so an attacker
   cannot pre-play an id with junk and block the genuine envelope. A
   seen-set entry records first-forward time and count; a duplicate
   arriving at least the policy retry interval after the last forward,
   with no acknowledgment seen, is forwarded again, at most K times
   (H: 3), rate-limited per envelope (§19.4). Dedup bounds floods; it
   must not strangle the retry §19.11 depends on.
4. **Expiry.** Envelopes past `expires_at` are dropped, never settled.
5. **Quotas a relay can actually enforce.** A relay does not know the
   payer — that is the point of the encryption — so earlier drafts'
   per-payer relay quota was unimplementable and is withdrawn. What a
   relay enforces is: a per-terminal quota for cached, signature-verified
   terminals; a per-neighbor link quota; and **one aggregate quota for
   all unknown-origin traffic together**, never subdivided by the
   forgeable `terminal_id` in the header, since an attacker who can mint
   identities can mint quota. Per-payer limits exist where the payer is
   known: at the accepting terminal, and live at the institution.
   The essential queue is checked against the terminal certificate, not
   taken from the header's word (§19.4); unknown-origin traffic is never
   in the essential queue (queue 1; queue 0 is directives and notices,
   §27.2).
6. **Voluntary phone relays.** Smartphone participation is opt-in, with
   battery/data limits; once opted in, relaying is default-on within
   those gates, with no per-envelope re-consent (§18.5). POS terminals,
   shop routers and fixed gateways are the backbone and phones add
   density and physical carriage, because mobile OSes limit background
   BLE/Wi-Fi operation (§17). §18.2 quantifies how much of each is
   actually needed — neither "phones will do it" nor "1% of terminals"
   survives percolation.
7. **Acknowledgment path.** Settlement confirmation returns through the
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
   under named uncertainty — priced merchant risk (§11), labeled as
   unknown at the terminal, never as paid and never as certainly
   unpaid. Reconciliation resolves the state afterwards, and
   settlement idempotency by `(credential_id, counter)` bounds the ambiguity (`envelope_id` is transport and reconciliation reference only): duplicate deliveries and retries of the same bytes settle at most once and return the original outcome with a new acknowledgment sequence (§19.11), so "unknown" can never become "debited twice". Settlement order at the institution is arrival order within a counter acceptance window (§19.8): reordering can change which of two payments finds funds, and that, too, is part of the priced risk of releasing goods without an acknowledgment.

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
   A terminal seeing an older counter from a credential it has served is seeing a clone or a replay, because an honest card's counter only rises; reordering is a transport phenomenon handled by the institution's acceptance window (§19.8), not a checkout one. Cross-merchant double-spend of a cloned device is bounded by caps and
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
explicit header, CRC on, under Brazil's restricted-radiation rules
(Anatel Ato 14448/2017, item 10; §24). Three corrections to earlier
drafts. First, the binding limit is **occupancy per frequency, not a 1%
duty cycle** (that figure was imported from another region's rules), and
**SF11 and SF12 at 125 kHz cannot be used at all** under a 400 ms
occupancy limit — at SF12 the preamble alone is 401 ms, at SF11 even a
1-byte payload needs ~414 ms. Second, **an 8-channel plan is not a
frequency-hopping system in this jurisdiction**: hopping below 250 kHz
channel width requires at least 35 hop frequencies, at most 0.4 s average
occupancy of any frequency in 14 s, up to 1 W peak (item 10.2.5). Eight
channels are defensible only as a **hybrid system** (item 10.4): hopping
with at most 0.4 s on any frequency in a period of 0.4 s × the number of
frequencies (3.2 s for eight channels), and, with hopping off, the digital
modulation power and spectral-density limits (1 W; 8 dBm in any 3 kHz) —
notably without the 500 kHz minimum bandwidth of pure digital modulation,
which 125 kHz LoRa would fail. Whether a given radio at a given power
passes the spectral-density measurement is a certification fact, not an
arithmetic one (energy spread evenly over 125 kHz would allow ~24.2 dBm;
a chirp is not even, and the test procedure decides); §19.6 specifies the
hybrid plan, the full-band hopping fallback, and what each costs. The act
must be read as amended, not as published in 2017: **Ato nº 14158, of
1 Oct 2025, revoked item 10.3.4.4** (the waiver of the 500 kHz minimum
bandwidth in the alternative digital-modulation evaluation) and tightened
item 10.6 (30 dB in the alternative method), in the consolidated text
updated 14 Oct 2025 (§24). The hybrid item 10.4.2 still refers to
10.3.2/10.3.3/10.3.4 without citing 10.3.1, so the hybrid reading above
survives as a reading — now a deliberately more fragile one, which is why
the full-hopping fallback is priced rather than mentioned (§19.6). Third,
the envelope is 334 bytes, fragments carry a manifest (§19.6), the
gateway is deaf while it transmits acknowledgments, and control traffic
exists — all of it now in the table instead of after it.

Net Mode A round trips per 8-channel gateway area (334 B envelope + 145 B
acknowledgment, manifest and fragment headers included, selective repeat
at a hypothesized 10% non-collision fragment loss, 5% control reserve,
gateway deafness while transmitting; useful channel occupancy S is a
hypothesis, with pure-ALOHA arithmetic in §19.6 showing what S means):

| SF | Max frame ≤400 ms | Envelope | Round-trip airtime | Net round trips/hour/area, S = 3% / 5% / 10% (H) |
|---|---|---|---|---|
| SF7 | 255 B (399.6 ms) | 2 fragments + manifest | 0.88 s | ~790 / **1,268** / 2,321 |
| SF8 | 138 B (399.9 ms) | 3 + manifest | 1.89 s | ~363 / **576** / 1,032 |
| SF9 | 66 B (390.1 ms) | 6 + manifest | 4.11 s | ~167 / **266** / 478 |
| SF10 | 24 B | not specified for Mode A (§19.6) | — | withdrawn, not derated |
| SF11/SF12 | — | not usable under 400 ms at 125 kHz | — | — |

Selective repeat is not a preference: at 10% fragment loss, whole-object
retry fails its first try 27% of the time at SF7 and 52% at SF9 for the
envelope alone (manifest included), 34% and 69% for the round trip.
Conclusion, stronger and less comfortable than before: at the 5% planning
occupancy one SF7 area covers a 10k neighborhood's essential peak
(257/hour) about five times over and all person-to-business traffic
(f ≤ 1.73); **one SF9 area, at 266/hour, covers the central hypothesis
with 3.5% margin — which is to say it does not cover it**, f ≤ 0.36, and
any plan that needs SF9 range in a neighborhood needs two areas or
triaged demand. A 500k city needs **11 SF7 areas at 5% occupancy, 6 at
10%** (49 at SF9: 12,833 / 266 = 48.2, and a fraction of an area is an
area, §18.1); a capital needs ~102 SF7 areas at 5% under ALOHA
assumptions dense urban deployment will not honor, and one area carries
~1.0% of its essential peak. LoRa drains prioritized essentials; it does
not carry a city's normal payment volume, and at SF9 it barely carries a
neighborhood's essentials. Wi-Fi/BLE form the dense local mesh; LoRa is
the long, narrow bridge. Urban range is far below rural range; no radio
propagation is measured here.

## 6. Threat model

One table, kept complete on purpose: a threat that lives only in a later
section is a threat the summary reader never meets. "Defense" names the
mechanism and where it is specified; "residual" is what remains after the
mechanism works, which is the column that decides whether the design is
honest.

| Threat | Defense in this design | Residual risk |
|---|---|---|
| Double spend (cloned secure element) | Atomic decrement or single-use key, monotonic counter, balance-after, caps, the total, deterministic fork rule and loss order at clearing (§11.1–§11.2, §19.5, §20) | Cannot be prevented offline across merchants; bounded by purse cap per clone and detected at settlement. Systemic chip compromise is not fund-coverable (§11, §27.7) |
| Replay | Idempotency by envelope id or (credential, counter), single-use invoice challenge, counter checks (§3.7, §19.5) | Duplicate delivery is safe by design; a replayed claim at a second merchant is a clone fork and is bounded as one |
| Forged envelopes or claims | Institution-provisioned keys, terminal-signed outer header, payer signature bound to invoice hash, domain separation (§19) | Key compromise bounded by caps, revocation freshness and suspension (§27.4, §28.2) |
| Flood / Sybil relays | Signed-only forwarding against a district cache, dedup, per-terminal and per-neighbor quotas, expiry, unknown-origin quota (§19.2, §19.4) | Valid-credential spam to quota; enrollment is the real perimeter (§21.3). RF flooding is jamming, below |
| Priority abuse (everything marked essential) | Eligibility is one bit in the terminal certificate and the relay checks queue and mode against the cached, unrevoked certificate; unknown origin is never essential (§27.1) | An eligible terminal can spend its own quota on non-essentials; bounded by quota, guarantee limits and volume audit, never by basket inspection |
| Fragment injection | Digest check on completion, candidate caps, per-neighbor quotas and quota-cut on repeated failure (§19.6) | Wasted airtime on the narrowest link; bounded, not eliminated (§25) |
| Metadata surveillance | End-to-end encryption of payer, payee and amount; a stable terminal id, whose leakage is declared (§19.7); no category code, no coordinates, no free text (§12, §19.7, §27.3) | Where and when a payment entered the mesh, for which institution, and in which queue, remain visible to a local observer; traffic analysis is possible and declared |
| Clock manipulation | Trusted time source, short validity, counters, snapshot age from `issued_at` (§7, §28.2) | A device with no trusted time must refuse Mode B; trusted-time coverage is itself a dependency |
| Core settlement outage | Queue with integrity, Mode B microvalues, state-unknown rule (§3.7, §11) | No settlement until restoration, by design; expired envelopes are rejected, never resurrected |
| RF jamming | Geometry, optical/NFC/contact last meter, band diversity, physical carriage, detection with backoff (§16) | **No radio answer under dense military jamming** — local acceptance, optical, contact, carriage and cash only. Mode A liveness does not survive; Mode B acceptance does |
| Compromised POS terminal | Certified hardware key, caps, counters, audit chain, snapshot-age good faith, revocation and emergency notices (§21.3, §27.5) | Can refuse, delay, learn its own customers' metadata and accept fraud to its guaranteed aggregate; cannot alter a payer instruction, forge an acknowledgment or debit anyone |
| Colluding or fake merchant | Enrolment quality, turnover-based guarantee limits, velocity limits, aggregate fund limits, delayed release above baseline, acquirer liability (§21.3, §27.7) | Offline acceptance always pays some fraud; bounded, attributable and priced, never zero. Eligibility enrollment is a peacetime target in Mode C |
| Substituted code / impostor till | Terminal-signed invoice; certified merchant name and amount displayed and spoken before PIN (§19.3, §21.2) | A payer who does not look or listen; reduced, not removed |
| Relay withholding / eclipse | Many egress points, sequential retry by another gradient, carriage, dedup that re-forwards retries, expiry, state unknown, reconciliation (§3.7, §18.3, §19.11) | A fully eclipsed area degrades to Mode B, card and cash; liveness is not guaranteed |
| Fake egress point | Egress is a certified role; envelopes encrypted to the institution; stored bytes kept until acknowledgment or expiry and retried by another gradient; acknowledgment-rate routing-around (§19.11, §21.5, §29.3) | Wasted checkout deadlines and harvested metadata in a clean-circle outage |
| Compromised gateway | Mutual TLS to pinned participant ingress, hardware-held short-lived credential, quotas, online revocation; payment security is end-to-end and prior to the gateway (§29.3) | Censorship, delay, reordering, metadata, and flooding ingress up to its quota (§19.11, §29.3). Not money — provided keys it never held stay never held |
| Revocation staleness | Exact sorted snapshots, additive deltas, emergency notices, guarantee decay, refuse age, institution suspension (§27.4–§27.5, §28.2) | Exposure window = snapshot age + validity, bounded by caps; jamming ages snapshots exactly when clones are worth most (§11) |
| Stolen device or card | Small unrefillable purse, per-payment user authentication, PIN try limits, velocity, revocation, key separation (§29.1) | Loss up to the loaded amount, like cash; revocation offline is always late |
| Coercion of the person | Caps the moment cannot rewrite, no offline loading or limit increase, purse value is redeemable only through an enrolled, named merchant at clearing — a passive card does not itself authenticate the terminal (§29.1) — no offline person-to-person or cash-out | A victim can be forced to buy goods or reveal a PIN. No duress PIN, for stated reasons; this design bounds money, it does not protect bodies |
| Organized fraud and fake identities | Pre-funding (the load is the fraudster's own money unless stolen), person-level provisioning limits, cooling periods, attested devices, cluster detection at clearing (§15.4, §21.4) | Blast radius multiplies with identities obtained; fund farming is bounded by aggregates and the §11.1 loss order, not prevented |
| Insider or issuer provisioning fraud | Attestation verified at provisioning, issuer bears its provisioning risk, risk-adjusted fund contributions, supervision and audit (§15.3, §29.2) | No envelope format fixes an issuer that mints purses; suspension of that institution is the scheme-level answer (§27.4) |
| Policy-bundle or directive key compromise | Threshold keys, tighten-only duty keys, hard ceilings refused by the terminal however well signed, monotonic ids, hash-chained history, short directive validity (§27.4, §28.1) | A compromised duty quorum can make a region careful for 72 h; a compromised scheme quorum is a scheme crisis with a firmware-and-ceremony recovery, declared rather than minimized |
| Crisis social engineering | The scheme never asks by message, link or call; coded coordination only, no free text; plain conditional wording (§15.7, §27.3) | People under stress can still be deceived by people, in person, with no network involved |
| Power exhaustion | Duty-cycled relays, gateway and terminal backup sized in days, contact card needs no citizen battery (§17, §23) | Beyond days without power this is a cash-and-rationing problem, not a communications one (§14) |
| Reconnection stampede | Queued presentment windows by class and region, essentials first (§27.7) | Clearing and dispute load after a long episode is a capacity commitment an operator must staff |
| AI-accelerated attack | Degraded mode as a requirement, exercises with a red team, caps and suspension that do not depend on detecting the attacker's method (§12) | Attacker adaptation is continuous; a design exercised once is a photograph |

Two readings of the table are required, not optional. First, almost every
defense ends in a cap, a quota, a decay or a suspension: offline systems
cannot distinguish the honest from the fraudulent in the moment, so they
bound what the moment can cost and settle the argument later with signed
evidence. Anyone selling prevention offline is selling something else.
Second, the residuals cluster where this document has always said they
would — jamming, systemic chip compromise, identity at scale, coercion,
and time. Mode C, bundles and snapshots narrow those residuals; none of
them closes one.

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
engineered payment continuity under invasion and blackouts; in Taiwan,
dual-offline money against financial war is a **debate, not a program** —
the argument is in a banking-institute article, while the central bank's
April 2026 report saw no urgent need for a retail CBDC, kept research and
pilots, and found offline payment tested but not yet mature (§24); and
northern-European states now treat payment continuity as civil
preparedness after Baltic cable damage — Nordic countries and Estonia
planned an offline card system after cable damage (reported May 2025),
Eesti Pank requires alternatives if cables are damaged, and a live
exercise ran in June 2026 (§13, §24). The concept's three modes map directly onto that need:
no single link to cut, bounded offline value, essentials first.

## 8. What this concept does not prove

Real radio propagation, commercial POS behavior, secure-element tamper
resistance, mobile-OS background relay viability in the field, or
regulatory acceptance. Cost is modeled with public anchors and
labeled hypotheses (§15), not measured: the operator and participants
hold the real unit costs, and §15.7 names the missing ones. §18.4
specifies the pre-registered exercise that would replace the critical
hypotheses with distributions. Those remain open questions for whoever
builds and regulates it, labeled as such.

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
| Neighborhood, 10k inhabitants | 257/hour |
| City, 500k inhabitants | 12,833/hour (3.6/second) |
| Capital, 5M inhabitants | 128,333/hour (36/second) |

Local mesh capacity, derived instead of asserted. v0.4 quoted "50–300
envelopes/second per Wi-Fi cell and 5–40/second for BLE (declared
assumptions)"; the assumptions were the whole number. The derivation, for
a 334-byte envelope plus the 6-byte link header (§19.11):

**BLE.** With data-length extension the radio packet holds 251 bytes and
the attribute payload ~244, so an envelope is two packets; a full packet
pair at the 1M PHY costs ~2.5 ms of airtime (2,120 µs packet + 150 µs
inter-frame + empty acknowledgment + 150 µs), i.e. **~5 ms of air per
envelope per hop, 200 envelopes/second of raw radio** (§24). No phone
gives a relay its whole radio. A forwarding node receives and retransmits,
and what it actually gets is radio availability × stack efficiency, both
hypotheses with the sensitivity shown: at 10% availability and 25%
efficiency (background phone, H) ~2.5 forwards/second/node; at 25%/50%
(foreground or plugged in, H) ~12.5; at 50%/50% (fixed terminal, H) ~25.
The connection-event bound is of the same order and often tighter: a
50 ms connection interval carrying 2–4 packets per event (H) is 20–40
envelopes/second per connection, a 100 ms interval with 2 packets is 10.
And the regime that actually governs phones is neither: an
*opportunistic* transfer that must discover, connect and tear down costs
0.5–5 seconds of setup (H, §17.3) for 5 ms of data — **0.2–2
envelopes/second/node, set by the operating system, not the radio.**
BLE's 37 data channels mean a cell is not one channel; the node, not the
cell, is the bottleneck, and per-cell figures without a node count are
meaningless, which is what was wrong with v0.4's.

**Wi-Fi.** One 20 MHz channel, 802.11n rates (MCS0 6.5, MCS1 13, MCS3 26,
MCS7 65 Mbit/s single-stream, §24), a ~414-byte frame with MAC, LLC, FCS
and IP/UDP overhead, ~36 µs preamble, DIFS, average backoff at minimum
contention window, SIFS and acknowledgment: a full cycle is ~731 µs at
MCS0, ~476 µs at MCS1, ~349 µs at MCS3 — 1,368 / 2,100 / 2,866 frames per
second per channel before anyone else transmits. Multi-hop on one channel
interferes with itself (derating ÷3.5, H) and contention with the rest of
a real band is not optional (÷2, H): **~195 envelope-hops/second per cell
at the edge rate, ~300–410 at MCS1–3**, before the control plane (§19.11)
takes its share. Discovery windows for peer-to-peer Wi-Fi are 16 of every
512 time units (~3.1% duty, ~524 ms period, §24) — cheap discovery, and a
floor of roughly half a second to establish a new data path, which is why
persistent neighbor links and opportunistic links are different designs
with different latency, below.

**Against demand, both are ample and neither was the constraint.**
Essential peak is 257/hour in a 10k neighborhood, 12,833/hour in a 500k
city, 128,333/hour in a 5M capital (f = 0.35, §18.1) — at the densities of
§18, ~0.036 envelopes/second/km² in all three, ~0.36 transmissions/
second/km² at 10 hops, plus a routing plane of the same order (§19.11).
One background phone forwarding 2.5/second, or one Wi-Fi cell at 195
hops/second, covers its square kilometer by orders of magnitude. Local
capacity does not break on f, on envelope size, or on radio choice; it
breaks on **whether neighbors exist, whether the operating system lets
them talk, and how many hops to egress** (§18.2–§18.3). Naive flooding
would break it (§19.11's 500 transmissions per payment), which is an
argument about protocol discipline, not bandwidth.

**Latency, coherent with hops — and v0.4's "0.3–2 s" withdrawn as a
general claim.** Per-hop time is set by discovery, not data: a background
BLE scan listening 5–10% of the time (screen-off and low-power modes,
§24) against a 200 ms advertising interval needs on average ~2–4 seconds
just to *see* a neighbor; balanced scanning at ~25% needs ~0.8 s;
foreground, ~0.2 s. Round trip (envelope out, acknowledgment back,
excluding queues and settlement), by profile (per-hop H: persistent Wi-Fi
0.03 s, persistent BLE 0.1 s, foreground discovery 0.4 s, background
discovery 2 s, bad background 5 s):

| Hops to egress | Wi-Fi persistent | BLE persistent | Foreground | Background | Bad background |
|---|---|---|---|---|---|
| 3 (dense neighborhood) | 0.2 s | 0.6 s | 2.4 s | 12 s | 30 s |
| 5 | 0.3 s | 1.0 s | 4 s | 20 s | 50 s |
| 10 (city planning rule, §18.3) | 0.6 s | 2.0 s | 8 s | 40 s | 100 s |
| 15 | 0.9 s | 3.0 s | 12 s | 60 s | 150 s |
| 23–45 (too few egress points) | 1.4–2.7 s | 4.6–9 s | 18–36 s | 92–180 s | 230–450 s |

Read against the 30–120 second checkout decision deadline: a fixed
backbone with persistent links answers inside a checkout with margin to
spare; foreground phones usually do; **a background phone mesh at 10–15
hops does not reliably answer inside a checkout at all**, and planning
p95 must add queueing (at 80% of any bottleneck's capacity mean wait is
~4× service time, at 90% ~9×, at 95% ~19× — the queue, not the radio, is
where p95 lives), retries (§19.11) and settlement itself. The honest
planning statement is therefore by topology, not by hope: Mode A with a
powered fixed backbone is a seconds-scale payment; Mode A over pocket
phones in background is a minutes-scale transport whose acknowledgment
often arrives after the goods decision, which is exactly the priced
merchant risk §3.7 and §11 already name — v0.5's contribution is that the
latency table no longer contradicts them. A capital differs from a city
here only in egress count (§18.3): hops, not population, set latency, and
a capital with egress every kilometer has a neighborhood's latency and a
capital's bill. Transport validity of hours (§9, three clocks) remains
coherent with all of the above; via LoRa the bridge queue dominates
everything (§19.6).

LoRa, net (§5, §19.6): per 8-channel gateway area at 5% useful occupancy
S (H, unmeasured), fragmentation, acknowledgment, selective repeat,
control reserve and gateway deafness included, SF7 ~1,268 Mode A round
trips/hour, SF8 ~576, SF9 ~266; at 10% occupancy 2,321 / 1,032 / 478.
SF10 is not Mode A transport (the manifest does not fit its 24-byte
frame), and SF11/SF12 are unusable at 125 kHz under the 400 ms dwell. One
SF9 area does **not** close a neighborhood with margin (266 against a
257/hour central peak); a 500k city needs 11 SF7 areas at 5% (6 at 10%);
one SF7 area carries ~1.0% of a capital's essential peak (~1.8% at 10%).
Eight channels are defensible only as a hybrid system under the Brazilian
restricted-radiation act, not as pure frequency hopping, and certification
decides the power spectral density (§19.6). S itself is not measured.

Fleet: 55.6 million POS terminals were reported in Brazil in Q2 2026
(central-bank statistics, with double counting across acquirers). Density, corrected in v0.3: an earlier draft
took comfort from "even 1% usable = ~26 relay nodes in a 10k
neighborhood". Percolation refutes it. Over a hypothesized 2 km² at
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
accelerator, and capability measurement belongs to an operator after the concept (§20.4, §26), never a gate on it.

Latency by topology is the table above; v0.4's single local-mesh range held only for persistent connections and is withdrawn. Via LoRa the queue dominates (§19.6).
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
§24). Encryption is **not** split by profile, and the suite is named in full,
because "HPKE, X25519" is not a specification: HPKE **base mode**,
KEM `0x0020` DHKEM(X25519, HKDF-SHA256), KDF `0x0001` HKDF-SHA256, AEAD
`0x0003` ChaCha20Poly1305, with the exact info string, associated data and
key identifiers fixed in §19.1 (RFC 9180, §24). The ephemeral KEM key is
generated in software and never needs the secure element, so both signing
profiles use the 32-byte encapsulated key. ChaCha20-Poly1305 rather than
an AES mode because the cheapest terminal in the fleet may have no AES
hardware (H, fleet-dependent; RFC 8439 gives the software rationale).
Mode A is two-layer, with the order of operations corrected in v0.5: the
payer signs the instruction, the terminal verifies it in clear, seals it
to the payer's institution and signs the outside (§19.2). The
acknowledgment returns under a per-envelope symmetric key carried inside
that seal, signed on the outside by the institution (§19.3). Mode B is a
signed claim readable by the accepting merchant locally.

Exact sizes (§19): Mode A **334 B** in both profiles, acknowledgment
145 B, Mode B applet claim 139 B, Mode B limited-use-key claim 241 B,
credential certificates 137–138 B and terminal certificates 177–178 B
presented at first contact and cached, never relayed per payment.
**Universal relay budget: 334 bytes.** Certificate
chains and post-quantum signatures (ML-DSA-44 alone is 2,420 B) are out
by a wide margin; post-quantum migration is a version change with a new
budget and new radio arithmetic, not a silent upgrade.

Assurance tiers follow what the hardware can be made to *enforce*, not
what chip is present (§20 is the full map, and it demotes most phones):
**T2 applet** (card, SIM/eSIM or embedded secure element running a
scheme applet that decrements atomically) carries full Mode B caps;
**T1 limited-use keys** (phone hardware keystore that enforces a
usage-count limit in hardware, attested as such) carries full caps in
single-use tokens, conditioned on mandatory hardware-enforced user authentication and 35-day token life, with every control T1 lacks named in §20.5; **T0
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
a compromised key mints fresh claims, so the merchant's guaranteed aggregate decays with snapshot age (100% to 24 h, 50% to 72 h, 25% and eligible outlets only beyond, H; transaction and purse caps unchanged; refusal past the refuse age, H 14 days urban; §28.2). No snapshot or no trusted time means Mode B refuses.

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

v0.4's version of this section contained a contradiction a careful
reader could drive a clone through: one paragraph honored one claim
per counter from the purse and sent "the excess" to the guarantee fund,
and the next listed as an invariant that honored value never exceeds
loaded value — leaving it genuinely unclear whether the second honest
merchant in a fork was paid, by whom, and up to what limit. It also
ordered claims "by counter, not arrival" without saying which of two
claims bearing the same counter won, which is an arrival race wearing a
deterministic costume. This section replaces it. The organising
decision is simple: **a fork decides who reimburses whom, never whether
an honest merchant is paid.**

### 11.1 Terms, and the order in which loss is borne

- A claim is **valid** if it is cryptographically sound, names the
  presenting payee, is within the absolute scheme caps, was not voided
  (§11.3), and is presented within the deadline (§11.3).
- A valid claim is in **good faith** if the merchant's audit record
  shows the §19.5 checks passed: trusted terminal time, a policy bundle
  and revocation snapshot inside the decay table, the credential or
  token absent from that snapshot, caps for the tier, and the guaranteed aggregate for the snapshot age
  respected, challenge issued by that terminal and unused, and the
  hash-chained record intact. Good faith is a checklist with evidence,
  not a judgment of character, and it is judged on the snapshot the
  merchant actually held — a merchant cannot be in bad faith for not
  knowing a revocation that had not reached the district.
- **Purse-honored** value is paid from the payer's loaded funds and
  never exceeds them. **Fund-compensated** value is paid by the
  guarantee fund (§15.3). **Issuer-absorbed** value is paid by the
  institution that provisioned the compromised credential. Merchant
  payment is the sum of the three, and can exceed loaded value in a
  fork; v0.4's invariant was true of the first term and was read as a
  claim about the sum.

Loss is borne in this order, and in no other:

1. **The purse**, up to loaded value, for the canonical claims
   (§11.2). Valid claims compete for the purse whether or not the
   merchant was in good faith: a payer whose card genuinely spent does
   not receive a windfall refund because a merchant's snapshot was an
   hour too old.
2. **The guarantee fund**, for good-faith excess only, up to
   **R$ 200 per credential per episode** (H — one extra full purse, the
   two-clone case) and up to the aggregate per-event, per-region and
   per-cluster limits of §10.
3. **The issuer of the compromised credential**, for good-faith excess
   beyond the fund's limits. This is §15.3's rule that the issuer bears
   its provisioning risk, given teeth: the institution that chose the
   hardware, the attestation standard and the auto-top-up parameters
   is the institution that pays when three copies of one purse appear,
   and a mutual fund that absorbed that cost without limit would be a
   subsidy for weak provisioning.
4. **Nobody, yet, in a systemic event.** If a secure-element class
   falls at once, fund limits and issuer absorption can both be
   exceeded by orders of magnitude, and this concept does not pretend
   otherwise (§11.4, last row). Who bears that residual — the state, the
   industry by levy, or merchants above a declared threshold — is a
   legislative decision that must be made in peacetime and written in
   scheme regulation (§12), because the one unacceptable answer is
   discovering during the crisis that it was the merchant all along.

A merchant bears loss only for what was in the merchant's control:
accepting outside good faith, presenting late, or releasing goods in
Mode A without an acknowledgment. A payer bears at most the loaded
value, and never any clone excess. Those two sentences are the consumer
promise of the whole design, and every rule below is checked against
them.

### 11.2 Forks: a total, deterministic rule that decides accounting

A fork is two or more valid claims that cannot all have come from one
honest device: the same counter twice, or branches whose balances do
not reconcile; in T1, the same token id twice. Clearing runs in two
phases so that determinism never delays an honest merchant's money.

**Provisional payment.** On presentment, a valid good-faith claim is
paid provisionally in full, within one business day of presentment (H),
from the issuer as clearing agent. Provisional payment to an honest
merchant is **not clawed back** because a fork later appears, because a
hash tie-break later goes the other way, or because a fund limit is
later reached; clawback exists only for duplicate presentment, a void
waiver the merchant itself signed (§11.3), or fraud and bad faith
established with evidence. A contingency instrument whose honest
acceptance can be retroactively unpaid will not be accepted in the next
crisis, which is the only crisis that matters.

**Final allocation**, at clearing close for the credential — the
presentment deadline of §11.3 — assigns every provisionally paid
centavo to purse, fund or issuer by the following rule, which is total
(it decides every case), deterministic (the same set of claims always
allocates the same way, in whatever order they arrived), and published
in scheme rules so any participant can recompute it:

1. Discard duplicates: identical claims are one claim, however many
   times presented, by whomever.
2. Group the valid T2 claims by counter, ascending. The canonical
   balance starts at the loaded balance of the epoch, which the issuer
   knows exactly, because loads happen only online and never on an
   unreconciled purse (§15.4).
3. In each counter group, prefer, in this order: **(a)** claims
   consistent with the canonical chain — for the counter immediately
   following the last canonical one, `balance_after` exactly the
   canonical balance minus the amount; after a gap, claims whose
   `balance_after` plus amount does not exceed the canonical balance,
   since unpresented debits can only have lowered it; **(b)** within
   that tier, good-faith claims; **(c)** within that tier, the smallest
   hash of the whole claim, lexicographically. The winner is canonical;
   the canonical balance becomes its `balance_after`. A group with no
   chain-consistent claim contributes no canonical claim, and its claims
   are excess.
4. Canonical claims are purse-honored. Their total cannot exceed
   loaded value, by construction of the chain. Everything else valid is
   excess: good-faith excess to the fund and then the issuer (§11.1),
   excess outside good faith rejected.
5. T1, per token: of the valid claims bearing one token id, prefer
   good faith, then the smallest claim hash. The winner is honored from
   the token up to its maximum; the remainder of the token is the
   payer's (§11.3); the rest is excess, as above.

Three honesties about this rule. First, **it does not find the genuine
branch**, because nothing can: a clone's branch is as chain-consistent
as the original's, which is what cloning means. Second, **the hash
tie-break is gameable** — a colluding terminal can grind challenges
until its claim hashes smallest — and this is tolerable only because
the prize is accounting classification, not money: the merchant is paid
the same amount from any of the three sources, and the payer's total
exposure is capped at loaded value either way. Where the tie-break can
move real money at the margin — the payer's refunded remainder when two
branches spent different totals — the amount at stake is bounded by the
purse cap, the payer may dispute with the device's pending-claim log as
evidence (§11.6), and the residual is declared rather than denied.
Third, **arrival order appears nowhere in final allocation**. It
appears in provisional payment only as timing — who is paid on Tuesday
rather than Thursday — and since honest provisional payment is not
clawed back, the race that v0.4 hid has been reduced to a race for
earlier payment, with the issuer, not the slower merchant, holding the
risk that the fund's limits are reached in between. That is a declared
consequence, and it is the correct party to hold it.

**One rule on provisional payment and delayed release, stated once so
§11 and §21.3 cannot be read against each other.** Provisional payment
to a good-faith merchant is never clawed back for losing a fork, for a
clone, or for snapshot staleness the merchant could not see. What may be
delayed — before payment, never recovered after it — is only the part of
a presentment that matches a defined risk pattern: (i) value above the
merchant's peacetime baseline for a comparable period (H: above 3x the
baseline, §21.3); (ii) a terminal or merchant first seen, reactivated, or
re-certified shortly before the episode; (iii) cluster signals at
clearing (many credentials, one terminal, amounts at the cap, no
peacetime trade). The baseline part is paid provisionally on the normal
schedule; the flagged excess is released after clearing checks within a
published deadline (H: 10 business days), with reasons and an appeal
path. Delayed release is therefore a fake-merchant control on anomalous
volume, not a general right to sit on honest merchants' money, and no
merchant who followed the checklist loses money already paid because a
fork later resolved against the claim.

### 11.3 Debit before acceptance, deadlines, voids and refunds

Offline value moves before anyone can promise the other side will
complete: the card decrements, and then the connection drops, the
terminal refuses, the customer walks away, or the claim is simply never
presented. v0.4 had no answer to this beyond a deadline. The answer has
three parts — check first, retain the claim, and be honest about what a
deadline proves.

**Pre-check, before any value moves.** Everything checkable without the
claim is checked before the decrement or the single-use signature: the
terminal verifies its own trusted time, policy bundle and snapshot,
the credential or token certificate, revocation, tier, the guaranteed aggregate for the snapshot age, its category and turnover limits, and that it has storage
reserved for the claim and audit record; it issues the challenge and
displays the amount. In T2 the applet then checks PIN, balance and its
own caps in the same session and decrements only if all pass — a
refusal by the applet moves nothing. In T1 the token certificate is
presented and checked before the key is used, because a single-use key
spent on a claim the terminal was always going to refuse is the worst
failure in the profile. What can still fail after value moves is
therefore a short, named list: transport of the claim, a signature or
counter inconsistency that indicates a defect or a clone, storage
failure despite the reservation, and a merchant who refuses anyway.

**Receipts.** Acceptance returns a terminal-signed **acceptance
receipt** (type 21, 97 bytes: `version_type` 1, `flags` 1, claim hash 16,
result 1, `terminal_id` 8, terminal time 4, `policy_id` 2, signature 64
— a local object, never relayed, §19.1). Refusal after debit must return the same object with a refusal
result, which is a **binding waiver**: a merchant who signs it and later
presents the claim has committed documented fraud, and clearing rejects
the claim or claws it back on the waiver alone. The payer device retains
the claim and any receipt: in T2 a pending-claim log inside the applet
of the last **16** claims with receipts (H; about 3.7 KB), in T1 in app
storage, with §20.5's caveat. A lost receipt changes nothing about the
money — the merchant's stored claim and audit record are the presentment
— it only weakens a later dispute. A claim the payer uploads with an
acceptance receipt is payable to the named payee even if the merchant's
terminal was destroyed; a claim uploaded without one is evidence of a
debit, not of a sale, and pays nobody.

**Deadlines, in trusted time wherever possible.** A claim must be
presented by the earliest of: **72 hours after the merchant's
authenticated reconnection** (the acquirer's log of the terminal's first
online session after the episode — a terminal that is online cannot
claim to be isolated), **30 days after the episode is declared ended for that region (§27.7)**, and **30 days after
the credential's or token's certified expiry** (study values, H; compare
the four-day and seven-day rules of §13). The third bound exists because
the second rests on a terminal-asserted date (§19.9): a postdated claim
can stretch its own acceptance date, but it cannot stretch the
certificate. If the clearing system itself is down at a deadline, the
deadline extends by the outage, automatically and publicly; a scheme
may not profit from its own failure. Claims accepted before a
credential expired remain presentable until the deadline; expiry stops
new payments, never old ones.

**Void and refund.** Early release of a debited-but-unpresented claim
happens in exactly two ways: the terminal's signed waiver, or the
merchant's authenticated online confirmation that the claim was not
accepted. Otherwise the value is locked until the deadline, and the
reason is logical, not bureaucratic: **non-presentment cannot be proved
before the deadline that defines it.** A payer-reported claim at online
synchronisation registers the debit and starts no refund; the merchant's
presentment, if it comes in time, wins. At the deadline, absence from
the clearing registry *is* the proof, and refund is automatic, without
application or fee: in T2, loaded value minus purse-honored claims
returns to the account, including every unpresented debit and every
remainder; in T1, each token returns its maximum minus what was honored
from it, and an unpresented token returns in full whether or not any
copy of any claim survives, because the issuer knows what it issued.
**A claim presented late is rejected** — not discounted, not queued for
sympathy — and the merchant bears it, because finality for the payer and
a deadline that means something are the same thing. The merchant who
was genuinely unable to present for thirty days is the hard case this
rule chooses against, openly: the alternative is a payer whose money is
locked for as long as any terminal anywhere might reappear. A regulator
may move the number; it may not have both finalities.

### 11.4 Who loses, case by case

| Case | Merchant | Payer | Fund / issuer |
|---|---|---|---|
| Honest claim, in deadline | Paid from the purse | Loaded value reduced by the purchase; remainder refunded or reloaded | Untouched |
| Duplicate presentment | Paid once; duplicates rejected | Unaffected | Untouched |
| Two clones, both good faith, full purses | Both paid in full | Loses at most the loaded R$ 200, never the excess | Purse R$ 200, fund R$ 200 |
| Three or more clones, good faith | All paid in full | At most loaded value | Purse R$ 200, fund R$ 200, issuer the rest (three full clones: issuer R$ 200; five: R$ 600) |
| Fork, one merchant outside good faith | Good-faith merchant paid; the other paid only if its claim is canonical, otherwise rejected | At most loaded value | Fund covers good-faith excess only |
| Stale snapshot, caps breached, revoked credential in the snapshot held | Bears the excess; canonical value still honored from the purse | At most loaded value; no windfall | Untouched |
| Credential revoked, but after the merchant's snapshot | Good faith by definition; paid | See theft, below | Fund, then issuer |
| Stolen device, reported | Good-faith merchants paid | **Not decided by claim dates** (§19.9): spends are the payer's up to loaded value unless the issuer's own records — report time, snapshot distribution, presentment — establish the claim could only have been accepted after revocation should have arrived, in which case the issuer bears it. Consumer-protection law may be more generous; scheme rules may not be less clear | Issuer, where its records place the loss there |
| Debit, then refusal with waiver | Paid nothing; presenting anyway is documented fraud | Refunded early, on the waiver | Untouched |
| Debit, no acceptance, no waiver, never presented | Paid nothing | Locked until the deadline, then refunded in full | Untouched |
| Merchant disappears or terminal destroyed | Nothing, unless the payer's claim-plus-receipt is uploaded (§11.3) | Refunded at the deadline | Untouched |
| Claim presented late | **Bears it** | Refunded; finality | Untouched |
| Payer disappears | Paid from the pre-funded purse | Remainder to the account and thence to the estate by ordinary law; the scheme confiscates nothing | Untouched |
| Acquirer disappears | Presents through another acquirer or the operator's portal, on the signed claims and audit chain; the claim names the payee, not the acquirer | Unaffected | Untouched |
| Issuer fails | Paid from segregated loaded funds, which scheme rules place outside the issuer's estate (§15.3); fund for good-faith excess | Loaded value is segregated, not a deposit claim on a failed institution — a legal requirement of the design, not a hope | Fund; issuer absorption fails with the issuer, and the fund's aggregate limits are sized knowing it (§11.6) |
| T1 token spent on an invalid claim, or remainder stranded | Paid what was validly claimed, if anything | Remainder, or the whole token, at the deadline; the lock-up is the cost, declared | Untouched |
| Mode A, goods released without acknowledgment, envelope expired, rejected for funds, or too old for the window | **Bears it** — the priced risk of §3.7, labeled at the terminal before the choice | Not debited | Untouched. The fund is for offline value, never for unacknowledged transport |
| Mode A, received in time, core down | Queued with a hold (§11.5); paid on restoration, or released with notice at the queue limit | Funds held, then settled or released | Untouched |
| Fake merchant, colluding cluster (§21.3–§21.4) | The cluster is paid provisionally and pursued afterwards: liability of merchant and acquirer, delayed release above peacetime baselines, cluster limits | At most loaded value, and only for claims their device actually signed | Fund up to cluster limits; recovery from the cluster and its acquirer |
| Systemic secure-element compromise | Paid up to fund and issuer limits; **the residual is unallocated by this concept** and must be allocated by legislation in peacetime (§11.1) | At most loaded value | Exhausted, by hypothesis. Suspension and guarantee decay are the defense; money is not |

Goods-release rule, unchanged and named: Mode A is
zero-counterparty-risk **only** if goods are released on the settlement
acknowledgment. Conditional acceptance is communicated before, at the
terminal, and after — never an unqualified "approved".

### 11.5 When the core is down: what validity means

Transport validity was written as if settlement were the event at the
end of it. When the central settlement system is down, that reading
makes every envelope either immortal or worthless, and it is neither.
**`expires_at` and `payer_expires_at` bound first authenticated receipt
by the payer's institution, not settlement.** Three cases, no fourth:

1. **Received in time, core up:** settled or rejected at once (§19.8).
2. **Received in time, core down, institution up:** the institution
   verifies exactly as in §19.8, consumes the counter, places a **hold**
   on the funds, and queues the instruction with its receipt time. The
   acknowledgment carries a distinct result — *received and queued,
   not settled* — because a merchant told "approved" when the payee's
   institution has received nothing has been lied to by the scheme. On
   restoration the queue settles in receipt order, idempotency intact,
   without re-checking expiry: the envelope was in time, and the core's
   outage is not the citizen's defect. Funds, limits and revocation were
   decided at receipt and are not re-decided, with one exception —
   a legal order or a fraud suspension arising in the interval, handled
   as it would be for any held payment and disclosed to both parties.
   The queue has a limit, **7 days** (H): beyond it the hold is released,
   both parties are notified with the reason, and the payment must be
   made again. An indefinite hold on a poor household's balance, in the
   name of a core that may return next month, is a harm, not a
   precaution. A merchant who released goods on a queued
   acknowledgment held a named, smaller risk than no acknowledgment
   at all — the payer's funds existed and were held — and the terminal
   says exactly that, in those words' plain equivalent.
3. **Not received in time, for any reason** — mesh dead end, egress
   down, institution down, core down and no queue to receive it: the
   envelope expires. Validity does not extend because the reason was
   sympathetic; nobody can prove when an unreceived envelope was where,
   and an expiry that stretches on unverifiable claims is a replay
   window with a humanitarian name. This is the case Mode B and the
   offline card exist for, and the honest sentence is the one §1 already
   contains: if the core is down and nothing can receive, the mesh
   transports and queues with integrity where it can, and microvalue
   carries the rest.

An institution that is itself down cannot receive, hold or queue, and no
other participant may queue on its behalf with a hold on funds it does
not hold. A scheme-level store of encrypted envelopes, delivered when
the institution returns, is permissible transport — and changes no
deadline: receipt by a store is not receipt by the institution, and an
envelope that expires in the store expires. Declared, so that nobody
builds the store and markets it as settlement.

### 11.6 Invariants, conservation, disputes, and the fund rechecked

**Conservation, stated so it can be checked.** For every credential and
epoch, at clearing close:

- **I1.** Purse-honored + refunded to the payer = loaded value. No
  centavo of loaded value is created, destroyed, or left in a limbo
  account; there are no contingency fees to leak into (§15.3), and
  seigniorage on the float is a separate, published flow, never a
  deduction from a purse.
- **I2.** Merchant payment = purse-honored + fund-compensated +
  issuer-absorbed. There is no fourth source, and in a systemic event
  the shortfall is reported as a shortfall, not balanced by quietly
  paying merchants less than the table in §11.4 promises.
- **I3.** Each claim is paid at most once, each counter honored from
  the purse at most once, each token honored at most up to its maximum,
  and a claim is never both paid to a merchant and refunded to the payer
  from the same loaded value. Fork excess is paid from fund or issuer
  money, which is why I1 and a paid fork do not contradict each other.
- **I4.** No debit without a valid signature; no refund before the
  deadline without a waiver or merchant confirmation; no presentment
  after it. Finality has a date, in both directions.
- **I5.** Payer loss ≤ loaded value; merchant loss only for what was in
  the merchant's control (§11.1); blast radius per credential ≤ loaded
  value from the purse plus R$ 200 from the fund, with the issuer's
  absorption beyond that being a balance-sheet fact about the issuer,
  published in the post-episode accounting (§12).

Checked against §11.4: the honest case (R$ 80 spent of R$ 200: honored
80, refunded 120), the two-clone case (honored 200, fund 200, merchants
400, refunded 0), the three-clone case (200 + 200 + 200 = 600), the
unpresented debit (honored 0, refunded 200), the T1 token (R$ 50 token,
R$ 31 claimed, R$ 19 refunded) and the bad-faith excess (honored 200,
excess rejected, refunded 0) all satisfy I1–I3 exactly. The cases that
strain the invariants are the ones the table flags: systemic compromise
breaks no invariant but leaves I2's sources insufficient, which is
reported, not hidden; and an issuer failure moves issuer absorption onto
the fund, which is why segregated loaded funds are a legal requirement
and not an accounting preference.

Liveness: every claim ends settled, rejected with a reason, or refunded,
by a date certain; every hold ends settled or released; there is no
"maybe debited" state after the deadline, and before it the state has a
name and a date. Declared impossibility, unchanged: cross-merchant
double-spend of a cloned secure element cannot be prevented offline —
only bounded, detected, and now, at least, allocated without
contradiction.

**Disputes.** The signed claim proves the device authorized that amount
to that payee; it does not prove goods were delivered, and scheme rules
must not pretend it does. Payment finality and commercial dispute are
separate: a refund for undelivered goods is a new payment or a merchant
waiver before presentment, under ordinary consumer law, with the claim,
receipt, invoice and audit chain as evidence available to both sides.
Disputes over allocation — which branch was genuine, whether good faith
held, whether a theft report preceded acceptance — are decided on the
signed objects and the institutions' trusted-time records, within a
**60-day** dispute window after clearing close (H), after which records
are reduced under §19.10's retention rule. A party that has disappeared
is covered case by case in §11.4; a party that merely does not answer
loses nothing it was owed and gains nothing it was not, because every
outcome above is computed from signed objects and deadlines, not from
cooperation.

**The fund, rechecked against the final caps.** The caps did not move in
v0.5 — R$ 50 per transaction, R$ 200 loaded, T1 included for the reasons
in §20.5 — so the scenario arithmetic stands, and is restated with the
new loss order applied. Excess scenarios (chosen stress levels, not
observed compromise rates): neighborhood 40 excess full purses =
R$ 8,000; city 1,800 = R$ 360,000; regional 38,000 = R$ 7.6 million. With
the fund capped at one extra purse per credential, a two-clone event is
the fund's whole exposure per credential and deeper cloning lands on
issuers, so the fund's scenario need is at most the excess figures above
and typically less. The hypothesis target of **1.5% of loaded value** —
R$ 90 million on the central R$ 6 billion float (§15.2) — is 450,000
excess full purses, about 5.9 times the regional scenario's R$ 15.2
million two-episode provision, and 0.75% of gross capped exposure if all
60 million central-scenario purses were loaded to the R$ 200 cap rather
than the R$ 100 average. Read in the other direction, which is the
direction that matters: 10,000 cloned credentials cost the fund at most
R$ 2 million, 100,000 at most R$ 20 million, and the fund is exhausted
only at about 450,000 simultaneously cloned full purses in good-faith
hands — a number that describes a systemic event, at which point §11.1
item 4, suspension and legislation are the answer and a bigger fund is
not. Scenarios must still include the jamming-assisted staleness window
(§16): interference that forces Mode B also ages snapshots, so clone
exposure and snapshot age rise together, and guarantee decay is the term that
keeps that product bounded. A real operator replaces every stress level
here with its own fraud data; the structure — purse, capped mutual fund,
issuer, declared systemic residual — is the part this concept asserts.

## 12. Governance and activation

Named decisions: the scheme operator declares degraded mode — a
participant does not self-declare. Because a declaration cannot reach
an already-isolated area, activation is pre-delegated through a
pre-signed policy bundle verifiable offline, with objective triggers
(study values: ≥30 min without connectivity, valid bundle, trusted
time, revocation snapshot within the decay table), 72 hours as a renewal interval rather than a cliff, extension and sunset below, and anti-flapping hysteresis. Civil defense owns the
essentials list; the operator owns caps, queues and settlement. Mode
B suspension authority travels as signed queue-0 directive (§27.4). Exercises
are part of the design: quarterly tabletop, semiannual live, annual
national with a clone-and-core-failure red team — a degraded mode
never exercised does not exist. Loss allocation belongs in scheme
regulation, never in a consumer click-through; post-episode public
accounting is required. Privacy by design: relays unable to read amount, payer or payee (§19.7), no
category code in the envelope (a pharmacy category would leak
sensitive data), linkability as corrected in §19.10 (Mode B claims linkable for the life of the credential, not merely a load epoch),
minimum retention.

**Activation, extension and sunset.** v0.4 pre-delegated activation
through a signed policy bundle, because a declaration cannot reach an
already-isolated area — and then imposed an automatic 72-hour sunset,
which would have switched off offline payment in exactly the area that
was still isolated at hour seventy-three, on the authority of a clock.
A sunset is a guard against emergency powers that never end; applied
blindly to a flood, it is a second disaster with a schedule. The rule is
therefore split by what the area can actually know.

An area knows three things locally, without anyone's permission:
whether it has authenticated connectivity, how old its revocation
snapshot and policy bundle are, and what time its trusted clocks say.
Authenticated connectivity means a mutually authenticated session with
the acquirer, the operator or a certified gateway acting for them — not
a captive portal, not a signal bar, not an unauthenticated network that
answers. Everything below is decided on those three facts and on signed
objects; nothing requires news from outside.

1. **Activation** is as in v0.4: objective triggers in the pre-signed
   policy bundle (study values: at least 30 minutes without authenticated
   connectivity, a valid bundle, trusted time, a snapshot inside the
   decay table), with anti-flapping hysteresis. The operator declares
   degraded mode where it can be heard; the bundle pre-delegates where it
   cannot.
2. **Seventy-two hours is a renewal interval, not a cliff.** Where the
   operator can be heard, a declaration expires in 72 hours unless
   renewed, and renewal is a named, logged, publicly accounted decision
   — the guard against a permanent emergency, applied where a decision
   maker exists. Where the area is still isolated at the interval's end,
   degraded mode **extends locally for a further interval**, automatically,
   each extension logged in the terminal's audit chain with the facts that
   justified it, and with caps governed not by the extension count but by
   snapshot age: the guarantee decay of §28.2 — full guaranteed aggregate to 24 hours, 50% to 72, eligible outlets only at 25% beyond (H), transaction and purse caps unchanged, because halving a basket does not halve a cloned purse. An isolated area thus gets
   poorer, narrower payment the longer it is alone — which is the truth
   of its situation — instead of full payment until an arbitrary hour and
   none after it.
3. **The hard stop exists and is named.** A revocation snapshot older
   than **14 days** (H), an expired policy bundle beyond its own grace, or
   the loss of trusted time ends new Mode B acceptance, however isolated
   the area remains. Fourteen days of unrevocable credentials is the point
   this concept stops defending; beyond it the instruments are the offline
   card on issuer credit, cash, and rationing (§14, §22), and a scheme that
   will not name such a point has not bounded its loss, only postponed
   admitting it. Mode A transport and carriage continue past the hard
   stop, because moving encrypted envelopes risks no one's purse; claims
   already accepted remain presentable (§11.3); nothing already owed is
   cancelled by a clock.
4. **Sunset bites on reconnection or stand-down.** On authenticated
   reconnection stable for **60 minutes** (H, the anti-flapping term), or
   on a signed stand-down or suspension policy however it arrives —
   including by mesh, as queue-0 traffic (§27.2) — new Mode B acceptance
   ends after a **6-hour** grace (H) for queues and checkouts in progress,
   presentment begins (§11.3), snapshots and bundles refresh, and Mode A
   drains its queue before standing down. A stand-down signed by the
   operator overrides local extension always, including in an area that
   believes itself isolated: pre-delegation is a loan of authority, and
   the signature that lent it can recall it. What a stand-down cannot do
   is arrive by magic; an area that receives nothing extends under rule 2,
   and the post-episode accounting (§12) reconciles what was done under
   pre-delegation, extension by logged extension.
5. **Flapping is a cost, priced.** An area whose connectivity returns for
   an hour a day will spend its grace periods and hysteresis budgets
   exactly as designed, and the design prefers it stay in degraded mode
   with fresh snapshots — each reconnection refreshes revocation and
   resets guarantee decay, which is worth more than a formal exit and re-entry.
   Exercises (§12) must include the flapping case and the
   still-isolated-at-sunset case by name, because both are more likely
   than the clean outage of the diagrams.

## 13. The world compared, by parameters

Offline payment is not one machine. At least five are in production,
pilot or preparation, and they differ in the economically relevant
respect: who decides, when, against whose money, and what caps the
loss. (i) **Local chip authorization** — the card chip and terminal
decide offline under a per-transaction floor and an accumulated chip
limit that the chip itself tallies; physical card and PIN; the issuer
bears qualifying risk. (ii) **Deferred authorization** — the terminal
stores the sale and the issuer decides only after reconnection; no
chip parameters are needed, so already-issued cards and card-based
mobile wallets can work, but no chip tallies an accumulated cap and
the merchant bears rejection risk unless loss sharing was agreed in
advance. (iii) **Stand-in processing** — a scheme or processor answers
for an unavailable issuer; it still needs a connection to that scheme,
so it covers issuer failure, not access failure. (iv) **Pre-funded
stored value** — value loaded online into secure hardware and spent
offline. (v) **Hardened physical points and cash.** Earlier drafts of
this document called (i) "deferred authorization"; that was wrong,
and the distinction matters because (ii) is cheaper to switch on and
harder to cap (§22).

Holding limits are not offline limits, a floor limit stated as a
minimum is not a cap, and a documented function is not evidence of
use. Cells the operator does not publish say so.

| System | Status | Hardware required | Caps (offline, unless stated) | Settlement | Transport without internet? | Double spend / excess, how bounded | Source + date |
|---|---|---|---|---|---|---|---|
| Sweden, offline chip cards + cash law | Production from 1 July 2026 (food, pharmacy, fuel; disruptions up to 7 days) | Physical chip card + PIN; terminal storage up to 7 days; contactless/phone not covered | Floor **at least** SEK 2,000/transaction at essential outlets (a minimum); accumulated chip limit at least one week of household essentials, amount agreed per issuer — exact amount not published; applies to cards issued from 1 July 2026 onwards. Cash duty: staffed grocery/pharmacy tills, up to 0.1 price base amount (SEK 5,920 in 2026, secondary), max 25 coins, exceptions | Stored, cleared on reconnection; issuer risk within rules | No — local acceptance only | Chip tallies accumulated limit, reset online; PIN; essential scope | Primary: Riksbank memo 3 Oct 2025 https://www.riksbank.se/globalassets/media/nyheter--pressmeddelanden/pressmeddelanden/2025/251003/memo---increased-possibilities-to-make-offline-card-payments-in-sweden.pdf ; Riksbank 1 July 2026 https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/press-releases/2026/offline-card-payments--the-options-are-now-expanding . Cash act detail secondary (no primary URL retrieved) |
| Denmark, card contingency (deferred) + local authorization outside it | Production: most nationwide supermarket chains by Apr 2026, pharmacies through Q3 2026; at least a week | Deferred: any Danish-issued card of the three widely used brands, **physical or card-based mobile wallet**; terminal storage (busiest stores may not hold a full week). Local: physical card + PIN | Deferred: merchant-set terminal amount limits — national amount not published; **no accumulated chip cap**. Local: national card DKK 20,000 spending limit; other brands DKK 1,000–1,500 / 3,000–5,000 bands in the primary chart; 80% of adults hold a locally authorizable card | Deferred: sent for authorization on reconnection, settled if approved; merchant rejection risk, pre-agreed loss sharing if socially critical. Local: processed on reconnection | No | Deferred: not prevented by chip; bounded by terminal limits, goods scope, loss sharing, re-submission. Local: chip tally | Primary: Danish Payments Council / Danmarks Nationalbank status report 13 Apr 2026 https://www.nationalbanken.dk/media/sggbyhnf/status-of-the-card-payment-contingency-measure-in-denmark.pdf |
| Norway, domestic card backup | Production; extended version since 2021; longer extension proposed, not adopted in sources found | Physical domestic card at staffed terminals; mobile-wallet cards not yet covered (secondary summary) | Settlement guarantee first 6 hours; essential chains may agree up to 7 days; manual cover check above NOK 2,500 (secondary); accumulated cap not published | Guaranteed within the window/conditions, cleared later | No | Guarantee window, manual check threshold, essential scope; chip tally not established in sources found | Primary for existence/week: Norges Bank Financial Infrastructure Report 2025 https://www.norges-bank.no/contentassets/0914990afd9743259cca1c48d544d2ef/fi_2025_eng_web_2145.pdf and 2026 https://www.norges-bank.no/contentassets/2f267ab035a6412b8c88f16e5ba52180/financial-infrastructure-2026.pdf?v=09062026224818 ; 6 h/NOK 2,500 detail secondary |
| Estonia, offline card exercise | Live exercise 10–11 June 2026, six shops, one hour; crisis solution, fixed shop network | Physical bank card + PIN; contactless phone/watch did not work | "Certain limits" — amounts not published | Not published in the release | No | Limits + fixed network; mechanism detail not published | Primary: Eesti Pank 11 June 2026 https://www.eestipank.ee/en/press/eesti-pank-and-large-supermarket-chains-ran-exercise-making-card-payments-when-there-no-network-11062026 |
| An international card scheme, Europe offline requirement | Announced Oct 2026; newly issued cards from Feb 2027, new/replacement terminals from May 2027 | Chip card (insert + PIN in reporting); enabled terminal | Up to €200/transaction set in advance by the issuer; accumulated limit issuer-set, not published | Submitted for clearing on reconnection | No | Chip-held limits | Primary (scheme): https://www.mastercard.com/news/europe/en/newsroom/press-releases/en/2026/mastercard-offline-payments-europe/ |
| UPI Lite / Lite X (India) | Lite in production; Lite X NFC offline launched 2023, current adoption not published in sources found | Phone; Lite X needs NFC on both devices (secondary) | Primary: UPI Lite ₹1,000/transaction, ₹5,000 total at any time from 4 Dec 2024; general offline framework ₹500/₹2,000. Lite X-specific ₹500/₹2,000/₹4,000-day and 4-day reconnection: **secondary only, possibly pre-enhancement — not quoted as current** | On-device balance; replenishment online only; reconciliation on reconnection | No — proximity transfer, no relay to live settlement found in primary sources | Pre-funded on-device balance, low caps, online replenishment; hardware enforcement detail not published in sources found | Primary: Reserve Bank of India framework updated 4 Dec 2024 https://m.rbi.org.in/scripts/RTGS_Notification.aspx?Id=12215 |
| Digital euro, offline modality | Preparation; political agreement 10 Dec 2026, not yet law; 12-month pilot planned H2 2027, no issuance date set | Secure chip in phone or smart card; pre-funded offline balance; NFC tap | Offline limit **not published/set**; ~€3,000 discussed is a holding limit, exact limit not set | Device-to-device offline; funding/defunding checked by providers | No relay design found | Secure hardware + limits; residual double-spend risk acknowledged in literature | Primary: ECB letter on the first progress report, 2 Dec 2026 http://www.ecb.europa.eu/pub/pdf/other/ecb.mepletter261209_Lalucq~43152009db.en.pdf ; political-agreement detail secondary https://www.fintechpro.com/news/eu-digital-euro-agreement-december-2026 |
| e-krona (Sweden) | Technical pilot concluded Oct 2023, platform shut down; no issuance decision | Phase 4: card instrument, balance+transactions stored; shadow wallet online | Pilot limits not quoted here — not verified in primary text opened (a secondary SEK 3,000/5-payments figure was **not** confirmed; do not use) | Actual e-kronas never leave the online system; ownership changes on synchronization | No | Reserved shadow-wallet balance, card security, boundaries | Primary: Riksbank Phase 4, Mar 2024 https://www.riksbank.se/globalassets/media/rapporter/e-krona/2024/e-krona-pilot-phase-4.pdf ; https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/notices/2024/the-e-krona-pilot-phase-4-offline-payments-with-e-krona/ |
| Sand Dollar (Bahamas) | Production CBDC since Oct 2020; offline **documented**, field use not evidenced in sources found | Authorized wallet (phone); offline hardware requirement not published | Offline preset amount **not published**. Holding tiers B$500 / B$8,000, monthly B$1,500 / B$10,000 — holding/transaction tiers, not offline limits | Wallets update on reconnection (documented) | No | Preset value (documented); enforcement detail not published | Secondary/academic: https://www.ie.ufrj.br/images/IE/TDS/2025/TD_IE_002_2025_TIGRE_PAULA.pdf ; https://afi-global.org/opinion/central-bank-digital-currency-lessons-from-the-bahamas/ |
| DCash (Eastern Caribbean) | **Discontinued**: pilot Mar 2021–12 Jan 2024; successor suspended 13 Feb 2026 in favor of fast payments | Mobile wallet | Pilot wallet bands reported secondarily; offline caps: not applicable/not published | Real-time in pilot (secondary) | No; offline was a successor requirement | n/a | Secondary: https://www.lacaribenanews.com/cdb-eccu-fast-payments-ai-capital-markets-dcash-suspended-2026/ (kept only to prevent citing it as offline precedent) |
| eCedi (Ghana) | Pilot 2022 (about four months, secondary), report Oct 2024 (secondary); no launch date found as of late 2026 | Offline leg: smart cards at merchants, no network; also phone apps | Not published in sources found | Sync after offline payments; detail not published | No | Secure card chip (design intent, secondary) | Secondary: https://ghana-crypto.org/e-cedi (participant count not primary-traced and not quoted) |
| e-CNY (China) | Pilot at scale / operational in pilot areas; status wording varies | Hardware wallets: IC/NFC cards, SIM, wearables; dual-offline NFC | Offline limit not published in sources found; ¥2,000/¥5,000/¥10,000-class figures are wallet-tier limits, operator-varying | Post-synchronization reconciliation (secondary) | No relay found | Secure hardware, tier limits, reconciliation, liability rules (secondary) | Secondary/academic: https://www.ie.ufrj.br/images/IE/TDS/2025/TD_IE_002_2025_TIGRE_PAULA.pdf |
| Ukraine, Power Banking | Production under war since Dec 2022; more than 2,400 branches reported Mar 2026 (secondary); primary-adjacent 2023: more than 2,370 in about 390 towns | Branch: alternative power, backup communications (incl. satellite in reporting), enhanced cash, extra staff | Not a per-payment offline cap system in sources found | Normal banking where backup link works; cash otherwise | No — hardened points, not mesh | n/a (online-over-backup or cash) | https://www.europeanpaymentscouncil.eu/news-insights/insight/payments-wartime-story-national-bank-ukraine (central-bank account, 2023); 2,400/2026 secondary |
| Pix proximity offline (Brazil, announced) | In development, announced Nov 2026; no public date, rule or limits found | NFC phone, chip card, tag or wearable (reported) | Not published | Not published; reporting indicates payer device may be offline while terminal may still need connection — **do not state as settled design** | No mesh announced | Not published | Secondary: https://emprestimofacil.com/pix/pix-offline/ |
| Cash | Production everywhere, receding acceptance | Notes/coins, change, deposit chain | Sweden duty cap above; otherwise jurisdiction-specific | Bearer, immediate | Physical carriage only | Counterfeit risk, not double spend | §15.1.5; Sweden row |

Excluded as not comparable: cross-border wholesale CBDC platforms
(online by design), stand-in processing as an *access* fallback (needs
scheme connectivity), and satellite backhaul alone (hardens points).

What the table does to this concept, plainly: Denmark removes the
cleanest version of two mesh arguments. A phone-only customer is not
necessarily stranded — deferred authorization can accept a card-based
mobile wallet with no chip parameters — and a country whose chips are
online-only is not necessarily facing mass reissue, because deferred
authorization works on cards already issued. What deferred
authorization cannot do is cap accumulated spend in the instrument,
tell the merchant the payment settled, or refill any limit during the
outage. That, not "phones", is the remaining mesh claim (§13.1, §22).

### 13.1 The differential, searched — method and negative result

**Question.** Does a production or pilot system transport a retail
payment *order* for a national instant-payment rail through third-party
relays that cannot read amount, payer or payee, to live settlement,
as a planned degraded mode?

**Method (2026-12-17).** Web search, English and Portuguese, over
central-bank/operator/scheme sites returned by search, academic
indexes returned by search (arXiv and journal hosts), and open project
pages. Query families: "offline mesh payment LoRa POS deferred
settlement relay instant payment"; "Bitcoin transaction mesh Bluetooth
LoRa gateway signed transaction relay"; "CBDC offline payment relay
third party mesh network transport payment order"; "BIS offline CBDC
double spending secure element"; plus the per-system primary searches
behind the table above. Inclusion: retail payment, third-party relay
or mesh transport, settlement or deferred settlement. Exclusion:
messaging-only meshes, online-only platforms, marketing without a
described mechanism. This is a documented search, not a patent search,
not a classified-program search, and not exhaustive in languages other
than English and Portuguese.

**Closest things found.** (a) Open cryptoasset relays: signed
transactions fragmented over LoRa/Bluetooth mesh to an internet
gateway, confirmations sometimes returned — real prior art for the
transport mechanism, no national rail, no merchant acceptance regime
(secondary survey https://nodestar.net/money-over-mesh.html).
(b) Simulated instant-rail mesh demos: an encrypted payment instruction
gossiped phone-to-phone to a bridge phone, backend dedup by ciphertext
hash, exactly-once settlement, with the honest label that the receiver
holds an IOU until a bridge connects and the mesh is simulated
(https://meshpay.furqankhan.dev/how-it-works ;
https://upi-without-internet-2-0.vercel.app/). (c) A Feb 2026 defensive
publication describing ecash tokens relayed between merchant terminals
over short-range radio mesh with deferred batch settlement
(https://archive.org/download/plaza-whitepaper/plaza-whitepaper.pdf).
(d) Hackathon LoRa payment prototypes with a gateway and prototype
backend (https://devpost.com/software/meshpay). (e) Academic offline
CBDC protocols: point-to-point secure-hardware payments, counters,
collect/transitivity — edge settlement, not relay to live settlement
(https://arxiv.org/abs/2012.08003). (f) A commercial mesh-plus-state-
channel CBDC proposal (2021) without production evidence found
(https://smartmesh.io/2021/08/06/smartmesh-offline-payment-with-cbdc-in-extreme-weather/).

**Negative result, with its method attached.** Searching as above on
2026-12-17, we did not find a production or regulator-piloted system
that relays opaque retail payment orders through third-party terminals
and phones to live settlement on a national instant rail as its planned
degraded mode. That is not a claim of absolute novelty: the transport
mechanism, encrypted-instruction gossip, exactly-once bridge settlement
and POS-mesh relay all exist in open experiments and demos named above.
The defensible claim is only integration — caps, activation, loss
allocation, exercises and a card baseline around that mechanism — and
even that claim expires the day a better search or a real pilot appears.
Measurements that would refute Mode A remain: rarity of partial
connectivity in real incidents, real relay density and background-relay
viability, merchants refusing release without acknowledgment, and
deferred card authorization proving good enough that live settlement
during an outage is worth little.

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
  meter, band diversity, physical carriage, detection with backoff.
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
- **Cost and who pays:** allocated in §15 with public anchors, labeled
  hypotheses and a named payer per line — operator from seigniorage,
  volume-proportional resilience levy on participants, pre-funded
  risk-adjusted guarantee fund, state for gateways and inclusion
  cards, no citizen fee and no merchant surcharge; rejected
  alternatives on the record. Central hypothesis ~R$ 1.39 per
  inhabitant/year — national components (scheme, participants, cards)
  plus a **named-district** fixed backbone, divided by 213 million
  inhabitants as a cost-sharing denominator, not a coverage claim
  (§15.2) — and ~R$ 4.21 all-in once the float's opportunity cost is
  counted, which dominates. Purchased backbone coverage of 10,000 km²
  instead of named districts would be ~R$ 2.30 per inhabitant/year for
  the system, ~R$ 5.12 with the float (H, §15.2). Not a budget: §15.7
  names the operator-held numbers still missing.
- **Adoption before the crisis:** pre-funding is still the weak point,
  and §15.4–§15.6 specify the design against it — consented auto-top-up
  (R$ 100 default, R$ 200 cap, never credit, idle value returned),
  inclusion card, peacetime no-signal use, published readiness metrics
  with fixed denominators. Sweden requires no pre-funding, but it does require carrying the physical card and remembering the PIN — exactly what Estonia's exercise found young customers had not done; Sand Dollar documents the offline function without evidence of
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
Europe, sourced in §24), debate is not a program (Taiwan: dual-offline money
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
   budgets, *after* accounting for synergies and cost mutualization; an
   earlier industry study without those synergies reached €18 billion
   (ECB, *A view on recent assessments of digital euro investment
   costs*, 10 Oct 2025,
   http://www.ecb.int/euro/digital_euro/timeline/profuse/shared/pdf/ecb.deprep251010_a_view_on_recent_assessments_of_digital_euro_investment_costs_for_the_euro_area_banking_sector.hu.pdf;
   ECB Eurogroup stocktake, 12 Nov 2025,
   https://www.ecb.europa.eu/euro/digital_euro/timeline/profuse/shared/pdf/ecb.dep251218_Eurogroup_meeting_Digital_euro_stocktake.en.pdf).
   Three lessons transfer: participant cost is a multiple of central
   cost; mutualization (shared providers, build once per technology
   stack, not once per licence) moves the total by a factor of three or
   more; and a central bank paying its own share from seigniorage, as
   with banknotes, is established practice. Pix Mesh is far smaller in
   scope — no new money, no new accounts, no acceptance mandate for
   e-commerce — so these figures bound, they do not scale linearly.
3. **Offline on existing hardware can be near-marginal — when the
   hardware already does it.** Sweden's expanded offline chip-card
   payments for essentials, agreed in October 2025 and in force from
   1 July 2026, rest on existing card-chip offline authorization; the
   central bank stated it did not expect extensive costs for networks,
   issuers or merchants, while noting recoding or card replacement in
   some cases, and credit losses on offline purchases fall on the card
   issuer under the agreement (Sveriges Riksbank, memo of 3 Oct 2025,
   https://www.riksbank.se/globalassets/media/nyheter--pressmeddelanden/pressmeddelanden/2025/251003/memo---increased-possibilities-to-make-offline-card-payments-in-sweden.pdf;
   press release of 1 July 2026,
   https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/press-releases/2026/offline-card-payments--the-options-are-now-expanding;
   cost statement reported Oct 2025,
   https://swedenherald.com/article/offline-contactless-payments-coming-by-next-summer).
   Honest reading: Sweden bought *local chip authorization on issuer
   credit* (deferred authorization is Denmark's different machine, §13/§22) with machinery already in the chip. Pix Mesh Mode B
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
   Published fee schedules for payment-terminal security programs
   list submission and listing fees in the low thousands of US dollars
   per device model (published fee schedule of a payment-terminal
   security program, accessed Dec 2026,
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
  mutualization lesson (§15.1.2) is adopted as a requirement: a
  reference implementation of the envelope, policy-bundle and
  deferred-clearing logic, a public conformance test harness, and
  certification of stacks, with participants configuring rather than
  re-inventing.
- **LoRa gateways are sparse public furniture, not a network build.**
  §9 showed a capital does not close over LoRa. Gateways belong at
  civil-defense, health and municipal points in isolation-prone areas,
  in the thousands, not on every street. (§18.3's 50–100 egress points
  for a 500k city are mostly *surviving* connectivity — fiber,
  satellite, another carrier — not purchased gateways; confusing the
  two would inflate this line by an order of magnitude, and an outage
  with no surviving egress is exactly the clean-circle case §18.3
  assigns to Mode B, carriage and LoRa trickle.)

One-off build, **hypothesis, central scenario** (basis in parentheses):

| Actor | What is actually bought | Central (R$ M) |
|---|---|---|
| Central bank / scheme operator | Scheme rules, policy-bundle PKI and signing ceremony, deferred-clearing and guarantee-fund module beside the existing rail, conformance harness, exercise program design (basis: a module beside a rail whose whole central IT cost recovery is ~R$ 80 M/yr, §15.1.1; far below a full-CBDC centre, §15.1.2) | 80 |
| Participants (mutualised) | Wallet/purse provisioning, attestation, auto-top-up, offline verification, deferred presentment, fraud and dispute handling, app UX. Hypothesis: 50–150 distinct stacks × R$ 1–4 M, plus configuration/testing across ~900 participants | 350 |
| Acquirers / terminal estate | Relay and offline-acceptance firmware per model/stack, laboratory certification and re-test, over-the-air rollout. Hypothesis: 20–60 stacks × R$ 0.5–2 M. No hardware | 60 |
| Public gateways | Hypothesis: 2,000–10,000 LoRa/fixed gateways × R$ 2,000–8,000 installed with backup power, repriced in v0.5: a 500k city needs 11 SF7 areas at 5% occupancy, not v0.4's roughly seven (§5), so the central line scales 30 × 11/7 ≈ 47 | 47 |
| Fixed backbone | A requirement, not a preference: background phones at 10–15 hops do not reliably answer inside a checkout (§9), so districts where Mode A is claimed need powered fixed relay points. **20,000 purchased gap-filling points (H) on top of firmware-enabled POS/routers** — enabled nodes are the terminal-firmware line above, bought points are this line, and the two must never be conflated. Hypothesis: 20,000 × R$ 2,500 installed central (range 10,000 × R$ 1,500 = R$ 15 M to 30,000 × R$ 4,000 = R$ 120 M, H). At §18.2's 16–28 fixed nodes/km² (300 m links) the bought points alone cover 20,000/28 ≈ 714 km² to 20,000/16 = 1,250 km²: **a named-district program, not national coverage** (denominator below) | 50 |
| Inclusion cards | Hypothesis: 10 million offline cards × R$ 20 delivered (chip card, personalization, distribution and enrollment dominate; the plastic is the cheap part). Riding existing benefit/social cards lowers this. 10 million is a first tranche, not the whole excluded population of §15.1.8; mass issue is in the high scenario | 200 |
| Communication, training, audit | Merchant and citizen communication that acceptance is conditional (§11), support scripts, independent security review, first exercises | 60 |
| **Total one-off** | over a 3–4 year build (780 − 30 + 47 + 50) | **~847** |

Recurring, **hypothesis, central scenario**: central operation, PKI,
policy bundles and exercises R$ 25 M/yr; participant maintenance,
support and fraud operations R$ 70 M/yr (~20% of their build);
terminal firmware and re-certification R$ 20 M/yr; gateway maintenance
and connectivity R$ 16 M/yr (10 × 11/7, rounded) and fixed-backbone maintenance R$ 10 M/yr (H, 20% of its build); card replacement 10 M cards / 5 years ×
R$ 20 = R$ 40 M/yr; exercises, audit and communication R$ 20 M/yr;
guarantee-fund administration and expected ordinary losses R$ 10 M/yr
(capital is separate, §15.3). **Total ~R$ 211 M/yr**, plus the build
amortized over ten years (R$ 84.7 M/yr) = **~R$ 296 M/yr all-in** (hypothesis, central: national components plus the named-district backbone below). The v0.5 increase is not inflation of scope: it is v0.4's gateway count and phone-latency claim corrected, and a district that does not buy the backbone must not claim checkout-scale Mode A there.

**The backbone's denominator, stated because v0.5 priced it without one.**
Enabled is not bought. Firmware-enabled POS terminals and shop routers
cost the acquirer line above and may, district by district, already reach
§18.2's density — 16 fixed nodes/km² for bare percolation at 300 m, 28
for robust mean degree — but no public census says where they do (§20.4),
and a claim may not rest on a census nobody ran. What the central
scenario **buys** is therefore the only coverage it may claim outright:
20,000 gap-filling points ÷ 28–16 nodes/km² = **~714–1,250 km² of named
districts** — at §18.3's hypothesis of a 500k city in 100 km²
(5,000 inhabitants/km²), roughly seven to twelve such cities' worth of
area, or ~3.6–6.3 million inhabitants at that density, chosen as
isolation-prone districts rather than whole cities in practice.
Districts outside the named program do not claim checkout-scale Mode A;
they get the card baseline, Mode B, carriage and whatever enabled nodes
happen to do, unclaimed. A larger claim requires counting enabled nodes
in that district, in peacetime, and publishing the count (§15.6) — or
buying the difference, at the arithmetic that follows.

Purchased coverage scales linearly and is priced here so no reader has
to guess (all H, R$ 2,500 per installed point, maintenance 20% of build
per year as above): **R$ 40,000–70,000 per km²** (16–28 × R$ 2,500), i.e.
R$ 40–70 M one-off per 1,000 km². A **10,000 km² purchased-coverage
scenario** — one hundred 500k-city areas at §18.3's density, ~50 million
inhabitants at that density, still not the whole country and not labeled
as it — is 160,000–280,000 points and **~R$ 400–700 M one-off** for the
backbone alone. Substituting the robust end (280,000 points, R$ 700 M,
R$ 140 M/yr maintenance) for the central backbone line: one-off
847 − 50 + 700 = R$ 1,497 M, recurring 211 − 10 + 140 = R$ 341 M/yr,
all-in 1,497/10 + 341 = **~R$ 491 M/yr, ~R$ 2.30 per inhabitant/year**
(213 M), and ~R$ 5.12 with the central float below. At the percolation
end (160,000 points) the same substitution gives ~R$ 401 M/yr, ~R$ 1.88
per inhabitant, ~R$ 4.70 with the float. What a country calls "national"
purchased coverage is a policy choice of how many square kilometers of
named districts to buy; this document supplies the price per square
kilometer and refuses to baptize any of these scenarios as the country.
Gateways scale with the same choice and are not re-derived here: the
2,000–10,000 gateway hypothesis belongs to the named-district program,
and a 10,000 km² program must re-price gateways, siting and power with
it — the backbone-only substitution above is a floor for that scenario,
declared as one.

Sensitivity, same arithmetic, only the hypotheses moved:

| Scenario | One-off | Recurring/yr | All-in/yr (build/10 + recurring) | Per inhabitant/yr (213 M, §9) | Per Pix transaction (80 bn, §9) |
|---|---|---|---|---|---|
| Low: high mutualization, cards ride existing programs, few gateways | R$ 350 M | R$ 90 M | R$ 125 M | **R$ 0.59** | 0.16 centavo |
| Central: national components + named-district backbone (~714–1,250 km² bought) | R$ 847 M | R$ 211 M | R$ 296 M | **R$ 1.39** | 0.37 centavo |
| Purchased coverage 10,000 km², robust density (H; backbone substitution only, a floor — see above) | R$ 1,497 M | R$ 341 M | R$ 491 M | **R$ 2.30** | 0.61 centavo |
| High: weak mutualization, mass card issue, partial terminal remediation, heavier support | R$ 2,000 M | R$ 450 M | R$ 650 M | **R$ 3.05** | 0.81 centavo |

Read against the anchor: the central scenario costs about 3.7× the
central rail's own cost-recovery fee per transaction (0.37 vs 0.10
centavo), which is the correct order of magnitude for "the edges are
where the money is", and about R$ 1.39 per inhabitant per year (hypothesis, central, named-district backbone; R$ 2.30 in the 10,000 km² purchased-coverage scenario). The per-inhabitant figure divides by the whole population because the levy would; it never means the whole population is covered by bought backbone. These
are planning hypotheses with a stated basis, not measurements; the
low scenario now means fewer districts claim Mode A at all, not the same coverage cheaper; the high scenario exists precisely because participant integration
estimates in every comparable program (§15.1.2) have been the
contested number.

**The largest cost is not in that table, and hiding it would be
dishonest: the float.** Pre-funded purses are citizens' money sitting
still. Central hypothesis: 60 million loaded purses × R$ 100 average =
R$ 6 billion loaded. At a **hypothesis** of 10%/year opportunity cost
(declared, not a forecast of any policy rate), that is **R$ 600
M/yr — more than twice the entire system cost** — R$ 2.82 per
inhabitant per year, borne by purse holders. Low case (40 M × R$ 50 ×
8%) is R$ 160 M/yr; high case (100 M × R$ 150 × 12%) is R$ 1.8
billion/yr. Total social cost, central: R$ 296 M + R$ 600 M =
**~R$ 896 M/yr, ~R$ 4.21 per inhabitant per year** (hypothesis, central, named-district backbone). This is exactly
the cost of cash in a wallet, made visible. Consequences adopted in
§15.4: a low default target, no encouragement to load the maximum,
instant unload while online, automatic return of idle value, and the
float held so that its seigniorage funds the scheme rather than
becoming an unpriced gift to intermediaries. Any version of this
concept that quotes only the R$ 1.39 — or quotes it without "named districts" attached — is advertising, not engineering. With the float, the 10,000 km² purchased-coverage scenario is ~R$ 491 M + R$ 600 M = ~R$ 1,091 M/yr, ~R$ 5.12 per inhabitant per year (H).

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
   together, not independently. The fund's exposure is capped at R$ 200 per credential per episode as well as in aggregate; good-faith excess beyond the fund is absorbed by the issuer that provisioned the compromised credential (§11.1), and the systemic residual beyond both is allocated by legislation in peacetime, never discovered by merchants in a crisis.
4. **Gateways and inclusion cards: the state**, through civil defense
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
  inclusion, wrong for participant integration: it socializes the cost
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
Sweden requires no pre-funding (it lends), though it does require the physical card and the PIN; a pre-funded purse must earn the same absence of pre-funding effort by automation, within consent.

**Consent.** Explicit opt-in, once, in plain language, separate from
account opening boilerplate: what the purse is, that the money leaves
the spendable account balance, that it earns nothing (§15.2 float,
stated to the user, not only here), the caps, and how to unload. No
silent enrollment, no pre-ticked box, no dark pattern; but the offer is
made at moments of attention — app update, first payment in a
low-signal area, civil-defense exercise campaigns — not buried in a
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
   epochs, 90-day credential rotation and **35-day T1 token life**
   (§10, §20.5) renew automatically while online; a T1 purse offline
   past 35 days is expired tokens, not a purse, and the shorter life
   is the priced cost of the profile with no clock in hardware. Value on an expired credential is not lost: after the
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
and pretending otherwise would be the false promise §1 refuses. The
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
   the measurement program: real relay density, real acceptance,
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
- **Settlement integrity:** deferred claims honored, rejected with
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

Additional v0.5 readiness metrics, same denominator discipline: eligible-outlet coverage by district (§27.1), snapshot size and age distribution, policy-bundle age, gateway and fixed-backbone availability, and measured useful channel occupancy S where LoRa is claimed (§19.6) — S is a hypothesis until measured.

### 15.7 Adversarial pass on this section

- **"Your central scenario is invented."** Partly true, and labeled:
  the anchors are public (§15.1), the unit costs are hypotheses with
  bases, and the range is a factor of five. What the section claims is
  the *structure* — edges dominate, mutualization decides, float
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
  provisioning and generous acceptance. Defenses: risk-adjusted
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
  it is quantitative: ~R$ 4.21 per inhabitant per year all-in (hypothesis, central:
  national components plus named-district backbone, §15.2; ~R$ 5.12 in
  the 10,000 km² purchased-coverage scenario), for insurance against episodes whose frequency
  nobody can state honestly. Against it: cash insurance also costs
  (§15.1.5), the peacetime no-signal use (§15.5.1) returns value
  daily, and the default target can be lowered if a society prices
  the insurance differently. This specification does not prove the
  premium is worth paying; it makes the premium visible, which is the
  precondition for a democratic decision about it.

### 15.8 What this closes, and what belongs to the world after it

Closed at concept level: cost allocated by actor with public anchors
and labeled hypotheses; a named payer for every line, with rejected
alternatives; cost per inhabitant and per transaction with
sensitivity, float included; auto-top-up specified with consent,
triggers, caps, insufficient-balance behavior, expiry and idle
return; inclusion by card; peacetime adoption and published readiness
metrics. §14 points here for both objections, with the residuals
below declared rather than closed by assertion.

Post-concept limits, never gates (§26), because only the operator,
participants and a legislature hold the answers: real integration and fleet-updatability costs;
secure-element penetration; the legal form of the levy, the segregated
float and its seigniorage; whether a social-policy card load exists;
which districts are named for bought backbone and how many square
kilometers a country chooses to buy (§15.2 prices the square
kilometer; it does not choose the map); and the political decision
that the insurance premium in §15.7 is worth paying. None of these is a reason to leave the concept's own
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

Reading: **distance is the defense, in both directions.** A handheld
jammer reliably denies normal mesh hop lengths (10–30 m) within a few
tens of meters — one shop, one queue, one street corner. It does not
reliably deny a deliberate 1 m transfer, and it does nothing at all
beyond a few hundred meters or through several walls. Raising BLE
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
is only ~4 dB above the signal — inside SF9 tolerance in this jurisdiction (SF10 keeps the physics but is not Mode A transport, §19.6) (SF11/SF12 are not usable at 125 kHz under the 400 ms dwell, §5 — the jamming margin v0.3 claimed from them does not exist here)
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
brutal data rate: a 334-byte envelope needs 3 fragments at 125 bytes
and ~8.2–16.5 s of airtime at 325–162 bit/s before overhead (H arithmetic:
334×8/325 ≈ 8.2 s; 334×8/162 ≈ 16.5 s). It is an essentials trickle under fire, never
volume.

**Military density.** Vehicle/airborne electronic warfare is a
different regime: hundreds of watts to kilowatts, directional antennas,
protocol-aware and adaptive. Public lessons from Ukraine are consistent
and humbling: jamming of navigation and communications is widespread
and continuous, adaptation cycles run in days, and the durable answers
have been to **leave the radio spectrum** — fiber-optic-controlled
drones, onboard optical guidance — or to accept degraded operation and
practice it (USNI Proceedings, Dec 2026; Ifri study reported Feb 2026).
A payments concept that promises radio continuity under dense military
jamming is lying. This one does not: see §16.3.

### 16.2 Mitigations by layer (what is actually specified)

1. **Shrink the link (geometry).** Degraded-mode UX must include a
   "bring devices close" transfer: at 1 m, BLE beats a handheld jammer
   20 m away on the numbers above. Proximity is a specified mode, not a
   user improvisation.
2. **Leave radio for the last meter.** Optical QR: QR maximum ~2,953 bytes, but ~300 bytes practical on a phone screen is the right planning figure (H) — so the 139-byte applet claim is one static code, the 241-byte phone claim is at the edge, the 334-byte envelope needs two frames, and till bundles (295/283 B) and first-contact bundles need animated/multi-frame codes (§19.5). NFC at 13.56 MHz, ≤~4 cm inductive coupling
   (ISO/IEC 14443): jamming a 4 cm inductive link from meters away
   requires field strengths that are impractical for a handheld device
   and conspicuous for anyone else. Contact chip and cash remain.
   **Mode B therefore survives jamming**: pre-funded acceptance is a
   local, last-meter act. What jamming kills is Mode A transport and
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
   same opaque-relay rules, §27.2 queue order (directives and notices first, then essentials), expiry respected. This is
   the payments analogue of the Ukraine lesson: when radio is denied,
   move matter, not waves. Latency is minutes to hours; the three-clock
   design (§9/§11) already separates checkout decision from transport,
   which is exactly what makes carriage useful rather than absurd.
5. **Detection and graceful degradation.** Specified indicators:
   noise floor / RSSI rising while SNR and packet success fall, across
   channels and neighbors at once (the pattern named in the 2026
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
- A jammer inside the room, meters from the till, also defeats the 1 m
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
- **Wi-Fi Aware / NAN discovery:** synchronized discovery windows of
  ~16 ms every ~524 ms ≈ **3.1% radio duty cycle** (protocol
  descriptions, 2025–2026). At a hypothesized 200 mW radio-on receive
  (H), discovery ≈ 6 mW average plus platform overhead — cheap *if*
  the chipset supports it and the OS exposes it, which is exactly where
  it fails as a universal path (§17.3). Wi-Fi Direct/classic P2P keeps
  radios associated and awake; planning figure (H) 100–300 mW sustained
  — acceptable for a plugged-in POS, not for a pocket phone all day.
- Transfers remain negligible on the local mesh, at 334 bytes as at 276: an
envelope is ~5 ms of BLE air (§9), and even charging every forward a full
wakeup — 0.5 s at 200 mW (H), 0.1 J — a thousand forwards a day is 100 J,
~0.18% of a 15.4 Wh battery; ten thousand, ~1.8%. The routing plane adds
a few 132-byte beacons per epoch per node (§19.11), not a battery line.
**Listening is still the entire energy problem; forwarding is still
free.** The one radio where transmitting is visible is LoRa, and it lives
on fixed nodes: at a hypothesized 0.4 W transmit draw, one SF9 envelope
(2.731 s) is ~1.09 J, one SF7 envelope ~0.26 J; a battery terminal
forwarding 500 SF9 envelopes a day spends ~0.15 Wh transmitting, against
~0.79 Wh/day for a LoRa receiver left listening continuously at a
hypothesized 33 mW — again listening, not sending, and the reason crisis
profiles duty-cycle receivers and schedule bridge windows where the
topology allows. A gateway at planning capacity transmits ~11% of the time
(§19.6); even at 1 W RF and 25% amplifier efficiency (H) that is ~0.45 W
average for transmission, small against the backup-power sizing §17.2 and
§23 already require. No number in §17.2's crisis-day table changes
materially; what changes is that the table may no longer be quoted without
§9's latency table beside it, because the duty cycle that saves the
battery is the same duty cycle that makes a background hop take seconds.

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
neighbor density and queue depth (dense area: most nodes sleep, a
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
   (platform mix × vendor killers × battery gates × user behavior).
   §18 therefore treats *effective* participation, not enrollment, and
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
   the scheme app, and enrollment at scale in banking apps — prominent
   opt-in, then default-on relaying within battery gates (§3.6). Silent
   enrollment is refused for money in §15.4 and is not smuggled back in
   for battery; if a legislature ever chose default enrollment with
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

| f | Neighborhood 10k | City 500k | Capital 5M |
|---|---|---|---|
| 0.10 | 73/h | 3,667/h | 36,667/h |
| 0.20 | 147 | 7,333 | 73,333 |
| **0.35 (central)** | **257** | **12,833** | **128,333** |
| 0.50 | 367 | 18,333 | 183,333 |
| 0.80 | 587 | 29,333 | 293,333 |
| 1.00 (no triage at all) | 733 | 36,667 | 366,667 |

Against capacities from §9/§19.6 (local mesh: ~195–410 Wi-Fi
envelope-hops/second per cell and 0.2–25 BLE forwards/second/node by
regime, derived in §9, against ~0.36 transmissions/second/km² of essential
demand; LoRa net Mode A round trips per 8-channel area at 5% useful
occupancy (H), fragmentation, acknowledgment, selective repeat, control
reserve and gateway deafness included: SF7 ~1,268/hour, SF8 ~576, SF9
~266; at 10% occupancy 2,321 / 1,032 / 478):

- **Local mesh never breaks on f.** Even f = 1.0, a neighborhood peak is
  0.2 envelopes/second. f is irrelevant to local capacity by orders of
  magnitude; neighbors, operating-system permission and hops are the
  constraints (§9, §18.2).
- **LoRa neighborhood: safe at SF7, not closed at SF9.** One SF7 area
  covers f ≤ 1,268×6/(10,000×0.44) ≈ **1.73** — all person-to-business
  traffic and more. One SF8 area covers f ≤ 0.79. One SF9 area covers
  f ≤ **0.36**, against a central hypothesis of 0.35: v0.4's "conditional,
  f ≤ 0.60" rested on a 276-byte envelope, no manifest, no deafness and a
  derating left outside the table, and is withdrawn. SF9 range in a
  neighborhood means two areas, a better antenna at SF7/SF8, or triage
  below the central hypothesis.
- **LoRa city 500k: a gateway-count decision, and a bigger one.** At
  f = 0.35 (12,833/hour) the city needs **11 SF7 areas at 5% occupancy, 6
  at 10%**; 23 at SF8, 49 at SF9 (5%). At f = 0.5, ~15 SF7 areas; at
  f = 1.0, ~29. Feasible as fixed public furniture in isolation-prone
  districts, not as an afterthought, and the plan must state its f, its SF
  and its occupancy hypothesis.
- **Capital 5M: broken at every f.** Central f needs ~102 SF7 areas at 5%
  (~56 at 10%) under ALOHA assumptions dense deployment will not honor
  (co-channel interference between areas, one unlicensed band shared with
  everyone). One SF7 area carries ~1.0% of essential peak at 5%, ~1.8% at
  10%. LoRa drains a prioritized subset of a capital; volume belongs to
  the offline card (§22), Mode B and whatever egress survives.
- **Rural trickle, corrected with SF10's withdrawal:** a 2,000-person
  settlement's central essential peak is ~51/hour, inside one SF9 area
  (~266/hour) with margin, and inside it even at 3% occupancy (~167/hour).
  §21.1's SF10 sentence is replaced by this one; SF10 remains available
  for short Mode C coordination, which must not inherit payment claims.

Verdict unchanged in shape, sharper in numbers: **f is the least critical
hypothesis; spreading factor, occupancy and egress count are not.** f
moves counts linearly, SF7 versus SF9 by a factor of ~4.8, and SF11/SF12 —
the long-range settings a planner would reach for — are not legally
available at 125 kHz here (§5). Range must be bought with antenna height,
siting and more gateways, not with spreading factor.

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

Supply, neighborhood 10k (H area 2 km², i.e. 5,000 inhab/km²; varied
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

**Break-even statement.** Mode A local mesh in a typical neighborhood
closes if and only if roughly **3–7% of phones are effectively relaying
at ~100 m effective range, or ~10–20% of POS terminals are enabled and
powered, or a mix** — before clustering derating, which can double it.
At 50 m effective range it needs ~14.6% of phones for bare percolation
(1,146 of ~7,900, table above) and ~25.9% for robust mean degree
(1,019 nodes/km² × 2 km² ≈ 2,038), before clustering derating:
possible only with
enrollment at scale and OS cooperation (§17.3), which opt-in alone may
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
(fiber, satellite, another carrier, LoRa gateway with backhaul).
Effective hop progress (H) 70 m at r=100 m:

| Egress points | Spacing | Worst-case distance | Hops (H) | Load each @ f=0.35 |
|---|---|---|---|---|
| 5 | 4.5 km | 3.2 km | ~45 | 2,567/h |
| 20 | 2.2 km | 1.6 km | ~23 | 642/h |
| 100 | 1.0 km | 0.7 km | ~10 | 128/h |
| 500 | 0.45 km | 0.3 km | ~5 | 26/h |

Bandwidth per egress is trivial at every row (2,567 × 334 B ≈ 0.86
MB/h). **Hops are the constraint**: at 45 hops, per-hop success must be
≥99.8% for 90% end-to-end (0.998^45 ≈ 0.91), latency and churn compound,
and directed routing state is stale on arrival. Planning rule derived:
**≤~10–15 hops to egress** (H), i.e. ≥~50–100 egress points in a 500k
city, or LoRa/fixed long links to collapse distance. Note what this
means: Mode A's middle topology (§13) is quantified — it pays when
surviving connectivity is *sprinkled* (a shop with fiber here, a
satellite terminal there), and it stops paying when the outage is a
clean circle kilometers wide with nothing inside. In the clean-circle
case the honest modes are B, carriage to the rim, and LoRa trickle.
Minimum viable topology, stated: (i) giant component (degree ≥4.5,
target 8) **or** fixed backbone at ≥300 m links; (ii) egress within
~10–15 hops / ~1 km; (iii) at least two independent egress types per
district; (iv) carriage paths (transit, delivery) mapped in peacetime.

### 18.4 Which hypotheses are critical, and the exercise that resolves them

Critical, in order: **(1) effective radio range in real streets/homes
(r enters squared); (2) effective relay participation (enrollment × OS ×
vendor × battery × behavior); (3) egress sprinkle in real incidents;
(4) clustering derating.** Not critical: essential fraction f (linear,
§18.1), envelope size within 139–334 B, local mesh bandwidth.

Exercise design (no agency dependency; a scheme operator, a university,
or volunteers can run it): one neighborhood, one weekend, consented
participants. Measure, pre-registered: (a) BLE/Wi-Fi effective range
distributions street-to-street, home-to-street, shop-to-shop (the r
distribution, not a point); (b) background-relay survival by platform
and vendor over 16 h (the enrollment→effective conversion); (c) battery
cost of the §17.2 profiles on cheap phones; (d) giant-component fraction
and hops-to-egress at 1/3/7/15% participation (seeded by switching
subsets on); (e) checkout UX under QR/NFC-only and carriage-only rules;
(f) useful channel occupancy S, capture and external interference, real background scan duty, beacon epoch behavior and hops to egress (§19.6, §19.11); (g) a lawful, shielded-environment interference test (or tabletop with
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
  participation, not enrollment, is the planning variable; foreground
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
  neighborhood where everyone opts out gets Mode B — a social fact the
  design can price in (§18) but not repeal. Sybil/flood defenses are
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

- Handheld jammer listing, 6 W, 3 W @2.4 GHz, 5–40 m claim (commercial listing specifications as accessed 2026-12-17; shopping URL deliberately not reproduced).
- Handheld 12 W, 4 W/band, 5–50 m (2025-11-12) (commercial listing specifications as accessed 2026-12-17; shopping URL deliberately not reproduced).
- Desktop 105 W, 10 W Wi-Fi, 25 W 920–965 MHz, ≤100 m (commercial listing specifications as accessed 2026-12-17; shopping URL deliberately not reproduced).
- Vehicle 400 W, 80–300 m claim (commercial listing specifications as accessed 2026-12-17; shopping URL deliberately not reproduced).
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

### 19.1 Encoding rules, suites and domain separation (all objects)

Binary, big-endian, fixed length per version and type, no optional fields,
no type-length-value, no text except the one field that must be text (the
merchant display name, §19.3) — with the counted-length exceptions
declared here, as §28 declares its own: the fragment manifest
(16 + 8·`count` bytes, §19.6), the emergency revocation notice (89 B plus
the entries its `count` and `entry_class` name, §27.5), and the policy
bundle, revocation snapshot and delta (§28). A fragment's payload length
is derived from its manifest, never claimed per fragment. There is no
`length` field in any fixed object: the length follows from version and
type, and a redundant field is only a second source of truth that can
disagree. A counted exception carries its count (and `total_length` where
§19.6 or §28 names one), and a receiver rejects any object whose actual
length does not follow exactly from that count and class. Money is integer centavos in
3 bytes (maximum R$ 167,772.15, far above every cap here, so overflow is
a format error, not a policy question); an amount of zero is a format
error in every payment object. Times are unsigned 32-bit Unix seconds.
Identifiers carry no personal data: a credential id is 128 random bits
assigned at provisioning and never reused, including across rotation
(rotation mints a new credential id, so counters never restart under an
old identity); a payee id is the scheme's merchant identifier, never a
tax id, phone number or account number; a terminal id is stable (§19.7).
`policy_id` is monotonic and never wraps: exhausting 65,535 bundles is a
scheme version change, not a rollover.

`version_type` is 2 bits version (this section is wire version 2; v0.4
objects are a different version and are dropped, not translated), 6 bits
type: 1 invoice, 2 Mode A envelope, 3 payer instruction, 4
acknowledgment, 5 Mode B applet claim, 6 Mode B limited-use claim, 7
credential certificate, 8 terminal certificate, 9 token certificate, 10
fragment manifest, 11 fragment, 12 retransmission request, 13 policy
bundle, 14 revocation snapshot, 15 audit record, 16 gradient beacon, 17
relay certificate, 18 coordination, 19 directive, 20 emergency
revocation notice, 21 acceptance receipt, 22 revocation delta, 23 gateway
certificate. Types 24–63 are unassigned; assigning one is a specification
change, not a bundle parameter. (v0.5 spent 4 bits on version and left its
own beacon, directive and audit objects with no type at all; 2 bits of
version is enough for a format that drops what it does not know.) An
unknown version or type is dropped, never best-effort parsed.

`flags` has exactly one definition, here, and every object below uses it:
**bits 0–1 queue, derived from type first** (§27.2). Queue 0 is only the
directive (type 19) and the emergency revocation notice (20); queue 2 is
only coordination (18) and the gradient beacon (16); queues 1 (essential)
and 3 (normal) are only payments and their acknowledgments — invoice,
envelope, payer instruction, acknowledgment and the Mode B claims
(types 1–6). Any other type-and-queue combination is a format error,
dropped at the format check before any authentication state is written
(§19.4): bits never promote an object across types, so a signed
coordination message or beacon claiming queue 0 is malformed, not urgent,
and a payment claiming queue 0 or 2 likewise. In objects that are never
in a relay queue — certificates, audit record, acceptance receipt, policy
bundle, snapshot and delta, the last three distributed by sync and
carriage rather than §27.2's queues (§28) — the bits are zero, carry no
queue meaning, and non-zero is a format error, the type deciding handling;
the manifest, fragment and retransmission request carry no `flags` at
all. **Bit 2 Mode C** (the object was issued under Mode C rules; in a mode
transition record, the state after the transition, §19.5). **Bit 3 signing
profile** (0 = E, 1 = P, §10): in certificates (types 7, 8, 9, 17, 23) it
is the subject key's profile — the key the certificate certifies — and the
signer's profile is in the policy bundle's entry for the signer key; in
every other object it is the signer's. An envelope has two signers, and
each signed part names its own. (v0.6 defined bit 3 as the signer's and
then used it as the terminal key's in the terminal certificate, whose
signer is the acquirer; two faithful implementations diverged, §25.)
**Bits 4–5 mode offered** (invoice only) **or signer class** (coordination
and beacon only), else zero; **bits 6–7 zero**, and non-zero reserved bits
are a format error. Within payments, the choice between queue 1 and 3 in
`flags` is still a claim, never a fact: the relay checks it against the
cached certificate (§19.4), and demotion changes the local queue, never
the wire bytes. The invoice is where 1-or-3 is first claimed; the payer
instruction and the Mode B claim copy it, the envelope carries the value
the terminal checked, and the acknowledgment inherits the envelope's
(§19.2–§19.3, §19.5) — no object invents its own queue downstream.

Signatures are 64 bytes in both profiles (Ed25519, or ECDSA P-256 as raw
r‖s over SHA-256 with low-s required and a deterministic or hedged nonce
from the signing hardware; a verifier rejects non-canonical encodings,
small-order Ed25519 points and r or s outside range). Every signature
input is `ASCII domain ‖ 0x00 ‖ object bytes`, with the signature itself
and any mutable field **omitted, not zeroed**, and one domain per object
type, so no object can ever be replayed as another, in another mode, or
in another scheme (every signed payment object also carries `scheme_id`
inside the signed bytes, or is bound to one that does, §19.5):

| Domain string | Signs |
|---|---|
| `pix-mesh/2/invoice` | invoice, all fields |
| `pix-mesh/2/payer-instruction` | Mode A instruction core, all fields |
| `pix-mesh/2/envelope` | outer header except `ttl`, then `enc ‖ ciphertext` |
| `pix-mesh/2/acknowledgment` | acknowledgment header except `ttl`, then nonce and ciphertext |
| `pix-mesh/2/claim-applet` | Mode B applet claim, all fields |
| `pix-mesh/2/claim-limited-use` | `token_id` from the token certificate, then the claim (binding the claim to its token at no wire cost) |
| `pix-mesh/2/certificate-credential` / `-terminal` / `-token` | the three certificates |
| `pix-mesh/2/policy-bundle` / `pix-mesh/2/revocation-snapshot` / `pix-mesh/2/revocation-delta` / `pix-mesh/2/audit-record` | bundle, snapshot, additive delta, hash-chained audit record |
| `pix-mesh/2/beacon` / `pix-mesh/2/certificate-relay` / `pix-mesh/2/certificate-gateway` | gradient beacon signed part (the chain value travels outside), relay and gateway certificates |
| `pix-mesh/2/coordination` / `pix-mesh/2/directive` / `pix-mesh/2/revocation-notice` / `pix-mesh/2/acceptance-receipt` | Mode C coordination, directive, emergency notice, local receipt or waiver |

The one mutable field in the whole design is `ttl`, on the relayed
objects that carry one (envelope, acknowledgment, coordination,
directive, notice), plus the beacon's hash-chain value, which changes
only by hashing forward (§19.11) and is outside the signature by
construction. It is outside every signature, outside every associated-data
string and outside every identifier hash, and trusted for nothing except
stopping loops: a relay that inflates it buys circulation until expiry,
bounded by dedup and quotas, and nothing else.

**The HPKE suite, complete.** Base mode (no pre-shared key, no sender
authentication — authentication here is the payer signature inside and
the terminal signature outside, and pretending the KEM also did it would
be a second, unreviewed claim); KEM `0x0020` DHKEM(X25519, HKDF-SHA256),
encapsulated key `enc` 32 bytes; KDF `0x0001` HKDF-SHA256; AEAD `0x0003`
ChaCha20Poly1305, tag 16 bytes (identifiers and sizes: RFC 9180 §§7.1–7.3,
§24). The `info` parameter is exactly the ASCII bytes
`pix-mesh/2 hpke mode-a instruction`, no terminator, identical for every
envelope: per-envelope context belongs in the associated data, not in a
string two implementations might format differently. The recipient key is
the destination institution's X25519 public key from the signed policy
bundle, named on the wire by `recipient_key_id` (4 bytes, assigned by the
scheme, unique per institution, never reused). The bundle carries, per
institution, its current and next HPKE recipient keys with validity
windows and its acknowledgment signing keys, so rotation has an overlap
instead of a cliff: an envelope sealed to a key valid at its `issued_at`
must remain openable until its expiry plus the reconciliation window, and
an institution that destroys a recipient private key earlier has chosen
to make valid envelopes unreadable. A `recipient_key_id` that is unknown,
belongs to another institution, or was not valid at `issued_at` is a
refusal at the till and a drop at egress, never a guess at which key was
meant. HPKE base mode gives confidentiality to that key and nothing about
who sealed the message; §19.2 says exactly which signature covers which
claim, because the audit of v0.4 was right that the previous text let
readers assume more.

Hashes are SHA-256, domain-separated the same way (`domain ‖ 0x00 ‖
bytes`), truncated to the leftmost bytes where a truncation is named.
Each truncation below states which attack it must resist; a 128-bit
truncation has ~128-bit second-preimage resistance and only ~64-bit
collision resistance, so it is used only where the attacker must match a
value someone else already fixed, never where the attacker gets to
choose both sides freely and profit from any collision.

### 19.2 Mode A: the till handoff, step by step, and the 334-byte envelope

The payer does not emit a relayable envelope, and — the v0.5 correction —
**the payer does not seal it either.** v0.4 had the terminal sign
ciphertext encrypted to the institution, which means the terminal
attested to contents it could not have checked: a payer device could get
a terminal signature over garbage, over a different amount, or over an
instruction to someone else, and relays would carry it as verified.
There are three honest ways out — the terminal verifies the instruction
in clear and seals it; a zero-knowledge proof that the ciphertext holds
a valid instruction matching the invoice; or no terminal attestation at
all — and this concept specifies the first, names the second as
unspecified research, and refuses to keep v0.4's wording, which claimed
the first while formatting none of them. The price is stated where it
belongs, in §19.7: the accepting merchant sees the credential id and
counter, as it already did from the credential certificate. Relays still
see neither.

**The handoff.** Times, caps and keys come from the signed policy bundle
both sides already hold (§12); nothing below needs connectivity.

1. **Invoice.** The terminal issues the 117-byte invoice (§19.3) with a
   fresh 12-byte random challenge, single use across *both* modes,
   amount, payee, terminal, mode offered, essential queue claimed,
   `issued_at`, a short checkout `expires_at`, and `policy_id`, signed
   with its certified key. With it, on first contact, its terminal
   certificate (117 + 178 = 295 B worst case, a multi-frame optical code
   or NFC, §16.2).
2. **Payer checks the merchant, not the sticker.** The payer device
   verifies the certificate to an acquirer key in the policy bundle,
   validity window, and that `terminal_id` and `payee_id` match the
   invoice; verifies the invoice signature with the certificate key;
   checks the checkout expiry against its own clock and the amount
   against the policy cap; and displays **the amount and the
   `merchant_display_name` from the certificate** (§19.3) for the person
   to confirm. Unauthenticated text beside a code is displayed as
   nothing. If the person's device holds a revocation snapshot, a revoked
   terminal is refused; a phone with no snapshot can still pay, because
   Mode A debits nothing until the institution decides — the asymmetry
   with Mode B (§19.5) is deliberate.
3. **Payer signs the instruction core.** On confirmation, and only after
   per-signature user authentication, the device persistently increments
   its Mode A counter (before signing, so a crash wastes a counter value
   rather than reusing one; gaps are legal, §19.2 below) and signs the
   81-byte core:

   | Field | B | Source of truth |
   |---|---|---|
   | `version_type` / `flags` | 1+1 | type 3; payer's profile, queue copied from the invoice |
   | `scheme_id` | 2 | policy bundle |
   | `credential_id` / `counter` | 16+4 | payer credential; monotonic per credential |
   | `destination_institution` / `recipient_key_id` | 4+4 | the credential's issuer; its HPKE key valid now, from the bundle |
   | `terminal_id` / `payee_id` / `amount_cents` | 8+16+3 | copied from the verified invoice, not retyped |
   | `invoice_hash` | 16 | leftmost 16 B of SHA-256(`pix-mesh/2/invoice-hash` ‖ 0x00 ‖ whole invoice including its signature) |
   | `expires_at` | 4 | invoice `issued_at` + the bundle's transport validity — computed by the payer, so the terminal cannot extend it |
   | `policy_id` | 2 | the invoice's, checked against the payer's bundle |

   The invoice hash binds challenge, times and terminal signature; the
   repeated fields are there so the institution need not be sent the
   invoice to know what it is settling, and the terminal's checklist
   below is what makes the repetition safe. 128-bit truncation is used
   against second preimage — matching an invoice this terminal already
   signed — not free collision search (§19.1).
4. **Payer hands over clear, signed bytes:** core + payer signature +
   credential certificate on first contact (81 + 64 + 138 = 283 B worst
   case). Nothing in this bundle is secret from the merchant, and nothing
   in it lets the merchant sign anything else.
5. **Terminal verifies before it attests — the local proof.** In order,
   refuse on first failure, and only a full pass may be sealed and
   signed: (a) credential certificate to an issuer key in the bundle,
   validity window, not in the revocation snapshot the terminal holds
   (snapshot age recorded; Mode A may proceed on a stale snapshot
   because the institution re-checks live, but the age is evidence, not
   decoration); (b) payer signature under the certificate key, profile
   matching the certificate; (c) core equals this terminal's own
   outstanding invoice, field by field — `invoice_hash`, terminal, payee,
   amount, policy, queue — and the challenge is unused and unexpired;
   (d) `destination_institution` is the certificate's issuer and
   `recipient_key_id` names that institution's HPKE key valid at the
   invoice time, so the envelope cannot be addressed to a key the payer
   never chose; (e) `payer_expires_at` is inside that interval — after now and at
   most `invoice.issued_at` plus the bundle's maximum transport
   validity, the payer being allowed to shorten it (canonical semantics
   below); (f) amount within the policy Mode A cap and this
   terminal's per-payer limit; (g) counter non-zero and greater than any
   counter this terminal has seen from this credential (a local check
   only; global freshness is the institution's, below); (h) essential
   queue 1 only if this terminal's own certificate allows it (§19.4).
   Then, atomically with acceptance, the challenge is marked used for
   both modes. **What the terminal signature therefore attests is exactly
   (a)–(h) at the snapshot age it held. It does not attest balance,
   account standing, global counter freshness, revocation after its
   snapshot, or that settlement will happen**, and no relay, gateway or
   reader of this document may upgrade it into those claims.
6. **Terminal seals.** Plaintext is core (81) ‖ payer signature (64) ‖
   `ack_key` (32), where `ack_key` is 32 fresh random bytes generated by
   the terminal for this envelope alone (§19.3) — 177 bytes. The payer
   signature does not cover `ack_key`, deliberately and visibly: it is the
   terminal's field, authenticated by the terminal's outer signature over
   the ciphertext, and the institution must treat it as terminal-asserted,
   never payer-asserted. HPKE (§19.1) to the named recipient key, with
   associated data exactly:
   `pix-mesh/2/envelope-ad` ‖ 0x00 ‖ `version_type ‖ flags ‖
   destination_institution ‖ recipient_key_id ‖ terminal_id ‖ issued_at ‖
   expires_at ‖ policy_id` — the immutable outer fields in wire order,
   **without `envelope_id`, without `ttl`, without the signature**.
   v0.4 said "the outer header is the associated data", which was circular
   (the header held a signature over the ciphertext) and mutable (it held
   `ttl`, so the first relay would have broken the seal). Nothing in the
   associated data changes after sealing, and nothing in it depends on
   the ciphertext.
7. **Identifier, then signature.** `envelope_id` is the leftmost 16 bytes
   of SHA-256(`pix-mesh/2/envelope-id` ‖ 0x00 ‖ associated-data fields as
   above ‖ `enc` ‖ ciphertext). Anyone can recompute it; nobody can
   choose it. Matching an existing id with different bytes is a 128-bit
   second-preimage problem; accidental collision among even a billion
   envelopes is ~10¹⁸/2¹²⁹ ≈ 1.5×10⁻²¹. The terminal then signs the outer
   header except `ttl`, followed by `enc ‖ ciphertext`, sets `ttl` from
   policy, stores the exact bytes and `ack_key`, and shows the payer a
   receipt reference derived from `envelope_id`. **A retry resends the
   stored bytes, never re-seals**: re-sealing the same instruction makes
   a different ciphertext and a different id, which is why settlement
   idempotency below is not the envelope id.

Outer header, 45 B: `version_type` 1, `flags` 1 (terminal's profile,
queue), `envelope_id` 16, `destination_institution` 4,
`recipient_key_id` 4, `terminal_id` 8, `issued_at` 4 (terminal trusted
time at sealing), `expires_at` 4 (the payer-signed value), `policy_id` 2,
`ttl` 1. Then `enc` 32, ciphertext 177 + 16 tag, terminal signature 64.
Total 45 + 32 + 193 + 64 = **334 B**, identical in both signing profiles,
because the only profile-dependent lengths (public keys) live in
certificates.

**At the institution**, where live facts exist: open the seal with the
named key; check the associated data against the header received; verify
the payer signature against the credential on file; check core against
header (institution, key id, terminal, expiry, policy, queue) — a
terminal that sealed some other instruction under this header fails here,
which is the bound on a lying terminal: denial and delay, not a different
payment; check expiry by the settlement system's trusted time (§3.7),
revocation, balance and limits live; and settle at most once per
`(credential_id, counter)`. Counters are a used-set, not a high-water
mark: envelopes arrive out of order, counter 5 before counter 4 is normal
mesh behavior, and rejecting 4 for arriving second would punish the
honest. The same counter with a different core is a conflict — first
settled stands, the other is rejected with reason and kept as signed
evidence of a cloned or malfunctioning device. Used counters are kept at
least for the credential's life plus the reconciliation window. Duplicate
deliveries of the same instruction, in the same or re-sealed bytes,
return the original outcome, so §3.7's "unknown" can still never become
"debited twice" — but the mechanism is the counter, and v0.4's sentence
crediting the envelope id is corrected accordingly. A compromised app
that can get signatures is bounded here, by the account's own limits and
per-signature user authentication; Mode A claims no offline enforcement
it does not need, because nothing is debited until the institution
decides.

District certificate cache, resized with the name in the certificate: at
§9 density a 10k neighborhood has ~2,610 reported terminals
(double-counted, so an upper bound); 2,610 × 178 B ≈ **465 KB**. A 500k
city is 130,500 × 178 B ≈ **23 MB**, which a terminal or gateway can hold
and a phone should not be asked to: phones cache their district, gateways
cache their city. Caches and revocation snapshots synchronise in peacetime
and are themselves signed, dated objects; a cache older than the policy
bundle allows downgrades the node to carriage-only. A terminal whose key
rotated after a relay's cache was taken is, to that relay, unknown-origin
— carried under the aggregate quota, not dropped, which is one of the
reasons that quota exists and must not be zero.

**Canonical expiry semantics (v0.5 integration).** The payer-signed field
in the 81-byte core is `payer_expires_at`; the outer `expires_at` must
equal it, and the institution rejects any difference (§19.8). The payer
device refuses an invoice whose `issued_at` is outside the policy
bundle's clock-skew allowance from its own clock — without that gate, a
terminal with a fast clock could make the payer's expiry be born late.
`payer_expires_at` is after now and at most `invoice.issued_at` plus the
bundle's maximum transport validity; the payer may shorten it, and the
terminal accepts the interval, not only equality. It is not the invoice's
checkout deadline (30–120 s): the three clocks of §9 stay separate.
`flags` is §19.1's single definition and is not redefined here. Essentials eligibility in the terminal certificate is **one bit**
(§27.1), the rest of that byte zero; no category code travels. The
`terminal_id` is stable for the certificate's life, which is what makes
district-cache verification and revocation by `terminal_id` (§27.5, §28.2)
coherent: a revoked id is refused however fresh the envelope, caches
never accept a superseded id for the same terminal, and re-certification
after revocation is a new enrollment act by the acquirer, not a rotation
the terminal can perform for itself. The leakage price is declared in
§19.7.

### 19.3 Invoice, acknowledgment, certificates

**Invoice, 117 B**: `version_type` 1, `flags` 1 (terminal's profile,
queue claimed, mode offered), `scheme_id` 2, `terminal_id` 8,
`payee_id` 16, `amount_cents` 3, `challenge` 12 (random, single use
across both modes — accepting a Mode B claim burns the challenge for
Mode A and the reverse, so one checkout can never be paid twice in two
modes), `issued_at` 4, `expires_at` 4 (checkout deadline, not transport
validity, §9), `policy_id` 2, `terminal_signature` 64. A printed or
stuck-on code cannot produce a valid invoice, which is the answer to the
substituted-code fraud that static codes invite (§21.3).

**Acknowledgment, 145 B — routable, authenticable, and with a key that
exists.** v0.4's acknowledgment was "HPKE to the terminal", but no
terminal held an X25519 key, it named no destination, carried no TTL, and
hid its only signature inside the encryption, so a relay could neither
route it nor tell it from flood. v0.5 chooses the per-envelope symmetric
return key over an X25519 key in the terminal certificate, for three
reasons: the envelope is self-contained (the payer's institution needs no
directory of other acquirers' terminal certificates at settlement time,
exactly when directories are least reachable); compromise of a terminal
later opens no past acknowledgment whose key was erased; and the bytes
are a wash on the round trip (32 bytes of `ack_key` in the envelope
against 32 bytes of `enc` saved in the acknowledgment), so the simpler
trust story wins. The cost, declared: a terminal that loses `ack_key`
cannot read its acknowledgment and must reconcile by status query
(§3.7); storing the key is part of storing the envelope.

Header, 44 B, in clear: `version_type` 1, `flags` 1 (institution signer's
profile; queue inherited from the envelope), `envelope_id` 16,
`terminal_id` 8 (the destination — this is what makes it routable),
`institution_id` 4, `signer_key_id` 4 (the institution's acknowledgment
signing key in the policy bundle), `issued_at` 4, `expires_at` 4, `ack_seq`
1, `ttl` 1. Then a 12-byte random nonce, ChaCha20-Poly1305 (RFC 8439)
under `ack_key` over 9 bytes of plaintext — `result` 1 (settled; rejected; already decided, with the original
outcome; **received and queued, not settled** (§11.5 — the core-down
answer, which must never be renderable as paid); expired before
presentment; counter conflict; **too old for the counter window**
(§19.8, distinguished from replay because the merchant's remedy and the
metrics differ)), `settled_at` 4, `amount_cents` 3, `reason` 1 — plus the
16-byte tag, associated data `pix-mesh/2/acknowledgment-ad` ‖ 0x00 ‖
header except `ttl`. Then the institution's 64-byte signature over the
header except `ttl`, the nonce and the ciphertext. Total
44 + 12 + 9 + 16 + 64 = **145 B**. There is no signature inside: the outer
signature already covers the ciphertext, and v0.4 was paying 64 bytes to
hide the one thing relays needed to check.

Who can do what, plainly. **Read the result:** the institution and the
terminal that generated `ack_key`; relays learn that this envelope was
answered, to which terminal, and when — not the answer. **Forge one a
relay will carry:** only a holder of an institution signing key in the
bundle; an acknowledgment whose signer is unknown is dropped, not
quota-carried, because the bundle, unlike a district terminal cache, is
meant to be complete. **Forge one the terminal will believe:** the
terminal checks the institution signature, the AEAD tag, and that
`envelope_id`, amount and result match an envelope it actually sent, so
the symmetric key alone forges nothing — a terminal could encrypt a fake
result to itself, which proves nothing to anyone, including in a dispute,
where the institution signature is the evidence. **Replay:** `ack_seq`
increments on every reissue and the dedup key is
`(type, envelope_id, ack_seq)`, so a reissued acknowledgment is not
strangled by the seen-set entry of the copy that was lost downstream; the
result for a settled counter never changes across reissues, and a terminal
that sees two different results for one envelope holds signed evidence of
an institution error and must surface it, not pick one. The random nonce
is safe here for a stated reason, not by habit: `ack_key` encrypts at most
256 messages ever, so nonce collision is below 256²/2/2⁹⁶ ≈ 4×10⁻²⁵;
a long-lived key would need a counter nonce instead. `expires_at` is the
acknowledgment's own — issue time plus the bundle's acknowledgment
validity (study value 24 hours, H) — and a relay must never drop an
acknowledgment because the *envelope* expired: the answer to "did it
settle in time?" is most valuable just after expiry. Absence of an
acknowledgment still means state unknown (§3.7); no format can fix that,
and this one does not pretend to.

Routing back: a relay that forwarded an envelope keeps soft state —
`envelope_id`, the neighbor it came from, expiry — and an acknowledgment
prefers that reverse path. Soft state is an optimisation, never a
requirement: where it is missing (restart, another route, physical
carriage), the acknowledgment is not flooded and not
directed by guesswork: §19.11's rule applies — the terminal resends the
stored envelope bytes after a policy timeout, settlement idempotency
returns the original outcome with a new `ack_seq`, and the resent
envelope rebuilds reverse state along whatever path works now.
Acknowledgments are small, signed and finite per envelope; an unbounded
acknowledgment flood would not be, which is why there is none.

**Terminal certificate, 177 B (E) / 178 B (P), field by field:**

| Field | B | Meaning |
|---|---|---|
| `version_type` / `flags` | 1+1 | type 8; terminal key's profile |
| `scheme_id` / `acquirer_id` | 2+4 | scheme; certifying acquirer |
| `terminal_id` / `payee_id` | 8+16 | stable terminal; merchant it may collect for |
| `public_key` | 32 / 33 | Ed25519, or P-256 compressed |
| `essentials_eligible` | 1 | one bit: 1 = certified essential outlet (§27.1), 0 = never essential queue; other bits zero. No category class, ever |
| `valid_from` / `valid_until` | 4+4 | certificate window; short by policy, because caches are stale by design |
| `cert_serial` | 4 | distinguishes rotations of one terminal, so revoking an old key need not revoke the shop |
| `acquirer_key_id` | 4 | bundle key that signed this |
| `merchant_display_name` | 32 | UTF-8, NUL-padded, truncated by the acquirer at a code-point boundary, no control or bidi-override characters |
| `acquirer_signature` | 64 | over all of the above |

The name is the field v0.4 promised in prose ("displays amount and
merchant name from the terminal certificate") and never formatted. 32
bytes is a compromise with its limits named: it holds most trading names,
truncates some, and is a confirmation aid for a person standing in the
shop, not a unique identity — two shops can share a name, and `payee_id`,
not the name, is what settles. The acquirer is answerable for the name it
certified, which is the actual defense against a certificate that says a
trusted name over an attacker's payee id; cryptography binds the name to
the key, and only the acquirer's onboarding binds either to a real shop
(§21.3). No address, tax id or category text travels in the certificate:
the cache is held by every relay in the district, and everything in it is
effectively public (§19.7).

**Credential certificate, 137–138 B**, unchanged in size: `version_type` 1,
`flags` 1, `scheme_id` 2, `issuer_id` 4, `credential_id` 16, public key
32 (E) or 33 (P), `assurance_tier` 1, `caps_code` 1, `valid_from` 4,
`valid_until` 4, `purse_cap_cents` 3, `issuer_key_id` 4,
`issuer_signature` 64. Issuer, acquirer and institution keys are in the
signed policy bundle (§12), which is why no chain travels per payment: one
signature to a key the verifier already holds. The cost of that choice is
named: the bundle becomes a high-value object that now also carries every
institution's HPKE recipient and acknowledgment signing keys, its signing
ceremony, size and rollover are scheme-critical (§23.4), and a participant
joining between bundles waits for the next one.

Acknowledgment return routing is §19.11: reverse state left by the envelope where it exists, never flooding as a normal fallback; loss is healed by resending the same envelope bytes (idempotent, new `ack_seq`, and a seen-set that re-forwards a retry instead of strangling it, §19.4), not by flooding acknowledgments.

### 19.4 Relay procedure

In order, drop on first failure and count the reason. The order is a
security property, not a style: nothing unauthenticated may write state
that can block something authenticated.

1. **Format.** Version, type, exact length for the type (or the exact
   counted length of §19.1's declared exceptions), the type-and-queue
   combination §19.1 allows and no other, reserved bits, non-zero amounts
   where visible, `ttl` non-zero.
2. **Time.** `expires_at` not passed against local trusted time with the
   policy skew allowance; `issued_at` not implausibly future;
   `expires_at − issued_at` within the policy maximum, so a forged far
   expiry buys no immortality. A node with no trusted time relays only
   under the bundle's carriage rules and never originates a time claim.
3. **Identifier.** For an envelope, recompute `envelope_id` from the bytes
   (§19.2); a mismatch is a drop. This is cheap and it is what makes the
   id unforgeable as a blocking weapon: junk bearing a genuine id must
   carry the genuine ciphertext.
4. **Authentication.** Envelope: terminal in the district cache, certificate
   valid at `issued_at`, not revoked in the current snapshot, signature
   verified. Acknowledgment: institution signer in the policy bundle,
   signature verified; unknown signer, drop. An envelope whose terminal is
   not in cache goes to the unknown-origin path below — it has not been
   authenticated and nothing downstream may treat it as if it had.
5. **Queue, checked, not declared.** The type has already decided which
   queues are possible at step 1 (§19.1: 0 only directive and notice, 2
   only coordination and beacon, 1 and 3 only payments and their
   acknowledgments); what remains to check is the payment's claim between
   1 and 3. Queue 1 (essential payments, §27.2) stands only if the cached
   certificate's
   `essentials_eligible` bit is set and the policy mode in force carries
   essentials; otherwise the object is demoted to normal (queue 3), not
   dropped — a misconfigured shop should lose precedence, not its
   customers' payments — and the demotion is counted. **Demotion is a
   local queue decision; the wire `flags` never change, because they are
   signed and in the associated data.** Each relay re-derives the queue
   from the certificate it holds, so a demoted object is demoted again
   downstream by the same rule, not by altered bytes. Honest bound: the
   certificate certifies the *shop's* eligibility, not this basket, so an
   essentials-eligible terminal can mark a non-essential sale queue 1.
   The bounds are the per-terminal queue-1 sub-quota, settlement-time
   audit against the acquirer, and loss of eligibility at renewal; no wire
   format can see inside the basket, and a category code per payment would
   leak exactly what §12 refuses to leak.
6. **Deduplication, now and not earlier.** Key `(object_type, envelope_id)`
   for envelopes, `(object_type, envelope_id, ack_seq)` for
   acknowledgments, in a bounded seen-set retained at least the maximum
   validity of the type. Type in the key is not pedantry: an envelope and
   its acknowledgment share an id by design, and v0.4's id-only seen-set
   would have swallowed the answer. The one permitted shortcut is a cache
   of exact-object digests of objects *already verified by this node*,
   which skips re-verifying identical bytes under replay flood; identical
   bytes cannot poison anything, and no unverified object ever enters it.
   **Retry is not a duplicate to be strangled.** A seen-set entry records
   first-forward time, count and the neighbor last forwarded to (the retry
   rule of §19.11 needs it); a duplicate arriving at least the policy
   retry interval after the last forward, with no acknowledgment seen, is
   forwarded again, at most K times (H: 3), rate-limited per envelope and
   counted against the originating terminal's quota. Dedup bounds floods;
   it must not strangle the retry §19.11 depends on — v0.5 specified both
   "forward at most once" and a retry healed by resending the same bytes,
   and the first relay that had seen the envelope would have killed the
   cure. Directives and notices keep their own repetition rules (§27.4);
   acknowledgments are already distinguished by `ack_seq`. **Replay of the
   retry, declared rather than prevented:** anyone who observed a genuine
   envelope can resend its identical bytes at the retry intervals, and no
   relay can tell that from the terminal's own retry — sameness of bytes
   is what a retry is. The replay spends up to the same K re-forwards per
   node and the same share of the originating terminal's quota, and can
   consume the retry budget the genuine terminal would have needed; it
   moves no money and creates no new decision, because settlement is
   idempotent and the acknowledgment goes to the terminal's key (§19.8).
   The bounds are K, expiry and the per-neighbor link quota, and the
   replay is attributable to the neighbor link that delivered it where
   the link has an identity; on raw radio without one, the residual is
   the one §19.6 already declares. That is the price of a retry
   deduplication must not strangle, stated instead of hidden.
7. **Quotas.** Per-terminal (verified terminals only, with a queue-1
   sub-quota), per-neighbor link, queues served in §27.2's order (0
   directives and notices, 1 essentials, 2 coordination and beacons,
   3 normal), each
   quota-capped so precedence cannot become a flood channel. No per-payer quota: the relay cannot see the payer
   (§3.5).
8. **Forward.** Decrement `ttl`, drop at zero, record soft reverse-path
   state for the acknowledgment (§19.3), forward toward egress (envelope)
   or toward `terminal_id` (acknowledgment).

**Unknown origin, one aggregate quota.** All envelopes whose terminal is
not in cache — genuine out-of-district or freshly rotated terminals and
attackers together, indistinguishable offline — share a single strict
budget of queue slots and airtime (study value: at most 5% of a node's
forwarding capacity, H, to be set by exercise, §18.4), always queue 3
(normal), with their own small seen-set that can never block a verified
object. The budget is never subdivided by `terminal_id`, source address or
any other value the sender chooses: per-identity quota over forgeable
identities is no quota, only bookkeeping. Format, time and identifier
checks (1–3) still apply, so unknown traffic is at least well-formed,
unexpired and hash-bound; its signature is checked by whoever finally can
— a gateway with a city cache, or the institution — and an envelope nobody
can authenticate by expiry dies unmourned. Declared residual: an attacker
can spend the whole aggregate share and starve genuine unknown terminals
in that district for as long as it can transmit. That is a bounded denial
of a fallback path, priced against the alternative — dropping every
terminal a cache missed — and §25 keeps it on the list.

A relay never modifies anything except `ttl`, never originates an
acknowledgment, never re-seals, re-signs or "repairs" an object, and
never holds an envelope past expiry to help: late presentment is rejected
by the settlement system (§3.7), so hoarding only manufactures ambiguity.
Seen-set sizing is not free: a gateway seeing 2,000 envelopes/hour for a
4-hour validity holds 8,000 ids (~128 KB plus overhead); a city egress
seeing 13,000/hour holds ~52,000 (~0.8 MB of ids). Trivial for fixed nodes,
a real budget line for cheap terminals, and the reason validity windows
are hours, not days. Signature verification is the other budget: it now
happens before dedup, so a flood of distinct well-formed junk from a
cached terminal id costs one verification each until the per-neighbor
quota cuts it — quota checks on the *link* therefore run before step 4 as
a rate limiter, while quota *accounting* per terminal runs after it, since
only a verified signature may spend a terminal's budget.

### 19.5 Mode B claims and the merchant's verification procedure

**Applet profile, 139 B**: `version_type` 1, `flags` 1, `scheme_id` 2,
`issuer_id` 4, `credential_id` 16, `load_epoch` 2, `counter` 4,
`amount_cents` 3, `balance_after_cents` 3, `payee_id` 16,
`invoice_challenge` 12, `terminal_issued_at` 4, `terminal_accept_until` 4, `policy_id` 2,
`assurance_caps_code` 1, `signature` 64. No envelope id field: the id is
derived from (credential, counter); `load_epoch` is accounting, not identity (§19.9), so a clone fork collides by
construction instead of by luck (§11). `balance_after` is what makes a
fork visible at clearing even when counters were manipulated.

**Limited-use-key profile, 241 B**: token certificate 134 B
(`version_type` 1, `flags` 1, `scheme_id` 2, `issuer_id` 4, `token_id`
16, public key 33, `max_amount_cents` 3, `expires_at` 4, `load_epoch` 2,
`issuer_key_id` 4, `issuer_signature` 64) plus claim 107 B
(`version_type` 1, `flags` 1, `payee_id` 16, `amount_cents` 3,
`invoice_challenge` 12, `terminal_issued_at` 4, `terminal_accept_until` 4, `policy_id` 2,
`signature` 64, by the single-use key). One token, one payment, amount
at most the token maximum; the unspent remainder is locked until
presentment or expiry and then returned. Denominations and their friction
are §20.3.

First contact adds the credential certificate (139 + 138 = 277 B applet
bundle), which is why §16.2 specifies multi-frame optical codes or NFC
for first contact and one static code thereafter.

Replay across modes, epochs and schemes, closed by construction rather
than by vigilance: every signature has its own domain (§19.1), so a claim
is never an instruction and an instruction is never a claim; the invoice
challenge is single use across both modes (§19.3), so one checkout cannot
collect in Mode A and Mode B; `scheme_id` and `policy_id` are inside the
signed bytes, and the limited-use claim, the one object with no scheme
field of its own, is bound to its token certificate — which carries the
scheme — through the signature input (§19.1); `load_epoch` is monotonic
per credential, a claim from an epoch the terminal's snapshot has already
superseded is refused, and credential rotation mints a new credential id,
so no counter ever restarts under an identity that has history. What
offline verification still cannot do is named in the table's own terms: a
terminal cannot know a revocation issued after its snapshot, a counter
spent at another merchant, or a balance the applet did not enforce. The
checks below are everything checkable at the till; the rest is caps,
snapshot decay and deferred detection (§10, §11), and any version of this
section that reads as prevention of cross-merchant double-spend is wrong.

Merchant verification, in order, with the failure action named. The
terminal, not the shopkeeper, does this; the shopkeeper sees one of
three outcomes in plain words.

| # | Check | On failure |
|---|---|---|
| 1 | Terminal has trusted time, a valid policy bundle and a revocation snapshot inside the decay table (§10) | Refuse Mode B entirely; offer card/cash. No snapshot, no purse |
| 2 | Format, version, lengths, reserved bits | Refuse, log |
| 3 | Certificate signature to a policy-bundle key; validity window; assurance tier allows Mode B | Refuse |
| 4 | Credential/token not in revocation snapshot | Refuse, log signed evidence |
| 5 | Claim signature under the claim domain for its profile; challenge equals the invoice this terminal just issued, unused in either mode, mode offered includes Mode B | Refuse — this is the replay and substituted-code check |
| 6 | `payee_id` is this merchant; amount equals the invoice; amount within per-transaction cap for tier; guaranteed aggregate for snapshot age (§28.2) | Refuse |
| 7 | Times: issued within skew, `terminal_accept_until` not passed, credential not expired | Refuse |
| 8 | Counter greater than the last counter seen from this credential at this terminal; claim id not already accepted | Refuse, log signed evidence (possible clone) |
| 9 | Balance-after consistent with cap and amount (applet); per-payer-per-merchant limits where the profile allows them (T2 only — T1 tokens are unlinkable, §20.5) and merchant category/turnover limits (§10, §21.4) | Refuse or accept a smaller basket, never split to evade a cap |
| 10 | Append hash-chained audit record with snapshot age (§11), store claim, mark challenge used | If storage fails, refuse: an unrecorded acceptance is unpayable |
| 11 | Display **conditional** acceptance with the amount and the words the scheme mandates | Never an unqualified "approved" (§11) |

**Audit record, 126 B (type 15)** — the object good faith rests on
(§11.1), specified rather than invoked: `version_type` 1, `flags` 1
(§19.1; Mode C bit as issued, queue bits zero), `terminal_id` 8,
`record_seq` 4 (monotonic per terminal, never reused), `prev_hash` 16
(leftmost 16 B of the hash of the previous record under the audit-record
domain; the first record of a chain names the terminal certificate's
hash, so a chain cannot be transplanted between terminals), `claim_hash`
16 (leftmost 16 B of the hash of the whole claim as presented),
`snapshot_id` 4, `snapshot_age_hours` 2 (age at acceptance, from the
snapshot's `issued_at` against trusted terminal time), `policy_id` 2,
`terminal_time` 4, `result` 1 (accepted in good faith; accepted beyond
the guaranteed aggregate at the merchant's own risk, §27.2; refused after
debit, the waiver case of §11.3; mode transition, §27.6, with the
`claim_hash` slot carrying the encoded cause below and `amount_cents`
zero), `amount_cents` 3, terminal `signature` 64.
1+1+8+4+16+16+4+2+2+4+1+3+64 = **126 B**.

**The transition cause, encoded in the `claim_hash` slot — 16 bytes, no
byte added.** v0.6 promised the cause in §27.6 and zeroed the only field
that could hold it. Layout: `cause_type` 1, `key_id` 2, `sequence` 4,
`observed` 2, `detail` 1, reserved zero 6 (= 16). The Mode C bit in
`flags` is the state after the transition (1 = entered, 0 = left);
`snapshot_id`, `snapshot_age_hours`, `policy_id` and `terminal_time` are
as at the transition; `amount_cents` is zero, and the audit record is not
a payment object, so §19.1's zero-amount rule does not apply to it.
Fields a cause type does not name are zero, and an unknown `cause_type`,
a non-zero reserved byte or a non-zero unnamed field is a malformed
record. Types: **1 directive** — the directive's `key_id` and `sequence`,
`detail` its `action` (§27.4); **2 automatic local entry** — `observed`
the hours since the last successful egress acknowledgment, saturating,
`detail` bit 0 sustained queue pressure under the bundle's automatic
Mode C threshold and bit 1 snapshot age past its threshold, at least one
set (§27.6); **3 pre-delegated trigger** — `observed` the value measured
against the bundle's activation threshold, in that threshold's units
(§28.1); **4 stable-connectivity exit** — `observed` the minutes
connectivity and acknowledgments had been stable, saturating, the
record's snapshot age showing the full-caps condition; **5 directive
expiry with no local trigger still holding** — the expired directive's
`key_id` and `sequence`, `detail` its `action`. Honest bound, the same as acceptance:
a directive sequence and a snapshot age can be re-evaluated at clearing
from signed facts, while queue pressure and local observed values are
the terminal's signed, ordered and falsifiable claim, not independent
proof — good faith is judged by that record and the policy in force
(§27.6), never by a cause nobody wrote down.

What it proves and what it does
not: clearing re-evaluates the checklist from signed facts — the claim
itself (caps, challenge, payee), the named snapshot's actual contents
(was the credential absent from *that* snapshot?), the policy in force,
and the chain, whose sequence gaps make omitted records visible and whose
amounts reconstruct the guaranteed aggregate the terminal spent. It does
not prove the terminal's clock was honest (§19.9) or that goods changed
hands (§11.6); it makes the merchant's account of the checklist signed,
ordered and falsifiable, which is what §11.1 asks of it. A claim presented
without its audit record, or with a broken chain, is not in good faith —
it may still compete for the purse (§11.1 item 1), never for the fund.

Storage, sized: claim plus audit record is 139 + 126 = 265 B in the applet
profile and 241 + 126 = 367 B in the limited-use profile, so 10,000 stored
claims with audit records is ~2.7–3.7 MB depending on profile mix. A supermarket accepting a 500k city's share of essentials for a
week is a terminal-storage non-problem and a presentment-queue problem;
§11's deadlines, not memory, are the constraint. Revocation snapshots are specified in §28.2 (central 6.60 MB, daily delta ~73 KB, H); their size is a published readiness metric (§15.6). The local acceptance/refusal receipt is 97 B, never relayed (§11.3); a card applet must hold a 16-claim pending log (~3.7 KB, H) or the number moves in procurement, not the mechanism.

### 19.6 Fragmentation, reassembly, airtime and the quantified derating

Fragmentation is per link, only where the object does not fit the frame,
and never end to end: a relay reassembles, verifies and re-fragments for
the next link, so a narrow bridge does not tax the whole mesh with its
frame size. v0.4's fragments carried only a digest of the whole object
and up to two candidate payloads per index, which is a combinatorial
invitation — two candidates at each of six indexes is 64 assemblies, at
twenty-six indexes it is a denial of service with extra steps — and a
digest *inside* a fragment authenticates nothing, since an attacker
hashes its own junk correctly. What binds fragments is a manifest fixed
before them.

**Manifest**, sent first, one frame: `version_type` 1 (type 10),
`object_digest` 12 (leftmost 12 B of SHA-256(`pix-mesh/2/object` ‖ 0x00 ‖
whole object)), `total_length` 2, `count` 1, then `count` fragment
digests of 8 bytes each (leftmost 8 B of SHA-256(`pix-mesh/2/fragment` ‖
0x00 ‖ index ‖ fragment payload)) — 16 + 8·count bytes. All fragments
but the last are equal length, derived from `total_length` and `count`, so
no length travels per fragment. **Fragment**: `version_type` 1,
`manifest_id` 8 (leftmost 8 B of the manifest's hash — an identifier, not
a security anchor; an ambiguous id is dropped), `index` 1, payload. A
receiver accepts a fragment only if it matches the manifest's digest for
that index — a 64-bit second-preimage target, chosen by the sender, not
the attacker — so each manifest has exactly one candidate assembly, and
the explosion is gone by construction. On completion the object digest,
then the object's own signature (§19.4), decide: the manifest is
unauthenticated and proves only internal consistency, never origin.

Bounds, because unauthenticated manifests are still a flood surface: at
most N concurrent manifests per neighbor and per interface (policy), at
most two manifests per `object_digest`, reassembly expiry with the object
or a short policy timer, whichever is sooner, `total_length` at most the
334-byte relay budget, `count` at most 32, and a neighbor whose manifests
repeatedly fail object digest or signature is quota-cut. On a link with no
authenticated neighbor identity — raw long-range radio is the honest
example — an attacker can race junk manifests for a digest it observed and
waste the slots until expiry. That bounds the attack to wasted airtime and
delayed reassembly; it does not eliminate it, authenticated link layers
are a deployment choice this concept does not smuggle in, and §25 keeps it
on the list.

**Selective repeat, addressed.** The receiver asks the neighbor that sent
the manifest for missing indexes only: `version_type` 1 (type 12),
`manifest_id` 8, `round` 1, bitmap 4 — 14 bytes, link-local, never
relayed, rate-limited per neighbor, at most a policy number of rounds,
and honored only for a manifest the sender actually sent on that link
within its reassembly window. Never whole-envelope retry: the derating
arithmetic below is the reason. **A lost manifest has a sender, not a
hope:** if no request or completion is heard within the policy timeout,
the sender retransmits the manifest once per round, at most the policy
number of rounds; fragments without a manifest are dropped, never
buffered on hope. The manifest's own loss is already inside the ×1.111
selective-repeat derating below (every frame, manifest included, is
retransmitted until it lands at 10% loss, H); what v0.5 lacked was not
airtime but a rule for who speaks next.

Counts on the §5 frame sizes (fragment header 10 B; manifest included;
direct = fits one frame, no manifest):

| Object | SF7 (255 B) | SF8 (138 B) | SF9 (66 B) | SF10 (24 B) |
|---|---|---|---|---|
| 334 B envelope | 2 frags + 32 B manifest, 386 B on air | 3 + 40 B, 404 B | 6 + 64 B, 458 B | **not specified** |
| 145 B acknowledgment | direct | 2 + 32 B, 197 B | 3 + 40 B, 215 B | not specified |
| 139 B Mode B claim | direct | 2 + 32 B, 191 B | 3 + 40 B, 209 B | not specified |

SF9 is tight and the tightness is declared: six 56-byte payloads hold
336 bytes against a 334-byte envelope, and the 64-byte manifest fits a
66-byte frame with two bytes to spare. Any future field added to the
envelope breaks SF9 into seven fragments and a manifest that no longer
fits its own frame, which is exactly the kind of consequence a field
proposal must price. **SF10 leaves Mode A in v0.5**: a 24-byte frame holds
a 14-byte payload, the envelope needs 24 fragments and a 208-byte manifest
that cannot travel in one frame, and a manifest-of-manifests to rescue the
slowest, most fragile setting is complexity bought for the worst case.
v0.4's SF10 capacity figures are therefore withdrawn, not derated; SF10
remains usable for short coordination messages under Mode C rules, which
are not payment objects and must not inherit this section's claims.
Overhead is real and now visible: 16% on air at SF7 for the envelope, 21%
at SF8, 37% at SF9, before retransmission — the price of knowing which
fragment is yours, against v0.4's cheaper format that did not know.

**The formula, implemented, not remembered.** AN1200.13: symbol time
`T = 2^SF / BW`; preamble `(8 + 4.25)·T`; payload symbols
`8 + max(ceil((8·PL − 4·SF + 28 + 16·CRC − 20·IH) / (4·(SF − 2·DE)))·(CR + 4), 0)`,
here BW = 125 kHz, CR = 1 (4/5), CRC = 1, IH = 0 (explicit header), DE = 1
only where symbol time exceeds 16 ms (SF11/12). Symbol times are 1.024 /
2.048 / 4.096 / 8.192 ms at SF7–SF10. The largest frame inside 400 ms is
therefore 255 B at SF7 (399.6 ms; the radio's own limit and the
regulation's arrive together), 138 B at SF8 (399.9 ms; 139 B is 410.1 ms),
66 B at SF9 (390.1 ms; 67 B is 410.6 ms), 24 B at SF10 (370.7 ms). SF9's
tightness is declared in the format above: six 56-byte payloads hold 336
bytes against a 334-byte envelope. Airtime per object, manifest first,
fragments equal but for the last, direct where the object fits one frame:

| Object | SF7 | SF8 | SF9 |
|---|---|---|---|
| Envelope 334 B | 32+177+177 B, **0.646 s** | 40+122+122+120, **1.231 s** | 64+66×5+64, **2.731 s** |
| Acknowledgment 145 B | direct, 0.236 s | 32+83+82, 0.657 s | 40+59+59+57, 1.376 s |
| Mode B claim 139 / 241 B | 0.231 / 0.379 s | 0.647 / 0.903 s | 1.335 / 2.177 s |
| Coordination 105 / directive 107 B | 0.179 / 0.185 s | 0.318 / 0.328 s | 1.007 / 1.027 s |
| Gradient beacon 126 B | 0.210 s | 0.369 s | 1.274 s |
| Revocation notice 217 / 329 B | 0.343 / 0.636 s | 0.841 / 1.231 s | 1.848 / 2.731 s |
| Selective-repeat request 14 B | 46 ms | 82 ms | 165 ms |
| **Mode A round trip** | **0.882 s** | **1.888 s** | **4.107 s** |

**Channels, reconciled with the regulation instead of waved at it.** The
bands are 902–907.5 and 915–928 MHz (Ato 14448/2017, item 10). A 200 kHz
raster in 915–928 MHz holds 64 channels of 125 kHz (915.2 to 927.8 MHz —
the raster the regional long-range parameters already use, §24; channel
separation must be at least the greater of 25 kHz and the 20 dB bandwidth,
which 200 kHz satisfies for 125 kHz channels, subject to certification
measurement). Three legal shapes exist and the design must pick one per
deployment, in writing: **(i) Hybrid, the planning default** — eight
channels of that raster per gateway area, pseudo-random hopping per frame,
at most 0.4 s on any frequency in 3.2 s, spectral density and power limits
with hopping off (item 10.4). A transmitter keeps a dwell ledger per
frequency; six SF9 fragments go on six different channels back to back,
and a retry waits for a channel its ledger allows, which is a scheduling
constraint, not a duty cycle. **(ii) Full hopping** — at least 35
frequencies (all 64, in practice), 0.4 s in 14 s per frequency, up to 1 W
(item 10.2.5). This is compliant by construction and has more spectrum,
and this document claims none of that capacity: a gateway that must hear
64 channels is eight concentrators or a software radio, co-channel and
adjacent-channel behavior in a dense city is unmeasured, and multiplying
the table by eight on paper is how concepts lie. It is the fallback if
hybrid certification fails at the power a deployment needs, priced as
gateway hardware, not as free capacity. **The 2025 amendment belongs in this paragraph, not in a footnote: **Ato
nº 14158, of 1 Oct 2025, revoked item 10.3.4.4** — the waiver of the
500 kHz minimum bandwidth in the alternative digital-modulation
evaluation — **and tightened item 10.6 to 30 dB in the alternative
method** (consolidated text updated 14 Oct 2025, §24). Item 10.4.2, the
hybrid item, still refers to 10.3.2/10.3.3/10.3.4 without citing 10.3.1,
so shape (i) survives as a reading of the current text; it is now a
deliberately more fragile reading than v0.5 admitted, because the
regulator has already moved once in the tightening direction, and a
deployment that cannot afford shape (ii) as a fallback has not priced
its own radio. Certification, not this document, decides. **(iii) Low
field strength** —
50 mV/m at 3 m in these bands is ~0.75 mW EIRP, roughly 21 dB below a
+20 dBm bridge: no hopping rules, and no bridge range either. Named so
nobody discovers it in a procurement. Equipment certification decides
what a given radio may do (§23); this section is a reading of the act, not
legal advice, and a deployment publishes its shape, raster and table.

**Occupancy, collisions and the deaf gateway.** Useful occupancy S is a
hypothesis and now it is a legible one: for pure ALOHA, `S = G·e^(−2G)`
for offered load G per channel, maximum 18.4% at G = 0.5, where 63% of
frames collide. S = 5% corresponds to G ≈ 0.056 and ~11% collision loss;
S = 10% to G ≈ 0.13 and ~23% loss; S = 3% is a band shared with everyone
else who owns a radio, which unlicensed spectrum is. Capture effect and
spreading-factor quasi-orthogonality help; external interference, hidden
nodes and multi-frame objects hurt; none is measured here, so the table
carries all three S values and planning uses 5%. Collision loss is already
inside S and must not be derated twice — v0.4 did; what is derated
separately is non-collision fragment loss (fading, H: 10%, selective
repeat costing ×1.111 airtime plus 14-byte requests), a 5% control reserve
(coordination, directives and beacons measured below at 0.4–2.1% of the
useful budget, **and the 14-byte selective-repeat requests, which are
inside this reserve, not outside the table**: at 10% fragment loss (H) a
round trip needs an expected ~0.21 requests at SF7, ~0.52 at SF8 and
~0.84 at SF9 — a request only where a manifest arrived and a fragment did
not — costing ~10 / ~42 / ~138 ms against derated round trips of ~0.98 /
~2.10 / ~4.56 s, i.e. **~1.0% / ~2.0% / ~3.0% of payment airtime**. Control
plus requests is therefore ~1.4% of the useful budget at SF7, ~2.5% at SF8
and ~5.0% at SF9: the 5% reserve is conservative at SF7 and SF8 and has
**no margin at SF9**, which is one more reason §5 refuses to call an SF9
area covered. H), and **gateway deafness**: one transmitter blanks all eight receivers
while it sends acknowledgments. At planning capacity the gateway
transmits 9.2% of the time at SF7, 11.7% at SF8, 11.3% at SF9, and the net
figures in §5 are the fixed point of that loss, not a footnote to it. The
downlink ceiling itself does not bind first: even at a hypothesized 50%
transmit duty a gateway could send ~6,872 acknowledgments/hour at SF7
and ~1,177 at SF9, against net area capacities of 1,268 and 266 — ALOHA
uplink and deafness bind long before dwell does, because 0.4 s per channel
per 3.2 s across eight channels permits, in the limit, continuous
transmission. What dwell does bind is burst shape: no frame over 400 ms,
no channel revisited inside its ledger window, and a gateway that queues
acknowledgments must schedule them across channels instead of draining
them on one.

**Control traffic, counted.** A 10k neighborhood at §27.3's hypotheses —
11 coordination messages/hour, directive repetition every 15 minutes, a
gateway beacon every 5 minutes on the bridge (twice the local epoch, H) —
is 5.2 s of airtime/hour at
SF7, 9.2 s at SF8, 30.5 s at SF9: 0.4%, 0.6% and 2.1% of the 5% useful
budget. Coordination remains affordable at 334 bytes (its ~1,618 B/hour is
~1.9% of essential-peak envelope bytes, not v0.4-era 2.3%); what would not
be affordable is coordination as chat, beacons as heartbeat, or directives
repeated by every node across a bridge instead of once per area. Queue 0
(§27.2) is small because it is quota-capped, and the caps are the design.

**Quotas must adapt, because a fixed one is fiction at SF9.** Fifty
eligible terminals (H, §27.3) sharing one area fairly get ~25
envelopes/hour each at SF7 planning capacity and **~5/hour at SF9**. A
fixed study quota of 60/hour per terminal over a LoRa bridge therefore
promises twelve times what an SF9 area holds, and one terminal spending it
at SF9 consumes ~182 s/hour of envelope airtime — ~13% of the entire
useful budget. Corrected: the gateway announces the current per-terminal
quota class in its beacon (`capacity_class`, §19.11), computed from its
spreading factor, eligible-terminal count and observed occupancy; fair
queueing per terminal (§27.2) does the rest, and a supermarket that needs
more than its share needs a second bridge or a wire, stated as
infrastructure rather than discovered as congestion.

**Bulk objects do not cross bridges in a crisis, with new numbers.** At
maximum frames, 14 bytes of bulk header (H), S = 5% and selective repeat,
one area moves ~217 B/s at SF7, ~112 B/s at SF8, ~48 B/s at SF9. The
168,433-byte policy bundle is ~13 minutes of an entire SF7 area, ~58
minutes at SF9; the central 6.60 MB revocation snapshot is **~8.4 hours at
SF7 and ~38 hours at SF9**, exclusive use; a 73 KB daily delta is ~6
minutes at SF7, ~25 at SF9, and the high-scenario 365 KB delta ~28 and
~127 minutes. §28's rules stand with these figures: snapshots never by
LoRa in a crisis, bundles in peacetime and by carriage, deltas only after
payments and preferably by local mesh or carriage. Storage was never the
constraint (district cache ~465 KB + central snapshot 6.6 MB ≈ 7.1 MB; a
city gateway ~23 MB + 6.6 MB ≈ 29.6 MB); distribution and freshness are.

**Seen-sets at Mode C validity.** Entries are not 16 bytes in any real
table; at ~32 bytes with overhead (H), envelopes and acknowledgments
together: a gateway at SF7 planning capacity over 24 hours holds 30,432 envelopes
(1,268 × 24), ~2.0 MB of seen-set with acknowledgments; an SF9 area ~0.5 MB; a city egress seeing
12,833/hour holds ~51,000 envelopes over 4 hours (~3.3 MB seen, ~2.1 MB
reverse state) and ~308,000 over Mode C's 24 hours (~19.7 MB and ~12.3
MB). Trivial for fixed nodes, a real budget for cheap terminals, and one
more reason validity is hours and Mode C's day is a priced exception
(§27.2), not a default. Bridge latency follows the queue: one SF9 round
trip is 4.1 s of airtime before waiting, mean wait is ~4× service at 80%
of capacity and ~9× at 90%, and an area planned at its essential peak
with 3.5% margin (§5) is an area whose acknowledgments arrive in tens of
minutes at peak. The checkout deadline does not extend (§27.2); the
merchant decision was already made under §3.7.

### 19.7 What the formats leak

There is no rotating stable terminal id, and v0.5 removes the phrase
wherever v0.4 used it. Relay verification works by looking the terminal up
in a district certificate cache; a rotating pseudonym is either in the
cache, in which case the cache maps it to the shop, or not in the cache, in
which case the signature cannot be checked and the envelope is
unknown-origin. Real unlinkability would need group or blind credentials
with revocation that survives offline — a research project, not a field
rename — and this concept does not claim it. `terminal_id` is stable, the
certificate (shop name included) is held by every relay in the district,
and the honest privacy claim is therefore: **amount, payer and payee id are
hidden from relays; which shop, when, how often, in which queue, for
which destination institution, and whether an answer came back, are not.**
A relay with the cache knows the shop's name and its essentials class, and
traffic volume per shop per hour is commercial information this design
leaks to its own relays; minimisation is retention limits and relay duties
(§12, §23), not cryptography it does not have. The accepting merchant sees
more, by the §19.2 correction: credential id, counter and institution of
its own customer, linkable across visits to that shop until the credential
rotates — comparable to a card number seen by a till, stated rather than
discovered later. Shorter credential rotation trades this against
provisioning load; the policy bundle sets it, and §15.6 should publish it.

Mode B claims are readable by the accepting merchant by design and linkable
for the life of the credential (§19.10 — a load epoch unlinks nothing); the limited-use-key profile is better here,
because each token is a fresh key, and worse everywhere else (§20.3).
Queue 1 itself leaks that a payment was essential; no category code
travels per payment (§12), though the terminal's certified class is in the
cache, and in Mode C everything carried is essential, which is the only
real fix. Acknowledgment timing leaks settlement latency per institution
to any observer of the mesh. None of this is cash-like privacy, and §14
already says so; v0.5's contribution is that the formats no longer
contradict the admission.

### 19.8 Mode A at the institution: verification, counter window, and what the invoice hash does not prove

v0.4 specified the merchant's verification procedure step by step and
left the institution's to a sentence. That asymmetry hid two defects:
a strictly monotonic counter check, which mesh reordering breaks on
the first busy day, and an `invoice_hash` that sounded like
verification and is not. Both are corrected here.

**Procedure, in order.** The institution is online; balance, limits
and revocation are live facts there, which is exactly why Mode A
needs no offline enforcement. Drop or reject on first failure, record
the reason, and never consume a counter for an instruction that was
not authenticated.

| # | Check | On failure |
|---|---|---|
| 1 | Length, version, reserved bits, the type-and-queue combination of §19.1; destination institution is this one; **recompute `envelope_id`** from the associated-data fields, `enc` and ciphertext (§19.2) and require equality with the header's | Drop, count. Forged bytes bearing a genuine id die here, before the id is believed for anything |
| 2 | **Authenticated duplicate only:** the recomputed `envelope_id` is already decided **and** the seal opens — decrypt as at step 4, the AEAD verifying ciphertext and associated data together | Return the original outcome, unchanged, with a new `ack_seq` (§3.7 idempotency), under the `ack_key` decrypted from the resent envelope itself, never one the presenter asserts and never one the institution had to store. The recomputed id binds the associated-data fields, `enc` and ciphertext, so a duplicate answered here is the same sealed bytes — `ttl`, mutable and excluded from the id, is the only field that may legitimately differ. This check comes before expiry and every check on new facts, so a genuine duplicate can never be re-decided, but after byte authentication, so an unauthenticated one is never answered at all: v0.6 returned the outcome on the header's word, which moved no money and still claimed an idempotency it had not authenticated (§25) |
| 3 | Outer validity: `issued_at` not in the future beyond the policy skew allowance, `expires_at` not passed by the institution's trusted time, and `expires_at − issued_at` within the policy maximum transport validity | Reject as expired or malformed. No counter consumed: an expired envelope can never become valid later |
| 4 | Decrypt the inner instruction; the immutable outer fields of §19.2 step 6 are the associated data — never the whole header, which holds `ttl` and the signature — so a ciphertext moved to another envelope fails here | Drop, count. Unauthenticated bytes move no state |
| 5 | Credential exists, belongs to this institution, is not revoked, suspended or retired, and the signing profile matches the credential | Reject with reason |
| 6 | Payer signature over the inner instruction, with domain separation | Reject. No counter consumed, no window movement — a forged instruction with a huge counter must not be able to push the window past the genuine ones |
| 7 | **Payer-signed expiry:** `payer_expires_at` not passed, and not further in the future than the policy maximum transport validity plus skew | Reject as expired. This is the check v0.4 could not make, because the field did not exist (below) |
| 8 | Amount positive and within scheme and account limits; `payee_id` exists and may receive; currency and policy in force | Reject with reason; the counter is consumed (step 10), because the instruction was authentic and decided |
| 9 | Counter inside the acceptance window and not already used — or used by **this same core**, in which case the stored outcome is returned (below) | Reject as conflict or too old, with the reasons distinguished in the acknowledgment and in metrics |
| 10 | Decide once, atomically with recording the outcome by `envelope_id` **and by `(credential_id, counter, core_hash)`** and consuming the counter: settle, queue with a hold if the core is down (§11.5), or reject for funds or limits | There is no state in which money moved and the outcome was not recorded, or the reverse |
| 11 | Emit the signed acknowledgment (§19.3) toward the terminal | Absence of the acknowledgment at the till still means state unknown (§3.7) |

Two things are deliberately **not** conditions of settlement. The
outer terminal signature is verified when the terminal's certificate
is available and its absence or an unknown terminal is a risk signal
with tighter limits, not a veto: the debit authority is the payer's
signature, and making a citizen's payment depend on a district cache
the institution may not hold would recreate, at the centre, the
implementability defect §19.2 removed at the relay. And the invoice
is not checked, because the institution does not have it (below).

**The counter window.** A mesh reorders by design: two envelopes
signed minutes apart can arrive hours apart, in either order, and a
third can expire in a dead end and never arrive at all. An institution
that demands `counter > last seen` rejects genuine payments for the
crime of taking a slower path, and an institution that waits for gaps
to fill waits forever. The check is therefore a sliding acceptance
window of the kind network security protocols have used for
anti-replay for decades (§24): the institution keeps, per credential,
the highest authenticated counter `H` and a bitmap of the **256**
counters ending at `H` (32 bytes). An authenticated counter `S` is:

- **inside the window and unused** — accepted for decision, bit set.
  This is the normal reordered case, not an anomaly;
- **inside the window and used, under a different `envelope_id`** —
  decided by the core, not by the bytes that carried it. The outcome is
  stored by `(credential_id, counter, core_hash)`: the **same core**
  re-sealed — a terminal that lost its stored bytes, or anyone who saw
  the instruction in clear at the till and sealed it again — returns the
  **original outcome**, exactly as §19.2 promises, never a bare replay
  rejection. A **different core** under the same counter is a conflict:
  a cloned or malfunctioning signing key, rejected, logged as signed
  evidence, and counted toward credential suspension policy. One
  denial is declared rather than designed away: who saw the 283-byte
  clear bundle at the till (the merchant's own staff, a captured optical
  code) can re-seal the same instruction under its own `ack_key` and race
  the genuine envelope. Payee, amount and counter are payer-signed, so
  no money moves anywhere else; what the attacker can steal is the
  **acknowledgment** — the answer goes to the re-sealer's key, and the
  genuine terminal, retrying its stored bytes, receives the original
  outcome under its own `ack_key` by the rule above, one retry later.
  Bounded denial of promptness, attributable at reconciliation, not a
  payment hole; a design that claimed otherwise would need the payer to
  sign the terminal's `ack_key`, which §19.2 deliberately keeps
  terminal-asserted;
- **below the window** — too old to distinguish from a replay.
  Rejected as too old. The genuine envelope that arrives this late
  has almost certainly also expired at step 3 or 7; where it has not,
  the loss is the merchant's priced risk if goods were released
  without an acknowledgment (§11), and the acknowledgment says so
  in plain reason codes, never as fraud;
- **above `H`** — accepted for decision and the window advances to
  `S`, but only after steps 5–8 pass, and only within a forward jump of
  **256** (the window's own width, H). A jump larger than the window is
  held for online resynchronisation of the credential rather than
  settled or silently dropped. v0.5 allowed 4,096, which contradicted
  its own sentence: one signature from a compromised app, 4,096 counters
  ahead, would have advanced a 256-wide window past every genuine
  instruction the owner could still present and locked the owner out.
  At 256 the worst one signature can do is consume its own counter and
  push the window to where honest instructions — at most 64
  unacknowledged, below — are still inside it or recoverable by
  resynchronisation, and no honest device jumps 256 payments either.

The window is sized against the device rule, not against hope: a
payer device may hold at most **64 unacknowledged Mode A
instructions** per credential (H), an instruction leaving that count
when its acknowledgment arrives or its payer-signed expiry plus skew
passes. Honest reordering therefore spans at most 64 counters among
instructions that can still settle, and a 256-wide window is four
times that span. A device that ignores the rule can only lock out its
own credential; it cannot spend twice, because a counter is consumed
at most once and an `envelope_id` decided at most once.

What the counter is not: on an ordinary phone (T0) the keystore holds
the signing key and does not maintain the counter, so the counter is
app-maintained and a compromised app can choose it. The counter is a
replay and idempotency instrument, never the security boundary. The
boundary is per-signature user authentication, account limits,
revocation and the fact that nothing is debited until the institution
decides. Gaps in the counter are expected — expired envelopes,
aborted checkouts, dead ends — and a gap alone is never treated as
evidence of fraud, in scheme rules or in a dispute.

**Arrival order, declared.** Mode A settles in the order instructions
are authenticated at the institution, not in counter order and not in
checkout order. The consequence is named rather than hidden: a later
payment can settle first and leave an earlier one rejected for funds,
and of two authentic instructions bearing the same counter under
different envelope ids, the first authenticated wins and the second
is rejected as a counter conflict (the same core, by contrast, returns
the original outcome, above). There is no fairness queue, because a queue
that waits for a mesh to finish reordering is a queue that never
settles. A merchant who releases goods on the acknowledgment is
exposed to none of this; a merchant who releases without one holds
exactly this risk, labeled at the terminal (§3.7, §11).

**`invoice_hash`, honestly.** The invoice is 117 bytes and the
envelope is 334; carrying both would break the 334-byte relay budget
and every radio table built on it, so the invoice does not travel.
What travels is a 16-byte truncated hash of it inside the payer-signed
instruction. That hash proves one thing: whoever held the payer key
signed a commitment to some invoice with that hash. At settlement it
proves nothing about the invoice's contents — the institution cannot
check that the amount and payee in the instruction match the invoice,
cannot see the challenge, and cannot judge the challenge's freshness.
v0.4's phrasing, "bound to the terminal-signed invoice by hash",
invited the reader to assume a verification nobody performs.

The design does not need that verification, and now says why. The
amount and the payee that move money are the ones inside the
payer-signed instruction, constructed by the payer's own device from
the invoice it displayed (§19.3); a terminal that shows one invoice
and hopes for a signature over another amount is defeated by the
payer device building the instruction, not by the hash. The hash earns
its 16 bytes afterwards, in a dispute: the merchant retains the signed
invoice (117 bytes, retained at least as long as the dispute window,
§11.6) and presents it; if it hashes to the signed commitment, the
invoice's amount, payee, challenge and terminal-attested times are
bound to the payment, and if the merchant cannot produce it, the
merchant's account of the checkout is unsupported. Two limits are
declared: a 128-bit truncated hash offers about 64 bits of collision
resistance, ample for dispute evidence and not a foundation for
anything stronger; and challenge freshness in Mode A is, as in Mode B
(§19.9), a fact only the issuing terminal can attest, bounded in
consequence by the payer-signed expiry and the single use of the
counter.

**The payer-signed expiry (new field).** In v0.4 the payer signed the
amount, the payee, the counter and the invoice hash — and no time at
all. The outer validity was written afterwards, by the terminal. A
terminal could therefore warehouse a genuinely signed instruction and
emit it days later under a fresh outer header, and the institution had
no payer-signed fact to refuse it with; the invoice's expiry was
inside a hash it could not open. The inner instruction therefore
carries `payer_expires_at` (4 bytes), set by the payer device as
`invoice.issued_at` plus the bundle's transport validity, which the
payer may shorten (§19.2 canonical semantics) — **never the invoice's
checkout deadline**, the 30–120 s after which the shopkeeper stops
waiting, which v0.5's sentence here conflated with transport validity —
after checking the invoice's times against its own clock within the
skew allowance. Mode A becomes
**334 bytes** (§19.2: the field is `payer_expires_at` inside the payer-signed 81-byte core; the outer header copies it and the institution rejects any difference). The universal relay budget is 334 bytes with no declared headroom, and the fragmentation tables are derived from 334 (§19.6). The payer device's clock is not trusted
time and is not claimed to be: the field bounds how long a signature
can be warehoused, and a device with a badly wrong clock produces
instructions that expire unborn or are refused at step 7 — a
usability failure with a plain reason code, not a hole.

### 19.9 Counters for life, terminal-attested time, and the lying terminal

**Counters never reset.** The Mode B applet counter and the Mode A
signing counter are each **32 bits, monotonic for the life of the
credential, and never reset** — not at a load, not at a new load
epoch, not at a top-up, not at a policy change, not by the issuer, not
by a repair script. A claim's identity is therefore
**(credential, counter)**; v0.4's epoch-in-identity phrasing implied
a counter that could restart with the epoch, which would have made a
genuine claim and a replay indistinguishable across loads. The load
epoch (16 bits) stays in the claim as accounting information — it says
which load the balance came from — and is no part of identity. A new
credential, with a new id and a new key (§19.10), is a new counter
space starting at one; the old credential is retired and can never
sign again, so the spaces cannot collide. Re-personalization of an
applet is a new credential, never a reset of the old one. The T1
profile has no counter at all: a token id is used at most once, and
§20.5 names what that absence costs.

Width, with the arithmetic shown: 2³²−1 counters is about 136 years at
one payment per second without pause, and about 11,800 years at a
thousand payments a day. Counter exhaustion is therefore not a
lifetime event for a citizen credential, and the rule exists so that
nobody has to improvise if it ever approaches: at 256 counters from
the maximum (H) the credential refuses new offline payments, keeps
answering for reconciliation, and is replaced online; it never wraps,
because a wrapped counter is a replay licence. The 16-bit load epoch
is about 179 years of daily loads, with the same refuse-and-replace
rule. A credential that reaches either limit in practice is evidence
of a defect or an attack, and scheme monitoring treats it as such,
not as wear.

**The card has no clock.** A chip card is powered by the terminal in
front of it; it has no battery, no real-time clock and no idea what
day it is except what the terminal tells it. This is the classic
condition of offline chip payment, in which the transaction date in
the card's cryptogram is the terminal's date, supplied to the card
(§24), and v0.4 wrote claim fields as if it were not. The applet claim's
`issued_at` and `accept_until` are therefore renamed
**`terminal_issued_at`** and **`terminal_accept_until`**, in the format
and everywhere in this document, and they mean exactly this: times the
terminal asserted, which the card copied into a signature. The
signature proves the card was shown those times; it does not prove
they were true. The same renaming applies to the T1 claim, for a
different reason stated plainly: a phone has a clock, but it is a
user- and app-influenced clock, and the documented secure hardware on
the open platform does not usually enforce time-validity authorizations
precisely because it lacks an independent secure real-time clock (§24).
Neither profile produces a payer-attested time. Times that decide
money at clearing are therefore taken, wherever possible, from parties
with trusted time: the institution's receipt time, the acquirer's
reconnection log, the credential's certified validity window (§11.3).

**Challenge freshness is a terminal-local fact.** The invoice challenge
(12 random bytes, §19.3) is generated by the terminal, single-use, and
valid for one checkout — a study value of 120 seconds (H), enforced by
the terminal against its own log of challenges issued and used, not
against any time written in the claim. The card's signature over the
challenge proves the card answered that challenge; it cannot prove
when, and no field can make it. What prevents a harvested claim from
being spent later is not freshness theatre but the combination that
already exists: the counter is consumed once, the balance has already
moved, the claim names one payee and one amount, and the presentment
deadline (§11.3) closes the window in trusted time. A terminal whose
random number generation is predictable weakens the first of these
defenses and none of the others; certified terminal randomness is a
certification requirement (§23), and predictable challenges in
harvested claims are a monitored fraud signal, as they have been in
chip payment generally (§24).

**The lying terminal, bounded and declared.** A compromised or
colluding terminal can tell the card any date it likes. The applet
refuses what it can refuse without a clock:

1. times outside the credential's certified validity window, or a
   `terminal_accept_until` more than the policy acceptance window
   after `terminal_issued_at`;
2. a `terminal_issued_at` earlier than the last terminal time the
   applet accepted, minus the policy skew allowance. The applet keeps
   that high-water mark across payments, initialised at provisioning
   and corrected only by an authenticated online issuer script — never
   by a terminal, and never together with any counter change, because
   counters do not change;
3. an amount, cap or balance the applet's own rules refuse, whatever
   date is asserted. Time lies do not mint value: the decrement, the
   caps and the counter are the card's, and the date is the only thing
   the terminal supplies.

What remains, declared as a residual and not solved: a lying terminal
can **backdate** within the skew and high-water limits, which matters
only where a rule foolishly depends on claim time — so §11 is written
so that as few as possible do, and theft-report allocation in
particular does not turn on a terminal-asserted date (§11.4); it can
**postdate** up to the credential's expiry, and thereby poison the
high-water mark and make the card refuse honest terminals afterwards.
That is a denial of service against one card, by a terminal its owner
chose to pay at, with the payment itself bounded by the caps; recovery
is the online issuer script above, and the alternative — no high-water
mark, unlimited backdating — is worse. And a lying terminal in
collusion with a cloned card is the fake-merchant and clone problem of
§21.3–§21.4, bounded by caps, clusters and liability, not by clocks.
A design that claims trusted time inside a passive card is selling
something; this one keeps trusted time where it can exist — terminals
with certified clocks, gateways, the Farol layer (§7), and the
institutions — and labels everything else as asserted.

### 19.10 What is linkable, corrected

v0.4 said Mode B claims were "linkable only within a load epoch". The
format it specified says otherwise: the applet claim carries a stable
16-byte `credential_id` and is verified against a stable certified key,
and neither changes when the purse is loaded. A load epoch is an
accounting number, not a pseudonym. The claim is corrected here rather
than the format, and the reason for that choice is stated, because the
other choice was available.

A pseudonym per load epoch that actually unlinks would need a fresh id
**and** a fresh certified key pair at every load — a new id over the
same key links by the key — which means key generation in the applet
and a certificate issuance at every auto-top-up (§15.4), a revocation
snapshot that must list every live pseudonym of a revoked citizen
instead of one credential, and a counter that either continues across
pseudonyms, linking them by counter range, or restarts, reopening the
replay question §19.9 closed. That machinery would buy unlinkability
between loads of the same purse, from merchants, while the issuer
necessarily knows every pseudonym it certified. This concept declines
it, and pays the honest price of declining: saying what is linkable.

**T2 (applet).** Every claim under one credential is linkable by
anyone who sees two of them: the accepting merchant, merchants who
collude or share an acquirer, and anyone who later obtains the claims.
A credential lives at most **90 days** (H, §10 rotation), and rotation
means a new id and a new key pair, provisioned online after the old
credential is reconciled (§15.4: no reload, and no rotation, on an
unreconciled purse). Rotation therefore breaks merchant-side linkage
across credentials — subject to the correlation that amounts, places
and terminal-asserted times always allow, which no identifier scheme
removes — and breaks nothing at the issuer, who provisioned both and
holds the account. The counter reveals how many offline payments the
credential has made, and the balance-after reveals the purse balance
to every accepting merchant; both are in the claim because fork
detection needs them (§11.2), and a citizen is told this at opt-in in
plain words, not in a privacy policy. This is not cash-like privacy,
not close to it, and no summary of this document may call it private
without the qualification in this paragraph.

**T1 (limited-use keys).** Each token is a fresh key with a random id,
so claims are not linkable by credential at the merchant — the one
privacy advantage of the profile that is worse everywhere else
(§20.5). Three qualifications keep that sentence true: the token
certificate carries the issuer, a load epoch and an expiry, so tokens
provisioned together share those values and narrow the set a claim came
from; denominations and amounts correlate; and the issuer knows exactly
whose token it was. Scheme rules therefore coarsen what can be
coarsened — token expiry on a scheme-wide grid rather than a personal
timestamp, load epoch values that do not encode a provisioning moment —
and the residual is declared: unlinkable by identifier, correlatable by
circumstance, fully known to the issuer.

**Mode A** is unchanged from §19.7: amount, payer and payee hidden from
relays; where and when a payment entered the mesh, and for which
institution, not hidden. The institution, of course, sees everything a
normal instant payment shows it, because Mode A *is* a normal instant
payment that traveled strangely.

Minimum retention follows from the above, not from taste: claims,
invoices and audit records are retained for the dispute window
(§11.6) and the post-episode accounting (§12), and then deleted or
reduced to aggregates, because a contingency system that quietly
becomes a permanent record of who bought food during a disaster has
failed at something more important than payments.

### 19.11 Routing: a signed gradient, a copy budget, and no flooding

Earlier drafts required "directed routing to many egress points" (§9) and
specified none of it. This section specifies the minimum that can be
costed and attacked: a distance gradient originated only by certified
egress, distance that a relay can lengthen but not shorten, strict
descent forwarding, soft reverse state for acknowledgments, and a bounded
copy budget where no gradient exists. It is deliberately not a general
mesh routing protocol — no link-state database, no route discovery per
payment, no coordinates (§27.3's targeting-list argument applies here
with more force).

**The egress beacon, 126 bytes.** Signed part, 46 bytes: `version_type` 1,
`flags` 1 (signer class; queue 2 by type, §19.1), `egress_id` 8, `egress_class` 1 (gateway,
terminal with connectivity, certified phone relay), `sequence` 4
(monotonic per egress), `issued_at` 4, `expires_at` 4, `anchor` 16,
`policy_id` 2, `region_id` 4, `capacity_class` 1; then the 64-byte
signature; then, outside the signature, the 16-byte current chain value.
46 + 64 + 16 = 126. Who may sign: a certified gateway, a terminal in the
district cache that currently holds connectivity, or a phone holding a
short-lived **relay certificate** (121–122 bytes: version, flags, scheme,
8-byte relay pseudonym, public key, class, validity window, issuer key id,
signature — issued in peacetime per credential, rate-limited, rotating, so
a phone can be egress without publishing its credential id). An
uncertified node can carry, forward and physically transport envelopes;
it cannot originate a gradient anyone must believe. The **gateway
certificate (type 23, 125–126 B)** is `version_type` 1, `flags` 1,
`scheme_id` 2, `gateway_id` 8, public key 32/33, `egress_class` 1,
`region_id` 4, `valid_from` 4, `valid_until` 4, `issuer_key_id` 4,
signature 64 — short-lived, renewed online (§23.3), revocable in the
snapshot's gateway section and by emergency notice (§27.5, §28.2). How a
verifier holds it is specified, because a beacon nobody can check is a
rumor: gateway and relay certificates are **cached in peacetime** with the
district terminal cache (gateways are few; the cache line of §19.2 does not
notice them), and a signer outside the cache must **present its certificate
on contact, before any gradient from it is accepted** — verified to a
bundle key, in region, unrevoked in the snapshot held, then cached for its
validity. No certificate, no gradient: the node may still carry envelopes
as an uncertified relay, which is the correct price for arriving unknown. That asymmetry is the
Sybil answer at the routing layer: identities are cheap, certified egress
is not, and the gradient only ever points at the latter.

**Distance by hash chain, because a claimed hop count is a lie waiting
for a motive.** For each beacon the egress picks a fresh seed `s`, sets
`anchor` to the leftmost 16 bytes of H³²(`s`) under the beacon domain
(§19.1), signs the anchor, and emits the beacon with chain value `s`
(distance 0). A relay that rebroadcasts replaces the chain value with its
hash. Any receiver can hash forward at most 32 times, find the anchor, and
learn the distance exactly. A relay can therefore *lengthen* its apparent
distance (hash extra times — self-harm, not an attack) and cannot shorten
it below what it received, because that is a 128-bit preimage problem.
What it can do, stated plainly, is **refuse to increment**: rebroadcast
the beacon unchanged and look one hop closer than it is. The bound is one
hop of advantage per attacking node in a chain, attracting traffic it can
then drop or delay — a sinkhole of radius one hop per identity, priced
below — and two colluding nodes with a side channel can tunnel a fresh
beacon across a city (a wormhole), which no hash chain prevents and this
design does not claim to. Freshness bounds both: beacons expire (study
value 10 minutes, H; 60 seconds after a change of egress state), sequence
numbers never go backwards, a node accepts at most the best two egress
gradients (H) and rebroadcasts each sequence at most once, suppressing
its rebroadcast if it has already heard the same sequence from three
neighbors (H). A beacon whose signer is unknown, revoked, out of region
or expired dies at the first node, exactly like a directive (§27.4).

**What dissemination costs, because it is not free and v0.4 never paid
for it.** Flooding a gradient is flooding. A 10k neighborhood at robust
density (~509 relaying nodes, §18.2), two egress gradients every 10
minutes, is 509 × 2 / 600 ≈ 1.7 transmissions/second across the area
before suppression, ~0.9/s after a hypothesized 50% suppression (H) —
against essential-peak payment traffic of 257/hour × ~10 hops ≈ 0.7
transmissions/second. **The routing plane is the same order of magnitude
as the payment plane it serves**, which is why the epoch is minutes, the
gradient count is two, and any proposal for per-second beacons or a
gradient per egress must show this arithmetic first. Per node it is
trivial (one 132-byte BLE packet, beacon plus link header, a few times per
epoch); per area it is the reason capacity tables in §9 carry a control
reserve instead of pretending payments are alone on the air. Over a LoRa
bridge the gateway's own beacon is one object per epoch — 0.21 s of airtime
at SF7, 1.27 s fragmented at SF9 (§19.6) — and beacons are never relayed
back across a bridge they came from.

**Forwarding rule.** Each node keeps, per neighbor heard directly, the
best verified gradient (egress, distance, expiry) and a link-quality
estimate. An envelope is forwarded only to a neighbor whose verified
distance to some live egress is **strictly smaller** than the node's own,
preferring smaller distance, then better link, then emptier queue as
signalled in the link header; ties are broken by hash of `envelope_id`, so
one envelope does not oscillate and many envelopes spread. Strict descent
plus the seen-set (§19.4) makes loops structurally uninteresting: a copy
cannot climb, cannot revisit a node, and dies at `ttl` (study value 32
hops, H; a LoRa bridge counts as one hop) or expiry, whichever first. The
6-byte link header — type, remaining copy budget, hops taken, queue class,
2-byte neighbor hint — is per-hop, unsigned, and trusted for nothing
except scheduling hints; its queue class in particular decides nothing,
because the receiver derives the queue from the signed object's type and
`flags` (§19.1) and ignores any disagreement. Everything that moves money is inside the signed
object, and a neighbor that lies in its link header can waste its own
quota, not redirect a payment. `capacity_class` in the beacon carries the
egress's current admission state, and it is how quotas adapt: a LoRa
gateway announces the per-terminal envelope quota its area can actually
honor (§19.6 shows why a fixed 60/hour cannot be that number), and
terminals obey the announced class or spend quota at the first relay that
checks.

**The acknowledgment comes back the way the envelope went, or the
envelope goes again.** A relay that forwards an envelope records soft
state — `envelope_id`, the neighbor it came from, the neighbor it went
to, expiry; ~40 bytes per entry with overhead (H) — retained for the
envelope's validity plus the acknowledgment's, capped by policy, oldest
evicted first under pressure. An acknowledgment follows reverse state
where it exists. Where it does not — restart, eviction, carriage, a
different route — this design does **not** flood the acknowledgment, and
v0.5 withdrew directed acknowledgment routing toward `terminal_id` by
district cache as the normal fallback, and it stays withdrawn. The terminal, which is the party that cares, simply
**resends the stored envelope bytes** after a policy timeout with jitter
(H): settlement is idempotent by `(credential_id, counter)` (§19.2), the
institution returns the original outcome with a new `ack_seq`, and the
resent envelope rebuilds reverse state along whatever path works now.
Retry is rate-limited per terminal and counts against its quota, so a
terminal cannot turn anxiety into a flood; at most a policy number of
retries (H) before the state is left honestly unknown (§3.7) until
reconciliation. Sizing: a city egress seeing 12,833 envelopes/hour holds
~51,000 reverse entries over a 4-hour validity (~2.1 MB) and ~308,000 over
Mode C's 24 hours (~12.3 MB) — a fixed node's budget line, and the reason
phones cap soft state and evict, accepting retries instead of memory.

**No gradient: a copy budget, not an epidemic.** A node with no live
gradient — clean circle (§18.3), partition, first minutes of an episode —
holds the envelope and may hand copies to neighbors it meets under
spray-and-wait: the link header carries a remaining copy budget (study
values 4 copies normal, 8 essential, H), a handover splits the budget,
budget 1 means carry-only, and any node that later hears a gradient
forwards by strict descent and stops spraying. **The copy budget is
unsigned and binds honest nodes only:** it rides in the per-hop link
header, so a malicious relay can inflate it, or hand a full budget to
every neighbor it meets, and no signature stops it — the budget could not
be signed without the originator signing every handover it will never see.
The bounds are therefore the ones that do not depend on the attacker's
honesty: the seen-set (once per node, plus §19.4's bounded retries),
per-neighbor quotas, and the policy maximum a receiver will accept — a
budget above the policy maximum for the object's queue is clamped to it,
never believed. What remains possible is a partition flood by a certified
neighbor: attributable, quota-cut, and finite, not a prevented one. The
transmission counts below are honest-node counts and are labeled as such
where they are used. Carriage (§16.2) is this rule with legs. What is refused is unbounded flooding, and the arithmetic
is the refusal: at 10 hops, directed forwarding is ~10–12 transmissions
per envelope including retries, a 4-copy spray at most ~40 **among honest
nodes** (above), and flooding a
500-node neighborhood 500 — 2.5 seconds of BLE airtime and 500 wakeups
for one payment, growing with node count, which is precisely the failure
§9 named and then left unspecified. Residual amplification, priced: a
valid terminal spending its whole local quota (H: 600 envelopes/hour on
the local mesh) through a 4-copy spray generates, among honest relays,
~24,000
transmissions/hour ≈ 6.7/second across an area — visible, quota-bounded,
attributable to a certified terminal, and small against local capacity
(§9); unknown-origin traffic is already capped in aggregate at 5% of a
node's forwarding (H, §19.4) and gets copy budget 1, never spray. Over
LoRa there is no spray at all: one copy, one bridge, selective repeat
(§19.6), because airtime there is the scarce thing itself. A sinkhole node
that attracts envelopes by not incrementing a beacon can drop what it
attracts; the bounds are the second gradient every node keeps and retry by
another path after timeout — stated precisely, because §21.5 must not
promise more: with a live gradient an envelope travels **one** strict-
descent path at a time, not many at once; multi-path here is sequential,
the terminal's retry (§19.4) preferring the other gradient or another
neighbor after a timeout with no acknowledgment, plus spray only where no
gradient exists. **The retry does not deterministically return to the
same sinkhole:** a relay re-forwarding a retry excludes the neighbor its
seen-set entry records for the previous forward (§19.4) whenever another
neighbor offers strict descent, and only then applies the distance, link
and hash tie-break above — so the deterministic tie-break by
`envelope_id`, which would otherwise choose the same neighbor every
time, cannot by itself send the retry back into the node that dropped
the original. The residual is declared: where no alternative
strict-descent neighbor exists (a single bridge, a funnel), where the
alternatives collude, or under the wormhole above, a retry may converge
on the same sinkhole again, bounded by K, expiry and the neighbor
scoring below, and degrading that area to Mode B, card and cash rather
than to a promise. Simultaneous copies down every gradient would multiply
the narrowest airtime by the gradient count to defend against a drop the
retry already heals, and this design declines it. The other bounds are neighbor scoring by observed
acknowledgments returned (H, local only, never gossiped as reputation),
and the fact that dropping payments is the most detectable behavior a
certified node can exhibit at reconciliation. Liveness is still not
guaranteed (§6); it is now at least specified enough to fail measurably.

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
| Chip card (scheme or inclusion card) | Applet balance, counter, caps, PIN | **T2, full caps** | Card issuer and personalization bureau; ordinary procurement |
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
(page views, not devices, §24); a 2026 peer-reviewed study of the open mobile platform
key storage, citing 2023 estimates, puts some form of secure element in
about 45% of open-platform devices and 96% of the closed platform's phones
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
the map is done, and real coverage is a post-concept limit in §26 — a
measurement only the industry can run, never a gate on this concept and
never a percentage this document invents. The measurement is specified so it cannot be
fudged: a provisioning census in the institutions' own apps (attested
tier, platform, NFC, OS version, by region and income band, aggregate
only), an issuer census of chip offline parameters, and an acquirer
census of terminal models, all published with denominators before any
launch claim. Planning until then uses the pessimistic reading: **the
card is the universal offline instrument; the phone purse is a bonus
for the subset that can prove T1 or T2.**

### 20.5 The controls T1 does not have, and what compensates

A single-use hardware key enforces exactly one thing: one signature.
Everything else v0.4's tier table let the reader assume was enforced
"in hardware" is enforced somewhere else, or not at all. The full
inventory, against T2:

| Control | T2 applet | T1 limited-use key | Compensation in T1, or the declared gap |
|---|---|---|---|
| Total offline value | Balance in the applet; value increases only online | Sum of token maxima issued | **Equally hard, by a different route:** the issuer simply does not issue tokens above the cap. Blast radius is bounded at issuance, which is why T1 keeps the same loaded cap (below) |
| Per-transaction cap | Refused inside the applet before any decrement | The key will sign any amount the app presents; `max_amount_cents` is in the issuer's token certificate, not in the key | Merchant refuses a claim above the token maximum or the scheme cap (§19.5); clearing refuses it again. A key spent signing an invalid claim is spent — the value returns only at the deadline (§11.3), which is a usability cost of app defects, named |
| Balance-after and chain consistency | In every claim; forks are visible as branches (§11.2) | None. Tokens are independent | None exists. Fork detection in T1 is per token only: two claims, one token id. A cloned key store is detected token by token, never as a branch, and missing tokens prove nothing until expiry |
| Counter | Lifetime, monotonic (§19.9) | None | Token id single use. No ordering, no gap analysis, no "how many offline payments" signal for risk policy |
| Per-payer-per-merchant limit | Credential id is stable; the terminal can count | **Impossible:** tokens are unlinkable by design (§19.10), so a terminal cannot know two tokens share an owner | Declared gap. Compensated only in aggregate: merchant category/turnover limits, per-event and per-cluster fund limits (§10, §21.4), and denomination structure. Any text that lists per-payer limits as a T1 defense is wrong |
| User authentication | PIN verified by the applet, with its own retry counter | Only if the key was provisioned to require it | **Mandatory, not optional:** a T1 key must be attested as requiring hardware-enforced user authentication for the single signature, invalidated by new biometric enrollment where the platform supports it, or the device is T0. Without this, phone malware spends the whole purse to a colluding merchant in one unattended minute |
| What the user sees | Terminal display and amount spoken (§21.2); the card checks the amount it is given against its caps | The app builds the claim; a compromised app can show one amount and sign another, up to the token maximum | Bounded by token maximum, user authentication per signature, and the merchant's invoice check; not eliminated. The display-integrity residual is larger in T1 than in T2 and is declared as such |
| Time | No clock; high-water mark against backdating (§19.9) | A phone clock the secure hardware does not trust (§19.9); no high-water mark in hardware | Shorter token life — **35 days** (H) against the credential's 90 — so a harvested or warehoused token dies sooner; deadlines in trusted time at clearing |
| Pending-claim log | In the applet, survives the phone (§11.3) | In app storage; lost with the phone or the app data | Not needed for the money: the issuer knows every token issued, so an unpresented token is refunded in full at the deadline with no claim copy at all (§11.3). Lost is only the evidence for a dispute |
| Revocation | One credential id in the snapshot | Every live token id | Snapshot size is a real cost of T1 (§19.5 sizing): a revoked T1 purse is up to a dozen entries, and token life is short partly for this reason |
| Snapshot-age guarantee decay (§28.2) | Merchant-enforced on the guaranteed aggregate; the applet does not know the snapshot age either | Same enforcement point; transaction caps do not halve, so no token remainder is stranded by decay | Decay narrows what the merchant is guaranteed, in both tiers equally; the card remains the universal instrument for the other rows (§20.4) |
| Divisibility | Any amount up to balance and caps | Denominations; at most as many payments as tokens (§20.3) | None. Cash-like friction, already declared |

**Why the loaded cap is nevertheless the same.** Caps exist to bound
loss, and the loss a T1 purse can cause is bounded by what the issuer
issued: R$ 200 of tokens cannot become R$ 201 of valid claims without
a cloned key, and a cloned key is the same class of event, with the
same per-credential excess, as a cloned applet. Halving the T1 cap
would halve the usefulness of the profile that already strands
remainders and runs out of tokens, in exchange for bounding a number
that issuance already bounds. What genuinely differs is *detection*
(no chain, no counter, no per-payer limits) and *display integrity*,
and those are priced where they belong: a higher risk-adjusted
guarantee-fund contribution for T1 exposure (§15.3), mandatory user
authentication, shorter token life, and the standing advice of §20.4
that the phone purse is a bonus and the card is the instrument. If
measured T1 fraud in peacetime use (§15.5) contradicts this paragraph,
the cap is the first parameter to move, and §15.6 publishes the
measurement that would show it.

## 21. Unmodeled settings and adversaries, modeled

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
acceptance is local and needs no neighbor; **(ii)** fixed long links
between known points — merchant, cooperative, health post, municipal
building, tower site — where 1–3 km hops with height and directional
antennas are engineering, not percolation, and where SF9 trickle
(§19.6) matches rural essential volume (a 2,000-person settlement's
central essential peak is ~51/hour, inside one SF9 area at ~266/hour net (H, §19.6), with margin rural volume actually has); **(iii)**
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

### 21.2.1 What Mode C, revocation and coercion add to accessibility and rural design

- **Codes are never shown as codes.** Coordination (§27.3) exists so that
  a terminal can say, in plain language, large type and audio, "this shop
  is accepting payment without internet" or "the cash point at the
  cooperative is open" — the codebook is what makes that sentence
  translatable, testable with older and low-literacy users in exercises,
  and identical everywhere. A mode change (§27.6) is announced the same
  way, at the terminal and on paper at municipal points, because an
  app-only notice excludes exactly the people §21.2 is about. Printed
  optical codes carry directives to terminals; printed words carry the
  meaning to people, and the two must be posted together.
- **Caps must not punish the household shopper.** The rejected Mode C cap
  cut (§27) and the rejected per-merchant episode cap (§27.2) were both,
  in effect, taxes on the person buying for a family at the only store in
  town. Velocity limits and guarantee decay were chosen instead partly
  for this reason, and exercises must test a week of shopping by one older
  person at one store, not only a fraudster's afternoon.
- **PIN failure is an accessibility event.** Three tries and no offline
  reset (§29.1) will lock honest purses in disasters, disproportionately
  older ones. Mitigations that do not open a back door: PIN chosen by the
  user at enrollment with an agent present, peacetime use so the PIN is
  practiced (§15.5), tactile keys and unhurried entry with no short
  timeout, a second instrument in the household where the household wants
  one, and the offline bank card and cash named in the same sentence as
  the purse, always. A contingency design with one door per person is a
  design for people who never forget anything under stress.
- **Rural staleness is normal, not suspicious.** Region profiles (§28.1)
  extend refuse ages and presentment where isolation is routine, with the
  fund charging for it openly; eligibility designation (§27.1) must cover
  the village general store, the cooking-gas seller and the cooperative
  before any declared Mode C; fair queuing per terminal (§27.2) exists so
  a rural bridge shared with a town does not become the town's bridge; and
  scheduled carriage (§21.1) carries snapshots, bundles and directives on
  the same timetables as envelopes, because one bus carrying a 6.6 MB snapshot
  beats ~38 hours of SF9 bridge capacity (§28.2). Declared residual:
  automatic Mode C in a district whose eligible outlet is closed, flooded
  or unpowered leaves card, cash and neighbors — which is why eligibility
  coverage is a peacetime metric and not a crisis discovery.
- **Coercion risk is not evenly distributed.** Older people, people living
  alone and people known to receive benefits are targeted in ordinary
  times and more so in disasters. The protections that help are the
  unglamorous ones already specified — small default target, no offline
  transfer to a person, no limit increase in the moment, agent paths that
  do not require explaining oneself to a phone — plus one rule for
  communication: never market the purse as a store of value worth taking.
  It is at most R$ 200 for food when the network is down, and every public
  sentence about it should sound like that.

### 21.3 The fake merchant

Three different animals. **(a) Substituted code / impostor till:** solved
in the format — the invoice is terminal-signed and the payer's device or
card terminal shows the certified merchant name and amount (§19.3); a
sticker cannot sign. Residual: a payer who does not look, which is why
the amount is also spoken (§21.2). **(b) Real terminal, fake business:**
a merchant enrolled to harvest offline claims for goods that do not
exist. Offline, no one can distinguish a sale from a story; the defenses
are enrollment quality, category/turnover limits (§10) set from peacetime
turnover rather than declarations, per-payer-per-merchant limits where
the profile allows them (T2 only, §20.5),
aggregate fund limits per event/region/cluster, delayed release only for the defined risk patterns of §11.2's single rule (flagged excess above baseline, newly seen or reactivated merchants, clearing clusters) — never clawback of provisional payment from a good-faith merchant, and personal liability of the enrolled merchant and
its acquirer (§23.3). Sizing the temptation: a fake essential merchant
capped at, say, R$ 20,000 of offline acceptance per episode (H) needs 400
maximum claims or 100 colluding purses at R$ 200 to reach it — possible
for organized fraud, expensive in identities, and visible at clearing as
a cluster. **(c) Stolen terminal:** terminal keys in certified hardware,
PIN or operator authentication to open offline acceptance, revocation in
the next snapshot, and caps that assume the snapshot is stale. Declared
residual: offline acceptance always pays some fraud; the design goal is
that it is bounded, attributable and priced, never zero.

### 21.4 Organized fraud at scale

The unit of fraud is the identity, not the envelope. Caps per credential
are only as strong as provisioning: if one person can obtain many
credentials across institutions, blast radius multiplies (§15.4 named
the tension and chose per-credential hardware caps plus person-level
limits at provisioning, residual declared). Attack arithmetic, with
hypotheses labeled: 10,000 fraudulently obtained purses at R$ 200 is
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
Systemic secure-element compromise remains not fund-coverable: guarantee decay,
Mode B suspension by signed policy, and the card baseline (§11, §22).
A scheme that cannot suspend its own purse in a day should not issue one.

### 21.5 The fake egress point

A node that advertises connectivity it does not have — to harvest
envelopes, to black-hole a district, or to learn metadata. Defenses:
egress is a *role with a certificate*, not a claim (§23); envelopes are
encrypted to the institution, so harvesting yields metadata and delay,
not money; the terminal keeps the stored bytes until acknowledgment or expiry and
retries by another gradient or neighbor after a timeout (§19.11 —
sequential multi-path, one strict-descent path at a time where a gradient
exists, bounded spray only where none does; v0.5's "more than one path
where quota allows" promised a simultaneity §19.11 does not specify),
because idempotency makes duplicate delivery safe (§3.7) — the cheapest
anti-black-hole measure in the design; egress reputation is measured in peacetime exercises and in
acknowledgment rates, and a gateway whose acknowledgments stop is
routed around automatically; acknowledgments are institution-signed, so
a fake egress cannot forge success, only silence; and silence already has
a defined meaning — state unknown, goods release is priced merchant risk
(§3.7). Residual: a fake egress in a clean-circle outage (§18.3) can
still waste the checkout deadline and collect metadata about a district.
That is a reason for certified gateways and short decision deadlines, not
a solvable cryptographic problem.

### 21.6 Settings still not modeled, declared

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
have now done in production or live exercise (§13, §24). The Nordic
pattern is two patterns, and v0.4 used one name for both. Sweden chose
**local chip authorization**: chip and terminal decide, the chip tallies
an accumulated limit, physical card plus PIN, issuer risk within the
floor. Denmark chose **deferred authorization** for its contingency: the
terminal stores, the issuer decides later, all already-issued cards and
card-based mobile wallets work, the merchant bears rejection risk subject
to pre-agreed loss sharing, and there is no accumulated chip cap. This
section prices both. No foreign floor was converted by exchange rate:
Brazilian study caps come from the Brazilian distribution (76% of
person-to-business Pix up to R$ 60).

### 22.1 The rivals, specified on the same denominators

Same country, same denominators as §9/§15/§18: 213 million inhabitants,
~80 billion Pix transactions in 2025, person-to-business ~0.44 per
inhabitant per day, median person-to-business Pix R$ 25, 76% of
person-to-business Pix up to R$ 60 in 2025 (§24), essential fraction
f = 0.35 central (H), essential peaks 257/hour (10k), 12,833/hour (500k),
128,333/hour (5M).

- **S-Credit (local chip authorization, Brazilian study values).** Physical
  chip card plus PIN at essential merchants; floor limit **R$ 100 per
  transaction** (H: above the R$ 60 that already covers 76% of
  person-to-business Pix, below a weekly shop for a large household);
  accumulated offline chip limit **R$ 300** since the last online
  transaction (H: twelve median transactions, the local analogue of
  Sweden's "one week of essential purchases"); terminal storage 7 days;
  issuer bears offline credit losses within the rules; contactless not
  assumed for S-Credit, because the local systems required card plus PIN (Danish deferred authorization accepts card-based mobile wallets);
  inclusion prepaid card tranche as in §15.5 for people no issuer will
  assess. No mesh, no purse, no float, no new citizen behavior beyond
  carrying the card and remembering the PIN.
- **S-Deferred (the Danish pattern, Brazilian study values).** Terminals
  store sales up to a merchant/scheme amount limit (H: R$ 100/transaction,
  same as S-Credit for comparability), all already-issued cards and
  card-based mobile wallets, issuer decides on reconnection, pre-agreed
  loss sharing for socially critical episodes, essential scope, 7-day
  storage target. Build H: center R$ 40 M, issuers R$ 75 M (no chip
  parameters, no reissue; dispute and loss-share handling remains),
  terminals R$ 60 M, inclusion cards R$ 200 M, communication R$ 60 M =
  **R$ 435 M one-off**; recurring H R$ 130 M/yr held equal to S-Credit
  deliberately, because lower build is bought with higher episode losses
  and nobody publishes the Brazilian loss rate; all-in 435/10 + 130 =
  **R$ 173.5 M/yr, about R$ 0.81 per inhabitant/year (hypothesis,
  central)**. The price is the ceiling: with no accumulated chip cap,
  gross exposure is holders x R$ 100 x transactions per holder — 80 M (H)
  x R$ 100 x 3 = R$ 24 B (the same as S-Credit only at three
  transactions), x10 = R$ 80 B, x30 = R$ 240 B. Ceilings under organized
  abuse, not expected losses. Controls are terminal limits,
  per-card-per-merchant velocity at the terminal, essential scope, goods
  restrictions, loss sharing and re-submission — none of which sees the
  card's spending at the shop across the street.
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
| **S-Deferred, central** | R$ 435 M | R$ 130 M | R$ 173.5 M | 0 | R$ 173.5 M | **R$ 0.81** |
| Pix Mesh, central — national components + named-district backbone (§15.2) | R$ 847 M | R$ 211 M | R$ 296 M | R$ 600 M | R$ 896 M | R$ 4.21 |
| Pix Mesh, 10,000 km² purchased backbone, robust (H, floor, §15.2) | R$ 1,497 M | R$ 341 M | R$ 491 M | R$ 600 M | R$ 1,091 M | R$ 5.12 |
| Mode A incremental over the card baseline, named districts | R$ 347 M | R$ 86 M | R$ 121 M | 0 | R$ 121 M | R$ 0.57 |
| Mode A incremental, 10,000 km² purchased backbone, robust (H, floor) | R$ 997 M | R$ 216 M | R$ 316 M | 0 | R$ 316 M | R$ 1.48 |

S-Prepaid central is §15.2 without gateways and mesh transport
(center R$ 70 M, participants R$ 280 M, terminals R$ 60 M, inclusion
cards R$ 200 M, communication R$ 60 M; recurring R$ 175 M/yr). Mode A
incremental is transport only (center R$ 40 M, participants R$ 150 M,
terminal relay firmware R$ 40 M, gateways R$ 47 M, fixed backbone R$ 50 M, communication
R$ 20 M = R$ 347 M; recurring R$ 86 M/yr; all-in 347/10 + 86 = R$ 120.7 M/yr, hypothesis central) — no purse, no float, no guarantee fund
for offline value, because the card baseline already carries that risk.
**Both mesh rows carry §15.2's denominator:** the central and incremental
central figures buy backbone for named districts (~714–1,250 km² bought,
the rest firmware-enabled and unclaimed), never national coverage; the
10,000 km² rows substitute 280,000 bought points (R$ 700 M one-off,
R$ 140 M/yr maintenance, H) for the 20,000-point line — incremental
997/10 + 216 = ~R$ 316 M/yr — and are floors, because gateways, siting
and power for that scale are not re-priced here (§15.2). The card rows need
no such denominator, which is itself part of the comparison: a card works
wherever a terminal is, and a bought mesh works where it was bought.

The high S-Credit scenario is not decoration: if most Brazilian chip
cards are configured online-only and parameters cannot be changed by
issuer script, accelerated reissue of 50 million cards at the §15.2
hypothesis of R$ 20 delivered is R$ 1 billion on its own, and nobody
publishes the enabled share (§20.4). Sweden expected no extensive costs
because its chips already did this (§15.1.3); Brazil cannot borrow that
sentence on Brazilian fleet evidence (§20.4 measurement belongs to an operator, §26; it is not a gate on this concept). And the high S-Credit scenario no longer bounds "the card alternative": where chips are online-only, S-Deferred, not mass reissue, is the baseline. Even so, the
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
a hypothesized 80 million eligible holders × R$ 300, is **R$ 24 billion**
of issuer credit that can be spent with no live balance check — a ceiling,
not an expected loss. Episode arithmetic keeps it honest: a 500k city
for 7 days at f = 0.35 is ~539,000 essential transactions, R$ 13.5 M at
the R$ 25 median or R$ 27 M at a hypothesized R$ 50 average essential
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
all. Acceptance is local, storage is megabytes (§19.5) — but megabytes are cheap and certified terminal storage and procedures are the constraint: Denmark warns the busiest stores may not hold a full week (§13) — and the essential
peak of a capital is absorbed by its tills in parallel. Every percolation
table, gateway count and jamming budget in this document is a cost the
simple alternative does not pay. What it cannot do is settle: the
merchant holds claims, the citizen's accumulated limit only shrinks, and
nobody learns anything until connectivity returns.

### 22.4 Scenario verdicts

| Scenario | Winner | Why |
|---|---|---|
| Merchant offline, connectivity sprinkled nearby, core up | **Mode A** | Live settlement, account limits instead of offline caps, acknowledgment, limits refill. The one topology the mesh was invented for (§13, §18.3) |
| Total isolation, urban, 1–7 days | **S-Credit** | Bigger accumulated value, no preload, card plus PIN, no participation rate to pray for |
| Settlement core down | **S-Credit** | The mesh queues with integrity and settles nothing; the card was never going to settle live anyway |
| Power failure | **Cash**, then whoever has batteries | Terminals die for everyone (§17); the Iberian blackout cut in-person card spending ~41–42% with cores alive (§24) |
| Dense jamming / hybrid war, radio denied | **S-Credit / contact card** | A contact chip has no radio to jam (§16.3). Mode B acceptance also survives; Mode A liveness does not |
| Rural, chronic no signal | **Card + scheduled carriage**, fixed links where volume justifies | No phone mesh exists at rural density (§21.1) |
| Prolonged, beyond caps and storage | **Neither** | Cash, hardened points, rationing, restoration. Any other claim is sales |
| Phone-only customer, no card carried | **Deferred card authorization, where adopted; Mode A otherwise** | Denmark accepts card-based mobile wallets offline; Sweden and Estonia do not. The mesh win is jurisdiction- and design-dependent, not structural |
| No credit assessment, no account, benefit recipient | **Prepaid / inclusion card** | Issuer credit excludes by design; pre-funding with a social-policy load does not (§15.4) |
| Organized fraud against the ceiling | **Prepaid, then S-Credit, then S-Deferred** | By ceiling: own money and bounded load; R$ 24 billion (H); no accumulated cap (§22.1) |
| Peacetime no-signal commerce | **Card**, mostly | It already works at the till; Mode A adds live settlement where a neighbor has signal |

Score, without flinching: the simple alternative wins or ties most of
the table, including the war rows this concept was born from. The mesh
wins one topology outright and one customer segment conditionally.

### 22.5 Does the incremental mesh pay? Break-even, honestly

Mode A incremental over the card baseline is ~R$ 121 M/yr central (hypothesis, **named-district backbone, §15.2**). What it can
rescue is not all essential trade — the card already carries most of it —
but the slice the card cannot: transactions above floor or accumulated
limits, phone-only customers, exhausted chips, merchants who need
settlement certainty to release goods. Hypothesise that slice at 10–30%
of essential value in sprinkled-connectivity outages (H, unmeasured; the
§18.4 exercise and real incident data are how a country would learn it).
A 500k city-day of essentials is R$ 1.9–3.9 M gross (§22.3 arithmetic),
so the rescued slice is roughly R$ 0.2–1.2 M per city-day. Equaling
R$ 121 M/yr then needs on the order of **100–630 such city-days a year** (121/1.155 to 121/0.1925) —
and gross trade is not social benefit: much of it is delayed rather than
destroyed, and the benefit is the avoided loss, the medicine obtained,
the queue that did not become a crowd. And the city-days must happen **in the districts that were bought** (or
counted enabled, §15.2): an outage in an unbought district rescues nothing
this budget paid for, which makes the central break-even harder than the
bare division suggests. The 10,000 km² purchased scenario (~R$ 316 M/yr,
H) needs on the same arithmetic roughly **270–1,640 such city-days a year**
(316/1.155 to 316/0.1925), spread over a hundred city-areas instead of
seven to twelve — more plausible geography, 2.6 times the premium, and
the same conclusion. **On expected retail value in a
normal year, the incremental mesh probably does not pay.** It pays, if it
pays, as insurance priced by a country that expects systematic attack on
payment communications, frequent partial outages, or a phone-only
population it refuses to abandon — and as peacetime infrastructure in
no-signal places only where the card demonstrably falls short. A country
with rare outages, high card carrying and no war on its horizon should
build S-Credit, keep cash alive, and stop.

### 22.6 Thesis, adjusted

1. **First, everywhere:** deferred authorization switched on where
   terminals allow it, plus cash acceptance and hardened points (fast, no
   reissue), with local chip limits converging through natural reissue;
   exercises. This concept recommends its rivals as step one, and the
   README says so. That order is stronger than v0.4's and worse for the
   mesh, which is why it belongs here.
2. **Second, for inclusion and bounded loss:** the prepaid purse card
   (T2), social-policy load decided as social policy, phone tokens (T1)
   where devices prove them.
3. **Third, only where measurement closes it and the topology and threat justify it:** Mode A
   mesh transport, beginning with the §18.4 measurement exercise and a
   fixed backbone in isolation-prone districts, re-scoped or abandoned
   in urban forms where participation × range does not close.
4. **Never:** a phone purse promised on a signing key (§20), a mesh sold
   as a substitute for cards and cash, or coverage percentages nobody
   measured.

What remains distinctive is narrower and, for that reason, defensible:
no production system in §13 transports the payment order through relays that cannot read it to live settlement as the planned degraded mode of a national
instant rail — and in this concept it does so in named districts, at a
priced square kilometer, not as an unpriced national blanket (§15.2).
Narrower is not nothing. In hybrid war, partial
connectivity is not a corner case — it is what systematic attack
produces, district by district, day after day — but that sentence is a
threat assessment a country must make for itself, not a number this
document can supply.
## 23. Governance of the gateway layer

### 23.1 Three kinds of node, three legal shapes

**Voluntary relays** (phones, shop routers) forward opaque envelopes
under scheme rules and the owner's consent; they hold no citizen value,
make no acceptance decision and must have a statutory safe harbor for
good-faith forwarding, or no sane person or shop will relay. **Accepting
terminals** are already regulated through acquirers and terminal
certification; offline acceptance is an acquirer obligation with merchant
liability as in §21.3. **Fixed gateways and egress points** are the new
object: certified, identified, sited, powered, audited — public
furniture with a named operator, never an anonymous box that claims to
have connectivity (§21.5). A country that will not legislate the safe
harbor and the gateway duty should build §22's card and stop there.

### 23.2 Who may run a gateway, and under what duties

Eligible operators, in order of preference: civil defense and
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

The radio's legal shape is a gateway duty, not a detail: eight 125 kHz channels are claimed only as a hybrid system, pure frequency hopping needs at least 35, and certification decides the power spectral density at the wanted power (§19.6). A gateway operator must hold the certification that matches the plan it actually runs.

### 23.3 Authentication, audit, removal, liability

Each gateway holds a scheme certificate in certified hardware, short-lived
and renewed online; egress advertisements are signed and dated, and nodes
prefer gateways whose acknowledgments actually return (§21.5). Audit is
continuous and boring: signed counters of envelopes received, forwarded,
expired and dropped by reason, clock quality, snapshot and cache age,
power state — presented when connectivity allows and compared against
neighbors' counters, because a black hole is visible in arithmetic
before it is visible in complaints. Removal has three speeds: automatic
routing-around on failed acknowledgments, scheme suspension by signed
policy for misbehavior or stale state, and revocation in the next
snapshot for compromise; reinstatement requires re-attestation, not an
apology. Liability follows control: the operator answers for availability
and metadata duties it contracted for, with service credits and removal
rather than open-ended payment liability it cannot price; the scheme and
participants answer for settlement, caps and the guarantee fund (§15.3);
nobody may contract out of the state-unknown rule (§3.7) by calling a
queued envelope paid.

### 23.4 Keys, bundles and the peacetime bill

The policy bundle (§28.1, 153,457 B base / 168,433 B with rollover, H) carries three keys per institution (signing, HPKE recipient, acknowledgment signing), acquirer, directive and ingress keys, caps, decay tables and activation triggers, so its signing is a ceremony with
multiple custodians, offline root material, published hashes and a
rollover rehearsed before it is needed; a bundle that cannot be verified
offline by a cheap terminal is a press release. Gateway operation in
peacetime is paid as §15.3.4 decided — the state, through civil defense
and municipal budgets, with participant obligation where the scheme
imposes it — at the §15.2 scale of the named-district program (thousands of
gateways, 20,000 bought backbone points), not a national network build;
a 10,000 km² purchased program is a different peacetime bill and must
re-price gateways and siting with it (§15.2). The honest peacetime problem is not money, it is attention:
batteries, antennas, certificates and siting permissions decay quietly,
so readiness (§15.6) publishes gateway availability by district and an
exercise that finds a dead gateway is a success, not an embarrassment to
be edited out.

## 24. Auditable sources for §9–§14, §19–§23 and §27–§29

Every number in those sections is one of three things: sourced below,
arithmetic shown in place from sourced inputs, or a declared hypothesis
(H). Claims that could not be traced were withdrawn or demoted, and are
listed at the end so the correction is auditable too. Accessed
2026-12-17 unless dated.

**Brazil, payments and population**

- Pix 2025: 79.8 billion transactions, R$ 35.36 trillion, 43%
  person-to-business, medians R$ 50 person-to-person and R$ 25
  person-to-business, 926 participants, 76% of person-to-business up to
  R$ 60 — BCB Pix management report (primary, the PDF the README anchors;
  v0.5 cited secondary blogs here for numbers the primary source carries,
  corrected):
  https://www.bcb.gov.br/content/estabilidadefinanceira/pix/relatorio_de_gestao_pix/relatorio_gestao_pix_2026.pdf
- Daily record 330.5 million transactions, 4 Dec 2026, BCB figures:
  https://borainvestir.b3.com.br/noticias/pix-bate-recorde-e-supera-330-milhoes-de-transacoes-em-um-dia/
- Retail payments H2 2025: Pix 54.7% of the retail payment transactions
  tracked by the BCB (cash is not in that denominator); active cards
  253.8 M credit, 159.7 M debit, 63.6 M prepaid — BCB retail payment
  statistics H2 2025, cited here from secondary reproduction because no
  primary PDF URL for this cut is in this repository (declared, not
  upgraded): https://www.celcoin.com.br/news/pix-segue-como-principal-instrumento-de-pagamento/ ;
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
- Spectrum: Anatel Ato 14448/2017 **as amended — Ato nº 14158, of 1 Oct
  2025, revoked item 10.3.4.4 and tightened item 10.6 (30 dB, alternative
  method); consolidated text updated 14 Oct 2025** (915–928 MHz hopping, 0.4 s average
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
- Chip-card standard offline authorization: floor limit, velocity, accumulated limits,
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
- UPI Lite X older secondary figures (not current primary fact, §13):
  https://www.ujjivansfb.bank.in/banking-blogs/banking-services/upi-lite-litex-vs-regular-upi-guide
- Sand Dollar holding tiers B$500/B$8,000, preset-value offline:
  https://thedocs.worldbank.org/en/doc/5dc5a8437b29d0b76590104bdd163127-0280032025/original/John-Kiff-Retail-CBDC-Landscape-MENA-Conference.pdf
- Ukraine Power Banking, ~2,400 branches: http://constituency2016.bank.gov.ua/en/news/all/mapa-viddilen-mereji-power-banking-teper-u-diyi
- Iberian blackout 28 Apr 2025, in-person card spending −41–42%, ECB
  Economic Bulletin 6/2025:
  https://www.ecb.europa.eu/press/economic-bulletin/articles/2025/html/ecb.ebart202506_02~1a773e2ca3.en.html
- Taiwan — debate versus program, kept separate: the dual-offline
  financial-war argument is a banking-institute article (debate):
  https://service.tabf.org.tw/TTB/Article/ArticleEn?aID=590 ; the central
  bank's April 2026 report (15 Apr) saw no urgent need for a retail CBDC,
  kept research and pilots, and found offline payment tested but not yet
  mature (program): https://www.legal500.com/guides/chapter/taiwan-blockchain-crypto-assets
- Baltic / northern Europe: Nordic countries and Estonia planned an
  offline payment system after cable damage (reported May 2025):
  https://www.computerweekly.com/news/366623740/Nordic-countries-plan-offline-payment-system-for-disaster-backup ;
  Eesti Pank requiring alternatives if cables are damaged, and the June
  2026 exercise in context (Nov 2026):
  https://centralbanking.app.incisivemedia.com/2026/11/20/estonia-readies-banks-for-infrastructure-attacks-deputy-says/content.html

**v0.5–v0.6 sources (accessed 2026-12-17).** RFC 9180 (HPKE) https://www.rfc-editor.org/rfc/rfc9180.txt ; RFC 8439 https://datatracker.ietf.org/doc/rfc8439/history/ ; RFC 4303 anti-replay window https://datatracker.ietf.org/doc/rfc4303/ ; RFC 9591 threshold signatures and RFC 8446 TLS 1.3 (IETF); open-platform keystore (secure hardware usually lacks an independent secure real-time clock; user-authentication enforcement queryable) https://developer.android.com/privacy-and-security/keystore?auto_signin=false ; chip-card transaction date/counter, secondary because the specification is not freely published: https://idnteq.net/tools/emv-tags/9A/ and https://idnteq.net/tools/emv-tags/9F36/ ; Anatel Ato 14448/2017 item 10 in the consolidated text as amended by Ato nº 14158/2025 (v0.6; v0.5 had checked only the 2017 text) https://informacoes.anatel.gov.br/legislacao/atos-de-certificacao-de-produtos/2017/1139-ato-14448 ; airtime formula reproductions https://iotindex.io/en/lorawan-airtime-calculator/ and https://countfolk.com/lorawan-airtime-duty-cycle-calculator/ ; regional parameters RP002-1.0.5 https://read.uberflip.com/i/1540208-rp002-1-0-5-lorawan-regional-parameters/25 ; BLE packet/throughput https://docs.silabs.com/bluetooth/2.13/bluetooth-general-system-and-performance/ ; background scan duty, practitioner report labeled as such https://dev.to/nedmah/your-android-ble-scan-quietly-dies-after-5-minutes-and-you-dont-even-know-it-1l60 ; 802.11n rates https://wireless.docs.kernel.org/en/latest/en/developers/documentation/ieee80211/802.11n.html ; Reserve Bank of India offline framework updated 4 Dec 2024 https://m.rbi.org.in/scripts/RTGS_Notification.aspx?Id=12215 ; ECB digital-euro progress-report letter 2 Dec 2026 http://www.ecb.europa.eu/pub/pdf/other/ecb.mepletter261209_Lalucq~43152009db.en.pdf ; Riksbank 1 July 2026 https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/press-releases/2026/offline-card-payments--the-options-are-now-expanding ; BCB Pix management report https://www.bcb.gov.br/content/estabilidadefinanceira/pix/relatorio_de_gestao_pix/relatorio_gestao_pix_2026.pdf ; BCB 16 Nov 2026 note (October 2026 cut) via secondary reproduction, primary URL not retrieved: https://www.ipe.jor.br/noticia/18613/economia/pix-celebra-6-anos-como-motor-de-inclusao-e-eficiencia-financeira-em-todo-o-brasil.html ; Sweden cash act detail secondary, no primary URL retrieved. BCB Pix security manual v3.6 is cited in §29.3 from a secondary reproduction and not asserted as current. "LoRa" is a trademarked modulation name used descriptively for precision; no affiliation is claimed. Company names are kept out of prose; URLs may contain them.

**Withdrawn or corrected in v0.6:** a fixed backbone priced without a
coverage denominator, and every per-inhabitant figure that let named
districts read as national coverage (§15.2, §22); a 4-bit type space with
no room for the beacon, directive, notice, receipt, delta or certificates,
and three definitions of `flags` (§19.1); "forward at most once" beside a
retry that needed the opposite (§19.4); an unsigned copy budget stated as
a bound on attackers (§19.11); a 4,096 counter jump that locked the owner
out (§19.8); a passive card implied to authenticate terminals (§29.1);
the 2017 spectrum text cited as if current (§19.6); §27.7's deadline
without §11.3's credential-expiry bound and its 3× fund scenarios;
48 SF9 areas, a ~30,800 seen-set, and inherited phrases contradicting
§11, §19.2, §19.10 and §19.11.

**Withdrawn or corrected in v0.5:** the 276-byte envelope, 288-byte budget and every capacity derived from them; rotating terminal identifiers; per-payer relay quota; SF10 Mode A transport; a single local-mesh latency range; "deferred authorization" as the Swedish mechanism; UPI Lite X secondary figures as current primary fact; Denmark and Norway figures without the local/deferred and guarantee distinctions; Sand Dollar offline as evidenced use; DCash as offline precedent; "Sweden requires zero user action"; census, field test, law or official reply as open slices or gates; seven gateway areas for a city; the 54.7% denominator and unscoped cash superlative in the README; Drex "retail pilot shut down"; Ukraine "offline transaction capacity"; fixed 60/hour LoRa terminal quota; flooding as an acknowledgment fallback; pro-rata haircuts of good-faith merchants; snapshot decay halving transaction caps.

**Hypotheses, labeled in place and collected here:** essential fraction
f and peak shape (§9, §18.1); local mesh derated capacity (§9); LoRa
useful occupancy 5–10% and fragment loss 10% (§19.6); neighborhood area,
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
capacities without fragmentation or acknowledgments (§18.1); holding
limits quoted as offline limits for the digital euro, e-CNY and Sand
Dollar (§13); Ghana pilot participant count (not traced to an auditable
source); "14.3 million shared terminals" (not traced); atomic purse
decrement in an ordinary phone secure element (§20); relay verification
of payer institution signatures (§19.2); unqualified "relays are blind"
(§19.7); "state-unknown rule (§3.7), reconciliation" in the threat table, which contradicted
§3.7; Sweden described as pre-funded in the v0.3 open items (§22).

## 25. Adversarial pass — what broke v0.5 and v0.6, and what v0.7 still cannot claim

An independent adversarial verification of v0.5 (a reviewer who wrote
none of it) reproduced its arithmetic and broke its text. The breaks, and
where each is answered — a list kept in the document because a concept
that hides its own audit is asking to be trusted instead of checked:

- **Retry strangled by dedup.** §19.11 healed a lost acknowledgment by
  resending the same bytes; §19.4 forwarded each verified object at most
  once. Both could not be true. Now the seen-set re-forwards a retry after
  the policy interval, bounded and quota-counted (§19.4).
- **Types that did not exist, `flags` defined three times.** The beacon,
  directive, notice, receipt, delta and two certificates had no type in a
  full 4-bit space, and queue, profile and mode bits moved between
  sections. One 6-bit type space, one `flags` definition (§19.1).
- **A backbone without a denominator.** 20,000 bought points at §18.2's
  density are ~714–1,250 km² of named districts, and R$ 1.39 per
  inhabitant was allowed to sound national. It no longer does, and larger
  purchased coverage is priced per square kilometer (§15.2, §22.5).
- **An unsigned copy budget stated as a bound; a 4,096 counter jump that
  locked the owner out; an acknowledgment stealable by re-sealing; a lost
  manifest with nobody obliged to speak; demotion that would have broken
  signed bytes; a T1 velocity limit §20.5 proves impossible; a card
  implied to authenticate terminals; a 2017 radio act cited after its
  2025 tightening; Mode C deadlines and fund scenarios contradicting
  §11.** Each is corrected in place (§19.4, §19.6, §19.8, §19.11, §27.2,
  §27.7, §29.1), with the residual declared where one remains.

That method was then run on v0.6 by a verifier who wrote none of it. It
reproduced the new arithmetic exactly, confirmed the corrections above in
the text rather than in any report, and still broke three things, with
two incomplete procedures behind them:

- **Queue 0 claimable by bits.** Only a payment in queue 0 was declared
  malformed and no rule derived the queue from type, so signed
  coordination or a certified relay's beacon could claim the directive
  queue — exactly the "a queue claim is a claim, never a fact" rule
  violated by the text that stated it. Now type decides which queues are
  possible and any other combination is a format error (§19.1, §19.4,
  §27.2).
- **`flags` bit 3, signer or subject.** Defined as the signer's profile,
  used in the terminal certificate as the terminal key's, whose signer is
  the acquirer. Now certificates name the subject key's profile and every
  other object the signer's (§19.1).
- **A transition cause with no field.** §27.6 required the cause in the
  audit chain; the 126-byte record zeroed `claim_hash` and had nowhere to
  put it, so Mode C good faith could not be judged as promised. The cause
  is now encoded in that slot, at no added byte (§19.5, §27.6).
- **Unauthenticated idempotency, and a deterministic sinkhole.** §19.8
  returned a decided outcome on the header's `envelope_id` before
  recomputing it or opening the seal, with no named source for the
  re-emitted `ack_key`; and the retry's deterministic tie-break could
  return it to the neighbor that dropped the original, while replay of a
  genuine retry spending K forwards and terminal quota went undeclared.
  Duplicates are now authenticated first, the retry excludes the previous
  neighbor where strict descent allows, and both residuals are declared
  (§19.4, §19.8, §19.11). The manifest and the emergency notice are
  declared counted-length exceptions, as §28 already declared its own
  (§19.1).

v0.7 is that closed list applied, and nothing else: no byte total,
capacity, cap or price changed. What this pass does **not** do is certify
the result. The reviewer method that broke v0.5 and then v0.6 — read
everything, redo the arithmetic, try to break the protocol — has not yet
been run on v0.7 by anyone independent of its editing, a correction list
applied by an editor is not a verification, and this document does not
declare a state of the art for itself, here or anywhere. The objections
below are v0.5's, kept because they still hold.


- **"You have talked yourself out of your own project."** Partly, and on
  purpose. What survives is a narrower claim with a named topology, a
  price and a measurement that could kill it (§18.4, §22.5). A concept
  repository that only ever confirms itself is worth less than one that
  publishes the comparison it loses.
- **"The card census could destroy S-Credit's central scenario."** Yes:
  online-only chips, terminals that cannot store and forward, or card
  scheme rules that will not move could push Brazil to the high scenario
  or beyond, and the prepaid card then becomes the baseline. That is an
  argument for S-Deferred first and for operator measurement (§20.4), not for assuming either answer — and never a gate on this concept (§26).
- **"Terminal-signed outer headers make the terminal a censor."** A
  terminal can refuse to emit, delay, or learn metadata about its own
  customers — as it already can in normal payments. It cannot alter the
  payer instruction, forge an acknowledgment or debit anyone. The
  residual is local denial and metadata, mitigated by many terminals,
  carriage and the card.
- **"Fragment injection wastes the narrow bridge."** True and bounded
  only by candidate caps, quotas and neighbor reputation (§19.6).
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

- **"Your terminal can still lie."** Yes, within bounds now named: it can
  refuse, delay, seal garbage under a valid header (the institution
  rejects it — denial, not a different payment), spend its queue-1
  sub-quota on non-essential baskets, and learn its own customers'
  credential ids. It cannot alter amount or payee, extend expiry, choose
  another recipient key than the payer signed for, replay a counter, or
  forge an acknowledgment anyone else must believe. v0.4 could not say
  the first list was complete; v0.6 can say it only with §19.8's addition —
  who saw the clear bundle can re-seal it and steal promptness, never
  money — because the terminal verifies in clear and every field it could
  move is payer-signed or hash-bound.
- **"The policy bundle is now the whole system."** More than before: it
  carries every institution's HPKE and acknowledgment keys besides issuer
  and acquirer keys, caps and validity windows. Its size, signing ceremony,
  distribution and rollover (§23.4) are scheme-critical, a stale bundle
  degrades a node by stated rules rather than by surprise, and a
  compromised bundle key is the one failure caps do not bound. Declared,
  not solved here.
- **"Counters and clocks are where offline systems die."** Agreed, and the
  specific traps are closed in text: counter incremented before signing,
  gaps legal, used-set not high-water mark, rotation mints a new identity,
  policy ids never wrap, acknowledgment expiry independent of envelope
  expiry, validity length checked as well as expiry. What remains is
  implementation and exercise, which a concept cannot do for itself.

- **"Your residuals are still residuals."** Yes, named in place: the
  systemic residual has no owner until legislation assigns it (§11.1); the
  fragment manifest is unauthenticated, so junk-manifest races waste
  airtime on a radio without neighbor identity (§19.6); power spectral
  density at the wanted power is a certification fact, not text (§19.6);
  useful occupancy S, capture, propagation and background-relay survival
  are unmeasured; a purse is empty in week three of a long episode
  (§27.8); a lying terminal can poison a card's time high-water mark
  (§19.9); the fork rule cannot identify the genuine branch and its hash
  tie-break is grindable, bounded to accounting (§11.2); T1 has no
  per-payer-per-merchant limit (§20.5); coercion of the person is bounded
  in money, not prevented (§29.1); no independent cryptographic review
  exists. Nothing in this repository declares a state of the art.

## 26. What this concept closes, and what belongs to the world after it

This is a concept: text, arithmetic and sources. Its completeness is
judged only on what text can close. Nothing in this section is a gate,
a pending step for the author, or a reason the concept is unfinished;
measurements, censuses, laws, pilots and replies from public bodies
belong to whoever builds, regulates or rejects it, and are declared
here as post-concept limits so nobody mistakes arithmetic for evidence.

Closed at concept level in v0.7 (v0.5's list and v0.6's, with their integration defects corrected as §25 records — one type space and one `flags` whose queue is derived from type, retry that survives dedup without returning deterministically to the same sinkhole, the audit record with its transition cause and the gateway certificate field by field, authenticated duplicates, a backbone with a coverage denominator, the spectrum act as amended): field-by-field protocol with named
suites, domain separation, till handoff, routable acknowledgment,
certificates, relay procedure, manifest fragmentation (§19.1–§19.7);
institution verification and counter window, counters for life and the
card's missing clock, corrected linkability, routing without flooding
(§19.8–§19.11); settlement, fork accounting, loss order, deadlines,
core-down validity and sunset (§11, §12); Mode C, directives and
emergency revocation (§27); policy bundle and revocation snapshot field
by field (§28); stolen devices, coercion, attestation and egress (§29);
complete threat table (§6); capacity and latency re-derived net, with
the radio's legal shape (§5, §9, §18, §19.6); the world compared by
parameters with a searched differential and its method (§13); both card
rivals priced, thesis adjusted again (§22); gateways repriced and the fixed backbone priced **with its denominator** — named districts bought, enabled nodes unclaimed, larger purchased coverage per square kilometer (§15.2); rural, accessibility, fake merchant, organized fraud
and fake egress (§21); gateway governance (§23); auditable sources and
withdrawn claims (§24).

Post-concept limits, declared, never gates: (1) real platform and fleet
coverage — the measurement is specified in §20.4 so it cannot be fudged,
and until an operator runs it no coverage percentage is claimed; the
concept plans on the pessimistic reading either way. (2) Field
measurement — radio, occupancy S, background relay, egress sprinkle,
rescued slice; the pre-registered exercise is specified, its results
are not invented. (3) Operator-held costs. (4) Legal form and enactment,
including the systemic residual §11.1 refuses to allocate by stealth.
(5) Independent cryptographic, accessibility and red-team review.
(6) Radio certification, including power spectral density and whether
the hybrid reading of the act as amended in 2025 survives a certifier
(§19.6 prices the full-hopping fallback either way). (7) Any response from any
public body — none is awaited, none is needed for the concept to be
read, criticized or adapted. (8) The democratic decision whether the
insurance premium is worth paying, for which layers, and **which districts
are named and how many square kilometers are bought** (§15.2). (9) An
independent adversarial verification of v0.7 itself: v0.5 and v0.6 each
had one and each found real breaks (§25); nothing here substitutes for
running that method again, and this concept does not grade its own
homework.

## 27. Mode C, specified: rationing transport, not goods

v0.4 named Mode C in one sentence and specified none of it. This section
specifies it, and starts by shrinking the claim to what a payment rail
can honestly do. **Mode C rations scarce transport and scarce guarantee.
It does not ration goods, create money, or decide what a family may eat.**
A state that wants rationing of goods needs a rationing instrument, with
its own law and its own politics; smuggling that decision into a payment
envelope would make the envelope carry exactly the purchase data §12
refuses to carry, and would still not work, because the terminal that
wants to lie about a basket can.

Three consequences follow, and they reverse two sentences in earlier
drafts:

- **No new money and no new payment format.** A Mode C payment is a Mode A
  envelope (334 B, §19.2) or a Mode B claim (139 B applet, 241 B
  limited-use key, §19.5) with a mode bit set in `flags` and stricter
  admission rules. Anything else would be a third purse to audit in a
  disaster. The only new objects are coordination, directives and
  emergency revocation notices (§27.3–§27.5).
- **"Smaller caps" was wrong, and is withdrawn.** An envelope is 334 bytes
  whether it pays R$ 5 or R$ 200. Lowering the per-transaction cap in a
  congested network does not save one byte; it splits the same basket
  into more envelopes and makes the congestion worse, while punishing the
  household buying for five people. What is scarce in Mode C is *count* —
  envelopes per hour through a bridge, claims a guarantee fund can stand
  behind — so Mode C rations count with quotas and queues, and caps value
  only where value is the risk (clone loss, §11; account exposure at the
  institution). Transport caps and risk caps are different instruments
  and earlier drafts conflated them.
- **Essentials eligibility attaches to the outlet, never to the purchase**
  (§27.1).

Mode C also has a hard limit that must be said in the same breath as the
design: a pre-funded purse of at most R$ 200 is empty after days of
essential shopping, and no queue discipline refills it. In a prolonged
episode Mode C's payment value is therefore mostly Mode A transport to
live settlement where any egress survives, plus orderly coordination;
Mode B in week three is whatever value households happened not to have
spent, and the offline card on issuer credit (§22) and cash carry the
rest. A concept that presents Mode C as indefinite offline commerce is
selling the purse twice.

### 27.1 How the terminal knows it is essential, without recording what was bought

It does not know what was bought. It knows what *it* is.

In peacetime, civil defense owns the essentials list (§12) — food, water,
pharmacy, fuel, cooking gas, transport and whatever else a country names
— and the acquirer translates that list, at enrollment and at each
certificate renewal, into **one bit** in the terminal certificate:
eligible, or not. §19.3's "essentials-eligibility code" is hereby
narrowed to that bit, with the remaining bits of the byte required zero:
a code with a value for pharmacy is a category code wearing a
certificate, and a relay that can read it learns what kind of shop a
payment entered the mesh from. One bit leaks one bit — this outlet sells
something on the list — and in Mode C, where everything carried is
eligible, it leaks nothing at all (§19.7).

No item, department, category, basket hash or essential-share assertion
travels in any object, is written to the audit chain, or is required at
clearing. A basket hash is not a privacy fix: baskets are low-entropy and
a hash of a small basket is a dictionary away from the basket. A terminal
assertion that "this basket was essential" is not a fraud fix either:
the only witness is the terminal making the assertion. Item-level
enforcement offline is therefore either surveillance or theatre, and
this design declines both.

Declared leakage, priced rather than denied: an eligible supermarket
will sell non-essential goods in Mode C, and an eligible pharmacy will
sell cosmetics. The bounds are the value caps, the per-terminal envelope
quota (non-essentials compete with the shop's own essential sales for
the same quota, which is the one incentive in this design that points
the right way without an inspector), peacetime-turnover-based guarantee
limits (§10, §21.3), and post-episode audit of *volume against baseline*,
never of baskets. If a society finds that leakage intolerable, the answer
is shop-level regulation during the emergency — opening rules, shelf
rules, inspectors — not purchase data in a payment rail.

Eligibility is a function, not a retail format. The only general store in
a village, selling food, gas and hardware from one till, must be
eligible or Mode C switches off commerce in exactly the places §21.1
already serves worst. Scheme duty, in peacetime: every district has named
eligible outlets, coverage is a published readiness metric (§15.6), and a
region without eligible coverage may not be put into declared Mode C
until the gap is closed or publicly accepted by the authority declaring
it. Automatic local entry (§27.6) can still happen there; that residual
is declared in §27.8.

**The relay check v0.4 was missing.** §19.4 verified the terminal
signature and then honored whatever queue the terminal claimed. A
non-eligible terminal marking everything essential (queue 1) was bounded only by
quota. Corrected relay procedure: queue and mode are checked against
the cached terminal certificate — Mode C carriage and the essential
queue require the eligibility bit in a cached, unrevoked certificate;
unknown-origin envelopes are never carried as essential and are not
carried at all in declared Mode C. A terminal that claims what its
certificate does not say is quota-cut and logged, not believed.

### 27.2 Queues, quotas and caps

The queue is bits 0–1 of §19.1's single `flags` definition — not a second
definition here, which is what v0.5 accidentally wrote — and it is derived
from object type first: only the types named in each row can be in that
queue, and any other combination is a format error, not a claim a relay
weighs (§19.1, §19.4):

| Queue | Traffic | Rule |
|---|---|---|
| 0 | Directives and emergency revocation notices (§27.4–§27.5) | First, always; tiny by construction and quota-capped so "first" cannot become a flood channel |
| 1 | Mode C / essential payments and their acknowledgments | Fair queue per originating terminal, not first-come: one supermarket must not starve a village store on the same bridge |
| 2 | Coordination and gradient beacons (§27.3, §19.11) | Below payments. Knowing a shop is open is worth less than paying it |
| 3 | Normal traffic | Carried only with spare capacity; dropped first, and not carried at all in declared Mode C |

Caps and quotas (study values, all policy-bundle parameters inside the
hard ceilings of §28.1):

- **Mode A in Mode C:** R$ 200 per transaction (H), enforced by the
  terminal at invoice time and re-checked by the payer's institution at
  settlement — relays cannot see the amount (§19.7) and must not be asked
  to enforce what they cannot see. The institution, which is online by
  definition when it settles, also enforces a per-account daily Mode C
  limit (H: R$ 500) and the account's ordinary limits. A terminal that
  emits above the cap produces a rejection its merchant pays for, which
  is the correct incentive.
- **Mode B in Mode C:** R$ 50 per transaction and the R$ 200 purse stand
  (§10). The purse is the cap. Per credential per merchant, a velocity
  limit (H: R$ 100 per 24 h; **T2 only — T1 tokens are unlinkable, §20.5,
  so no terminal can count one owner's tokens, and aggregate limits are
  the compensation**) slows a stolen purse without blocking a
  household that shops at the only store in town all week; an episode cap
  per merchant would block exactly that household, and is rejected. A
  clone fork gains nothing at one terminal in any case, because the
  counter check (§19.5 #8) already refuses the second fork there; clones
  must spread across merchants, which is what makes them visible at
  clearing (§11).
- **Snapshot-age decay hits the guarantee, not the basket.** §10's table
  (≤24 h full, 24–72 h half, >72 h essentials only) is corrected in what
  it halves. Halving the per-transaction cap does not halve clone loss —
  a cloned purse is worth R$ 200 at R$ 25 a time too — it only splits
  baskets. What decays is the merchant's *guaranteed* aggregate: 100%,
  then 50%, then 25% of the turnover-based episode limit (H), with
  essentials-only acceptance past 72 h and refusal past the bundle's
  refuse age (§28.2). A merchant may accept beyond the guaranteed
  aggregate at its own risk, labeled as such at the terminal (§11);
  the scheme must not forbid a shopkeeper from feeding a street on her
  own credit, and must not pretend the fund stands behind it either.
  Hard caps (credential, transaction, purse) never decay upward and are
  never waivable by the merchant.
- **Transport quotas:** per-terminal envelopes per hour by link class
  (on a LoRa bridge, the adaptive per-terminal quota the gateway announces in its gradient beacon, §19.11 — a fixed 60/hour would exceed an SF9 area with a handful of terminals, so the quota is computed from measured capacity and eligible-terminal count, not fixed in this text; local-mesh quotas remain bundle parameters, an order of magnitude larger), coordination at most 4/h per signer (H),
  directives repeated at most every 15 minutes per node (H). Quotas are
  per certified terminal, so splitting one shop into many terminals to
  buy quota is an enrollment fraud with a name and an acquirer attached
  (§21.3), not an anonymous Sybil attack.
- **Validity:** Mode C Mode A transport validity may extend to 24 h (H),
  because a narrow bridge queues for hours and an envelope that expires
  in the queue wastes the airtime it already consumed. The price is
  named: seen-sets grow with validity — at §19.6 planning capacity a gateway holds 30,432 envelopes over 24 hours (1,268 × 24; ~2.0 MB of seen-set with acknowledgments at ~32 bytes per entry, H), and a city egress seeing 12,833/hour holds ~308,000 (~19.7 MB seen, ~12.3 MB reverse state).
  State unknown (§3.7) also lasts longer, which is a merchant-risk cost,
  not a footnote. Checkout decision deadlines do not extend: the
  shopkeeper still cannot wait a day for an acknowledgment.

### 27.3 Coordination messages: coded, signed, and deliberately boring

Free text is refused. A free-text channel in a disaster is a rumor
channel with a scheme signature on it, untranslatable, unquotable and
impossible to render in plain language or audio (§21.2). Coordination is
a codebook fixed in the specification — the policy bundle carries only a
`codebook_id` and cannot invent codes (§28.1) — covering payment
continuity and nothing else: egress open/closed, gateway up/down,
eligible outlet accepting/not accepting, cash point open/closed, charging
point, policy/snapshot available at a named point, restoration estimate
class, episode declared/ended. General emergency messaging belongs to
civil defense alerting and to general-purpose mesh projects (§7); a
payment scheme that becomes the town crier will be blamed, correctly,
for every message it carries.

**Coordination object, 105 B**: `version_type` 1, `flags` 1 (signer class;
queue 2 by type, §19.1), `signer_id` 8, `sequence` 4, `region_id` 4, `code` 2,
`subject_id` 8, `value` 2 (code-defined: estimate class, queue class,
never money), `issued_at` 4, `expires_at` 4, `policy_id` 2, `ttl` 1
(mutable, outside the signature, as in §19.2), `signature` 64.
1+1+8+4+4+2+8+2+4+4+2+1+64 = **105 B** — one LoRa frame at SF7, two
fragments at SF9 (§19.6 payloads).

`signer_id` is one namespace, declared in the bundle: a terminal or
gateway id (8 B) as cached, or, for operator and civil-defense keys, the
bundle `key_id` (2 B) zero-extended to 8 bytes, with bits 4–5 of `flags`
naming the signer class (§19.1) so the two can never be confused. Who may sign what, enforced by the relay against cache and bundle, not by
politeness: an eligible terminal may assert only its own acceptance
status; a certified gateway only its own state and egress; the operator
and civil-defense keys (§27.4) may assert regional codes. A message
outside its signer's scope is dropped and counted. Expiry at most 6 h
(H); a newer `sequence` from the same signer for the same code and
subject supersedes the old one, so "shop open" cannot outlive the shop.
There is **no coordinates field**, deliberately: citizens know where the
shop is, and a signed, gossiped map of live gateways, cash points and
powered outlets is a targeting list in the hybrid-war case this document
claims to take seriously (§7.1). `region_id` and locally known identities
are enough; siting data stays in peacetime registries with access control.

Traffic, sized so capacity work does not have to guess: a 10k
neighborhood with 50 eligible terminals (H) reporting every 6 h, two
gateways and the operator reporting hourly, is ~11 messages/hour,
~1,190 B/hour; directive repetition every 15 minutes adds 428 B/hour.
Against ~85,838 B/hour of essential-peak Mode A envelopes (257 × 334 B,
§18.1) that is **~1.9%** — coordination is affordable, and any design in
which it is not has let it become chat.

### 27.4 Directives: who can order what, and how the order travels offline

A declaration that cannot reach an isolated area is a press release
(§12). Directives are therefore small signed objects that can travel by
mesh, LoRa, physical carriage, or printed optical code on a municipal
noticeboard — the channel does not matter, because the signature does
the work.

**Directive object, 107 B**: `version_type` 1, `flags` 1 (queue 0 by type, §19.1), `key_id` 2,
`sequence` 4 (monotonic per key), `region_id` 4 (0 = national),
`institution_id` 4 (0 = all), `action` 1, `param_code` 1, `param_value` 2
(a percentage or a count, never an amount of money), `issued_at` 4,
`effective_at` 4, `expires_at` 4, `policy_id` 2, `prev_hash` 8 (truncated
hash of the previous directive from this key, so a withheld directive
leaves a visible gap), `ttl` 1 (unsigned), `signature` 64.
1+1+2+4+4+4+1+1+2+4+4+4+2+8+1+64 = **107 B**.

Actions are a closed list: enter Mode C, exit Mode C, suspend Mode B,
resume Mode B, set guarantee-decay step, suspend an institution's
credentials, suspend a gateway class, end episode. No action moves money,
raises a hard ceiling, names a person, or carries text.

**Authority is asymmetric, because the errors are asymmetric.**
Tightening late costs fraud; loosening wrongly costs the fund.

- **Duty keys — tighten only.** National and regional duty keys, each a
  2-of-3 threshold among named duty holders (H), may enter Mode C,
  suspend Mode B, suspend one institution's credentials, or step the
  guarantee decay down, within their region, for at most 72 h. A region
  cut off from the capital can therefore protect itself without waiting
  for the capital, and a stolen duty share can at worst make a region
  more careful for three days.
- **Scheme key — loosen and renew.** A 3-of-5 threshold (H) among scheme
  custodians, required to exit Mode C early, resume Mode B, renew beyond
  72 h, or end an episode. Maximum directive validity 7 days, hard-coded
  (§28.1): an emergency order that never expires is a constitution.
- **Civil-defense key** signs coordination codes and requests; it cannot
  suspend a purse or move a cap. The operator owns caps, queues and
  settlement (§12), and the key layout says so in cryptography instead of
  in an organigram.
- **An institution requests; it does not sign.** An institution may
  request suspension of its own credentials — the fast answer to one
  issuer's compromise, short of suspending everyone's purse — and a duty
  key signs the directive, scoped by `institution_id`. **No participant
  key signs a directive.** The format says so as plainly as the rule:
  `key_id` is 2 bytes, a bundle directive key (§28.1), and cannot even
  name a participant's 4-byte key; v0.5's sentence granting institutions
  a directive signature was unimplementable in its own format, and the
  request path — authenticated to the operator by the institution's
  ordinary channel, or pre-delegated triggers where that channel is down
  (§27.6) — is the honest mechanism.

Threshold signatures use the Ed25519 ciphersuite of RFC 9591 (FROST,
June 2024, https://www.rfc-editor.org/rfc/rfc9591.txt), whose output is
an ordinary 64-byte Ed25519 signature: a cheap terminal verifies one
signature against one bundle key and never learns how many custodians
were awake. That is the whole reason for choosing it; multi-signature
objects would cost 64 bytes per custodian on the narrowest link in the
system. Declared cost: threshold key generation and share custody are
ceremony-critical (§23.4), RFC 9591 is informational rather than a
standards-track specification, and a deployment must have the ceremony
reviewed independently — this concept specifies the shape, not the
ceremony.

Propagation and anti-replay: queue 0, verify before relaying (an unsigned
or out-of-scope directive dies at the first node), every node stores the
current directive set — it is a handful of 107-byte objects — and
exchanges sequences on contact, so carriage heals partitions. A node
stores the highest `sequence` seen per key and refuses lower ones;
expired directives are dropped and the node reverts to policy-bundle
defaults *plus whatever local triggers still hold* (§27.6), never
automatically to normal. Replaying last year's suspension fails on
sequence and on expiry independently. Withholding a directive is the
attack that remains: a censor who controls every path into an area can
delay a suspension, which is why automatic triggers and snapshot decay
exist underneath the orders, and why `prev_hash` gaps are audit evidence
afterwards. No design in which safety depends on an order arriving is
safe.

### 27.5 Emergency revocation notices

Full revocation snapshots are megabytes (§28.2) and will not cross a
LoRa bridge in a crisis. The revocations that cannot wait are few and
named: a compromised gateway, a stolen terminal fleet, a participant
key. **Notice object: 89 B + entries** (a declared counted-length exception, §19.1) — `version_type` 1, `flags` 1 (queue 0 by type),
`key_id` 2, `sequence` 4, `region_id` 4, `entry_class` 1, `count` 1,
`issued_at` 4, `expires_at` 4, `policy_id` 2, `ttl` 1, `signature` 64
(= 89 B), plus 8 B per terminal/gateway/key entry or 16 B per credential
entry, at most 16 terminal/gateway/key entries (217 B worst case) or 15 credential entries (329 B) (H) — the count yields, not the 334-byte relay budget. Signed by a duty or scheme key, queue 0,
additive only — a notice can revoke, never un-revoke; un-revocation
happens only by expiry in a full snapshot. Mass credential compromise is
not answered by listing a million credentials over radio; it is answered
by suspending the institution (§27.4) and saying so.

### 27.6 Entering and leaving Mode C

Three doors in, because each one alone fails a real case:

1. **Declared:** a directive (§27.4), regional or national.
2. **Automatic, local:** no successful egress acknowledgment for 24 h
   (H) *and* either sustained queue pressure or snapshot age past 72 h.
   A single isolated terminal in a healthy city restricting itself to
   essentials is a small, self-correcting error; a city waiting for an
   order that cannot arrive is the large one. Note that Mode B is already
   essentials-only past 72 h of snapshot age (§10): automatic Mode C is
   that rule extended to transport, not a new cliff.
3. **Pre-delegated:** the policy bundle's activation triggers (§12) for
   forecast events, where the order can be signed before the storm.

Leaving is deliberately harder than entering (hysteresis, §12): a scheme
directive, or connectivity and acknowledgments stable for 60 minutes
(H) with a snapshot inside the full-caps age, or directive expiry with
no local trigger still holding. Flapping between modes at a till — normal
traffic accepted, then dropped, then accepted — destroys merchant trust
faster than either mode does. Every transition is written to the audit
chain with its cause encoded in the transition record's `claim_hash` slot
(§19.5: directive key, sequence and action; automatic, pre-delegated,
stable-exit or directive-expiry values; the Mode C bit naming the state
after), because good faith at clearing is judged by the state the
terminal was provably in (§11), not by the state the capital believed it
was in — and a cause promised in prose with no field to hold it, which is
what v0.6 wrote, proves nothing (§25).

What the citizen sees is part of the specification, not of a later design
phase: one plain sentence at the terminal and in the app, in large type
and available as audio (§21.2) — that only essential shops are being
carried, that acceptance is conditional, and what to do instead. Codes
are for machines; a coordination code must never be displayed as a code.

### 27.7 Settlement of Mode C claims, fraud, and the loss ceiling

Mode C claims settle by §11 unchanged — the total, deterministic fork
rule and loss order of §11.1–§11.2 (a fork decides who reimburses whom,
never whether an honest merchant is paid), cap re-check, audit chain —
with three amendments that a prolonged episode forces:

- **Deadlines run from reconnection and episode end, not from
  acceptance.** §11's 30-day absolute cap, read from acceptance, would
  void honest claims accepted on day one of a forty-day isolation.
  Corrected: presentment within 72 h of the terminal regaining
  connectivity, absolute cap 30 days after the episode is declared ended
  for that region, **and never beyond 30 days after the credential's or
  token's certified expiry (§11.3)** — the third bound v0.5 dropped here,
  which exists because acceptance dates are terminal-asserted and
  certificates are not. A forty-day isolation therefore needs credential
  life that covers it (90-day credentials, §10, usually do; 35-day T1
  tokens, §20.5, often will not), or the claim dies with the certificate —
  declared, not discovered at clearing (study values). The fraud window grows with the
  episode; the fund prices episode length, or the scheme admits it is
  insuring only short disasters.
- **Presentment is queued, not a stampede.** When a region reconnects,
  every terminal presenting at once is a self-inflicted denial of service
  against the clearing module. Bundle parameters set presentment windows
  by terminal class and region, essentials first, with the deadline
  measured from the window, not against it.
- **The fund's aggregate limit is the real ceiling, and exhaustion has a
  rule written in advance.** Order of loss is §11.1's, unchanged by Mode C: the purse, then the guarantee fund to its per-credential and aggregate limits for good-faith claims, then the issuer that provisioned the compromised credential. There is no pro-rata haircut of good-faith merchants and no first-come race: a merchant who followed the checklist is paid, and the systemic residual beyond purse, fund and issuer is unallocated by this concept and assigned to peacetime legislation (§11.1) — declared, never silently dumped on the isolated merchants the scheme exists for. Provisional payment and the narrow delayed-release patterns are §11.2's single rule.

Fraud in Mode C is Mode B fraud with concentration added. Fewer eligible
outlets means a fake eligible merchant (§21.3) is worth more, enrollment
of eligibility becomes a target in peacetime, and a colluding eligible
terminal can also abuse queue 1 until its quota stops it. Sizing the
ceiling honestly, with hypotheses labeled: at §21.3's H of R$ 20,000
guaranteed per merchant per episode, 50 eligible terminals in a
neighborhood are a theoretical R$ 1.0 million of guaranteed acceptance
and 2,500 in a 500k city are R$ 50 million — against §11's guarantee
scenarios of **R$ 8,000 and R$ 360,000 (§11.6** — 40 and 1,800 excess
full purses; v0.5 cited figures three times §11.6's, corrected). Those
two pairs of numbers are not in
contradiction; they measure different things, and the difference is the
point. The fund is sized for *expected excess from compromised
credentials* (40 excess purses in the neighborhood scenario), while the
merchant caps bound *gross* acceptance, most of which is honest trade
backed by real loaded value. What the fund cannot survive is gross
acceptance turning fraudulent at scale — systemic secure-element
compromise, or eligibility enrollment captured wholesale. §11 already
declares systemic compromise not fund-coverable; Mode C adds only that
suspension (§27.4) must be possible in hours, regionally, by duty key,
and that a scheme which cannot do that should not declare Mode C at all.

### 27.8 What Mode C does not fix

An empty purse; a district with no eligible outlet; a merchant who will
not accept conditional payment at any guarantee level; prices, shortages
and queues for goods, which are not payment failures; dense jamming,
under which queue discipline over radio is irrelevant and only local
acceptance, optical/NFC/contact and carriage remain (§16.3); and the
politics of the essentials list, which this design assigns to civil
defense and then obeys in one bit. Mode C is the least valuable of the
three modes and the easiest to oversell. Its honest worth is narrow:
when transport is the scarce thing, it spends transport on food and
medicine first, keeps orders and revocations moving at 107 bytes, and
stops normal traffic from drowning both.

## 28. The policy bundle and the revocation snapshot, field by field

§12 and §19.3 made the policy bundle the highest-value object in the
design — every participant key, every cap, every trigger — and then did
not specify it. An unspecified high-value object is where concepts hide
their assumptions. Both objects below are exceptions to §19.1's fixed
length rule, declared as such: they are peacetime-distributed, counted
sections, never per-payment relay traffic, and a terminal that cannot
verify one offline, cheaply and completely must refuse it whole.

### 28.1 Policy bundle

**Header, 52 B**: `version_type` 1, `flags` 1, `scheme_id` 2, `policy_id`
2 (monotonic; the value every payment object already carries, §19),
`key_epoch` 2, `issued_at` 4, `valid_from` 4, `valid_until` 4,
`prev_bundle_hash` 16, `codebook_id` 2, `region_registry_id` 2,
`participant_key_count` 2, `directive_key_count` 2, `ingress_count` 2,
`region_profile_count` 2, `total_length` 4.

**Bundle-key certificate, 107 B**: `key_id` 2, `profile` 1, public key 32,
`valid_from` 4, `valid_until` 4, root signature 64. The scheme root
public key is a trust anchor in certified terminal and gateway firmware
and in the institution's app provisioning; the root itself stays offline
(§23.4) and signs bundle keys, not weekly bundles. Rollover is therefore
a bundle carrying a new certificate, rehearsed before it is needed, and
root rollover is a firmware and re-provisioning event — expensive,
declared, and the reason the root signs almost nothing.

**Parameters, 79 B, fixed layout**: Mode B transaction, purse and default
target caps (3 B each); Mode C Mode A transaction and daily account caps
(3+3); per-credential-per-merchant velocity, T2 only (§20.5) (3); merchant guaranteed
episode base (4 — a large supermarket's episode limit does not fit in
3 bytes of centavos, and pretending it does would cap honesty, not
fraud); snapshot full/half/refuse ages in hours (2+2+2); Mode A and Mode C
transport validity in minutes (2+2); checkout deadline in seconds (2);
Mode B acceptance window and presentment in hours, absolute cap in days
(2+2+2); clock-skew allowance in seconds (2); activation, automatic
Mode C, exit-stability and sunset thresholds (2+2+2+2); relay TTL (1);
unknown-origin, terminal and Mode C terminal quotas per hour (2+2+2);
coordination quota (1); directive repetition interval (2); seen-set
retention (2); concurrent fragment objects (1); PIN tries (1); credential
and certificate life in days (2+2); guarantee-decay percentages (1+1);
fund aggregate code (1); envelope retry interval in seconds and retry
count K (§19.4) (2+1); manifest retransmission timeout in seconds and
rounds (§19.6) (2+1); reserved, required zero (2). The 79 bytes do not
grow: v0.6's retry and manifest rules are paid from v0.5's reserved
bytes, which is what reserved bytes are for. No text, no
optional fields, no parameter without a named consumer in this document.

**Participant keys, 52 B each**: `institution_id` 4, `key_id` 4, `role` 1
(issuer signing, acquirer signing, HPKE recipient, acknowledgment signing — no suspension role: no participant key signs a directive, §27.4), `profile` 1, public key 33 (fixed width; 32-byte keys are
zero-prefixed, because variable width here buys one byte and a parser
bug), `valid_from` 4, `valid_until` 4, `status` 1. This section is why no
certificate chain travels per payment (§19.3), and its cost is the one
§19.3 named: a participant joining or rotating between bundles waits for
the next bundle, so bundle cadence is an operations commitment, not a
detail.

**Directive keys, 47 B each**: `key_id` 2, `authority` 1 (scheme, national
duty, regional duty, civil defense), `region_id` 4, public key 32,
`valid_from` 4, `valid_until` 4. Study layout for Brazil: 1 scheme + 1
national duty + 1 civil defense + 27 regional duty = 30 keys.

**Ingress points, 28 B each**: `ingress_id` 4, `institution_id` 4,
certificate hash 16, `valid_until` 4 — the pinned identities a gateway
may submit to (§29.3), so a gateway cannot be pointed at an impostor by
whoever controls its network that day.

**Region profiles, 11 B each**: `region_id` 4, `profile_code` 1, snapshot
refuse age (2), presentment hours (2), Mode C validity (2). §21.1 promised
longer windows for declared isolation-prone areas, priced in the fund;
this is where that promise lives, as data a terminal can check, instead
of as a paragraph.

**Signature, 64 B**, threshold Ed25519 (§27.4) over every preceding byte
with domain separation.

**Size, with the arithmetic shown.** Fixed part at the study layout:
52 + 107 + 79 + 30×47 + 64×28 (ingress, H) + 27×11 + 64 = 3,801 B.
Participant keys dominate: 926 participating institutions ended 2025
(§15.2); at three keys each (signing, HPKE recipient, and a separate acknowledgment-signing key — the certificate-issuing key must not sign acknowledgments online) plus 100 acquirer keys (H) that is 2,878 entries x 52 B, plus the 3,801 B fixed part. Total **153,457 B base, 168,433 B with 10% rollover overlap (H)**.
Trivial for a terminal, a phone or a peacetime update; about 13 minutes
of an entire low-end SF7 gateway area's useful capacity, or ~58 minutes at
SF9 (§19.6 rates), which is why bundles are distributed in peacetime and
by carriage, and why the crisis objects in §27 are 105–107 bytes instead.

**Validity and rollback.** Issued weekly, valid 45 days (study values),
overlapping, so one missed distribution is not an outage. A node stores
the highest `policy_id` accepted and refuses lower ones; `prev_bundle_hash`
makes a forked bundle history detectable when nodes next compare notes.
An expired bundle does not brick a terminal in week seven of a disaster:
the last valid bundle continues for essentials and Mode C with guarantee
decay applied, and may never be used to raise a cap, admit a new
participant key, or leave Mode C. Expiry narrows authority; it does not
switch off food.

**What the bundle may change, and what it may not.** This is the section
that contains a compromised bundle key, so it is written as refusal
rules in the terminal, not as intentions at the operator. A terminal
rejects a bundle, however well signed, that violates any hard ceiling
fixed in the specification and firmware:

| The bundle may | The bundle may never |
|---|---|
| Lower any cap, quota, validity or age threshold; raise them only within the hard ceilings | Mode B transaction above R$ 100 or purse above R$ 400 (hard ceilings, study values — headroom for inflation and policy, not for a quiet redesign into general offline money) |
| Add, rotate or retire participant, directive and ingress keys inside their roles | Create a new role, a new directive action, a new coordination code, or free text anywhere |
| Set decay percentages, quotas, deadlines, region profiles | Disable or weaken signature, counter, snapshot, trusted-time or eligibility checks; admit T0 or software wallets to Mode B (§20); introduce credit, overdraft or offline loading |
| Extend validity windows within ceilings | Directive validity above 7 days, bundle validity above 60 days, coordination expiry above 24 h, transport validity above 48 h |
| Name regions and profiles from the registry | Carry a category code, a purchase field, a person, a coordinate, or a price |

Changing a hard ceiling is a specification and firmware change with
public notice — slow on purpose. A scheme whose emergency parameters can
be rewritten without limit by one signed object has not distributed
trust; it has concentrated it and signed the concentration.

### 28.2 Revocation snapshot: payers, terminals, gateways and keys

v0.4 spoke of revoked credentials and left terminals and gateways to
"the next snapshot" without a format. Revocation has five classes, and
they differ in size, urgency and who needs them:

| Class | Entry | Who must hold it | Urgency |
|---|---|---|---|
| Credentials (applet purses, Mode A credentials) | 16 B `credential_id` | Accepting terminals | Bulk; decay covers staleness |
| Limited-use tokens | 16 B `token_id` | Accepting terminals | Bulk. Note the privacy price of §19.5: a token certificate names no credential, so revoking a T1 purse means listing each of its tokens, which the issuer can do and nobody else can |
| Terminals | 8 B `terminal_id` | Relays, gateways, terminals | High: a stolen terminal signs outer headers (§19.2) |
| Gateways | 8 B gateway id | Relays, terminals, ingress | High, and immediate at ingress online (§29.3) |
| Participant / directive keys | 8 B (institution + key, or key id padded) | Everyone | Highest; normally a directive or notice first (§27.5), snapshot second |

**Snapshot object**: header and signature 122 B — `version_type` 1,
`flags` 1, `scheme_id` 2, `snapshot_id` 4 (monotonic), `issued_at` 4,
`valid_until` 4, `base_snapshot_id` 4, `prev_hash` 16, credential, token
and terminal counts (4+4+4), gateway and key counts (2+2), `total_length`
4, `key_id` 2, signature 64 — then the five sections, each sorted, each
searched by binary search, no compression in the format (distribution may
compress; a cheap terminal must not need a decompressor to refuse a
stolen card, and sorted random identifiers barely compress in any case).
Identifiers are the opaque random ids of §19.1, never tax ids, account
numbers or names: a snapshot is a list of random numbers that must be
refused, and it should be useless for anything else. Probabilistic
filters are rejected for the credential section: a false positive in a
revocation filter is a citizen refused food by mathematics, with no
appeal offline. Exact lists, sized below, are affordable; cleverness
here would be cruelty with a citation.

**Size, with the arithmetic shown.** Only revoked *and unexpired*
credentials need listing, and credentials rotate at 90 days (§10), so the
snapshot is a flow, not an archive. At §15.2's central hypothesis of
60 million loaded purses: revoked-unexpired at 0.1% / 0.5% / 2.5% (H —
lost, stolen, replaced and fraud-revoked; no public Brazilian series was
found, and an operator must replace these with its own loss data) is
60,000 / 300,000 / 1,500,000 credentials. With tokens, terminals, gateways
and keys at declared hypotheses:

| Scenario | Credentials | Tokens | Terminals | Gateways+keys | Total |
|---|---|---|---|---|---|
| Low | 60,000×16 B | 20,000×16 B | 5,000×8 B | 70×8 B | **1.32 MB** |
| Central | 300,000×16 B | 100,000×16 B | 25,000×8 B | 250×8 B | **6.60 MB** |
| High | 1,500,000×16 B | 500,000×16 B | 100,000×8 B | 1,200×8 B | **32.8 MB** |

(Header and signature included; counts beyond credentials are H.) A
terminal holding the central snapshot, the bundle and a district
certificate cache (~465 KB, §19.2) holds ~7.1 MB; a city gateway with a
~23 MB cache holds ~29.6 MB. Storage is not the constraint and never was.
Distribution and freshness are: the central full snapshot is ~8.4 hours
of a whole SF7 gateway area's useful capacity and ~38 hours at SF9 (§19.6; SF10 is not Mode A transport at all). **A full snapshot therefore never travels by LoRa
in a crisis**, and any plan that requires it to is not a plan.

**Delta versus full.** The revocation delta is type 22 (§19.1), the
snapshot header's fields with `base_snapshot_id` naming what it extends.
Deltas are additive only: new revocations since a
named `base_snapshot_id`, hash-chained, signed, monotonic. Removals happen
only when a full snapshot drops expired entries, because an additive-only
delta cannot be turned into an un-revocation by whoever compromises a
distribution path. Central steady state: 300,000 revoked-unexpired
credentials over a 90-day life is ~3,333 new revocations/day; with tokens
and terminals in proportion the daily delta is **~73 KB** (high scenario
~365 KB) — about 6 minutes of SF7 capacity, ~25 minutes at SF9 (§19.6).
Even that competes with food payments, so the order of distribution is:
peacetime sync first, then any surviving connectivity at a gateway or
terminal, then local mesh and carriage from whoever got it, and LoRa only
for the 89-byte-plus-entries emergency notices of §27.5. Full snapshot
weekly, delta daily, notice immediately (study cadence). A node that
misses deltas takes the next full; a node offered a delta against a base
it does not hold refuses it rather than guessing.

**Freshness and the old-snapshot table.** Age is measured from
`issued_at` against trusted time, never from receipt — a snapshot carried
for a week and delivered today is a week old. Behaviour, consolidating
§10 and §27.2:

| Snapshot age | Mode B | Mode A carriage |
|---|---|---|
| ≤24 h | Full caps, full guarantee | Normal |
| 24–72 h | Same transaction and purse caps; merchant guaranteed aggregate at 50% (H) | Normal; unknown-origin quota tightened |
| >72 h to refuse age | Eligible outlets only; guaranteed aggregate at 25% (H); automatic Mode C trigger armed (§27.6) | Essential queue only for cached eligible terminals |
| Past refuse age (bundle/region profile; H: 14 days urban, longer where §21.1 prices it) | **Refuse Mode B.** Card, cash, and Mode A where a path exists | Carry directives, notices and coordination; payments only under a current directive |
| No snapshot, or no trusted time | Refuse Mode B entirely (§19.5 #1) | Carriage-only (§19.2) |

The refuse age is the honest end of offline value: past it, the terminal
cannot distinguish a purse from a list of stolen purses it has never
seen, and continuing to accept is not resilience but unpriced credit
issued by a shopkeeper. Rural profiles may extend it, with the fund
charging for the extension in the open (§21.1), because a village that is
routinely isolated for a week must not be designed as if it were a
capital having a bad day.

**Regional snapshots, mostly refused.** Credentials are national because
people move, and a displaced person in a disaster is exactly who must not
be refused for holding the wrong region's purse. Terminal and gateway
sections may be district-scoped in distribution, since relays only verify
cached terminals in any case (§19.2); the signed national object remains
the source, and a district extract must itself be signed, dated and
traceable to a `snapshot_id`, or extracts become a forgery channel.
Snapshot size and age distribution are published readiness metrics
(§15.6), not surprises discovered in an exercise.

## 29. Stolen devices, coercion, attestation and the egress door

### 29.1 The stolen phone, the stolen card, and the person being coerced

Brazilian payment security already learned, expensively, that the
attacker often holds the victim and the unlocked phone together: the
central bank's fraud-prevention rules cap night-time transfers between
individuals (R$ 1,000 in the standard 20:00–06:00 window) and delay
client-requested limit increases by at least 24 hours, precisely so that
coercion in the moment cannot rewrite the limits that bound it (BCB
Resolution 142 of 23 Sep 2021, as summarised in BCB's own Pix forum
material, 9 Sep 2021,
https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Forum_Pix_Plenaria/20210909-Forum_Pix.pdf).
Offline value must be designed for the same attacker, with less help: no
server sees the transaction, no fraud model scores it, and no alarm can
be raised through a network that is down.

What actually bounds the loss, in order of how much work each item does:

1. **The purse is small and cannot be refilled offline.** At most R$ 200
   loaded, R$ 100 by default (§10, §15.4), no offline loading, no credit,
   no limit increase by anyone holding the device. The maximum purse loss
   to a thief or a coercer is the loaded amount — stated at opt-in, like
   cash in a wallet (§15.5), because it is cash in a wallet.
2. **Purse value is redeemable only through an enrolled merchant — and a
   passive card does not authenticate the terminal.** v0.5 said a claim
   was "valid only against a terminal-signed invoice from an enrolled
   terminal", which let the reader believe the applet checks that. It
   does not, as specified: **a passive card does not verify a terminal
   certificate in this design; it signs the payee, amount and challenge it
   is shown**, inside its caps and after its PIN. "Only certified
   merchants" is enforced at clearing (enrolled payee, audit chain,
   liability, §11, §19.5), not by the applet. What that still buys, and
   what it does not: there is no offline person-to-person transfer and no
   offline cash-out, so a coercer with a reader cannot move purse value to
   his own account or phone — he still needs an enrolled, named merchant,
   with an acquirer, a turnover baseline and a name (§21.3), to turn value
   into money, and a claim naming anyone else is worthless at clearing.
   But the display the victim sees is the terminal's, a hostile reader can
   show one amount and present another within the caps, and only the
   applet's own caps, PIN and balance bound that moment. Terminal
   authentication inside the applet — certificate verification on a
   passive card, with its key storage, update and time problems — is the
   alternative this concept declines and prices as a residual, not a
   property it claims. The restriction is also a real loss of usefulness —
   neighbors cannot pay each other offline — declared as a chosen trade,
   not an oversight.
3. **Separation of keys.** The purse credential cannot debit the account;
   the Mode A signing credential cannot spend the purse; neither can
   change caps, targets or auto-top-up, which are online acts with the
   institution's ordinary authentication and cooling periods (§15.4).
   Stealing the contingency instrument must never be a path into the
   account it contingencies for.
4. **User authentication per payment, bound to the key.** Card: offline
   PIN verified in the applet, tries limited by bundle parameter (H: 3),
   amount spoken before PIN entry (§21.2). Phone: the signing or token
   key requires user authentication for each payment — an unlocked phone
   is not a signed claim — with PIN always available where biometrics
   fail (§21.2). Biometrics are a convenience, never the only door, and
   never required: fingers and faces fail in rain, age, manual work and
   disaster, and a coerced finger is easier to obtain than a coerced PIN.
5. **Velocity and revocation.** Per-credential-per-merchant velocity
   (T2 only, §27.2; T1 has aggregate limits instead, §20.5), remote revocation effective at the next snapshot or emergency
   notice (§28.2), auto-top-up paused on report, and re-provisioning only
   with cooling period (§15.4). Offline, revocation is always late; the
   caps exist because of that sentence.

**No duress PIN, and why.** A secret PIN that silently alarms, shows a
fake balance or declines politely is a recurring proposal and this design
refuses it, for reasons that are about the victim rather than the
cryptography. Offline there is nobody to alarm: the terminal can only log
and wait. A fake decline or fake balance that behaves differently from a
real one can be tested by an attacker who knows the scheme exists — and
a national scheme's features are public — at which point the duress PIN
has identified the victim as uncooperative in front of the coercer. A
second PIN is also a second thing for an older or frightened person to
remember, confuse and be punished for confusing. What protects people in
the documented Brazilian pattern is boring and already above: small
amounts, limits the moment cannot rewrite, value that cannot be sent to
the attacker, and delay. If a country wants a duress mechanism, it belongs
in the online account, where an alarm has somewhere to go, designed with
police and victims rather than by a payment concept.

Declared residuals: a victim can be forced to buy goods, to reveal a PIN,
or to hand over a card whose PIN is written on it, and no format in this
document prevents any of those. A forgotten PIN offline has no reset —
an agent cannot reset what the applet will not, and a back door for
agents is a back door for everyone — so PIN choice, carrier design and
peacetime use (§15.5) carry weight that cryptography cannot. Three wrong
tries locking a purse in a disaster is a real harm traded against a real
theft risk; the number is a bundle parameter so a society can argue about
it with data, and the argument should include older users in exercises,
not only fraud departments.

### 29.2 Attestation, platform by platform: what is proved, and what is not

§20 decided tiers by enforcement and left attestation as a word. The
chain, in every case, is: hardware or chip issuer root → device or chip
attestation key → attested scheme key with its properties → institution
verification at provisioning, online, against a fresh challenge →
credential certificate (§19.3) that carries only the resulting tier.
Terminals offline never see a platform chain; they see the institution's
signature over a tier, which is why provisioning fraud is issuer risk
(§15.3, §21.4) and why re-attestation on rotation (§20.2) is not optional.

**Open platform.** Key attestation returns a certificate chain to a
hardware attestation root, with an extension naming the security level
(software, trusted environment, or discrete secure element), the
challenge, and the key's enforced properties; the institution verifies
the chain, the challenge and — the part that decides T1 — that the
usage-count limit is in the hardware-enforced list, not merely requested
(§20.2; platform documentation, accessed 2026-12-17,
https://developer.android.com/identity/digital-credentials/credential-issuer/keystore-attestation).
Software-level attestation, an unlocked or unverified boot state, or a
chain that does not reach the expected root is not a lower tier of purse.
It is no purse.

**Closed platform.** The documented app-attestation service creates a
hardware-based P-256 key in the secure enclave, has the platform owner's
servers certify that the key belongs to a valid, uncompromised instance
of the app on genuine hardware, embedding the hash of the institution's
one-time challenge, and thereafter signs assertions locally with a
monotonic counter (platform documentation, accessed 2026-12-17,
https://developer.apple.com/documentation/devicecheck/establishing-your-app-s-integrity).
Read carefully, that proves *app and device genuineness at provisioning*
and *continuity of the same enclave key* afterwards. It does not prove a
balance, a cap, a user, a biometric, or any limit on use: the same
documentation states there is no restriction on the number of assertions
a key can make, and keys do not survive reinstallation, migration or
restore. The tier therefore stands exactly as §20.2 left it: **T0, Mode A,
no purse**, now with the reason sourced rather than asserted. Attestation
still earns its keep for Mode A — the institution knows it provisioned a
genuine app instance on genuine hardware, which raises the cost of
credential farming (§21.4) — and its price is named: a dependency on the
platform owner's servers at provisioning time. That dependency is
acceptable in peacetime and must never be on the crisis path; a credential
that needs a foreign server awake in order to buy food is not a
contingency credential.

One candidate is named so that it is examined rather than smuggled in:
because assertions carry a monotonic counter, an issuer could in
principle certify a *window* of counter values as a fixed number of
capped payments, T1-shaped. This concept does **not** adopt it. The
counter is documented as an anti-replay device for server requests, not
as a payment counter with guaranteed semantics; the app can burn counter
values; the key is not documented as bound to per-payment user
authentication; reinstallation destroys the key and the value story with
it; and building national offline money on undocumented behavior of a
closed platform's anti-fraud API, revocable by an operating-system update,
is the opposite of the sovereignty argument in §7.1. If the platform
owner ever documents and commits to such semantics, the tier map can be
re-argued with evidence. Until then, owners of these phones use Mode A,
the offline card and cash, and the document says so without embarrassment.

**Cards, SIMs and embedded secure elements (T2).** Attestation is the chip
and applet chain of the issuer who personalised it: scheme applet identity
and version, chip certification, personalization records, and the
applet's own counters. The institution is trusting a procurement and
certification chain it can audit, which is a different and older kind of
trust than a phone platform's — and the reason §22 puts the card first.

**Without attestation, nothing.** No scheme credential, no purse, no
"provisional" tier, no crisis enrollment path that skips provisioning
because the crisis is urgent. A person whose device cannot attest uses
the inclusion card (§15.5), the offline bank card, cash, or a human agent.
Every historical temptation to enrol first and verify later has been paid
for in fraud by the people the enrollment was meant to help.

### 29.3 Egress to institution: the door, the credential, and what a compromised gateway can actually do

A gateway never connects to the central settlement system. In Brazil,
participants reach the instant-payment interfaces over the financial
system's private network, with TLS 1.2 or above, mandatory mutual
authentication and national-PKI certificates in the payment-system
profile (BCB Pix security manual v3.6, 19 Jan 2024, §2 — cited here from a secondary reproduction checked 2026-12-17, not reconfirmed as the current version; secondary reporting in December 2026 describes a later SFN security manual, so an implementer must take the current manual from the BCB, and nothing in this section depends on the version number: private network, TLS 1.2 or above, mutual authentication and national-PKI certificates are the stable shape).
A municipal gateway on a school roof is not a participant and must not
become one by the back door. It submits envelopes to an **ingress point**
operated by a participant or by the scheme operator — the pinned
identities in the policy bundle (§28.1) — and the participant, inside its
own regulated perimeter, decides what enters normal settlement.

The channel is named, not gestured at: **TLS 1.3 (RFC 8446, August 2018,
https://datatracker.ietf.org/doc/html/rfc8446) with mutual certificate
authentication**, no 0-RTT for submissions (replay is harmless by
idempotency, §3.7, but a security design should not need that sentence),
server identity pinned to the bundle's ingress certificate hash, client
identity a scheme-CA certificate whose private key was generated in and
never leaves the gateway's certified hardware (§23.2), short-lived
(H: 90 days), renewed online with re-attestation of software and clock
quality, revocable immediately at ingress — online revocation is the one
revocation in this design that is not late — and listed in the snapshot
for the mesh side (§28.2). Per-gateway quotas, signed submission counters
reconciled against the audit counters of §23.3, and automatic cut-off on
quota, clock or counter misbehavior. A voluntary phone relay that regains
connectivity is not a gateway and holds no such credential: it submits
through its own institution's app channel under that institution's
ordinary authentication, at consumer quotas, or it hands envelopes to a
terminal or gateway. Egress is a role with a certificate (§21.5), at every
door.

Then the important sentence: **TLS here is admission control, not payment
security.** The payment was already safe or unsafe before the gateway
touched it. A fully compromised gateway, with its credential, its radio
and its operator's cooperation, can do exactly this much:

| Attempt | Why it fails, or does not |
|---|---|
| Read payer, payee or amount | Inner instruction is HPKE-encrypted to the payer's institution; the gateway holds no key (§19.2) |
| Alter amount, payee or destination | Terminal signature over header and ciphertext; the immutable outer fields of §19.2 step 6 are the HPKE associated data — never the whole header, which holds `ttl` and the signature; payer signature binds the invoice hash (§19.2) |
| Forge a payment | Needs a payer credential key and a certified terminal key; it has neither |
| Forge success | Acknowledgments are institution-signed and encrypted to the terminal (§19.3); a gateway can manufacture silence, not settlement |
| Replay an envelope for a second debit | Settlement idempotency by `(credential_id, counter)`, outcome stored by `(credential_id, counter, core_hash)`; duplicate or re-sealed delivery of the same core returns the original outcome, a different core is a conflict (§3.7, §19.8). `envelope_id` is transport identity only |
| Resurrect an expired envelope | First presentment after expiry is rejected by the settlement system's trusted time (§3.7) |
| Mint or alter Mode B claims in transit | Claims are credential-signed and audit-chained at acceptance, and forks are decided by §11.2's total rule at clearing (§11, §19.5); the gateway is a courier of signed paper |
| Issue directives or un-revoke itself | Directive keys are threshold-held elsewhere (§27.4); notices are additive only (§27.5) |
| **Drop, delay, reorder or selectively censor** | **It can.** Bounded by many egress points, sequential retry by another gradient (§19.11), carriage, acknowledgment-rate routing-around (§21.5), quotas and audit counters; never eliminated |
| **Collect metadata** | **It can**: envelope ids, destination institutions, stable terminal ids, times, queues (§19.7). Minimum retention and privacy-law duties (§23.2) are obligations, not cryptography |
| **Flood ingress within its credential** | **It can, to its quota**, after which ingress cuts it off and revokes online. The credential's purpose is to make this attributable and finite |

So the claim, stated to the standard the formats support: a compromised
gateway is a censorship, delay and metadata problem, not a money problem —
provided the keys it never held stay never held, which is a provisioning
and certification duty, not a property of radio. The residual that matters
most is the quiet one: in a clean-circle outage (§18.3) a single gateway
may be the only door, and censorship by the only door is indistinguishable
from the outage itself until carriage or restoration proves otherwise.
That is an argument for many doors and for Mode B underneath, not for
trusting doors harder.
