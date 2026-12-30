"""Exact finite first-return budgets and atomic compatibility for CRF-1 through CRF-6."""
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
I, tr, mm = ae.eye, ae.transpose, ae.mul
add, sub, scale, cols = ae.add, ae.sub, ae.scale, ae.columns


def positive_basis(m):
    """For symmetric m, independent columns index a basis modulo its kernel."""
    if m != tr(m):
        raise ValueError("expected symmetry")
    pivots = ae.pivots(m)
    principal = cols(tr(cols(m, pivots)), pivots)
    if pivots and not ae.positive(principal):
        raise ValueError("indefinite form")
    return pivots, principal


def blocks(count, entry):
    return tuple(row for j in range(count)
                 for row in ae.join(*(entry(j, k) for k in range(count))))


def first_visits(r):
    """Return F_1,...,F_m. Keep the order R_(n-k) F_k."""
    f = []
    for n in range(1, len(r)):
        value = r[n]
        for k, previous in enumerate(f, 1):
            value = sub(value, mm(r[n-k], previous))
        f.append(value)
    return f


def leading_grams(r):
    """Schur residuals of T_n against the actual earlier word span."""
    p = len(r[0])
    result = []
    half = F(1, 2)

    def gram(j, k):
        return scale(half, add(r[j+k], r[abs(j-k)]))

    for n in range(1, (len(r)-1)//2+1):
        pivots, principal = positive_basis(blocks(n, gram))
        row = ae.join(*(gram(n, k) for k in range(n)))
        cross = cols(row, pivots)
        residual = sub(gram(n, n), mm(cross, ae.inverse(principal), tr(cross)))
        positive_basis(residual)
        if len(residual) != p:
            raise ArithmeticError("wrong mark dimension")
        result.append(scale(F(1, 2**(4*n-2)), residual))
    return result


def analyze(returns):
    """Admit a finite prefix, then recover its delayed returns and leading Grams."""
    if not isinstance(returns, (list, tuple)) or len(returns) < 2:
        raise ValueError("supply at least R_0 and R_1")
    if any(not isinstance(m, (list, tuple)) or
           any(not isinstance(row, (list, tuple)) for row in m) for m in returns):
        raise ValueError("each return must be a matrix")
    r = tuple(map(ae.matrix, returns))
    p, order = len(r[0]), len(r)-1
    if r[0] != I(p) or any(len(m) != p or m != tr(m) for m in r):
        raise ValueError("R_0 must be identity and all returns symmetric of the same size")
    history = blocks(len(r), lambda j, k: r[abs(j-k)])
    pivots, _ = positive_basis(history)
    f = first_visits(r)
    zero = scale(0, I(p))
    budget = sub(I(p), mm(r[1], r[1]))
    remaining = budget
    first = None
    for j, value in enumerate(f[1:], 2):
        if value != zero and first is None:
            first = j
        remaining = sub(remaining, mm(tr(value), value))
    positive_basis(remaining)
    h = leading_grams(r)
    half_matches = [value == scale(F(1, 8*16**j), budget) for j, value in enumerate(h)]
    out = dict(order=order, history_rank=len(pivots), first_visits=f,
               first_delayed_nonzero=first, outgoing_budget=budget,
               returned_delayed=sub(budget, remaining), remaining=remaining,
               leading_grams=h, half_by_depth=half_matches,
               geometric_prefix=first is None)
    if first is None:
        out["minimum_single_leg_dimension"] = p+(order//2)*len(ae.pivots(budget))
    if order >= 2:
        out["gamma"] = scale(F(1, 8), add(budget, f[1]))
        out["sigma"] = scale(F(1, 8), sub(budget, f[1]))
    return out


def atom(a, c, mass, order):
    """Compatibility with at least this much mass on a cosine, plus a deadline."""
    a, c, mass = map(ae.exact, (a, c, mass))
    if not (-1 < a < 1 and -1 <= c <= 1 and 0 < mass <= 1):
        raise ValueError("require |a| < 1, |c| <= 1 and 0 < mass <= 1")
    if type(order) is not int or order < 1:
        raise ValueError("use a positive integer order")
    t = [F(1), c]
    for _ in range(2, order+1):
        t.append(2*c*t[-1]-t[-2])
    diff = [a**j-mass*v for j, v in enumerate(t)]
    remainder = tuple(tuple(diff[abs(j-k)] for k in range(order+1)) for j in range(order+1))
    try:
        positive_basis(remainder)
    except ValueError:
        compatible = False
    else:
        compatible = True
    w = mass if abs(c) == 1 else mass/2
    upper = (1-w)*(1-a*a)/(w*(1-2*a*c+a*a))
    return dict(order=order, compatible=compatible, single_point_weight=w,
                failure_no_later_than=1+upper.numerator//upper.denominator)


def main():
    try:
        data = json.load(sys.stdin)
        mode = data.pop("mode")
        if mode == "returns":
            result = analyze(**data)
        elif mode == "atom":
            result = atom(**data)
        else:
            raise ValueError("mode must be returns or atom")
    except (ValueError, KeyError, TypeError, AttributeError, ZeroDivisionError) as exc:
        raise SystemExit(f"Invalid return data. {exc}") from exc
    print(json.dumps(result, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
