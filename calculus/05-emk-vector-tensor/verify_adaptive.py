"""Finite exact AEG and RDT verifications, including adverse inputs."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb, prod
from pathlib import Path

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Use Python 3.12.")

HERE = Path(__file__).resolve().parent


def local(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


aeg = local("adaptive_emk", HERE.parent/"04-emk-connection"/"adaptive_emk.py")
decoder = local("tensor_decoder", HERE/"tensor_decoder.py")
M, I, tr, mm = aeg.matrix, aeg.eye, aeg.transpose, aeg.mul
add, sub, scale, join, cols = aeg.add, aeg.sub, aeg.scale, aeg.join, aeg.columns
counts, cases = Counter(), Counter()


def check(group, condition):
    if not condition:
        raise ArithmeticError(f"{group} failed after {counts[group]} checks")
    counts[group] += 1


def reject(fun, *args):
    try:
        fun(*args)
    except (ValueError, TypeError):
        counts["expected_rejections"] += 1
    else:
        raise ArithmeticError("invalid data accepted")


def rank(a):
    return len(aeg.pivots(a))


def comm(a, b):
    return sub(mm(a, b), mm(b, a))


def diag(entries):
    return M([[v if i == j else 0 for j in range(len(entries))]
              for i, v in enumerate(entries)])


def kron(a, b):
    return M([[x*y for x in u for y in v] for u in a for v in b])


def words(seed, ops, length):
    # One column block per word, ordered by outermost (last applied) letter.
    out = [seed]
    for _ in range(length):
        out = [mm(op, item) for op in ops for item in out]
    return join(*out)


def recover(seed, ops, r, p, nxt):
    """Reconstruct from even and odd word forms and the compressed actions."""
    cases["block_inverses"] += 1
    w = words(seed, ops, r+1)
    y = tuple(mm(p, t, p) for t in ops)
    b = words(seed, y, r+1)
    check("side_words", mm(p, w) == b)
    g = sub(mm(tr(w), w), mm(tr(b), b))
    data = aeg.quotient(g)
    indices, metric, j = data
    check("first_invisible_rank", len(indices) == rank(sub(nxt, p)))
    if not indices:
        check("stopped", w == b)
        return
    # Independent comparison with the actual image, used only for checking.
    layer = cols(sub(w, b), indices)
    check("quotient_isometry", mm(tr(layer), layer) == metric and mm(layer, j) == sub(w, b))
    # Relations on a spanning, generally redundant, list of old word vectors.
    old = join(*(words(seed, y, k) for k in range(r+1)))
    basis = aeg.pivots(old)
    bank = cols(old, basis)
    left = mm(aeg.inverse(mm(tr(bank), bank)), tr(bank))
    check("old_bank", mm(bank, left) == p)
    maps = []
    width = len(j[0])//len(ops)
    for i, t in enumerate(ops):
        images = tuple((F(0),)*(len(old[0])-width)+row[i*width:(i+1)*width] for row in j)
        c = mm(cols(images, basis), left)
        check("old_relations", mm(c, old) == images)
        check("recovered_outgoing", mm(layer, c) == mm(sub(nxt, p), t, p))
        maps.append(c)
    for i, t in enumerate(ops):
        star = ops.index(tr(t))
        form = mm(tr(w), t, w)
        old_term = mm(tr(b), y[i], b)
        incoming = mm(tr(b), tr(maps[star]), metric, j)
        outgoing = mm(tr(j), metric, maps[i], b)
        z = aeg.descend(sub(form, add(old_term, incoming, outgoing)), data)
        check("odd_inverse", mm(layer, z) == mm(sub(nxt, p), t, layer))
        if len(indices) < len(j[0]):
            bad_index = next(k for k in range(len(j[0])) if k not in indices)
            bad = diag([int(k == bad_index) for k in range(len(j[0]))])
            reject(aeg.descend, bad, data)


def adaptive():
    for n in range(3, 7):
        shift = M([[int(i == j+1) for j in range(n)] for i in range(n)])
        rev = tr(shift)
        diagonal = diag([F(j+1, n+1) for j in range(n)])
        gen = add(shift, scale(2, rev), diagonal)
        star = tr(gen)
        for ops in ((shift, rev), (gen, star), (add(shift, rev), diagonal)):
            for roots in ((0,), (0, n-1)):
                cases["adaptive_hierarchies"] += 1
                seed = cols(I(n), roots)
                layers = list(aeg.adaptive_layers(seed, ops, I(n)))
                check("terminal", layers[-1][0] == I(n) and layers[-1][2] == 0)
                for r, (p, gram, gain) in enumerate(layers):
                    nxt = layers[min(r+1, len(layers)-1)][0]
                    check("least_rank", rank(gram) == gain == rank(nxt)-rank(p))
                    check("orthogonal_cut", tr(p) == p == mm(p, p) == mm(nxt, p))
                    for t in ops:
                        check("least_repair", mm(nxt, t, p) == mm(t, p))
                    x, y = ops
                    check("curvature", mm(p, comm(x, y), p) ==
                          mm(p, comm(mm(nxt, x, nxt), mm(nxt, y, nxt)), p))
                    if r <= 2:
                        recover(seed, ops, r, p, nxt)
                        cy = [mm(p, v, p) for v in ops]
                        for k in range(2*r+2):
                            check("word_prefix", mm(tr(seed), words(seed, ops, k))
                                  == mm(tr(seed), words(seed, cy, k)))
    # Equivariance in a nonorthogonal frame, with the metric transported.
    g = M([[1, 2, 0], [0, 1, -1], [1, 0, 1]])
    gi = aeg.inverse(g)
    s = M([[0, 0, 0], [1, 0, 0], [0, 1, 0]])
    v = cols(I(3), [0])
    original = list(aeg.adaptive_layers(v, [s], I(3)))
    moved = list(aeg.adaptive_layers(mm(g, v), [mm(g, s, gi)], mm(tr(gi), gi)))
    for (p, gram, r), (u, other, k) in zip(original, moved, strict=True):
        check("covariance", u == mm(g, p, gi) and r == k and gram == other)
    # A nonzero two-channel joint Gram can have zero antisymmetric part.
    x = M([[0, 1, 0], [1, 0, 0], [0, 0, 0]])
    y = M([[0, 0, 1], [0, 0, 0], [1, 0, 0]])
    p, gram, rank2 = next(aeg.adaptive_layers(v, [x, y], I(3)))
    check("flat_control", gram == I(2) and rank2 == 2 and rank(mm(p, comm(x, y), p)) == 0)
    cycle = M([[0, 0, 1], [1, 0, 0], [0, 1, 0]])
    cut = diag([1, 1, 0])
    check("forward_control", mm(tr(v), cycle, cycle, cycle, v) !=
          mm(tr(v), cycle, cut, cycle, cut, cycle, v))
    rot, swap = M([[0, -1], [1, 0]]), M([[0, 1], [1, 0]])
    p, gram, gain = next(aeg.adaptive_layers(cols(I(2), [0]), [rot, swap], I(2)))
    f = sub(comm(mm(p, rot, p), mm(p, swap, p)), scale(2, mm(p, rot, swap, p)))
    check("EMK", gain == 1 and f == scale(2, p))
    for a, b in product(range(1, 4), repeat=2):
        for t in range(6):
            c = F(1-t*t, 1+t*t)
            s = F(2*t, 1+t*t)
            loss = a*a*s*s+b*b*c*c
            check("rank_one_budget", loss >= min(a*a, b*b) and (a != b or loss == a*a))
    reject(aeg.quotient, [[1, 2], [2, 1]])
    reject(aeg.quotient, [[1, 2], [1, 1]])
    reject(aeg.descend, [[1]], aeg.quotient([[0]]))
    reject(lambda: list(aeg.adaptive_layers(v, [x], diag([1, 0, 1]))))

def typed():
    one, p, q = I(2), diag([1, 0]), diag([0, 1])
    r, k = M([[0, -1], [1, 0]]), M([[0, 1], [1, 0]])
    def lift(t):
        return sub(kron(t, one), kron(one, tr(t)))
    contraction = M([[1, 0, 0, 1]])
    for x, y in product((r, k, add(r, k), mm(r, k), p), repeat=2):
        tx, ty = lift(x), lift(y)
        check("Lie_lift", comm(tx, ty) == lift(comm(x, y)))
        check("contraction", rank(mm(contraction, tx)) == 0)
        c = kron(p, q)
        def defect(a, b, cut):
            return mm(cut, tr(a), sub(I(len(cut)), cut), b, cut)
        check("rectangular_gram", defect(tx, ty, c)
              == add(kron(defect(x, y, p), q), kron(p, defect(tr(x), tr(y), q))))
    for t in range(-3, 4):
        u = M([[1, t], [1, t+1]])
        g = tr(aeg.inverse(u))
        transport = kron(u, g)
        check("dual_eval", mm(contraction, transport) == contraction)
        pc, qc = kron(p, p), kron(q, q)
        check("slot_derivative", sub(mm(qc, transport), mm(transport, pc)) ==
              add(kron(sub(mm(q, u), mm(u, p)), mm(g, p)),
                  kron(mm(q, u), sub(mm(q, g), mm(g, p)))))
        h = cols(I(4), [t % 4])
        f = cols(I(4), [(t+2) % 4])
        check("field_split", sub(mm(qc, f), mm(transport, pc, h))
              == add(mm(qc, sub(f, mm(transport, h))),
                     mm(sub(mm(qc, transport), mm(transport, pc)), h)))
    check("parity", mm(r, k) != mm(k, r)
          and kron(mm(r, k), mm(r, k)) == kron(mm(k, r), mm(k, r)))
    # Contraction removes both matching grades before the cutoff on the rest.
    for a, b, c, radius in product(range(3), range(3), range(3), range(5)):
        v, dual = cols(I(3), [a]), cols(I(3), [b])
        actual = mm(tr(dual), v)[0][0]*(int(c <= radius)-int(a+b+c <= radius))
        check("contraction_defect", actual == int(a == b and c <= radius < 2*a+c))


def measurements(diag_values, off, slots, depth):
    """Independent action in the original orthonormal product bases.

    Compress after each complete power in B_2 and B_3. No leading-coefficient,
    monic basis, or inverse formula is used in computing the observations.
    """
    def act(vector, power=1, cut=False):
        for _ in range(power):
            target = defaultdict(F)
            for nu, value in vector.items():
                for slot, k in enumerate(nu):
                    u = value if slots[slot] == "v" else -value
                    target[nu] += u*diag_values[k]
                    if k:
                        target[nu[:slot]+(k-1,)+nu[slot+1:]] += u*off[k-1]
                    if k+1 < len(diag_values):
                        target[nu[:slot]+(k+1,)+nu[slot+1:]] += u*off[k]
            vector = {s: c for s, c in target.items() if c}
        return {s: c for s, c in vector.items() if not cut or sum(s) < depth}

    def pair(f, g):
        return sum((value*g.get(nu, 0) for nu, value in f.items()), F(0))

    seed = (0,)*len(slots)
    compressed = [{seed: F(1)}]
    raw = compressed[0]
    for k in range(1, depth+1):
        raw = act(raw)
        compressed.append(act(compressed[-1], cut=True))
        if k < depth:
            check("tensor_prefix_vectors", compressed[k] == raw)
    check("tensor_prefix_last", pair(raw, compressed[depth-1]) ==
          pair(compressed[-1], compressed[depth-1]))
    u, v = compressed[depth-2:depth]
    readings = []
    for power in (2, 3):
        lhs = act(act(v, power, True), cut=True)
        rhs = act(act(v, cut=True), power, True)
        readings.append(pair(u, lhs)-pair(u, rhs))
    check("first_tensor_defect", readings[0] == pair(raw, raw)-pair(compressed[-1], compressed[-1]))
    return readings


def tensor():
    samples = {}
    for n in range(2, 6):
        for family in range(2):
            diag_values = [F(5+(j*3+family) % 6, 16) for j in range(n+2)]
            off = [F(1+(j+family) % 3, 32) for j in range(n+1)]
            beta = [x*x for x in off[:n-1]]
            for length in range(1, 5):
                tuples = list(product(range(n), repeat=length))
                check("total_degree_rank", sum(sum(v) < n for v in tuples) == comb(n-1+length, length))
                for signs in product("vd", repeat=length):
                    slots = "".join(signs)
                    k2, k3 = measurements(diag_values, off, slots, n)
                    result = decoder.decode(diag_values[:n], beta, slots, k2, k3)
                    cases[result["status"]] += 1
                    check("new_mass", result["h_N"] == prod(off[:n])**2)
                    check("new_coupling", result["beta_N"] == off[n-1]**2)
                    low, high = result["alpha_open_interval"]
                    check("admission", low < diag_values[n] < high)
                    if slots.count("v") == slots.count("d"):
                        check("balanced", result["status"] == "underdetermined"
                              and result["alpha_N"] is None and k3 == 0)
                        changed = diag_values[:]
                        changed[n] += F(1, 64)
                        check("same_readings", measurements(changed, off, slots, n) == [k2, k3])
                        reject(decoder.decode, diag_values[:n], beta, slots, k2, k3+1)
                    else:
                        check("orientation", result["status"] == "unique"
                              and result["alpha_N"] == diag_values[n])
                        for endpoint in (low, high):
                            bad = result["cubic_offset"]+endpoint*result["cubic_slope"]
                            reject(decoder.decode, diag_values[:n], beta, slots, k2, bad)
                    if length > 1:
                        check("mixed_control", k2 > length*result["h_N"])
    for n in (2, 3, 4):
        alphas = [F(1, 2)]*n
        off = [F(1, 8)]*(n-1)
        for word in ("v", "d", "vv", "vd", "dd", "vvd"):
            readings = measurements(alphas, off, word, n)
            out = decoder.decode(alphas, [v*v for v in off], word, *readings)
            check("terminal_tensor", out["status"] == "terminal" and out["alpha_N"] is None)
            check("terminal_mixed", (readings[0] > 0) == (len(word) > 1))
            cases["terminal"] += 1
    for word, terminal in (("vv", False), ("vd", False), ("vv", True)):
        size = 2 if terminal else 3
        a, b = measurements([F(1, 2)]*size, [F(1, 8)]*(size-1), word, 2)
        result = decoder.decode(["1/2", "1/2"], ["1/64"], word, a, b)
        samples[result["status"]] = {"k2": a, "k3": b, **result}
    check("table", samples["unique"]["k2"] == F(3, 2048)
          and samples["unique"]["k3"] == F(9, 2048)
          and samples["underdetermined"]["alpha_open_interval"] == [F(1, 30), F(29, 30)]
          and samples["terminal"]["k3"] == F(3, 1024))
    for a, b, word, k2, k3 in [
        (["1/2"], [], "v", 0, 0),
        (["1/2", "1/2"], ["1/4"], "v", 0, 0),
        (["1/2", "1/2"], ["1/64"], "vv", 0, 0),
        (["1/2", "1/2"], ["1/64"], "vd", 1, 0),
        (["1/2", "1/2"], ["1/64"], "v", 0, 1),
        (["1/2", "1/2"], ["1/64"], "x", 0, 0),
        (["1/2", "1/2"], ["1/64"], "v", 0.5, 0),
    ]:
        reject(decoder.decode, a, b, word, k2, k3)
    return samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    adaptive()
    typed()
    examples = tensor()
    report = {
        "scope": "finite exact rational controls only, no experimental or xi readings",
        "source": "Recognition-Kernel-Framework@5c68d0486a47deceb52abfe1d1ad64af63433788",
        "cases": dict(cases), "checks": sum(counts.values()),
        "groups": dict(counts), "examples": examples,
    }
    raw = (json.dumps(report, indent=2, sort_keys=True, default=str)+"\n").encode()
    if args.check and (HERE/"ADAPTIVE_CERTIFICATE.json").read_bytes() != raw:
        raise SystemExit("ADAPTIVE_CERTIFICATE.json differs from exact replay")
    sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
