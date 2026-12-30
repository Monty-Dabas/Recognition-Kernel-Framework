"""Finite operator-owned scenario recognition, advisory only, no record writes."""
from functools import lru_cache
from itertools import combinations
import json

from .contracts import evaluate

MAX_SCENARIOS = 64
MAX_PROBES = 12


def token(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def plan(scenarios, probes, *, target="status"):
    """Scenarios are (envelope, profile, context) tuples; probes are
    (name, positive integer cost, list of possible readings aligned to scenarios).
    Readings are hypothetical, never acquired or supplied to the evaluator.
    Only complete declared scenarios are evaluated; errors fail closed.
    """
    if target not in ("status", "receipt"):
        raise ValueError("unknown target")
    if not 1 <= len(scenarios) <= MAX_SCENARIOS or len(probes) > MAX_PROBES:
        raise ValueError("scenario/probe bound exceeded")
    names = set()
    for name, cost, readings in probes:
        if (not isinstance(name, str) or not name or name in names or
                type(cost) is not int or not 1 <= cost <= 10**9 or
                len(readings) != len(scenarios)):
            raise ValueError("invalid probe")
        names.add(name)
    results = [evaluate(*scenario) for scenario in scenarios]
    labels = tuple(token(r["status"] if target == "status" else r) for r in results)
    vals = tuple(tuple(token(v) for v in p[2]) for p in probes)
    costs = tuple(p[1] for p in probes)
    all_ids = tuple(range(len(scenarios)))
    all_probes = tuple(range(len(probes)))

    def homogeneous(ids):
        return len({labels[i] for i in ids}) == 1

    def partitions(ids, probe):
        out = {}
        for i in ids:
            out.setdefault(vals[probe][i], []).append(i)
        return {k: tuple(v) for k, v in sorted(out.items())}

    # A separating pair mask: each cross-target pair must be hit at least once.
    pairs = [(i, j) for i, j in combinations(all_ids, 2) if labels[i] != labels[j]]
    masks = [sum(1 << k for k, (i, j) in enumerate(pairs) if v[i] != v[j]) for v in vals]
    full = (1 << len(pairs)) - 1
    cover = 0
    for m in masks:
        cover |= m
    result = {"target": target, "scenario_count": len(scenarios),
              "target_classes": len(set(labels)), "release_authorized": False,
              "fixed": None, "adaptive": None, "blind_witness": None}
    if cover != full:
        k = next(k for k in range(len(pairs)) if not cover & (1 << k))
        result["blind_witness"] = list(pairs[k])
        return result

    # Fixed exact optimum, tie by index tuple. Every subset is considered.
    best = None
    for size in range(len(probes) + 1):
        for subset in combinations(all_probes, size):
            m = 0
            for p in subset:
                m |= masks[p]
            if m == full:
                candidate = (sum(costs[p] for p in subset), subset)
                if best is None or candidate < best:
                    best = candidate
    result["fixed"] = {"cost": best[0], "probes": [probes[p][0] for p in best[1]]}

    @lru_cache(None)
    def solve(ids, remaining):
        if homogeneous(ids):
            return 0, {"leaf_scenarios": list(ids)}
        best = None
        for p in remaining:
            groups = partitions(ids, p)
            if len(groups) == 1:
                continue
            rest = tuple(j for j in remaining if j != p)
            children = {v: solve(group, rest) for v, group in groups.items()}
            if any(child is None for child in children.values()):
                continue
            cost = costs[p] + max(child[0] for child in children.values())
            if best is None or (cost, p) < best[:2]:
                best = (cost, p, {"probe": probes[p][0],
                                  "branches": {v: child[1] for v, child in children.items()}})
        return None if best is None else (best[0], best[2])

    adaptive = solve(all_ids, all_probes)
    result["adaptive"] = {"worst_cost": adaptive[0], "tree": adaptive[1]}
    return result
