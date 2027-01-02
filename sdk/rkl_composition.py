"""Exact finite semantic paths, not arbitrary domain equivalence."""
from dataclasses import dataclass
from recognition_sdk import compile_transfer
from sdk.rkl_semantic import compile_bridge

@dataclass(frozen=True)
class Path:
    bridges: tuple
    direct: object

    def apply(self, encoded):
        return self.direct.apply(encoded)

    def replay(self, encoded):
        for bridge in self.bridges:
            encoded = bridge.map_residue(encoded)
        return encoded

def compile_path(sources, *, label_contract):
    if type(sources) not in (tuple,list) or not 2 <= len(sources) <= 16:
        raise ValueError("require 2..16 declared representations")
    bridges = tuple(compile_bridge(a,b,source_contract=label_contract,
                    target_contract=label_contract) for a,b in zip(sources,sources[1:]))
    av = bridges[0].source.residue_readout.target
    bv = bridges[-1].target.residue_readout.target
    return Path(bridges, compile_transfer(av,bv))
