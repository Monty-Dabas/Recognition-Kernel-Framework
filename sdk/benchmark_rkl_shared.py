"""Controlled route-cost replay, not measured hardware latency or energy."""
import json
from unittest.mock import patch
from sdk.rkl_passport import passport
from sdk.rkl_execution_router import Device
from sdk.rkl_execution_evidence import ExecutionLedger, ExecutionEvidence
from sdk.rkl_adaptive_execution import AdaptiveExecution

def benchmark():
    source = "axis a V\ntarget x V 2"
    receipt, files = passport(source)
    devices = [Device(n,"native-c99",32,64,8,1) for n in ("a","b")]
    costs = {"a":100,"b":10}
    result = {}
    for mode in ("cold","matched","adverse","guided_matched","guided_adverse","guarded_matched","guarded_adverse"):
        ledger = ExecutionLedger(receipt["sha256"],"synthetic",["a","b"])
        if mode != "cold":
            for n in costs:
                latency = costs[n] if mode in ("matched","guided_matched","guarded_matched") else 110-costs[n]
                ledger.accept(ExecutionEvidence(receipt["sha256"],"synthetic","peer",n,n,latency),authorize=lambda _:True)
        engine = AdaptiveExecution(source,receipt,files,devices,shared=ledger if mode != "cold" else None,environment="synthetic",guided=mode.startswith(("guided_","guarded_")),residue_guard=mode.startswith("guarded_"))
        times = []
        routes = []
        for i in range(16):
            n = engine.choose()
            with patch("sdk.rkl_adaptive_execution.perf_counter_ns",side_effect=[0,costs[n]]):
                out = engine.execute(str(i),(i,),{k:lambda x:(2*x[0],) for k in costs})
            if out["status"] != "PASS" or out["value"] != (2*i,):
                raise ArithmeticError("exactness failure")
            times.append(out["elapsed_ns"])
            routes.append(out["device"])
        result[mode] = {"first_cost":times[0],"total_cost":sum(times),"routes":routes}
    return {"scope":"synthetic declared route costs; no hardware timing claim","results":result}

if __name__ == "__main__":
    print(json.dumps(benchmark(),sort_keys=True))
