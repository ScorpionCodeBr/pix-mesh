# Pix Mesh — Specification (draft v0.1, concept)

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
