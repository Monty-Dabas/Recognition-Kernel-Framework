"""Scoped semantic bridge: exact residue readout, not inferred label equivalence."""
from dataclasses import dataclass
from recognition_sdk import compile_transfer
from recognition_sdk.rkl import compile_rkl

@dataclass(frozen=True)
class SemanticBridge:
    source: object
    target: object
    adapter: object
    label_contract: str

    def map_residue(self, encoded):
        return self.adapter.apply(encoded)

    def map_bits(self, encoded):
        return tuple(int(x != 0) for x in self.map_residue(encoded).value.fractions())

def compile_bridge(source, target, *, source_contract, target_contract):
    if (type(source_contract) is not str or not source_contract
            or source_contract != target_contract):
        raise ValueError("explicit matching label semantics required")
    a, b = compile_rkl(source), compile_rkl(target)
    if a.residue_readout is None or b.residue_readout is None:
        raise ValueError("declared residue views required")
    av, bv = a.residue_readout.target, b.residue_readout.target
    # Canonical RIP checks shared typed carrier and exact factorization D A = B.
    # Binary zero flags alone are insufficient for general linear mappings.
    return SemanticBridge(a, b, compile_transfer(av, bv), source_contract)
