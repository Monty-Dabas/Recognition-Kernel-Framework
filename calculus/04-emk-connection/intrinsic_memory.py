"""Finite CRF memory, minimum linear probes, interactions and reversal diagnostics."""
from __future__ import annotations

import importlib.util
import json
import sys
from fractions import Fraction as F
from pathlib import Path

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Use Python 3.12.")

_spec = importlib.util.spec_from_file_location("return_memory", Path(__file__).with_name("return_memory.py"))
crf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(crf)
ae = crf.ae
I, tr, mm, add, sub = ae.eye, ae.transpose, ae.mul, ae.add, ae.sub


def difference(visits, values):
    """D_F on one prefix, with values represented as column matrices."""
    if len(values) > len(visits)+1:
        raise ValueError("missing first visits")
    out = []
    for n, value in enumerate(values):
        for k in range(1, n+1):
            value = sub(value, mm(visits[k-1], values[n-k]))
        out.append(value)
    return out


def integral(returns, values):
    """I_R as a left-acting convolution."""
    if len(values) > len(returns):
        raise ValueError("missing returns")
    return [add(*(mm(returns[n-j], values[j]) for j in range(n+1)))
            for n in range(len(values))]


def rectangle(height, width, entry):
    return tuple(row for a in range(height)
                 for row in ae.join(*(entry(a, b) for b in range(width))))


def probe_decoder(d):
    """Factor d through actual independent output rows, retaining original order."""
    indices = ae.pivots(tr(d))
    if not indices:
        return (), tuple(() for _ in d)
    probes = tuple(d[i] for i in indices)
    pivots = ae.pivots(probes)
    decoder = mm(ae.columns(d, pivots), ae.inverse(ae.columns(probes, pivots)))
    if mm(decoder, probes) != d:
        raise ArithmeticError("incomplete probe decoder")
    return indices, decoder


def column(m, j):
    return [row[j] for row in m]


def analyze(returns, past, future):
    """Analyze the marked span of signed linear combinations of forward words."""
    if any(type(n) is not int or n < 1 for n in (past, future)):
        raise ValueError("past and future must be positive integers")
    if not isinstance(returns, (list, tuple)) or len(returns) != past+future+1:
        raise ValueError("supply R_0 through R_(past+future) inclusive")
    admitted = crf.analyze(returns)
    r, visits = tuple(map(ae.matrix, returns)), admitted["first_visits"]
    n, a = len(r[0]), r[1]
    d = rectangle(future, past, lambda i, j: sub(r[i+j+2], mm(r[i+1], r[j+1])))
    hankel = rectangle(future, past, lambda i, j: visits[i+j+1])
    indices, decoder = probe_decoder(d)
    rank = len(ae.pivots(hankel))
    if len(indices) != rank:
        raise ArithmeticError("first-return and coherent memory ranks differ")
    gram = crf.blocks(past, lambda i, j: sub(r[abs(i-j)], mm(r[i+1], r[j+1])))
    hidden = len(crf.positive_basis(gram)[0])
    if rank > hidden:
        raise ArithmeticError("memory exceeds reachable complement")
    witness = None
    if rank:
        col = ae.pivots(d)[0]
        step, axis = divmod(col, n)
        present = column(r[step+1], axis)
        delta = column(d, col)
        k = next(i//n+1 for i, val in enumerate(delta) if val)
        before = column(r[step+1+k], axis)
        reinserted = column(mm(r[k], r[step+1]), axis)
        witness = dict(preparation_power=step+1, axis=axis, common_present=present,
                       future_order=k, coherent=before, reinserted=reinserted,
                       difference=delta[(k-1)*n:k*n])
    erased, comparisons = I(n), []
    first_cross = {}
    coordinate_sectors = all(a[i][j] == 0 for i in range(n) for j in range(n) if i != j)
    weighted = F(0)
    for k, visit in enumerate(visits, 1):
        erased = mm(a, erased)
        defect = sub(I(n), mm(tr(r[k]), r[k]))
        comparisons.append(dict(order=k, coherent=r[k], erased=erased,
                                reverse_loss_rank=len(crf.positive_basis(defect)[0]),
                                invisible_input_dimension=n-len(ae.pivots(r[k]))))
        weighted += (k-1)*sum(x*x for row in visit for x in row)
        if coordinate_sectors and k > 1:
            for i in range(n):
                for j in range(i):
                    if visit[i][j]:
                        first_cross.setdefault((j, i), dict(axes=[j, i], order=k, value=visit[i][j]))
    return dict(past=past, future=future, minimum_extra_scalars=rank, hankel_rank=rank,
                reachable_hidden_dimension=hidden, visible_dimension=n,
                probe_rows=[dict(future_order=j//n+1, axis=j % n) for j in indices],
                decoder=decoder, same_present_witness=witness, first_visits=visits,
                coordinate_axes_reduce_first_return=coordinate_sectors,
                first_hidden_links=list(first_cross.values()) if coordinate_sectors else None,
                finite_weighted_sum=weighted, comparisons=comparisons)


def main():
    try:
        result = analyze(**json.load(sys.stdin))
    except (ValueError, KeyError, TypeError, AttributeError, ZeroDivisionError) as exc:
        raise SystemExit(f"Invalid memory data. {exc}") from exc
    print(json.dumps(result, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
