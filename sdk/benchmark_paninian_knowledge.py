"""Full-corpus benchmark; report timing without a fixed speedup claim."""
import json
from pathlib import Path
from time import perf_counter_ns
from sdk.paninian_knowledge import build_index
from sdk.paninian_knowledge_receipt import bind,PreparedKnowledge

def run(index,n=128):
    observations=[{"record":i,"status":"licensed"} for i in range(n)]
    start=perf_counter_ns()
    baseline=[bind(index,o,[53,1001]) for o in observations]
    baseline_ns=perf_counter_ns()-start
    start=perf_counter_ns()
    prepared=PreparedKnowledge(index)
    optimized=[prepared.bind(o,[53,1001]) for o in observations]
    optimized_ns=perf_counter_ns()-start
    if baseline!=optimized:
        raise ArithmeticError("receipt mismatch")
    return {"observations":n,"baseline_ns":baseline_ns,"optimized_ns":optimized_ns,
            "speedup":baseline_ns/max(1,optimized_ns),"exact_match":True}

if __name__=="__main__":
    index=build_index(Path(__file__).resolve().parents[1]/"research"/"panini_grammar")
    print(json.dumps(run(index),sort_keys=True))
