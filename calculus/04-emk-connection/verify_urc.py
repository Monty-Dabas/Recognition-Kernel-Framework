"""Finite exact URC/DEG controls. No imports from the frozen source packets."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Python 3.12 required")

from recognition_curvature import extend

HERE = Path(__file__).resolve().parent
counts = Counter()


def check(group, truth):
    if not truth:
        raise ArithmeticError(f"{group} failed after {counts[group]} checks")
    counts[group] += 1


def reject(*args):
    try:
        extend(*args)
    except (ValueError, TypeError):
        counts["decoder_rejections"] += 1
    else:
        raise ArithmeticError("accepted invalid or terminal bank")


def mat(n, f):
    return tuple(tuple(F(f(i, j)) for j in range(n)) for i in range(n))


def diag(values):
    return mat(len(values), lambda i, j: values[i] if i == j else 0)


def eye(n):
    return diag([1]*n)


def tr(a):
    return tuple(zip(*a, strict=True))


def scale(s, a):
    return mat(len(a), lambda i, j: s*a[i][j])


def add(*args):
    return mat(len(args[0]), lambda i, j: sum(a[i][j] for a in args))


def sub(a, b):
    return add(a, scale(-1, b))


def mul(*args):
    a, *rest = args
    for b in rest:
        cols = tr(b)
        a = tuple(tuple(sum(x*y for x, y in zip(row, col, strict=True))
                        for col in cols) for row in a)
    return a


def bracket(a, b):
    return sub(mul(a, b), mul(b, a))


def corner(a, n):
    return tuple(row[:n] for row in a[:n])


def block(a, b, c, d):
    return tuple(x+y for x, y in zip(a+c, b+d, strict=True))


def rank(rows):
    rows = [list(map(F, row)) for row in rows]
    r = 0
    for j in range(len(rows[0])):
        pivot = next((i for i in range(r, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[pivot], rows[r] = rows[r], rows[pivot]
        for i in range(r+1, len(rows)):
            k = rows[i][j]/rows[r][j]
            rows[i] = [x-k*y for x, y in zip(rows[i], rows[r], strict=True)]
        r += 1
    return r


def diff(f, g, u):
    return sub(mul(g, u), mul(u, f))


def edges():
    r = mat(2, lambda i, j: i-j)
    k = mat(2, lambda i, j: i != j)
    p, one, zero = diag([1, 0]), eye(2), diag([0, 0])
    q = sub(one, p)
    for i, j, t in product(range(-1, 2), repeat=3):
        u, ui = add(one, ((0, i), (0, 0))), add(one, ((0, -i), (0, 0)))
        v = add(k, scale(j, p))
        f, g, h = add(p, scale(t, k)), add(q, scale(i, r)), add(k, scale(t, p))
        b, c = diff(f, g, u), diff(g, h, v)
        check("transport", add(mul(c, u), mul(v, b)) == diff(f, h, mul(v, u)))
        check("transport", mul(add(b, mul(u, f)), ui) == g)
        check("transport", add(mul(ui, b), mul(diff(g, f, ui), u)) == zero)
        check("transport", add(mul(ui, b), mul(add(diff(g, f, ui), one), u)) != zero)
        check("product", diff(mul(f, g), mul(g, h), u)
              == add(mul(b, g), mul(g, diff(g, h, u))))
        y, x = mul(g, g), mul(f, f)
        l = add(mul(g, b), mul(b, f))
        check("chain", diff(x, y, u) == l)
        check("chain", diff(mul(x, x, x), mul(y, y, y), u)
              == add(mul(y, y, l), mul(y, l, x), mul(l, x, x)))
        d = bracket(f, p)
        check("projection", bracket(d, p) == add(mul(p, f, q), mul(q, f, p)))
        check("projection", bracket(bracket(d, p), p) == d)
        check("projection", diff(p, p, f) == scale(-1, d))
        check("singular_arrow", diff(f, g, zero) == zero and p != zero)
    check("chain_control", bracket(mul(r, r), p) != scale(2, mul(r, bracket(r, p))))
    check("lost_corner", mul(p, r, r, p) != mul(p, r, p, r, p))
    check("nonselfadjoint", mul(q, p, k, p) == zero and bracket(mul(p, k), p) != zero)
    check("frame", sub(bracket(r, k), scale(2, mul(r, k))) == zero)
    fp = sub(bracket(mul(p, r, p), mul(p, k, p)), scale(2, mul(p, r, k, p)))
    check("frame", fp == scale(2, p))
    check("frame", add(fp, mul(p, r, q, k, p), scale(-1, mul(p, k, q, r, p))) == zero)
    for a in (r, k, add(r, k), add(k, p), p):
        for b in (k, r, sub(r, p), one):
            lhs = sub(mul(p, bracket(a, b), p), bracket(mul(p, a, p), mul(p, b, p)))
            check("frame", lhs == sub(mul(p, a, q, b, p), mul(p, b, q, a, p)))
    for t in (F(0), F(1), F(-3, 4)):
        check("morphic", (t+1)**2-t**2 == (t+1)+t)
    check("flat_clock", (2-2)*7 != 1-0)
    for a, b, c, d in product(range(-1, 2), repeat=4):
        check("four_traces", (d-c)-(b-a) == (d-b)-(c-a))
    check("mixed_jump", (1-(-1))-((-1)-1) == 4)
    # In (normal, tangential) coordinates only the second entry survives.
    for n, t in product(range(-2, 3), repeat=2):
        wedge = lambda x, y: x[0]*y[1]-x[1]*y[0]
        check("seam_trace", wedge((1, 0), (n, t)) == wedge((-1, 0), (-n, -t)) == t)


def graph():
    z, one = diag([0]*3), eye(3)
    r = block(z, scale(-1, one), one, z)
    def mark(p):
        return block(sub(one, p), p, p, sub(p, one))
    total = diag([0]*6)
    for i in range(3):
        p, s = diag([int(j < i) for j in range(3)]), diag([int(j <= i) for j in range(3)])
        d = sub(s, p)
        dd = block(d, z, z, d)
        a, w = mul(r, dd), mul(mark(s), mark(p))
        check("graph", mul(a, a) == scale(-1, dd))
        check("graph", mul(a, add(w, eye(6))) == sub(w, eye(6)))
        check("graph", mul(total, a) == diag([0]*6))
        check("graph", rank(add(mul(sub(scale(2, s), one), sub(scale(2, p), one)), one)) == 2)
        total = add(total, a)
        check("graph", mul(sub(eye(6), total), mark(s)) == mul(add(eye(6), total), mark(z)))


def phase():
    rows = []
    for a, k in product(range(-3, 4), range(-3, 4)):
        u, v = F(a, 5), F(k, 5)
        x = u*u+v*v
        y = ((3*u+1)**2+9*v*v)/((3+u)**2+v*v)
        d = 256*x*y-(1-9*x-9*y+x*y)**2
        m = ((u, -v), (v, u))
        p = diag([1, 0])
        gram = sub(mul(p, tr(m), m, p), mul(p, tr(m), p, m, p))
        check("joint_phase", d == 36*(1-y)**2*gram[0][0] >= 0)
        check("joint_phase", (d == 0) == (v == 0))
        rows.append((x, y, d))
    def moment(i, j):
        return sum(x**i*y**j for x, y, _ in rows)/len(rows)
    theta = sum(d for _, _, d in rows)/len(rows)
    check("joint_phase", theta == -moment(2, 2)+18*(moment(2, 1)+moment(1, 2))
          -81*(moment(2, 0)+moment(0, 2))+92*moment(1, 1)
          +18*(moment(1, 0)+moment(0, 1))-moment(0, 0))
    check("unaligned_control", 256*0*0-(1-9*0-9*0+0*0)**2 < 0)


def jacobi(diagonal, off):
    def element(i, j):
        if i == j:
            return diagonal[i]
        return off[min(i, j)] if abs(i-j) == 1 else 0
    return mat(len(diagonal), element)


def evaluate(x, n):
    y = corner(x, n)
    z2, z3 = corner(mul(x, x), n), corner(mul(x, x, x), n)
    k2, k3 = bracket(y, z2), bracket(y, z3)
    # Use independent monic norms from the input, never the decoder output.
    w = [x[i-1][i] for i in range(1, n)]
    factor = prod(w[:-1], start=F(1))*prod(w, start=F(1))
    return factor*k2[-2][-1], factor*k3[-2][-1], k2, k3


def cheb(x, n):
    t = sub(scale(2, x), eye(len(x)))
    f, g = eye(len(x)), t
    for _ in range(1, n):
        f, g = g, sub(scale(2, mul(t, g)), f)
    return g[0][0]


def source(alpha, off):
    x = jacobi(alpha, off)
    dim = len(x)
    powers = [eye(dim)]
    for _ in range(2*dim):
        powers.append(mul(powers[-1], x))
    checked = 0
    for n in range(2, dim):
        y = corner(x, n)
        weights = [v*v for v in off[:n-1]]
        a, b, k2, k3 = evaluate(x, n)
        decoded = extend(alpha[:n], weights, a, b)
        check("inverse", decoded["alpha_N"] == alpha[n])
        check("inverse", decoded["beta_N"] == off[n-1]**2)
        check("inverse", decoded["moment_2N"] == powers[2*n][0][0])
        check("inverse", decoded["moment_2N_plus_1"] == powers[2*n+1][0][0])
        check("return", decoded["first_chebyshev_gap"] == cheb(x, 2*n)-cheb(y, 2*n))
        check("monic", a == prod(off[:n])**2)
        check("monic", b == a*sum(alpha[n-2:n+1]))
        check("plane", rank(k2) == 2 and tr(k2) == scale(-1, k2))
        projection = diag([1]*(n-1)+[0]*(dim-n+1))
        check("plane", k2 == scale(-off[n-1]**2, corner(bracket(x, projection), n)))
        check("plane", mul(k2, k2) == scale(-off[n-1]**4 * off[n-2]**2, diag([0]*(n-2)+[1, 1])))
        check("plane", k3 == add(mul(y, k2), mul(k2, y), scale(alpha[n], k2)))
        check("old_corner", bracket(y, mul(y, y)) != k2)
        _, _, next2, next3 = evaluate(x, n+1)
        check("old_corner", corner(next2, n) == corner(next3, n) == diag([0]*n))
        old_power = eye(n)
        for j in range(2*n):
            check("prefix", powers[j][0][0] == old_power[0][0])
            old_power = mul(old_power, y)
        check("prefix", powers[2*n][0][0]-old_power[0][0] == a)
        # One joint Gram for both responses, with independently computed blocks.
        families = (x, powers[2])
        def gram(t, z):
            return sub(corner(mul(tr(t), z), n), mul(tr(corner(t, n)), corner(z, n)))
        full = block(*(gram(t, z) for t in families for z in families))
        out = tuple(x[i][:n]+powers[2][i][:n] for i in range(n, dim))
        check("gram", mul(tr(out), out) == full)
        check("gram", rank(full) == rank(out) == min(dim-n, 2))
        tail = sub(full, mul(tr(out[:1]), out[:1]))
        check("gram", tail[-1][-1] == (off[n-1]*off[n])**2 if n+1 < dim
              else tail == diag([0]*(2*n)))
        for edge in decoded["admissible_b_open"]:
            reject(alpha[:n], weights, a, edge)
        reject(alpha[:n], weights, -a, -b)
        checked += 1
    return checked


def controls():
    edges()
    graph()
    phase()
    # All families are strictly inside (0,1) by diagonal dominance.
    total = 0
    for t in range(8):
        alpha = [F(4 + ((i*i + i*t + 3*t) % 5), 12) for i in range(9)]
        off = [F(1+(i+2*t) % 4, 32) for i in range(8)]
        total += source(alpha, off)
    h, w = F(1, 2), F(1, 8)
    for choices in product((F(1, 3), h, F(2, 3)), repeat=3):
        total += source(list(choices), [w, w])
    y = jacobi([h, h], [w])
    x = jacobi([h, h, h], [w, w])
    z = jacobi([h, h, F(2, 3)], [w, w])
    t = jacobi([h, h, h], [w, w/2])
    a, b, *_ = evaluate(x, 2)
    aa, bb, *_ = evaluate(z, 2)
    check("same_bank", corner(x, 2) == corner(z, 2) == corner(t, 2) == y)
    check("same_bank", aa == a and bb != b and evaluate(t, 2)[0] != a)
    check("same_bank", evaluate(y, 2)[:2] == (0, 0))
    check("depth_one", bracket(corner(x, 1), corner(mul(x, x), 1)) == ((0,),)
          and mul(x, x)[0][0] != x[0][0]**2)
    reject([h], [], a, b)
    reject([h, h], [0], a, b)
    reject([h, h], [F(1, 4)], a, b)
    reject([h, h], [w*w], 0, 0)
    reject([h, h], [w*w], 0, b)
    reject([h, h], [w*w], 1, 1)
    reject([h, h], [w*w], 0.5, b)
    return {
        "scope": "finite rational synthetic controls, no actual xi moments",
        "source_banks": 35,
        "strict_extensions": total,
        "by_group": dict(counts),
        "checks": sum(counts.values()),
        "worked_example": {"a": a, "b": b, **extend([h, h], [w*w], a, b)},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = (json.dumps(controls(), sort_keys=True, indent=2, default=str)+"\n").encode()
    if args.check and data != (HERE/"URC_CERTIFICATE.json").read_bytes():
        raise SystemExit("URC_CERTIFICATE.json mismatch")
    sys.stdout.buffer.write(data)
