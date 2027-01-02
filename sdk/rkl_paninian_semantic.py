"""Learn from typed semantic residues without overriding canonical normalization."""
from copy import deepcopy
from proof_lab.semantic_paninian_normalizer import PaninianSemanticNormalizer
from proof_lab.semantic_paninian_types import NormalizationStatus
from sdk.rkl_shared_demo import SharedRecognition
from sdk.rkl_exchange import encode, receive

SOURCE = """axis ambiguity count
axis unknown count
axis type_failure count
target a count 1 0 0
target u count 0 1 0
target t count 0 0 1
flip ambiguity unknown type_failure
invariant a
invariant u
invariant t"""

class SemanticRecognition:
    def __init__(self, presentation, label_contract):
        if type(label_contract) is not str or not label_contract:
            raise ValueError("explicit external label contract required")
        self.normalizer = PaninianSemanticNormalizer(deepcopy(presentation))
        self.presentation_hash = self.normalizer.presentation.presentation_hash
        self.memory = SharedRecognition(SOURCE,
            "paninian-semantic-v1:" + self.presentation_hash + ":" + label_contract)

    def recognize(self, claim):
        if self.normalizer.presentation.presentation_hash != self.presentation_hash:
            raise ValueError("presentation changed")
        result = self.normalizer.normalize(claim)
        features = tuple(int(result.status == status) for status in (
            NormalizationStatus.AMBIGUOUS_BINDU, NormalizationStatus.UNKNOWN_SYMBOL,
            NormalizationStatus.TYPE_GUARD_FAILURE))
        return result, features

    def observe(self, claim, origin, record, label):
        _, values = self.recognize(claim)
        event = self.memory.evidence(origin, record, values, label)
        self.memory.accept(event)
        return encode(event)

    def receive(self, payload, *, authorize):
        return receive(self.memory, payload, authorize=authorize)

    def predict(self, claim, record):
        result, values = self.recognize(claim)
        return result, self.memory.predict(record, values)

    def curvature_predict(self, claim, record):
        result, values = self.recognize(claim)
        return result, self.memory.curvature_predict(record, values)
