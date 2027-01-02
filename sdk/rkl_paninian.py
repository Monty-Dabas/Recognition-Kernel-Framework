"""Bridge existing compiled Paninian sandhi to canonical RKL evidence learning."""
from proof_lab.paninian_instruction_format import (
    VOWELS, SANDHI_RECORDS, compile_sandhi, _priority_nf,
)
from sdk.rkl_shared_demo import SharedRecognition
from sdk.rkl_exchange import encode, receive

SOURCE = "axis conflict count\ntarget residue count 1\nflip conflict\ninvariant residue"
CONTRACT = "paninian-sandhi-v1: externally labelled binary outcome; feature=multiple applicable rules"

class PaninianRecognition:
    def __init__(self):
        self.rules = [(r["sid"], compile_sandhi(r)) for r in SANDHI_RECORDS]
        self.memory = SharedRecognition(SOURCE, CONTRACT)

    def recognize(self, junction):
        if type(junction) is not tuple or len(junction) != 2 or any(x not in VOWELS for x in junction):
            raise ValueError("require two supported vowels")
        applicable = tuple(sid for sid, rule in self.rules if rule(junction) is not None)
        return {"normal_form": _priority_nf(junction, self.rules),
                "applicable": applicable, "features": (int(len(applicable) > 1),)}

    def observe(self, junction, origin, record, label):
        values = self.recognize(junction)["features"]
        event = self.memory.evidence(origin, record, values, label)
        self.memory.accept(event)
        return encode(event)

    def receive(self, payload, *, authorize):
        return receive(self.memory, payload, authorize=authorize)

    def predict(self, junction, record):
        return self.memory.predict(record, self.recognize(junction)["features"])

    def curvature_predict(self, junction, record):
        return self.memory.curvature_predict(record, self.recognize(junction)["features"])
