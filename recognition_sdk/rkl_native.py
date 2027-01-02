"""Experimental C99 export of canonical RKL integer readouts.

No compiler invocation, arbitrary source interpolation, or floating conversion.
Input ABI: signed int32 coordinates; output ABI: signed int64 coordinates.
Caller retains record identity and declared units. Unsupported cases refuse.
"""
from dataclasses import dataclass
from math import lcm
from .rkl import compile_rkl

@dataclass(frozen=True)
class NativeExport:
    c_source: str
    input_units: tuple
    output_units: tuple
    input_width: int
    output_width: int
    denominators: tuple
    unique_rows: int
    nonzero_terms: int

def export_c99(source, *, residue=False, rational=False):
    program = compile_rkl(source)
    readout = program.residue_readout if residue else program.readout
    if readout is None:
        raise ValueError("no declared residue")
    view = readout.target
    rows = view.matrix
    denominators = tuple(lcm(*(c.denominator for c in row)) for row in rows) if rational else (1,) * len(rows)
    if any(d > 1000000 for d in denominators):
        raise ValueError('native denominator limit')
    rows = tuple(tuple(c*d for c in row) for row,d in zip(rows,denominators))
    n, m = len(program.units), len(rows)
    if not 1 <= n <= 32 or not 1 <= m <= 32:
        raise ValueError("native width limit")
    if any(c.denominator != 1 or abs(c) > 1000000 for row in rows for c in row):
        raise ValueError("native integer coefficient domain exceeded")
    # 32 * 10^6 * 2^31 < 2^63, including all partial sums.
    lines = ["#include <stdint.h>", "#include <stddef.h>",
             "int rkl_eval(const int32_t *x, size_t nx, int64_t *y, size_t ny) {",
             f"  if (!x || !y || nx != {n} || ny != {m}) return 1;",
             f"  int64_t tmp[{m}];"]
    seen = {}
    for i,row in enumerate(rows):
        if row in seen:
            lines.append(f'  tmp[{i}] = tmp[{seen[row]}];')
            continue
        seen[row] = i
        terms = [f"((int64_t)x[{j}] * ({int(c)}LL))" for j,c in enumerate(row) if c]
        lines.append(f"  tmp[{i}] = " + (" + ".join(terms) or "0") + ";")
    lines += [f"  for (size_t i=0; i<{m}; ++i) y[i]=tmp[i];",
              "  return 0;", "}"]
    return NativeExport("\n".join(lines)+"\n", program.units,
                        tuple(a.unit for a in view.target.axes), n, m, denominators, len(seen),
                        sum(sum(bool(c) for c in row) for row in seen))
