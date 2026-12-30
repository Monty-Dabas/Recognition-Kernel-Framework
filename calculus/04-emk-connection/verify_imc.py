"""IMC rational controls. All-depth results are proved in the accompanying chapter."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Use Python 3.12.")

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("intrinsic_memory", HERE/"intrinsic_memory.py")
im = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(im)
ae = im.ae
M, I, tr, mm, inv = ae.matrix, ae.eye, ae.transpose, ae.mul, ae.inverse
add, sub, scale, cols, join = ae.add, ae.sub, ae.scale, ae.columns, ae.join
counts, cases = Counter(), Counter()


def check(group, success):
    if not success:
        raise ArithmeticError(f"{group} failed after {counts[group]} checks")
    counts[group] += 1


def reject(*args):
    try:
        im.analyze(*args)
    except (ValueError, TypeError):
        counts["rejected_controls"] += 1
    else:
        raise ArithmeticError("bad input accepted")


def scalar(x):
    return M([[x]])


def diag(values):
    return M([[v if j == k else 0 for j in range(len(values))] for k, v in enumerate(values)])


def gram(x):
    return mm(tr(x), x)


def rank(m):
    return len(ae.pivots(m))


def powers(m, count):
    result = [I(len(m))]
    for _ in range(count):
        result.append(mm(m, result[-1]))
    return result


def rotation(c, s):
    return join(c, scale(-1, s))+join(s, c)


def check_calculus(r, visits):
    n = len(r[0])
    v = [M([[(-1)**(k+j)*(2*j+k+1)] for j in range(n)]) for k in range(len(r))]
    fields = [M([[(i+1)*(k+1)-j*j for j in range(n)] for i in range(n)]) for k in range(len(r))]
    dx = im.difference(visits, v)
    check("integral_inverse", im.integral(r, dx) == v)
    check("difference_inverse", im.difference(visits, im.integral(r, v)) == v)
    lhs = im.difference(visits, [mm(g, x) for g, x in zip(fields, v, strict=True)])
    for j in range(len(v)):
        rhs = mm(fields[j], dx[j])
        for k in range(1, j+1):
            term = sub(mm(fields[j], visits[k-1]), mm(visits[k-1], fields[j-k]))
            rhs = add(rhs, mm(term, v[j-k]))
        check("product_rule", lhs[j] == rhs)


def direct(w, n, p, f):
    """Compare solely visible reconstruction with the full source in a different calculation."""
    size = len(w)
    check("orthogonal", gram(w) == I(size))
    j, q = cols(I(size), range(n)), cols(I(size), range(n, size))
    a, b = mm(tr(j), w, j), mm(tr(j), w, q)
    l, t = mm(tr(q), w, j), mm(tr(q), w, q)
    pw, pt = powers(w, p+f), powers(t, p+f)
    r = [mm(tr(j), u, j) for u in pw]
    out = im.analyze(r, p, f)
    visits = out["first_visits"]
    check_calculus(r, visits)
    if mm(a, r[2]) != mm(r[2], a):
        cases["noncommuting"] += 1
    # A general initial hidden component may supply an inhomogeneous term.
    u = M([[k-2] for k in range(size)])
    signal = [mm(tr(j), z, u) for z in pw]
    dx = im.difference(visits, signal)
    for k in range(1, p+f+1):
        check("hidden_initial_state", dx[k] == mm(b, pt[k-1], tr(q), u))
        if k >= 2:
            check("first_return_kernel", visits[k-1] == mm(b, pt[k-2], l))
        check("orientation", r[k] == mm(tr(j), tr(pw[k]), j))
        check("full_inverse", mm(tr(pw[k]), pw[k], j) == j)
        lost = mm(tr(q), pw[k], j)
        check("reverse_loss", gram(lost) == sub(I(n), gram(r[k])))
        entry = out["comparisons"][k-1]
        check("reverse_rank", entry["reverse_loss_rank"] == rank(lost))
        check("kernel_count", entry["invisible_input_dimension"] == n-rank(r[k]))
        if k > 1:
            last = out["comparisons"][k-2]["erased"]
            check("erased_energy", sub(gram(last), gram(entry["erased"])) == gram(mm(l, last)))
    # Actual hidden preparations and future probes, with all intervening paths allowed.
    reach = join(*(mm(tr(q), pw[k], j) for k in range(1, p+1)))
    observe = tuple(row for k in range(1, f+1) for row in mm(tr(j), pw[k], q))
    target = mm(observe, reach)
    check("hidden_size", out["reachable_hidden_dimension"] == rank(reach))
    check("memory_rank", rank(target) == out["minimum_extra_scalars"] == out["hankel_rank"])
    selected = [n*(x["future_order"]-1)+x["axis"] for x in out["probe_rows"]]
    if selected:
        probes = tuple(target[i] for i in selected)
        check("independent_probes", rank(probes) == len(selected))
        check("future_decode", mm(out["decoder"], probes) == target)
        witness = out["same_present_witness"]
        k, axis = witness["preparation_power"], witness["axis"]
        original = cols(mm(pw[k], j), [axis])
        reset = mm(j, tr(j), original)
        check("same_present", mm(tr(j), original) == mm(tr(j), reset))
        turn = witness["future_order"]
        difference = mm(tr(j), pw[turn], sub(original, reset))
        check("different_future", rank(difference) == 1 and
              im.column(difference, 0) == witness["difference"])
    else:
        check("no_memory", out["same_present_witness"] is None and rank(target) == 0)
    # Hidden-space isometry identities behind the weighted sum.
    synthesis = join(*(mm(pt[j], l) for j in range(p)))
    observation = tuple(row for j in range(f) for row in mm(b, pt[j]))
    check("synthesis", mm(synthesis, tr(synthesis)) == sub(I(size-n), mm(pt[p], tr(pt[p]))))
    check("observation", gram(observation) == sub(I(size-n), gram(pt[f])))
    check("hankel_factor", mm(observation, synthesis) ==
          im.rectangle(f, p, lambda i, j: visits[i+j+1]))
    check("finite_weight_bound", out["finite_weighted_sum"] <= size-n)
    cases["direct_sources"] += 1
    return out


def controls():
    quarter = direct(rotation(scalar(0), scalar(1)), 1, 2, 2)
    check("quarter_revival", quarter["comparisons"][1]["coherent"] == scalar(-1)
          and quarter["comparisons"][1]["erased"] == scalar(0))
    check("quarter_memory", quarter["minimum_extra_scalars"] == 1
          and quarter["finite_weighted_sum"] == 1)
    for a, s in [(1, 0), (F(3, 5), F(4, 5)), (F(-5, 13), F(12, 13))]:
        out = direct(rotation(scalar(a), scalar(s)), 1, 4, 5)
        check("one_state", out["minimum_extra_scalars"] == int(bool(s)))
        if s:
            check("infinite_kernel_prefix", all(x[0][0] for x in out["first_visits"]))
            d = out["comparisons"][0]
            check("inverse_distinction", d["reverse_loss_rank"] == 1
                  and d["invisible_input_dimension"] == 0)
    for z in (1, 2, -3):
        v = M([[1], [z], [2]])
        u = sub(I(3), scale(F(2)/gram(v)[0][0], mm(v, tr(v))))
        c = mm(u, diag([0, F(3, 5), F(-5, 13)]), u)
        s = mm(u, diag([1, F(4, 5), F(12, 13)]), u)
        for p, f in [(1, 1), (2, 3), (3, 2), (4, 4)]:
            out = direct(rotation(c, s), 2, p, f)
            check("axes_gate", out["first_hidden_links"] is None)
    check("matrix_order_used", cases["noncommuting"] > 0)
    return quarter["same_present_witness"]


def delays():
    for k in range(2, 11):
        # Independently apply a cyclic shift to the marked axis.
        u = M([[int(i == (j+1) % k) for j in range(k)] for i in range(k)])
        r = [scalar(w[0][0]) for w in powers(u, 2*k-2)]
        out = im.analyze(r, k-1, k-1)
        check("delay_rank", out["minimum_extra_scalars"] == k-1)
        check("exact_weighted_count", out["finite_weighted_sum"] == k-1)
        check("cycle_revival", out["comparisons"][k-1]["coherent"] == scalar(1))
        cases["cycles"] += 1
    for depth in (2, 3, 5, 7):
        seq = [scalar(F(1, 3)**k) for k in range(2*depth+1)]
        out = im.analyze(seq, depth, depth)
        check("geometric_zero_memory", out["minimum_extra_scalars"] == 0)
        check("geometric_hidden", out["reachable_hidden_dimension"] == depth)
        mixed = im.analyze([scalar(1)]+[scalar("1/2")]*(2*depth), depth, depth)
        check("incomplete_weight", mixed["minimum_extra_scalars"] == 1
              and mixed["finite_weighted_sum"] < F(1, 9))
        for j, visit in enumerate(mixed["first_visits"], 1):
            check("mixed_returns", visit == scalar(F(1, 2**j)))
    for bad in [([I(1)]*3, -1, 1), ([I(1)]*3, 1, True), ([I(1)]*2, 1, 1),
                ([scalar(1), scalar(0), scalar(2)], 1, 1),
                ([scalar(1), scalar(0), [[0.0]]], 1, 1)]:
        reject(*bad)


def paths():
    examples = []
    for ell in range(2, 10):
        c = M([[F(1, 4) if abs(j-k) == 1 or j == k == 0 else
                F(-1, 4) if j == k == ell else 0
                for k in range(ell+1)] for j in range(ell+1)])
        check("strict_path", ae.positive(add(I(ell+1), c)) and ae.positive(sub(I(ell+1), c)))
        v = cols(I(ell+1), [0, ell])
        old, now = v, mm(c, v)
        r = [I(2), mm(tr(v), now)]
        for _ in range(2, ell+1):
            old, now = now, sub(scale(2, mm(c, now)), old)
            r.append(mm(tr(v), now))
        out = im.analyze(r, ell//2, ell-ell//2)
        expected = F(1, 2**(ell+1))
        check("first_cross", out["first_hidden_links"] == [dict(axes=[0, 1], order=ell, value=expected)])
        for k in range(1, ell):
            check("path_locality", r[k][0][1] == out["first_visits"][k-1][0][1] == 0)
        check("reciprocity", r[ell][0][1] == r[ell][1][0] == expected)
        examples.append([ell, expected])
        cases["paths"] += 1
    # Both a visible route and a hidden route contribute to this unrestricted return.
    c = M([[0, "3/5", 0], ["3/5", 0, "4/5"], [0, "4/5", 0]])
    second = sub(scale(2, mm(c, c)), I(3))
    result = im.analyze([I(3), c, second], 1, 1)
    check("intermediate_visit", second[0][2] == F(24, 25)
          and result["first_visits"][1][0][2] == F(12, 25))
    # Exact zero first-visit link with the same visible route using a larger bank.
    c = scale(F(1, 8), M([[0, 2, 0, 1], [2, 0, 2, 0],
                            [0, 2, 0, -2], [1, 0, -2, 0]]))
    v = cols(I(4), [0, 1, 2])
    a = mm(tr(v), c, v)
    second = mm(tr(v), sub(scale(2, mm(c, c)), I(4)), v)
    result = im.analyze([I(3), a, second], 1, 1)
    check("intermediate_only", second[0][2] != 0 and result["first_visits"][1][0][2] == 0)
    # Even when all three axes reduce A, two delayed links can relay through the middle.
    a = scale(F(1, 8), diag([-1, 0, 1]))
    link = scale(F(1, 8), M([[0, 1, 0], [1, 0, 1], [0, 1, 0]]))
    r = [I(3), a]
    for _ in range(3):
        r.append(add(mm(a, r[-1]), mm(link, r[-2])))
    result = im.analyze(r, 2, 2)
    check("third_sector", r[4][2][0] == F(1, 64)
          and all(visit[2][0] == 0 for visit in result["first_visits"]))
    check("two_distinct_links", result["first_hidden_links"] == [
        dict(axes=[0, 1], order=2, value=F(1, 8)), dict(axes=[1, 2], order=2, value=F(1, 8))])
    return examples


def banks():
    # Five distinct interior cosines. No source modes are sampled.
    c = diag([0, F(3, 5), F(-3, 5), F(5, 13), F(-5, 13)])
    s = diag([1, F(4, 5), F(4, 5), F(12, 13), F(12, 13)])
    w = rotation(c, s)
    pw = powers(w, 14)
    x = scale(F(1, 2), add(I(5), c))
    e = M([[1]]*5)
    rows = []
    for n in (1, 2, 3, 4):
        v = join(*(mm(z, e) for z in powers(x, n-1)))
        # Use the exact monomial Gram metric instead of irrational normalization.
        j = v+scale(0, v)
        dual = mm(inv(gram(j)), tr(j))
        r = [mm(dual, z, j) for z in pw]
        corrected = add(sub(r[2], scale(2, mm(r[1], r[1]))), I(n))
        raw = mm(sub(I(5), ae.projector(v, I(5))), x, v)
        check("shared_rank_one", rank(corrected) == 1 and
              mm(gram(v), corrected) == scale(8, gram(raw)))
        # Cyclicity of the correction direction tests nonzero overlap with each simple mode.
        axis = cols(corrected, [ae.pivots(corrected)[0]])
        check("mode_cyclicity", rank(join(*(mm(z, axis) for z in powers(r[1], n-1)))) == n)
        for p in range(1, 5):
            span = join(*(mm(z, j) for z in pw[:p+1]))
            hidden = mm(sub(I(10), mm(j, dual)), span)
            observed = tuple(row for z in pw[1:11] for row in mm(dual, z, hidden))
            h = im.rectangle(10, p, lambda i, k: sub(r[i+k+2], mm(r[i+1], r[k+1])))
            expected = min(10, 2*n+p-1)
            check("laurent_dimension", rank(span) == expected)
            check("history_cost", rank(h) == rank(observed) == rank(hidden) == expected-n)
            rows.append([n, p, rank(h)])
            cases["finite_polynomial_spans"] += 1
    # Two-site mark of a three-site Jacobi bank in the sum/difference frame.
    c = scale(F(1, 4), M([[0, 1, 0], [1, 0, 1], [0, 1, 0]]))
    mark = M([[1, 1], [1, -1], [0, 0]])
    dual = scale(F(1, 2), tr(mark))
    a = mm(dual, c, mark)
    r2 = mm(dual, sub(scale(2, mm(c, c)), I(3)), mark)
    result = im.analyze([I(2), a, r2], 1, 1)
    check("two_modes", result["first_hidden_links"] ==
          [dict(axes=[0, 1], order=2, value=F(-1, 16))])
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    witness = controls()
    delays()
    links, dimensions = paths(), banks()
    record = {
        "scope": "Synthetic exact finite cases only. Infinite and IRH statements use written proofs.",
        "basis": "Recognition-Kernel-Framework@e3f4f4f2b54655202e4f87317e5e4d3d492d14c8",
        "cases": dict(cases), "checks": sum(counts.values()), "groups": dict(counts),
        "quarter_turn": witness, "path_length_and_first_cross": links,
        "five_cosines_N_p_extra_coordinates": dimensions,
    }
    raw = (json.dumps(record, indent=2, sort_keys=True, default=str)+"\n").encode()
    if args.check and (HERE/"IMC_CERTIFICATE.json").read_bytes() != raw:
        raise SystemExit("IMC_CERTIFICATE.json differs from exact replay")
    sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
