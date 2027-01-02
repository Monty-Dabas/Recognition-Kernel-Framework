"""Host-only benchmark; includes canonical verification in adaptive timings."""
import json
from statistics import median
from time import perf_counter_ns
from recognition_sdk.rkl import compile_rkl
from sdk.rkl_passport import passport
from sdk.rkl_execution_router import Device
from sdk.rkl_adaptive_execution import AdaptiveExecution
from sdk.rkl_native_runner import native_runner

def main():
    source = "axis a V\naxis b V\ntarget x V 2 -3"
    p = compile_rkl(source)
    receipt, files = passport(source)
    devices = [Device(n,"native-c99",32,64,8,1) for n in ("O0","O2")]
    values = [(i,i-17) for i in range(500)]
    expected = [p.run(str(i),x).value.fractions() for i,x in enumerate(values)]
    times = {n:[] for n in ("canonical","native","adaptive")}
    with native_runner(source,optimization="-O0") as r0, native_runner(source) as r2:
        for trial in range(5):
            a = AdaptiveExecution(source,receipt,files,devices)
            def adaptive():
                out = []
                for i,x in enumerate(values):
                    r = a.execute(str(i),x,{"O0":r0,"O2":r2})
                    if r["status"] != "PASS":
                        raise RuntimeError("adaptive refusal")
                    out.append(r["value"])
                return out
            arms = [("canonical",lambda:[p.run(str(i),x).value.fractions() for i,x in enumerate(values)]),
                    ("native",lambda:[r2(x) for x in values]),("adaptive",adaptive)]
            for name,run in (arms if trial%2==0 else reversed(arms)):
                start = perf_counter_ns()
                out = run()
                times[name].append(perf_counter_ns()-start)
                if out != expected:
                    raise RuntimeError("exactness mismatch")
    print(json.dumps({"scope":"host C99, compilation excluded; adaptive includes full canonical verification",
        "observations":len(values),"samples_ns":times,"median_ns":{n:median(t) for n,t in times.items()},
        "exact_match":True},sort_keys=True))
if __name__=="__main__":
    main()
