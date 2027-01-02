"""Experimental bridge; caller supplies trusted IEL replay and authorization."""
from dataclasses import asdict
from sdk.rkl_execution_evidence import ExecutionLedger, ExecutionEvidence

def export_receipt(ledger, *, evaluate):
    if type(ledger) is not ExecutionLedger:
        raise ValueError("invalid execution ledger")
    return evaluate(ledger.passport,ledger.environment,[asdict(e) for e in ledger.export()])

def import_receipt(ledger, certificate, expected_head, *, replay, authorize):
    if type(ledger) is not ExecutionLedger:
        raise ValueError("invalid execution ledger")
    verified = replay(ledger.passport,ledger.environment,certificate,expected_head)
    # Stage all changes before returning a new ledger; original remains unchanged.
    staged = ExecutionLedger(ledger.passport,ledger.environment,sorted(ledger.routes))
    for ev in ledger.export():
        staged.accept(ev,authorize=lambda _:True)
    for record in verified["records"]:
        ev = ExecutionEvidence(**record["tau"]["payload"]["evidence"])
        staged.accept(ev,authorize=authorize)
    return staged
