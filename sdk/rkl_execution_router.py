"""Deterministic capability selection; no device discovery or execution claim."""
from dataclasses import dataclass
from sdk.rkl_passport import verify_passport

@dataclass(frozen=True)
class Device:
    name: str
    backend: str
    input_bits: int
    output_bits: int
    temporary_bytes: int
    cost: int

def select_device(source, receipt, files, devices, *, residue=False, rational=False):
    if not verify_passport(source,receipt,files,residue=residue,rational=rational):
        raise ValueError("passport mismatch")
    if not isinstance(devices,(tuple,list)) or len(devices)>128:
        raise ValueError("device list limit")
    required=receipt["body"]["abi"]["temporary_payload_bytes"]
    eligible=[]
    names=set()
    for d in devices:
        if type(d) is not Device or type(d.name) is not str or not d.name or d.name in names:
            raise ValueError("invalid device identity")
        names.add(d.name)
        if d.backend not in ("native-c99","embedded-c99"):
            continue
        if any(type(v) is not int or v<0 for v in (d.input_bits,d.output_bits,d.temporary_bytes,d.cost)):
            raise ValueError("invalid device capability")
        if d.input_bits>=32 and d.output_bits>=64 and d.temporary_bytes>=required:
            eligible.append(d)
    if not eligible:
        return {"status":"HOLD","reason":"no compatible declared device"}
    chosen=min(eligible,key=lambda d:(d.cost,d.name))
    return {"status":"READY","device":chosen.name,"backend":chosen.backend,
            "passport":receipt["sha256"],"declared_cost":chosen.cost}
