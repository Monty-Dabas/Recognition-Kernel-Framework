"""Local evidence exchange experiment, not authenticated network intelligence."""
from dataclasses import dataclass
from hashlib import sha256
import json
from sdk.rkl_learning_demo import ResidueLearning

@dataclass(frozen=True)
class Evidence:
    schema: str
    origin: str
    record: str
    bits: tuple
    label: int

class SharedRecognition:
    def __init__(self, source, label_contract):
        if not isinstance(label_contract, str) or not label_contract:
            raise ValueError("explicit label semantics required")
        self.label_contract = label_contract
        self.schema = sha256(json.dumps(
            ["rkl-residue-binary-v1", source, label_contract],
            ensure_ascii=True).encode()).hexdigest()
        self._learner = ResidueLearning(source)
        self._events = {}

    def evidence(self, origin, record, values, label):
        return Evidence(self.schema, origin, record,
                        self._learner.features(record, values), label)

    def accept(self, event):
        if (type(event) is not Evidence or event.schema != self.schema
                or any(type(x) is not str or not 1 <= len(x) <= 256
                       for x in (event.origin, event.record))
                or type(event.bits) is not tuple
                or len(event.bits) != len(self._learner.cut)
                or any(type(b) is not int or b not in (0, 1) for b in event.bits)
                or type(event.label) is not int or event.label not in (0, 1)):
            raise ValueError("incompatible evidence")
        key = (event.origin, event.record)
        if key in self._events:
            if self._events[key] != event:
                raise ValueError("conflicting evidence identity")
            return False
        if len(self._events) >= 4096:
            raise ValueError("evidence capacity exhausted")
        self._learner.ledger.learn(event.bits, event.label)
        self._events[key] = event
        return True

    def export(self):
        return tuple(self._events[k] for k in sorted(self._events))

    def predict(self, record, values):
        return self._learner.predict(record, values)

    def curvature_predict(self, record, values, *, order=1):
        return self._learner.curvature_predict(record, values, order=order)
