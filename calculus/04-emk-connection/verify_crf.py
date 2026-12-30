"""Finite rational checks of CRF. The infinite claims use the written proofs."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Use Python 3.12.")

HERE = Path(__file__).resolve().parent


def local(name):
    spec = importlib.util.spec_from_file_location(name, HERE/(name+".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


crf, arg = local("return_memory"), local("autonomous_geometry")
ae = crf.ae
M, I, tr, mm, cols = ae.matrix, ae.eye, ae.transpose, ae.mul, ae.columns
add, sub, scale, join = ae.add, ae.sub, ae.scale, ae.join
counts, cases = Counter(), Counter()


def check(group, success):
    if not success:
        raise ArithmeticError(f"{group} failed after {counts[group]} checks")
    counts[group] += 1


def reject(fun, *args):
    try:
        fun(*args)
    except (ValueError, TypeError):
        counts["rejected_inputs"] += 1
    else:
        raise ArithmeticError("invalid input accepted")


def scalar(x):
    return M([[x]])


def diag(values):
    return M([[v if i == j else 0 for j in range(len(values))] for i, v in enumerate(values)])


def gram(v):
    return mm(tr(v), v)


def capacities(y, gamma, cube):
    """Evaluate CRF-4 on the old frame without any square roots."""
    d = sub(y, mm(y, y))
    sigma = sub(d, gamma)
    result = arg.contraction(y, gamma, cube)
    b = result["width"]
    a = sub(result["hidden_form"], mm(gamma, arg.dagger(y), gamma))
    cap = result["next_gram_max_given_cubic"]
    imbalance, alignment = sub(gamma, sigma), sub(scale(2, a), b)
    left = sub(d, scale(16, cap))
    first = mm(imbalance, arg.dagger(d), imbalance)
    second = scale(4, mm(alignment, arg.dagger(b), alignment))
    check("two_squares", left == add(first, second))
    check("loss_rank", len(ae.pivots(left)) == len(ae.pivots(join(first, second))))


def direct(c, s, p, order):
    """Compare the decoder with actual doubled unitary paths and one-leg powers."""
    n = len(c)
    w = arg.block(c, scale(-1, s), s, c)
    check("unitary", gram(w) == I(2*n))
    j = cols(I(2*n), range(p))
    mark = cols(I(n), range(p))
    x = scale(F(1, 2), add(I(n), c))
    q = sub(I(2*n), mm(j, tr(j)))
    y = mm(tr(mark), x, mark)
    e = sub(mm(x, mark), mm(mark, y))
    gamma = gram(e)
    sigma = mm(tr(mark), x, sub(I(n), x), mark)
    cube = mm(tr(mark), x, x, x, mark)
    capacities(y, gamma, cube)
    returns, visits, unreturned = [I(p)], [], []
    all_paths = hidden = j
    for _ in range(order):
        all_paths = mm(w, all_paths)
        before_cut = mm(w, hidden)
        visits.append(mm(tr(j), before_cut))
        hidden = mm(q, before_cut)
        unreturned.append(gram(hidden))
        returns.append(mm(tr(j), all_paths))
    result = crf.analyze(returns)
    check("opposite_legs", (gamma, sigma) == (result["gamma"], result["sigma"]))
    check("ordered_total", result["outgoing_budget"] == scale(4, add(gamma, sigma)))
    remainder = I(p)
    for k in range(order):
        check("first_visit", visits[k] == result["first_visits"][k])
        remainder = sub(remainder, gram(result["first_visits"][k]))
        check("hidden_energy", unreturned[k] == remainder)
    check("remainder", result["remaining"] == remainder)
    # Rebuild the earlier word span directly, independently of the cosine Gram.
    bank, v = mark, mark
    for wanted in result["leading_grams"]:
        v = mm(x, v)
        lost = mm(sub(I(n), ae.projector(bank, I(n))), v)
        check("leading_gram", wanted == gram(lost))
        bank = join(bank, cols(lost, ae.pivots(lost)))
    if mm(returns[1], returns[2]) != mm(returns[2], returns[1]):
        cases["noncommuting"] += 1
    cases["doubled_source"] += 1
    return result


def sources():
    for a, b in [(1, 0), (-1, 0), (0, 1), (F(3, 5), F(4, 5)), (F(-5, 13), F(12, 13))]:
        out = direct(scalar(a), scalar(b), 1, 10)
        # A single cosine gives a scalar geometric tail of first visits.
        for k, value in enumerate(out["first_visits"][1:], 2):
            check("single_atom_visits", value == scalar(-b*b*a**(k-2)))
        check("single_atom_tail", out["remaining"] == scalar(b*b*a**18))
    c0 = diag([1, F(3, 5), F(-5, 13), 0])
    s0 = diag([0, F(4, 5), F(12, 13), 1])
    for u, v in product((1, 2), (1, -2)):
        direction = M([[1], [u], [v], [2]])
        rot = sub(I(4), scale(F(2)/gram(direction)[0][0], mm(direction, tr(direction))))
        c, s = (mm(tr(rot), op, rot) for op in (c0, s0))
        for p in (1, 2, 3):
            direct(c, s, p, 7)
    check("noncommuting_exercised", cases["noncommuting"] > 0)


def truncated(a, r):
    """Visible polynomials of a finite optimal Jacobi bank in monic coordinates."""
    y = (1+a)/2
    d = y*(1-y)
    diag_x = [y] + ([F(3, 4)-y/2] if r else []) + [F(1, 2)]*max(0, r-1)
    weights = [d/2]+[F(1, 16)]*max(0, r-1)
    x = M([[diag_x[j] if j == k else 1 if j == k+1 else weights[j] if k == j+1 else 0
            for k in range(r+1)] for j in range(r+1)])
    metric = [F(1)]
    for b in weights[:r]:
        metric.append(metric[-1]*b)
    mx = mm(diag(metric), x)
    check("strict_truncation", ae.positive(mx) and ae.positive(sub(diag(metric), mx)))
    c = sub(scale(2, x), I(r+1))
    seed = cols(I(r+1), [0])
    prev, now = seed, mm(c, seed)
    returns = [scalar(1), scalar(a)]
    for _ in range(2, 2*r+3):
        prev, now = now, sub(scale(2, mm(c, now)), prev)
        returns.append(scalar(now[0][0]))
    prefix = crf.analyze(returns[:-1])
    check("geometric_prefix", prefix["geometric_prefix"] and all(prefix["half_by_depth"]))
    check("least_single_leg", prefix["minimum_single_leg_dimension"] == r+1)
    check("history_rank", prefix["history_rank"] == 2*r+2)
    full = crf.analyze(returns)
    check("late_index", full["first_delayed_nonzero"] == 2*r+2)
    check("late_defect", full["first_visits"][-1] == scalar(-4*d))
    check("late_energy", full["remaining"] == scalar(4*d-(4*d)**2))
    check("terminal_layer", full["half_by_depth"] == [True]*r+[False])
    cases["truncated_banks"] += 1


def prefixes():
    for a, r in product((F(-1, 3), F(0), F(1, 2)), range(6)):
        truncated(a, r)
    for m in range(1, 10):
        # A non-scalar mark with two endpoint directions and two active directions.
        values = [F(-1), F(0), F(1, 3), F(1)]
        r = [diag([a**k for a in values]) for k in range(m+1)]
        out = crf.analyze(r)
        check("endpoint_half", all(out["half_by_depth"]))
        check("endpoint_rank", out["history_rank"] == 4+2*m)
        check("endpoint_single_leg", out["minimum_single_leg_dimension"] == 4+2*(m//2))
    # Direct permutation witnesses with first return at exactly m.
    for m in range(2, 15):
        u = M([[int(j == (k+1) % m) for k in range(m)] for j in range(m)])
        seed = cols(I(m), [0])
        v = seed
        seq = [scalar(1)]
        for _ in range(m):
            v = mm(u, v)
            seq.append(mm(tr(seed), v))
        out = crf.analyze(seq)
        check("cycle_deadline", out["first_delayed_nonzero"] == m)
        check("cycle_recovery", out["remaining"] == scalar(0))
        check("cycle_energy", out["returned_delayed"] == scalar(1))
        cases["cycles"] += 1
    # Half-infinite strict symmetric example, observed through a finite prefix.
    n = 7
    x = M([[F(1, 2) if i == j else F(1, 8) if abs(i-j) == 1 else 0
            for j in range(n)] for i in range(n)])
    signs = diag([(-1)**j for j in range(n)])
    check("self_dual", mm(signs, x, signs) == sub(I(n), x))
    v = cols(I(n), [0])
    for k in range(1, n):
        v = mm(x, v)
        check("self_dual_gram", v[k][0]**2 == F(1, 64)**k)
    reject(crf.analyze, [scalar(1), scalar(0), scalar(2)])
    reject(crf.analyze, [scalar(1), scalar(1), scalar(0)])
    reject(crf.analyze, [scalar(1), [[0.25]]])
    reject(crf.analyze, [scalar(0), scalar(1)])
    reject(crf.analyze, [I(2), [[1, 1], [0, 1]]])
    reject(crf.analyze, [scalar(1)])


def atom_admissible(a, c, p, m):
    """Independent two-column test after whitening the geometric history."""
    # (cos(jt), sin(jt)/sin(t)) with c=cos(t), polynomial at the endpoints.
    u, v = F(1), F(0)
    uu, uv, vv = F(1), F(0), F(0)
    s2 = 1-c*c
    for _ in range(m):
        next_u, next_v = c*u-s2*v, u+c*v
        x, y = next_u-a*u, next_v-a*v
        uu += x*x/(1-a*a)
        uv += x*y/(1-a*a)
        vv += y*y/(1-a*a)
        u, v = next_u, next_v
    t, z = 1-p*uu, 1-p*s2*vv
    return min(t, z, t*z-p*p*s2*uv*uv) >= 0


def atoms():
    for a, c, p in product((F(-1, 3), F(0), F(1, 2)),
                           (F(-1), F(-3, 5), F(0), F(4, 5), F(1)),
                           (F(1, 4), F(1, 2), F(2, 3), F(1))):
        still_possible = True
        deadline = crf.atom(a, c, p, 1)["failure_no_later_than"]
        for m in range(1, min(9, deadline+2)):
            got = crf.atom(a, c, p, m)
            compatible = got["compatible"]
            check("atom_independent", compatible == atom_admissible(a, c, p, m))
            check("atom_monotone", still_possible or not compatible)
            check("atom_deadline", m < deadline or not compatible)
            still_possible = compatible
        check("deadline_endpoint", not crf.atom(a, c, p, deadline)["compatible"])
        cases["atom_parameters"] += 1
    # The joint, conjugate-pair test can disprove an earlier match.
    strict = crf.atom(0, "3/5", "1/2", 3)
    check("pair_stronger", not strict["compatible"] and strict["failure_no_later_than"] == 4)
    for bad in ((1, 0, 1, 1), (0, 2, 1, 1), (0, 0, 0, 1),
                (0, 0, 2, 1), (0, 0, 1, 0), (0, 0, 1, True)):
        reject(crf.atom, *bad)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sources()
    prefixes()
    atoms()
    example = crf.analyze([scalar(x) for x in (1, 0, 0, 0, -1)])
    report = {
        "scope": "Synthetic exact finite controls only. General and infinite claims use written proofs.",
        "basis": "Recognition-Kernel-Framework@f0f564fde110122946f5be05085d257cb4848c78",
        "cases": dict(cases), "checks": sum(counts.values()), "groups": dict(counts),
        "late_failure": example, "atom_example": crf.atom(0, 0, "1/2", 4),
    }
    raw = (json.dumps(report, indent=2, sort_keys=True, default=str)+"\n").encode()
    if args.check and (HERE/"CRF_CERTIFICATE.json").read_bytes() != raw:
        raise SystemExit("CRF_CERTIFICATE.json differs from exact replay")
    sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
