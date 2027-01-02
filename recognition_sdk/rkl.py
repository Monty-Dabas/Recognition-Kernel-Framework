"""Experimental RKL-0: typed linear readouts using the canonical SDK."""
from dataclasses import dataclass
from fractions import Fraction
import shlex
from . import Axis, Schema, identity_view, make_view, compile_readout

@dataclass(frozen=True)
class Program:
    readout: object
    units: tuple
    def run(self, record, values):
        return self.readout.read(record, values, units=self.units)

def compile_rkl(source):
    """Grammar: axis NAME UNIT; target NAME UNIT COEFFICIENT...
    One declaration per line. No Python evaluation or implicit unit conversion.
    """
    if not isinstance(source, str) or len(source) > 16384:
        raise ValueError("invalid source size")
    axes, targets, rows = [], [], []
    for line in source.splitlines():
        tokens = shlex.split(line, comments=True)
        if not tokens:
            continue
        kind, *args = tokens
        if kind == "axis" and len(args) == 2 and not targets:
            axes.append(Axis(*args))
            if len(axes) > 32:
                raise ValueError("axis limit")
        elif kind == "target" and axes and len(args) == len(axes) + 2:
            name, unit, *coefficients = args
            if any(len(c) > 64 for c in coefficients):
                raise ValueError("coefficient limit")
            row = tuple(Fraction(c) for c in coefficients)
            if any(c and a.unit != unit for a, c in zip(axes, row)):
                raise ValueError("unit mismatch")
            targets.append(Axis(name, unit))
            rows.append(row)
            if len(targets) > 32:
                raise ValueError("target limit")
        else:
            raise ValueError("invalid declaration")
    if not axes or not targets:
        raise ValueError("missing axes or targets")
    schema = Schema("rkl-source", tuple(axes))
    target = make_view(schema, "rkl-target", tuple(targets), tuple(rows))
    return Program(compile_readout(identity_view(schema), target),
                   tuple(a.unit for a in axes))
