"""Mode A: blind mesh transport emulation.

A neighborhood of POS terminals and volunteer phone relays floods signed
envelopes hop by hop until one reaches a gateway with connectivity, where
normal settlement would happen. Relays cannot read or alter envelopes
(end-to-end encryption in production; here they only carry opaque ids).

Modelled: radio range, per-link loss, per-hop delay, network partition,
deduplication by envelope id, per-node forwarding quota (flood control),
envelope expiry. NOT modelled: real radio propagation, OS background
limits, battery, or any commercial terminal behaviour.
"""

from __future__ import annotations

import heapq
import math
import random
import statistics
from dataclasses import dataclass, field


@dataclass
class Node:
    node_id: int
    x: float
    y: float
    kind: str  # "pos", "phone", "gateway"
    online: bool = False  # gateways with working connectivity


@dataclass
class SimResult:
    injected: int
    delivered: int
    expired: int
    latencies: list[float] = field(default_factory=list)
    forwards: int = 0

    @property
    def delivery_rate(self) -> float:
        return self.delivered / self.injected if self.injected else 0.0

    def percentile(self, p: float) -> float:
        if not self.latencies:
            return float("nan")
        data = sorted(self.latencies)
        idx = min(len(data) - 1, math.ceil(p / 100 * len(data)) - 1)
        return data[max(0, idx)]

    @property
    def median_latency(self) -> float:
        return statistics.median(self.latencies) if self.latencies else float("nan")


class Mesh:
    """Deterministic (seeded) flooding mesh over a square neighborhood."""

    def __init__(self, seed: int = 42, n_pos: int = 100, n_phones: int = 60,
                 area_m: float = 1000.0, radio_range_m: float = 130.0,
                 link_loss: float = 0.15, hop_delay_s: float = 0.35,
                 partition_x: float | None = None,
                 online_gateways: int = 2):
        self.rng = random.Random(seed)
        self.link_loss = link_loss
        self.hop_delay_s = hop_delay_s
        self.partition_x = partition_x
        self.nodes: list[Node] = []
        for i in range(n_pos):
            self.nodes.append(Node(i, self.rng.uniform(0, area_m),
                                   self.rng.uniform(0, area_m), "pos"))
        for i in range(n_phones):
            self.nodes.append(Node(n_pos + i, self.rng.uniform(0, area_m),
                                   self.rng.uniform(0, area_m), "phone"))
        # Four gateways near the corners; only some keep connectivity.
        corners = [(60, 60), (area_m - 60, 60), (60, area_m - 60),
                   (area_m - 60, area_m - 60)]
        for j, (x, y) in enumerate(corners):
            self.nodes.append(Node(len(self.nodes), x, y, "gateway",
                                   online=j < online_gateways))
        self.neighbors: dict[int, list[int]] = {n.node_id: [] for n in self.nodes}
        for a in self.nodes:
            for b in self.nodes:
                if a.node_id >= b.node_id:
                    continue
                if math.dist((a.x, a.y), (b.x, b.y)) > radio_range_m:
                    continue
                # Partition: no link crosses the cut line (e.g. a dead
                # carrier zone / flooded avenue splitting the neighborhood).
                if partition_x is not None and (a.x - partition_x) * (b.x - partition_x) < 0:
                    continue
                self.neighbors[a.node_id].append(b.node_id)
                self.neighbors[b.node_id].append(a.node_id)

    def run(self, n_envelopes: int = 300, ttl_seconds: float = 120.0,
            quota_per_node: int | None = None,
            junk_envelopes: int = 0,
            relay_signature_check: bool = True) -> SimResult:
        """Flood envelopes from random POS terminals toward any gateway.

        quota_per_node caps how many envelopes a node forwards during the
        run (flood/abuse control). junk_envelopes injects unsigned spam.
        With relay_signature_check (the SPEC rule: relays only forward
        envelopes carrying a valid institution signature), junk dies at
        the first relay and consumes no mesh capacity. Without it, junk
        floods the whole mesh -- measured as total forwards (airtime /
        battery), the resource an attacker actually exhausts.
        """
        rng = self.rng
        pos_ids = [n.node_id for n in self.nodes if n.kind == "pos"]
        gateway_ids = {n.node_id for n in self.nodes if n.online}
        result = SimResult(injected=n_envelopes, delivered=0, expired=0)
        forward_count: dict[int, int] = {n.node_id: 0 for n in self.nodes}

        # Event queue: (time, seq, node_id, envelope_index, is_junk)
        events: list[tuple] = []
        seq = 0
        seen: dict[int, set[int]] = {}
        delivered_at: dict[int, float] = {}
        injected_at: dict[int, float] = {}

        def push(t, node, env, junk):
            nonlocal seq
            heapq.heappush(events, (t, seq, node, env, junk))
            seq += 1

        for env in range(n_envelopes):
            src = rng.choice(pos_ids)
            t0 = rng.uniform(0, 30)  # payments spread over 30 s
            injected_at[env] = t0
            seen[env] = set()
            push(t0, src, env, False)
        for junk in range(junk_envelopes):
            src = rng.choice(pos_ids)
            push(rng.uniform(0, 30), src, 1_000_000 + junk, True)
            seen[1_000_000 + junk] = set()

        while events:
            t, _, node, env, junk = heapq.heappop(events)
            if env in seen and node in seen[env]:
                continue  # deduplication by envelope id
            seen.setdefault(env, set()).add(node)
            if not junk and node in gateway_ids and env not in delivered_at:
                if t - injected_at[env] <= ttl_seconds:
                    delivered_at[env] = t
                continue
            if not junk and t - injected_at[env] > ttl_seconds:
                continue  # expired in transit: no debit, envelope dies
            if junk and relay_signature_check:
                continue  # unsigned junk dropped at first relay (SPEC rule)
            if quota_per_node is not None and forward_count[node] >= quota_per_node:
                continue  # quota exhausted: node stops relaying
            forward_count[node] += 1
            result.forwards += 1
            for nb in self.neighbors[node]:
                if rng.random() < self.link_loss:
                    continue
                delay = rng.expovariate(1.0 / self.hop_delay_s)
                push(t + delay, nb, env, junk)

        result.delivered = len(delivered_at)
        result.expired = n_envelopes - result.delivered
        result.latencies = [delivered_at[e] - injected_at[e]
                            for e in sorted(delivered_at)]
        return result
