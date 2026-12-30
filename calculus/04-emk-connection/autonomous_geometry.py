"""ARG. Exact recognition tests in an orthonormal old frame, with rational data."""
from __future__ import annotations

import importlib.util
import json
import sys
from fractions import Fraction as F
from pathlib import Path

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Use Python 3.12.")

_spec = importlib.util.spec_from_file_location("adaptive_emk", Path(__file__).with_name("adaptive_emk.py"))
ae = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ae)
matrix, eye, transpose, mul = ae.matrix, ae.eye, ae.transpose, ae.mul
add, sub, scale, join, quotient = ae.add, ae.sub, ae.scale, ae.join, ae.quotient
HALF = F(1, 2)


def block(a, b, c, d):
    return join(a, b) + join(c, d)


def square(rows, n, *, symmetric=True):
    if not isinstance(rows, (list, tuple)) or any(not isinstance(row, (list, tuple)) for row in rows):
        raise ValueError("use a matrix of rational entries")
    m = matrix(rows)
    if len(m) != n or len(m[0]) != n or (symmetric and m != transpose(m)):
        raise ValueError("incompatible dimensions or symmetry")
    return m


def psd(m):
    """Reject an indefinite or nonsymmetric form. Return independent indices."""
    return quotient(m)[0]


def dagger(m):
    """Moore-Penrose inverse of a positive semidefinite rational matrix."""
    indices = psd(m)
    if not indices:
        return scale(0, m)
    v = ae.columns(m, indices)
    return mul(v, ae.inverse(mul(transpose(v), m, v)), transpose(v))


def emk(r, k, cross):
    """Recover the T48 representation from Y_R, Y_K and E_R* E_K."""
    n = len(r)
    r, k = square(r, n, symmetric=False), square(k, n)
    if transpose(r) != scale(-1, r):
        raise ValueError("skew R required")
    cross = square(cross, n, symmetric=False)
    c = sub(mul(r, k), cross)
    square(c, n)
    h = scale(HALF, block(sub(eye(n), c), sub(k, r), add(k, r), add(eye(n), c)))
    indices, g, j = quotient(h)
    m = len(indices)
    u, v = tuple(row[:n] for row in j), tuple(row[n:] for row in j)
    zero, i = scale(0, g), eye(m)
    layer_one = block(sub(eye(n), mul(transpose(r), r)), cross,
                      transpose(cross), sub(eye(n), mul(k, k)))
    increment = len(psd(layer_one))
    return dict(Y_RK=c, dimension=2*m, RK_increments=[increment, 2*m-n-increment],
                metric=block(g, zero, zero, g), embedding=u+v,
                R=block(zero, scale(-1, i), i, zero), K=block(zero, i, i, zero))


def contraction(y, gram, cubic=None, next_gram=None):
    """Use Y, Gamma, optional raw PX^3P and/or pulled-back (FE)*FE.

    All returned matrices are forms in the old coordinates. A next Gram is
    a separate reading. It is not the raw fourth moment.
    """
    n = len(y)
    y, gram = square(y, n), square(gram, n)
    comp = sub(eye(n), y)
    psd(y)
    psd(comp)
    d = mul(y, comp)
    piv = psd(gram)
    psd(sub(d, gram))
    low = mul(gram, dagger(y), gram)
    high = sub(gram, mul(gram, dagger(comp), gram))
    b = sub(high, low)
    mid = add(low, scale(HALF, b))
    base = add(mul(y, y, y), mul(y, gram), mul(gram, y))
    limit = scale(F(1, 4), b)
    slack = limit
    if next_gram is not None:
        next_gram = square(next_gram, n)
        psd(next_gram)
        slack = sub(limit, next_gram)
    indices = psd(slack)
    probes = [(i, j) for pos, i in enumerate(indices) for j in indices[pos:]]
    out = dict(added_dimension=len(piv), width=b, cubic_center=add(base, mid),
               cubic_min=add(base, low), cubic_max=add(base, high),
               next_gram_max=limit, free_rank=len(indices),
               required_cubic_entries=probes, forced_cubic=not indices)
    if cubic is None and indices:
        return out
    moment = square(cubic, n) if cubic is not None else add(base, mid)
    m = sub(moment, base)
    a = sub(m, low)
    psd(a)
    psd(sub(high, m))
    cap = sub(a, mul(a, dagger(b), a))
    cap_rank = len(psd(cap))
    if next_gram is not None:
        psd(sub(cap, next_gram))
    y2 = add(mul(y, y), gram)
    floor = add(mul(y2, y2), mul(y, gram, y), mul(y, m), mul(m, y),
                mul(m, dagger(gram), m))
    out.update(cubic=moment, hidden_form=m, hidden_operator=ae.descend(m, quotient(gram)),
               next_gram_max_given_cubic=cap, max_next_dimension_given_cubic=cap_rank,
               fourth_min_given_cubic=floor, fourth_max_given_cubic=add(floor, cap))
    if next_gram is not None:
        out["fourth"] = add(floor, next_gram)
    return out


def horizon(y, gram, depth, cubic=None):
    """Sharp single-depth and simultaneous guarantees for the leading defect."""
    if type(depth) is not int or depth < 2:
        raise ValueError("use integer depth >= 2")
    record = contraction(y, gram, cubic)
    cap = (record["next_gram_max"] if cubic is None
           else record["next_gram_max_given_cubic"])
    best = scale(F(1, 16**(depth-2)), cap)
    return dict(depth=depth, single_depth_max=best, simultaneous=scale(HALF, best),
                further_growth_possible=bool(psd(cap)),
                simultaneous_cubic=(record["cubic_center"] if cubic is None
                                    else record["cubic"]))


def reconstruct(center, slack, readings):
    """Extend an upper triangle on pivot indices. Check feasibility separately."""
    n = len(center)
    center, slack = square(center, n), square(slack, n)
    indices, _, j = quotient(slack)
    required = {(i, k) for pos, i in enumerate(indices) for k in indices[pos:]}
    if set(readings) != required:
        raise ValueError("incomplete or unexpected reading positions")
    if not indices:
        return center
    h = matrix([[ae.exact(readings[min(i, k), max(i, k)]) - center[i][k]
                 for k in indices] for i in indices])
    return add(center, mul(transpose(j), h, j))


def main():
    try:
        data = json.load(sys.stdin)
        mode = data.pop("mode")
        if mode == "emk":
            result = emk(**data)
        elif mode == "contraction":
            result = contraction(**data)
        elif mode == "horizon":
            result = horizon(**data)
        else:
            raise ValueError("mode must be emk, contraction or horizon")
    except (ValueError, KeyError, TypeError, AttributeError, ZeroDivisionError) as exc:
        raise SystemExit(f"Invalid recognition data. {exc}") from exc
    print(json.dumps(result, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
