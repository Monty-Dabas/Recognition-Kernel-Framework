"""RDT-4–6. Rational inverse for the total-degree cut on identical Jacobi slots."""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from fractions import Fraction as F
from math import factorial, prod

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Use Python 3.12.")


def rational(value):
    if type(value) not in (F, str, int):
        raise TypeError("use exact rational numbers or strings")
    return F(value)


def last_pivots(diag, weights):
    """Last LDL pivots of the bank and its complement."""
    if len(diag) < 2 or len(diag) != len(weights) + 1:
        raise ValueError("supply N >= 2 diagonals and N-1 squared couplings")
    lo, hi = diag[0], 1 - diag[0]
    if min(lo, hi) <= 0:
        raise ValueError("first diagonal outside strict range")
    for a, b in zip(diag[1:], weights, strict=True):
        if b <= 0:
            raise ValueError("old squared couplings must be positive")
        lo, hi = a - b/lo, 1 - a - b/hi
        if min(lo, hi) <= 0:
            raise ValueError("old bank fails strict positivity or contraction")
    return lo, hi


def advance(old, diag, weights, signs, *, exterior=False):
    """Finite signed action in monic coordinates, or just the exiting part."""
    n = len(diag)
    out = defaultdict(F)
    for state, value in old.items():
        degree = sum(state)
        for j, (i, sign) in enumerate(zip(state, signs, strict=True)):
            if exterior == (degree + 1 == n):
                out[state[:j]+(i+1,)+state[j+1:]] += sign*value
            if not exterior:
                out[state] += sign*value*diag[i]
                if i:
                    out[state[:j]+(i-1,)+state[j+1:]] += sign*value*weights[i-1]
    return {k: v for k, v in out.items() if v}


def decode(alpha, beta, slots, quadratic, cubic):
    """Return an exact one-slot extension, an open family, or a terminal record."""
    diag = tuple(map(rational, alpha))
    weights = tuple(map(rational, beta))
    lo, hi = last_pivots(diag, weights)
    if not isinstance(slots, str) or not slots or set(slots) - set("vd"):
        raise ValueError("use a nonempty word of v (vector) and d (dual)")
    k2, k3 = rational(quadratic), rational(cubic)
    signs = tuple(1 if c == "v" else -1 for c in slots)
    q, n = len(slots), len(diag)
    norms = [F(1)]
    for b in weights:
        norms.append(norms[-1]*b)
    old = {(0,)*q: F(1)}
    for _ in range(n-1):
        old = advance(old, diag, weights, signs)
    w = advance(old, diag, weights, signs, exterior=True)
    z = advance(advance(old, diag, weights, signs), diag, weights, signs, exterior=True)
    mixed = F(0)
    for state, c in w.items():
        # Compare the recurrence with a separate signed multinomial formula.
        signed = prod(s**i for i, s in zip(state, signs, strict=True))
        if c*prod(factorial(i) for i in state) != signed*factorial(n):
            raise ArithmeticError("inconsistent raising coefficient")
        if max(state) < n:
            mixed += c*c*prod(norms[i] for i in state)
    h = (k2-mixed)/q
    if h < 0:
        raise ValueError("quadratic reading falls below its forced mixed contribution")
    b = h/norms[-1]
    norms.append(h)
    fixed = F(0)
    for state, c in w.items():
        d = sum((s*diag[i] for s, i in zip(signs, state, strict=True) if i < n), F(0))
        fixed += c*(z.get(state, 0)+c*d)*prod(norms[i] for i in state)
    slope = sum(signs)*h
    result = dict(depth=n, slots=slots, h_N=h, mixed=mixed,
                  cubic_offset=fixed, cubic_slope=slope, beta_N=b)
    if not slope and k3 != fixed:
        raise ValueError("cubic reading conflicts with the zero-slope identity")
    if not h:
        return dict(result, status="terminal", alpha_N=None)
    lower, upper = b/lo, 1-b/hi
    if lower >= upper:
        raise ValueError("no strict extension exists for this coupling")
    result["alpha_open_interval"] = [lower, upper]
    if not slope:
        return dict(result, status="underdetermined", alpha_N=None)
    a = (k3-fixed)/slope
    if not lower < a < upper:
        raise ValueError(f"outside strict interval {lower} < alpha_N < {upper}")
    return dict(result, status="unique", alpha_N=a, sensitivity=1/abs(slope))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("alpha", help="comma-separated old diagonal")
    parser.add_argument("beta", help="comma-separated old squared off-diagonals")
    parser.add_argument("slots", help="ordered word, e.g. vv, vd or vvd")
    parser.add_argument("quadratic", help="marked quadratic commutator entry")
    parser.add_argument("cubic", help="marked cubic commutator entry")
    args = parser.parse_args()
    try:
        result = decode(args.alpha.split(","), args.beta.split(","), args.slots,
                        args.quadratic, args.cubic)
    except (ValueError, TypeError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, default=str, sort_keys=True))


if __name__ == "__main__":
    main()
