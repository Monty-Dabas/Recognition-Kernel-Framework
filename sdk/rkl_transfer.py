"""Trusted in-process transfer; raw residue provenance must be authorized."""
from sdk.rkl_shared_demo import Evidence

def transfer_evidence(path, receiver, encoded, *, origin, label, authorize):
    if authorize(path, encoded, origin, label) is not True:
        raise ValueError("transfer not authorized")
    destination = path.bridges[-1].target
    if receiver._learner.program.residue_readout.target != destination.residue_readout.target:
        raise ValueError("destination residue mismatch")
    if receiver.label_contract != path.bridges[-1].label_contract:
        raise ValueError("destination label mismatch")
    mapped = path.apply(encoded)
    bits = tuple(int(x != 0) for x in mapped.value.fractions())
    return receiver.accept(Evidence(receiver.schema, origin, mapped.record, bits, label))
