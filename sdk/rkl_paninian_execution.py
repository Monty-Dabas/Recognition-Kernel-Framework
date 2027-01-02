"""Source-tree adapter; only the numeric conflict readout is routed, not grammar."""
from sdk.rkl_paninian import PaninianRecognition, SOURCE
from sdk.rkl_passport import passport
from sdk.rkl_adaptive_execution import AdaptiveExecution
from sdk.rkl_execution_evidence import ExecutionLedger, ExecutionEvidence
from sdk.rkl_iel_bridge import export_receipt, import_receipt

class PaninianExecution:
    def __init__(self, devices, environment):
        self.grammar = PaninianRecognition()
        self.receipt, self.files = passport(SOURCE, residue=True)
        self.ledger = ExecutionLedger(self.receipt["sha256"], environment,
                                      [d.name for d in devices])
        self.engine = AdaptiveExecution(SOURCE, self.receipt, self.files, devices,
            residue=True, shared=self.ledger, environment=environment,
            guided=True, residue_guard=True)

    def execute(self, junction, origin, record, runners, *, authorize):
        grammar = self.grammar.recognize(junction)
        result = self.engine.execute(record, grammar["features"], runners)
        if result["status"] == "PASS":
            event = ExecutionEvidence(self.ledger.passport, self.ledger.environment,
                origin, record, result["device"], result["elapsed_ns"])
            self.ledger.accept(event, authorize=authorize)
        return {"grammar": grammar, "execution": result}

    def export(self, *, evaluate):
        return export_receipt(self.ledger, evaluate=evaluate)

    def restore(self, certificate, expected_head, *, replay, authorize):
        staged = import_receipt(self.ledger, certificate, expected_head,
                                replay=replay, authorize=authorize)
        self.ledger = staged
        self.engine.shared = staged
