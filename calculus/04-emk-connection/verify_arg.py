"""Independent finite rational controls for ARG-1 through ARG-8."""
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


def local(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


arg = local("autonomous_geometry", HERE/"autonomous_geometry.py")
decoder = local("tensor_decoder", HERE.parent/"05-emk-vector-tensor"/"tensor_decoder.py")
ae = arg.ae
M, I, tr, mm, inv = ae.matrix, ae.eye, ae.transpose, ae.mul, ae.inverse
add, sub, scale, join, cols = ae.add, ae.sub, ae.scale, ae.join, ae.columns
half = F(1, 2)
counts, cases = Counter(), Counter()


def check(group, condition):
    if not condition:
        raise ArithmeticError(f"{group} failed after {counts[group]} checks")
    counts[group] += 1


def reject(fun, *args):
    try:
        fun(*args)
    except (ValueError, TypeError):
        counts["rejected_controls"] += 1
    else:
        raise ArithmeticError("invalid data accepted")


def scalar(x):
    return M([[x]])


def part(m, i, j, n):
    return tuple(row[j:j+n] for row in m[i:i+n])


def nonnegative(m):
    """Independent exact Schur test, removing zero rows explicitly."""
    if m != tr(m):
        return False
    while m:
        d = m[0][0]
        if d < 0 or (not d and any(m[0])):
            return False
        m = tuple(tuple(row[j] - (row[0]*m[0][j]/d if d else 0)
                        for j in range(1, len(m))) for row in m[1:])
    return True


def check_emk():
    # Direct T48 copies. Different old inclusions can have identical r and k.
    for m, u, v in [
        (1, [[1]], [[0]]), (1, [[0]], [[1]]),
        (1, [["3/5"]], [["4/5"]]), (1, [["3/5", "-4/5"]], [["4/5", "3/5"]]),
        (2, [[1, 0], [0, "3/5"]], [[0, "4/5"], [0, 0]]),
        (2, [["3/5"], [0]], [[0], ["4/5"]]),
        (3, [["3/5", 0], [0, 0], [0, "4/5"]],
         [[0, "3/5"], ["4/5", 0], [0, 0]]),
    ]:
        w = M(u)+M(v)
        z, i = scale(0, I(m)), I(m)
        r = arg.block(z, scale(-1, i), i, z)
        k = arg.block(z, i, i, z)
        n = len(w[0])
        check("isometry", mm(tr(w), w) == I(n))
        q = sub(I(2*m), mm(w, tr(w)))
        cr, ck = (mm(tr(w), t, w) for t in (r, k))
        cross = mm(tr(mm(q, r, w)), q, k, w)
        rec = arg.emk(cr, ck, cross)
        s, g, rr, kk = (rec[key] for key in ("embedding", "metric", "R", "K"))
        check("isometry", mm(tr(s), g, s) == I(n))
        check("ordered_product", rec["Y_RK"] == mm(tr(w), r, k, w))
        layers = list(ae.adaptive_layers(w, [r, k], I(2*m)))
        increments = [x[2] for x in layers]
        check("growth", (increments+[0])[:2] == rec["RK_increments"])
        check("growth", increments[-1] == 0 and len(increments) <= 3)
        check("growth", rec["dimension"] == n+sum(increments))
        for length in range(1, 7):
            for word in product((0, 1), repeat=length):
                original, rebuilt = w, s
                for j in word:
                    original, rebuilt = mm((r, k)[j], original), mm((rr, kk)[j], rebuilt)
                check("emk_word_returns", mm(tr(w), original) == mm(tr(s), g, rebuilt))
        cases["emk_inclusions"] += 1
    for t in range(-8, 9):
        cross = scalar(F(t, 8))
        result = arg.emk(scalar(0), scalar(0), cross)
        check("cross_term", result["Y_RK"] == scale(-1, cross))
        check("cross_term", result["RK_increments"] == ([1, 0] if abs(t) == 8 else [2, 1]))
    reject(arg.emk, scalar(0), scalar(0), scalar(2))
    reject(arg.emk, scalar(1), scalar(0), scalar(0))
    reject(arg.emk, scale(0, I(2)), I(2), [[0, 1], [0, 0]])


def check_direct(x, n):
    """Read a source by direct multiplication before invoking the decoder."""
    size = len(x)
    check("source", nonnegative(x) and nonnegative(sub(I(size), x)))
    w = cols(I(size), range(n))
    x1, x2 = mm(x, w), mm(x, x, w)
    y, cube, fourth = mm(tr(w), x1), mm(tr(x1), x2), mm(tr(x2), x2)
    e = sub(x1, mm(w, y))
    gram = mm(tr(e), e)
    basis = join(w, cols(e, ae.pivots(e)))
    p = ae.projector(basis, I(size))
    fe = mm(sub(I(size), p), x2)
    nxt = mm(tr(fe), fe)
    info = arg.contraction(y, gram, cube, nxt)
    check("direct_fourth", info["fourth"] == fourth)
    check("direct_hidden", info["hidden_form"] == mm(tr(e), x, e))
    check("lower_fourth", nonnegative(sub(fourth, info["fourth_min_given_cubic"])))
    check("upper_fourth", nonnegative(sub(info["fourth_max_given_cubic"], fourth)))
    check("rank", info["added_dimension"] == len(ae.pivots(e)))
    check("capacity", info["max_next_dimension_given_cubic"] >= len(ae.pivots(fe)))
    for known in (None, nxt):
        query = arg.contraction(y, gram, next_gram=known)
        probes = query["required_cubic_entries"]
        values = {(i, j): cube[i][j] for i, j in probes}
        slack = query["next_gram_max"]
        if known is not None:
            slack = sub(slack, known)
        check("minimum_probes", arg.reconstruct(query["cubic_center"], slack, values) == cube)
        d = len(ae.pivots(slack))
        check("minimum_probes", len(probes) == d*(d+1)//2)
    cases["direct_contractions"] += 1


def check_matrix_sources():
    # Two blocks with exact endpoints, a rank drop, and noncommuting old data.
    check_direct(M([[0, 0, 0], [0, 1, 0], [0, 0, "1/2"]]), 2)
    check_direct(scale(half, M([[1, 1], [1, 1]])), 1)
    check_direct(scale(F(1, 8), M([[4, 0, 4, 0], [0, 4, 0, 1],
                                   [4, 0, 4, 0], [0, 1, 0, 3]])), 2)
    check_direct(scale(F(1, 8), M([[4, 0, 1, 0], [0, 4, 2, 0],
                                   [1, 2, 4, 1], [0, 0, 1, 4]])), 2)
    for u, v, t in product((-1, 0, 1), repeat=3):
        x = scale(F(1, 16), M([[7, 1, 1, u, 0, 0], [1, 9, v, 2, 0, 0],
                               [1, v, 6, 1, 1, t], [u, 2, 1, 8, t, -1],
                               [0, 0, 1, t, 9, 1], [0, 0, t, -1, 1, 7]]))
        check_direct(x, 2)
    for y, gamma in [(half, F(1, 16)), (F(1, 3), F(1, 9)), (F(2, 3), F(1, 36))]:
        e = {F(1, 16): F(1, 4), F(1, 9): F(1, 3), F(1, 36): F(1, 6)}[gamma]
        low, high = gamma/y, 1-gamma/(1-y)
        for j in range(9):
            z = low+(high-low)*j/8
            check_direct(M([[y, e], [e, z]]), 1)
    # Partial saturation can remove two of the three probes.
    g = scale(F(1, 16), I(2))
    y = scale(half, I(2))
    nxt = M([[F(3, 256), 0], [0, 0]])
    info = arg.contraction(y, g, next_gram=nxt)
    check("partial_saturation", info["required_cubic_entries"] == [(1, 1)])
    full = arg.contraction(y, g, next_gram=info["next_gram_max"])
    check("saturation", full["forced_cubic"] and full["cubic"] == info["cubic_center"])
    reject(arg.contraction, y, g, info["cubic_min"], nxt)
    reject(arg.contraction, y, g, None, scale(2, nxt))
    reject(arg.contraction, y, g, None, scale(-1, nxt))
    reject(arg.contraction, y, g, I(2))
    reject(arg.contraction, y, scale(5, g))
    reject(arg.contraction, y, scale(-1, g))
    reject(arg.contraction, scalar(0), scalar("1/4"))
    reject(arg.contraction, [[0.5]], scalar(0))
    reject(arg.reconstruct, y, g, {(0, 0): 0})
    reject(arg.horizon, y, g, 1)


def check_chain(y, gram, k, depth, simultaneous, row):
    """Construct a rational block Jacobi source in monic coordinates.

    The old metric is I. Each raising block is I. The metric at each
    successive layer makes its lowering block the adjoint of the raise.
    """
    n = len(y)
    i, zero = I(n), scale(0, I(n))
    lo = mm(inv(y), gram)
    width = sub(i, add(lo, mm(inv(sub(i, y)), gram)))
    b = mm(gram, width)
    z = add(lo, mm(width, k))
    c = mm(b, k, sub(i, k))
    check("normalized_symmetry", c == tr(c) and nonnegative(c))
    diag, metrics = [y, z], [i, gram]
    for j in range(2, depth+1):
        final = j == depth and not simultaneous
        if j == 2:
            metrics.append(c if final else scale(half, c))
            diag.append(sub(i, k) if final else add(scale(half, sub(i, k)), scale(F(1, 4), i)))
        else:
            metrics.append(scale(F(1, 8 if final else 16), metrics[-1]))
            diag.append(scale(half, i))
    x, metric = (), ()
    for j, diagonal in enumerate(diag):
        blocks, weights = [], []
        for h in range(len(diag)):
            weights.append(metrics[j] if j == h else zero)
            if h == j:
                blocks.append(diagonal)
            elif h == j-1:
                blocks.append(i)
            elif h == j+1:
                blocks.append(mm(inv(metrics[j]), metrics[h]))
            else:
                blocks.append(zero)
        x += join(*blocks)
        metric += join(*weights)
    mx = mm(metric, x)
    check("chain_contraction", ae.positive(metric) and nonnegative(mx)
          and nonnegative(sub(metric, mx)))
    seed = cols(I(len(x)), range(n))
    cubic = part(mm(x, x, x), 0, 0, n)
    given = cubic if row == "fixed_cube" else None
    check("initial_gram", sub(part(mm(x, x), 0, 0, n), mm(y, y)) == gram)
    if row == "fixed_y":
        check("first_row", gram == scale(half, mm(y, sub(i, y))))
    v = seed
    for j in range(1, depth+1):
        v = mm(x, v)
        # The first j blocks span the earlier words by the identity raises.
        residual = ((F(0),)*n,)*(j*n) + v[j*n:]
        direct = mm(tr(residual), metric, residual)
        check("direct_leading_gram", direct == metrics[j])
        if j == 1:
            continue
        policy = arg.horizon(y, gram, j, given)
        if row == "fixed_y":
            check("first_row", policy["single_depth_max"] ==
                  scale(F(1, 16**(j-1)), mm(y, sub(i, y))))
        if simultaneous or j < depth:
            check("half_all_depths", direct == policy["simultaneous"])
        else:
            check("separate_optima", direct == policy["single_depth_max"])
        if j == 2:
            direct4 = part(mm(x, x, x, x), 0, 0, n)
            check("chain_fourth", arg.contraction(y, gram, cubic, direct)["fourth"] == direct4)
    if not simultaneous:
        check("saturated_endpoint", not ae.positive(mx) and not ae.positive(sub(metric, mx)))
    cases[row+"_chains"] += 1


def check_horizons():
    y = M([["1/3", 0], [0, "1/2"]])
    gram = scale(F(1, 36), M([[2, 1], [1, 3]]))
    b = sub(gram, mm(gram, inv(mm(y, sub(I(2), y))), gram))
    h = scale(half, I(2))
    k = add(h, scale(F(1, 240), mm(inv(b), M([[1, 0], [0, -1]]))))
    check("noncommuting", mm(y, gram) != mm(gram, y) and mm(b, k) != mm(k, b))
    for horizon in (2, 3, 4, 6):
        for simultaneous in (False, True):
            check_chain(y, gram, k, horizon, simultaneous, "fixed_cube")
            check_chain(y, gram, h, horizon, simultaneous, "fixed_gram")
    for horizon in (2, 5, 10):
        for simultaneous in (False, True):
            check_chain(scalar("1/3"), scalar("1/9"), scalar("1/2"),
                        horizon, simultaneous, "fixed_y")
    # Same Y and Gamma. A finite optimum and a longer continuation at half.
    fixed = arg.horizon(scalar(half), scalar("1/16"), 3)
    check("worked_horizon", fixed["single_depth_max"] == scalar("3/4096")
          and fixed["simultaneous"] == scalar("3/8192"))
    return fixed


def check_examples():
    y, gram = scalar(half), scalar("1/16")
    raw = arg.contraction(y, gram, scalar("7/32"))
    check("scalar_interval", raw["fourth_min_given_cubic"] == scalar("41/256")
          and raw["fourth_max_given_cubic"] == scalar("11/64"))
    for z, cube in [("1/3", "5/24"), ("2/3", "11/48")]:
        check("scalar_ambiguity", arg.contraction(y, gram, scalar(cube))["hidden_operator"] == scalar(z))
    for t in (F(1), half, F(0)):
        info = arg.contraction(y, scale(t*t, gram))
        check("specialization", info["added_dimension"] == int(t != 0)
              and info["forced_cubic"] == (t == 0))
    record = decoder.decode(["1/2", "1/2"], ["1/64"], "vd", "3/2048", "0")
    check("balanced_record", record["status"] == "underdetermined"
          and record["alpha_open_interval"] == [F(1, 30), F(29, 30)])
    y = M([[half, "1/8"], ["1/8", half]])
    g = M([[0, 0], [0, record["beta_N"]]])
    plan = arg.horizon(y, g, 2)
    upper = plan["single_depth_max"][1][1]/record["beta_N"]
    uniform = plan["simultaneous"][1][1]/record["beta_N"]
    check("balanced_bound", upper == F(7, 30) and uniform == F(7, 60))
    # Monic 4 by 4 witnesses independently test all diagonals including edges.
    for j in range(11):
        a = F(1, 30)+F(14, 15)*j/10
        limit = (a-F(1, 30))*(F(29, 30)-a)/F(14, 15)
        cubic = add(mm(y, y, y), mm(y, g), mm(g, y), scale(a, g))
        info = arg.contraction(y, g, cubic)
        check("balanced_curve", info["next_gram_max_given_cubic"] == scale(limit, g))
        if j in (0, 10):
            continue
        for beta in (limit, limit+F(1, 1000)):
            x = M([[half, "1/64", 0, 0], [1, half, "1/64", 0],
                   [0, 1, a, beta], [0, 0, 1, 1-F(j, 10)]])
            weights = (1, F(1, 64), F(1, 4096), beta/4096)
            metric = M([[weights[p]*int(p == q) for q in range(4)] for p in range(4)])
            mx = mm(metric, x)
            check("balanced_admission", (nonnegative(mx) and nonnegative(sub(metric, mx)))
                  == (beta == limit))
    return dict(alpha_open=record["alpha_open_interval"], beta_3_max=upper,
                beta_3_simultaneous=uniform, beta_2=record["beta_N"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    check_emk()
    check_matrix_sources()
    forecast = check_horizons()
    balanced = check_examples()
    report = {
        "scope": "Synthetic finite rational examples. All-depth assertions use the written proofs.",
        "basis": "Recognition-Kernel-Framework@9a9d7b219d5a265163ada9848c37fbb87d868f59",
        "cases": dict(cases), "checks": sum(counts.values()), "groups": dict(counts),
        "balanced_pair": balanced, "depth_three_for_y_half_gram_1_over_16": forecast,
    }
    raw = (json.dumps(report, sort_keys=True, default=str, indent=2)+"\n").encode()
    if args.check and (HERE/"ARG_CERTIFICATE.json").read_bytes() != raw:
        raise SystemExit("ARG_CERTIFICATE.json differs from replay")
    sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
