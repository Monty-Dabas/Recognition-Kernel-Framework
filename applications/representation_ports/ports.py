"""Thin in-process binding of declared application observations to RIP.

No network, private backends, storage, inferred units, operational authority,
or independent solver. Inputs and derived outputs may themselves be sensitive:
the caller is responsible for keeping them inside its authorized boundary.
"""
from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from applications.recognition_unified.fast import Vector
from applications.recognition_unified.representation import (
    Axis, Encoded, Schema, View, compile_prepared, join, transfer,
)


@dataclass(frozen=True)
class Outcome:
    """EXACT is algebraic readout only; HOLD/REFUSED carry no numeric output."""
    status: str
    reason: str
    values: tuple[Fraction, ...] = ()


@dataclass(frozen=True)
class Reading:
    channel: str
    record: str
    units: tuple[str, ...]
    values: tuple


@dataclass(frozen=True)
class ObservationPort:
    """Fixed task and observation catalogue on one declared rational source.

    Channel names are local labels, not credentials. Caller supplies genuine
    same-record coordinates and appropriate calibration; this module can
    establish consistency in the admitted linear image, not physical truth.
    """
    name: str
    target: View
    channels: tuple[tuple[str, View], ...]

    def __post_init__(self):
        if (type(self.name) is not str or not self.name
                or type(self.target) is not View
                or type(self.channels) is not tuple or not self.channels):
            raise ValueError("declared port required")
        names = []
        axes = []
        matrix = []
        for entry in self.channels:
            if type(entry) is not tuple or len(entry) != 2:
                raise ValueError("immutable channel pair required")
            name, view = entry
            if (type(name) is not str or not name or name in names
                    or type(view) is not View or view.source != self.target.source):
                raise ValueError("unique same-source channel required")
            names.append(name)
            axes.extend(Axis(f"{name}:{axis.name}", axis.unit) for axis in view.target.axes)
            matrix.extend(view.matrix)
        # A catalogue that can never meet its target is not an adapter.
        union = View(self.target.source, Schema(self.name + "/catalogue", tuple(axes)),
                     tuple(matrix))
        transfer(union, self.target)

    @property
    def output_axes(self):
        return self.target.target.axes

    def read(self, record: str, readings: tuple[Reading, ...]) -> Outcome:
        """Evaluate only supplied channel readings; no implicit observation.

        Missing/insufficient information -> HOLD. Malformed, mixed-record or
        mutually inconsistent evidence -> REFUSED, even if task-blind.
        This is a trusted local API, not an authentication or internet boundary.
        """
        if (type(record) is not str or not record or type(readings) is not tuple):
            return Outcome("REFUSED", "INVALID_REQUEST")
        if not readings:
            return Outcome("HOLD", "NO_OBSERVATION")
        allowed = dict(self.channels)
        supplied = {}
        for item in readings:
            if (type(item) is not Reading or type(item.channel) is not str
                    or type(item.record) is not str or item.record != record
                    or item.channel not in allowed or item.channel in supplied):
                return Outcome("REFUSED", "CHANNEL_OR_RECORD_MISMATCH")
            view = allowed[item.channel]
            if (type(item.units) is not tuple or
                    item.units != tuple(axis.unit for axis in view.target.axes)):
                return Outcome("REFUSED", "UNIT_MISMATCH")
            if type(item.values) is not tuple or len(item.values) != len(item.units):
                return Outcome("REFUSED", "INVALID_VALUES")
            try:
                supplied[item.channel] = Encoded(view, record, Vector.from_values(item.values))
            except (ValueError, TypeError, ZeroDivisionError):
                return Outcome("REFUSED", "INVALID_VALUES")
        try:
            joint = join(*(supplied[name] for name, _ in self.channels if name in supplied))
        except ValueError:
            return Outcome("REFUSED", "INCONSISTENT_OBSERVATIONS")
        try:
            adapter = transfer(joint.view, self.target)
        except ValueError as exc:
            if str(exc) == "target blind":
                return Outcome("HOLD", "TARGET_BLIND")
            raise  # unexpected engine change: do not misclassify it as evidence
        values = adapter.apply(joint).value.fractions()
        return Outcome("EXACT", "DECLARED_TASK_ONLY", values)


class OrderedSamplePort:
    """Prepare ordered newest-plus-change readout in the existing RIP v0.2.

    Exactly one stream per instance. Sequence is an ordinal, not physical
    time. Gaps do not advance the state; replay the missing ordinal or start
    a separate explicitly initialized segment. Never fill a gap with zero.
    """
    def __init__(self, *, stream: str, unit: str, start: int = 0):
        if type(stream) is not str or not stream or type(start) is not int or start < 0:
            raise ValueError("explicit stream and nonnegative start")
        if type(unit) is not str or not unit:
            raise ValueError("explicit unit")
        state = Schema("ordered-sample/state", tuple(Axis(f"lag{i}", unit) for i in range(4)))
        inp = Schema("ordered-sample/input", (Axis("sample", unit),))
        out = Schema("ordered-sample/output", (Axis("latest", unit), Axis("change", unit)))
        B = View(inp, state, ((0,), (0,), (0,), (1,)))
        O = View(state, out, ((0, 0, 0, 1), (0, 0, -1, 1)))
        A = View(state, state, ((0, 1, 0, 0), (0, 0, 1, 0),
                               (0, 0, 0, 1), (0, 0, 0, 0)))
        self._model = compile_prepared(B, O, MappingProxyType({"append": A}))
        self._stream, self._unit, self._next = stream, unit, start
        self._state = None

    @property
    def retained_rank(self):
        return self._model.rank

    @property
    def next_sequence(self):
        return self._next

    def push(self, *, stream: str, sequence: int, unit: str, value) -> Outcome:
        if (type(stream) is not str or stream != self._stream
                or type(unit) is not str or unit != self._unit
                or type(sequence) is not int or sequence < 0):
            return Outcome("REFUSED", "STREAM_UNIT_OR_SEQUENCE")
        if sequence < self._next:
            return Outcome("REFUSED", "REPEATED_OR_REVERSED_SEQUENCE")
        if sequence > self._next:
            return Outcome("HOLD", "MISSING_SEQUENCE")
        try:
            u = Vector.from_values((value,))
        except (ValueError, TypeError, ZeroDivisionError):
            return Outcome("REFUSED", "INVALID_VALUES")
        if self._state is None:
            self._state = self._model.prepare(u)
            self._next += 1
            return Outcome("HOLD", "WARMUP")
        state = self._model.step(self._state, "append", u)
        values = self._model.read(state).fractions()
        self._state, self._next = state, self._next + 1
        return Outcome("EXACT", "DECLARED_TASK_ONLY", values)
