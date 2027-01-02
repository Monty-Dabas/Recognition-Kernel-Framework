"""Unified source-tree facade; semantic inputs remain explicitly typed."""
from sdk.rkl_paninian_execution import PaninianExecution
from sdk.rkl_paninian_context import PaninianContext

class PaninianCognitive:
    def __init__(self, presentation, devices, environment):
        self.execution = PaninianExecution(devices, environment)
        self.context = PaninianContext(presentation)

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
