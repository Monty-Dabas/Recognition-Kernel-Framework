"""AEG-1,4,5. Exact finite real cuts, with the supplied positive pairing."""
from __future__ import annotations

import sys
from fractions import Fraction as F

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Use Python 3.12.")


def exact(x):
    if type(x) not in (int, str, F):
        raise TypeError("use rational entries")
    return F(x)


def matrix(rows):
    m = tuple(tuple(exact(x) for x in row) for row in rows)
    if not m or not m[0] or any(len(row) != len(m[0]) for row in m):
        raise ValueError("expected a nonempty rectangular matrix")
    return m


def eye(n):
    return tuple(tuple(F(i == j) for j in range(n)) for i in range(n))


def transpose(a):
    return tuple(zip(*a, strict=True))


def mul(a, *rest):
    for b in rest:
        cols = transpose(b)
        a = tuple(tuple(sum((x*y for x, y in zip(row, col, strict=True)), F(0))
                        for col in cols) for row in a)
    return a


def add(*terms):
    return tuple(tuple(map(sum, zip(*rows, strict=True))) for rows in zip(*terms, strict=True))


def scale(k, a):
    return tuple(tuple(k*v for v in row) for row in a)


def sub(a, b):
    return add(a, scale(-1, b))


def join(*arrays):
    return tuple(tuple(x for row in rows for x in row) for rows in zip(*arrays, strict=True))


def pivots(a):
    """Return original column indices of a maximal independent sublist."""
    rows = [list(row) for row in a]
    selected = []
    for j in range(len(a[0])):
        p = len(selected)
        k = next((i for i in range(p, len(rows)) if rows[i][j]), None)
        if k is None:
            continue
        rows[k], rows[p] = rows[p], rows[k]
        for i in range(p+1, len(rows)):
            if rows[i][j]:
                t = rows[i][j]/rows[p][j]
                rows[i] = [u-t*v for u, v in zip(rows[i], rows[p], strict=True)]
        selected.append(j)
    return tuple(selected)


def columns(a, indices):
    return tuple(tuple(row[j] for j in indices) for row in a)


def inverse(a):
    n = len(a)
    if len(a[0]) != n:
        raise ValueError("square matrix required")
    rows = [list(row) for row in join(a, eye(n))]
    for j in range(n):
        k = next((i for i in range(j, n) if rows[i][j]), None)
        if k is None:
            raise ValueError("singular matrix")
        rows[j], rows[k] = rows[k], rows[j]
        pivot = rows[j][j]
        rows[j] = [x/pivot for x in rows[j]]
        for i in range(n):
            if i != j:
                c = rows[i][j]
                rows[i] = [x-c*y for x, y in zip(rows[i], rows[j], strict=True)]
    return tuple(tuple(row[n:]) for row in rows)


def positive(a):
    """Exact LDL via successive Schur complements."""
    if a != transpose(a):
        return False
    while a:
        d = a[0][0]
        if d <= 0:
            return False
        a = tuple(tuple(x-row[0]*y/d for x, y in zip(row[1:], a[0][1:], strict=True))
                  for row in a[1:])
    return True


def projector(b, metric):
    dual = mul(transpose(b), metric)
    return mul(b, inverse(mul(dual, b)), dual)


def adaptive_layers(seed, responses, metric):
    """Yield successive (retained projector, joint Gram, next rank) until closure.

    Seed columns generate the initial bank. The list is used exactly as supplied.
    Add metric adjoints to a forward list when two-sided word matching is wanted.
    The algorithm uses an unnormalized basis, so Gram rank is intrinsic while
    raw Gram eigenvalues require the induced domain metric.
    """
    b, g = matrix(seed), matrix(metric)
    ts = tuple(map(matrix, responses))
    n = len(g)
    if not ts or len(b) != n or not positive(g):
        raise ValueError("expected a positive metric, compatible seed and nonempty list")
    if any(len(t) != n or len(t[0]) != n for t in ts):
        raise ValueError("incompatible response")
    if len(pivots(b)) != len(b[0]):
        raise ValueError("use independent seed columns")
    while True:
        p = projector(b, g)
        e = mul(sub(eye(n), p), join(*(mul(t, b) for t in ts)))
        gram = mul(transpose(e), g, e)
        indices = pivots(gram)
        yield p, gram, len(indices)
        if not indices:
            return
        b = join(b, columns(e, indices))


def quotient(gram):
    """Represent the positive quotient by (basis indices, metric, column map)."""
    g = matrix(gram)
    if g != transpose(g):
        raise ValueError("asymmetric defect")
    indices = pivots(g)
    if not indices:
        return (), (), ()
    principal = columns(transpose(columns(g, indices)), indices)
    if not positive(principal):
        raise ValueError("indefinite defect")
    j = mul(inverse(principal), transpose(columns(g, indices)))
    if mul(transpose(j), principal, j) != g:
        raise ValueError("inconsistent null space")
    return indices, principal, j


def descend(form, quotient_data):
    """Recover the hidden operator from its corrected form in AEG-5."""
    indices, metric, j = quotient_data
    h = matrix(form)
    if not indices:
        if any(any(row) for row in h):
            raise ValueError("nonzero form on a zero quotient")
        return ()
    if len(h) != len(j[0]) or len(h[0]) != len(j[0]):
        raise ValueError("wrong word-block dimensions")
    restricted = transpose(columns(transpose(columns(h, indices)), indices))
    if mul(transpose(j), restricted, j) != h:
        raise ValueError("form does not descend through both kernels")
    return mul(inverse(metric), restricted)


if __name__ == "__main__":
    # Two symmetric exchange responses, initially one visible axis.
    a = ((0, 1, 0), (1, 0, 0), (0, 0, 0))
    b = ((0, 0, 1), (0, 0, 0), (1, 0, 0))
    for p, gram, rank in adaptive_layers(((1,), (0,), (0,)), [a, b], eye(3)):
        print("retained", len(pivots(p)), "additional", rank)
