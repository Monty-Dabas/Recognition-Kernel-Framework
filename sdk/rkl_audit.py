"""Finite audit receipts; not signatures or independent evidence certification."""
from hashlib import sha256
import json

def audit_path(path, encoded):
    direct = path.apply(encoded)
    sequential = path.replay(encoded)
    if direct != sequential:
        raise ValueError("path replay mismatch")
    receipt = {
        "version": "rkl-path-audit/1",
        "record": direct.record,
        "hops": len(path.bridges),
        "label_contract": path.bridges[0].label_contract,
        "source_axes": [(a.name,a.unit) for a in encoded.view.source.axes],
        "views": [
            {"axes": [(a.name,a.unit) for a in v.target.axes],
             "matrix": [[str(x) for x in row] for row in v.matrix]}
            for v in (encoded.view, *(b.target.residue_readout.target for b in path.bridges))
        ],
        "input": [str(x) for x in encoded.value.fractions()],
        "output": [str(x) for x in direct.value.fractions()],
    }
    payload = json.dumps(receipt,sort_keys=True,separators=(",",":"),ensure_ascii=True)
    return {"receipt": receipt, "sha256": sha256(payload.encode("ascii")).hexdigest()}
