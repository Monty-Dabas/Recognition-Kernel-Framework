"""Contextual relation index using the existing typed normalizer, not a truth oracle."""
from copy import deepcopy
from proof_lab.semantic_paninian_normalizer import PaninianSemanticNormalizer
from proof_lab.semantic_paninian_types import TypedClaim

class PaninianContext:
    def __init__(self, presentation):
        self.normalizer = PaninianSemanticNormalizer(deepcopy(presentation))
        self.presentation_hash = self.normalizer.presentation.presentation_hash
        self._claims = {}

    def inspect(self, claim):
        if type(claim) is not TypedClaim:
            raise ValueError("typed claim required")
        if self.normalizer.presentation.presentation_hash != self.presentation_hash:
            raise ValueError("presentation changed")
        normalized = self.normalizer.normalize(claim)
        relations = tuple((key, self.normalizer.compare(old, claim))
                          for key, old in sorted(self._claims.items()))
        return normalized, relations

    def admit(self, record, claim):
        if type(record) is not str or not 1 <= len(record) <= 256:
            raise ValueError("invalid record")
        normalized, relations = self.inspect(claim)
        if record in self._claims:
            if self._claims[record] != claim:
                raise ValueError("conflicting record")
            return False, normalized, relations
        if normalized.canonical is None:
            return False, normalized, relations
        if len(self._claims) >= 256:
            raise ValueError("context capacity exhausted")
        self._claims[record] = claim
        return True, normalized, relations
