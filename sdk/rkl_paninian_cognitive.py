"""Unified source-tree facade; semantic inputs remain explicitly typed."""
from sdk.rkl_paninian_execution import PaninianExecution
from sdk.rkl_paninian_context import PaninianContext
from sdk.rkl_paninian_semantic import SemanticRecognition

class PaninianCognitive:
    def __init__(self, presentation, devices, environment, *, semantic_label_contract):
        self.execution = PaninianExecution(devices, environment)
        self.context = PaninianContext(presentation)
        self.semantic_learning = SemanticRecognition(presentation, semantic_label_contract)

    def inspect(self, junction, claim):
        grammar = self.execution.grammar.recognize(junction)
        semantic, relations = self.context.inspect(claim)
        return {"grammar": grammar, "semantic": semantic, "relations": relations}

    def admit_claim(self, record, claim):
        return self.context.admit(record, claim)

    def execute(self, junction, origin, record, runners, *, authorize):
        return self.execution.execute(junction, origin, record, runners,
                                      authorize=authorize)

    def export_execution_memory(self, *, evaluate):
        return self.execution.export(evaluate=evaluate)

    def restore_execution_memory(self, certificate, expected_head, *, replay, authorize):
        self.execution.restore(certificate, expected_head, replay=replay, authorize=authorize)

    def _learner(self, domain):
        if domain == "grammar":
            return self.execution.grammar
        if domain == "semantic":
            return self.semantic_learning
        raise ValueError("unknown learning domain")

    def observe(self, domain, observation, origin, record, label):
        return self._learner(domain).observe(observation, origin, record, label)

    def receive(self, domain, payload, *, authorize):
        return self._learner(domain).receive(payload, authorize=authorize)

    def predict(self, domain, observation, record, *, curvature=False):
        learner = self._learner(domain)
        if curvature:
            return learner.curvature_predict(observation, record)
        return learner.predict(observation, record)
