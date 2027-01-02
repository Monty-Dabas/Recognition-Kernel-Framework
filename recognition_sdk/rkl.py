"""Experimental RKL-0: typed linear readouts using the canonical SDK."""
from dataclasses import dataclass
from fractions import Fraction
import shlex
from . import Axis, Schema, View, identity_view, make_view, compile_readout, compile_word_readout

@dataclass(frozen=True)
class Program:
    readout: object
    units: tuple
    transformed: object = None
    invariant: tuple = ()
    def verify(self, record, values):
        if self.transformed is None:
            raise ValueError('no declared invariant')
        original = self.run(record, values).value.fractions()
        changed = self.transformed.read(record, values, units=self.units).value.fractions()
        residue = tuple(changed[i] - original[i] for i in self.invariant)
        return {'record': record, 'residue': residue, 'pass': all(r == 0 for r in residue)}

    def run(self, record, values):
        return self.readout.read(record, values, units=self.units)

def compile_rkl(source):
    """Grammar: axis NAME UNIT; target NAME UNIT COEFFICIENT...
    One declaration per line. No Python evaluation or implicit unit conversion.
    """
    if not isinstance(source, str) or len(source) > 16384:
        raise ValueError("invalid source size")
    axes, targets, rows = [], [], []
    signs, invariant = None, []
    for line in source.splitlines():
        tokens = shlex.split(line, comments=True)
        if not tokens:
            continue
        kind, *args = tokens
        if kind == "axis" and len(args) == 2 and not targets and signs is None:
            axes.append(Axis(*args))
            if len(axes) > 32:
                raise ValueError("axis limit")
        elif kind == "target" and axes and signs is None and len(args) == len(axes) + 2:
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
        elif kind == "flip" and targets and signs is None and args:
            names = [a.name for a in axes]
            if len(set(args)) != len(args) or any(a not in names for a in args):
                raise ValueError("invalid flip axes")
            signs = tuple(-1 if a in args else 1 for a in names)
        elif kind == "invariant" and signs is not None and len(args) == 1:
            names = [a.name for a in targets]
            if args[0] not in names or names.index(args[0]) in invariant:
                raise ValueError("invalid invariant")
            invariant.append(names.index(args[0]))
        else:
            raise ValueError("invalid declaration")
    if not axes or not targets:
        raise ValueError("missing axes or targets")
    schema = Schema("rkl-source", tuple(axes))
    target = make_view(schema, "rkl-target", tuple(targets), tuple(rows))
    src = identity_view(schema)
    transformed = None
    if signs is not None:
        if not invariant:
            raise ValueError("missing invariant")
        action = View(schema, schema, tuple(tuple(s * int(i == j) for j in range(len(axes)) ) for i, s in enumerate(signs)))
        transformed = compile_word_readout(src, target, {"flip": action}, ("flip",))
    return Program(compile_readout(src, target), tuple(a.unit for a in axes), transformed, tuple(invariant))
