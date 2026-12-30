"""DEG-3/4. Extend a marked positive Jacobi bank using two monic readings."""
from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction as F
from math import prod

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Use Python 3.12 for this certificate.")


def rational(x):
    if type(x) not in (int, F, str):
        raise TypeError("use integers or exact rational strings")
    return F(x)


def pivots(alpha, beta):
    """Last LDL pivots of Y and I-Y. Subdiagonals in beta are squared."""
    if len(alpha) < 2 or len(beta) + 1 != len(alpha):
        raise ValueError("need N >= 2 diagonal and N-1 squared coupling entries")
    lo, hi = alpha[0], 1 - alpha[0]
    if min(lo, hi) <= 0:
        raise ValueError("old bank is not strict at index 0")
    for i, (d, w) in enumerate(zip(alpha[1:], beta, strict=True), 1):
        if w <= 0:
            raise ValueError(f"nonpositive squared coupling at index {i}")
        lo, hi = d - w / lo, 1 - d - w / hi
        if min(lo, hi) <= 0:
            raise ValueError(f"old bank is not strict at index {i}")
    return lo, hi


def moment_pair(alpha, beta):
    """Seed moments of orders 2N and 2N+1 by monic tridiagonal action."""
    n = len(alpha)
    v = [F(1)] + [F(0)] * (n - 1)
    for _ in range(2*n + 1):
        previous = v[0]
        v = [alpha[i]*v[i] + (v[i-1] if i else 0)
             + (beta[i]*v[i+1] if i+1 < n else 0) for i in range(n)]
    return previous, v[0]


def extend(alpha, beta, a, b):
    """Return exact values, rejecting terminal, reversed and infeasible steps."""
    alpha, beta = tuple(map(rational, alpha)), tuple(map(rational, beta))
    a, b = rational(a), rational(b)
    lo, hi = pivots(alpha, beta)
    h = prod(beta, start=F(1))
    s = sum(alpha[-2:])
    if a == b == 0:
        raise ValueError("terminal record has no recoverable next diagonal")
    if a <= 0:
        raise ValueError("quadratic monic entry must be positive for a strict step")
    lower, upper = s*a + a*a/(h*lo), (s+1)*a - a*a/(h*hi)
    if not lower < b < upper:
        raise ValueError(f"outside strict region, need {lower} < b < {upper}")
    weight, diagonal = a/h, b/a - s
    even, odd = moment_pair(alpha, beta)
    return {
        "N": len(alpha),
        "beta_N": weight,
        "alpha_N": diagonal,
        "moment_2N": even + a,
        "moment_2N_plus_1": odd + a*(2*sum(alpha) + diagonal),
        "first_chebyshev_gap": (1 << (4*len(alpha)-1))*a,
        "admissible_b_open": [lower, upper],
        "sensitivity_to_b_at_fixed_a": 1/a,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("alpha", help="comma-separated diagonal entries")
    parser.add_argument("beta", help="comma-separated squared off-diagonals")
    parser.add_argument("a", help="quadratic curvature entry in the monic basis")
    parser.add_argument("b", help="cubic curvature entry in the monic basis")
    args = parser.parse_args()
    try:
        result = extend(args.alpha.split(","), args.beta.split(","), args.a, args.b)
    except (ValueError, ZeroDivisionError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, default=str, sort_keys=True))


if __name__ == "__main__":
    main()
