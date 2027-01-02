"""Experimental RKL-0: typed linear readouts using the canonical SDK."""
from dataclasses import dataclass
from fractions import Fraction
import shlex
import re
from . import Axis, Schema, View, identity_view, make_view, compile_readout, compile_word_readout

@dataclass(frozen=True)
class Program:
    readout: object
    units: tuple
    transformed: object = None
    invariant: tuple = ()
    residue_readout: object = None
    structural_invariant: tuple = ()
    def verify(self, record, values):
        if self.transformed is None:
            raise ValueError('no declared invariant')
        residue = self.residue_readout.read(record, values, units=self.units).value.fractions()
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
            if any(len(c) > 64 or not re.fullmatch(r'[+-]?(?:[0-9]+(?:/[0-9]+|\\.[0-9]*)?|\\.[0-9]+)', c) for c in coefficients):
                raise ValueError("coefficient limit")
            try:
                row = tuple(Fraction(c) for c in coefficients)
            except (ValueError, ZeroDivisionError) as exc:
                raise ValueError("invalid rational coefficient") from exc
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
    residue_readout = None
    structural = ()
    if signs is not None:
        if not invariant:
            raise ValueError("missing invariant")
        action = View(schema, schema, tuple(tuple(s * int(i == j) for j in range(len(axes)) ) for i, s in enumerate(signs)))
        transformed = compile_word_readout(src, target, {"flip": action}, ("flip",))
        defects = tuple(tuple(c * (s - 1) for c, s in zip(rows[i], signs)) for i in invariant)
        structural = tuple(not any(row) for row in defects)
        defect_view = make_view(schema, "rkl-residue", tuple(targets[i] for i in invariant), defects)
        residue_readout = compile_readout(src, defect_view)
    return Program(compile_readout(src, target), tuple(a.unit for a in axes), transformed, tuple(invariant), residue_readout, structural)


class RecognitionMemory:
    """Bounded process-local reuse of compiled programs, never observation results.

    Exact source identity is required. No cross-process trust or learning claim.
    """
    def __init__(self, capacity=32):
        from collections import OrderedDict
        if type(capacity) is not int or not 1 <= capacity <= 128:
            raise ValueError("invalid memory capacity")
        self._capacity = capacity
        self._programs = OrderedDict()
        self.hits = 0
        self.misses = 0

    def prepare(self, source):
        if not isinstance(source, str) or len(source) > 16384:
            raise ValueError("invalid source size")
        if source in self._programs:
            self.hits += 1
            self._programs.move_to_end(source)
            return self._programs[source]
        program = compile_rkl(source)
        self.misses += 1
        self._programs[source] = program
        if len(self._programs) > self._capacity:
            self._programs.popitem(last=False)
        return program

    def clear(self):
        self._programs.clear()
        self.hits = self.misses = 0
