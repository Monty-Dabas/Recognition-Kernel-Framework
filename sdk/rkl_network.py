"""Bounded declared network; no inferred semantics or measured latency claims."""
from collections import deque
from heapq import heappush, heappop
from sdk.rkl_semantic import compile_bridge
from sdk.rkl_composition import compile_path

class RecognitionNetwork:
    def __init__(self, sources, *, label_contract, links):
        if not isinstance(sources, dict) or not 2 <= len(sources) <= 16:
            raise ValueError("2..16 named representations required")
        if any(type(k) is not str or not k for k in sources):
            raise ValueError("invalid node")
        self.sources = dict(sources)
        self.contract = label_contract
        self.edges = {k: {} for k in sources}
        self.refused = []
        for a,b,cost in links:
            if a not in sources or b not in sources or a == b or type(cost) is not int or not 1 <= cost <= 1000000:
                raise ValueError("invalid declared link")
            if b in self.edges[a]:
                raise ValueError("duplicate link")
            try:
                compile_bridge(sources[a],sources[b],source_contract=label_contract,target_contract=label_contract)
            except ValueError:
                self.refused.append((a,b))
                continue
            self.edges[a][b] = cost

    def route(self, start, end):
        if start not in self.edges or end not in self.edges or start == end:
            raise ValueError("invalid endpoints")
        queue = [(0,(start,))]
        seen = set()
        while queue:
            cost, nodes = heappop(queue)
            node = nodes[-1]
            if node in seen:
                continue
            seen.add(node)
            if node == end:
                return nodes, cost, compile_path(tuple(self.sources[n] for n in nodes),label_contract=self.contract)
            for nxt, weight in sorted(self.edges[node].items()):
                if nxt not in seen:
                    heappush(queue,(cost+weight,nodes+(nxt,)))
        raise ValueError("no certified route")
