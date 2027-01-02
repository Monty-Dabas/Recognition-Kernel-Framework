"""Compare matched exact readouts; report timings without speed assertions."""
import json
from statistics import median
from time import perf_counter_ns
from recognition_sdk.rkl import compile_rkl

def benchmark(records=1000, repeats=5):
    source = "axis a V\naxis b V\ntarget observed V 2 -3\nflip a\ninvariant observed"
    start = perf_counter_ns()
    p = compile_rkl(source)
    compile_ns = perf_counter_ns() - start
    inputs = [(str(i), (i-500, 7)) for i in range(records)]
    def baseline():
        return [tuple(b-a for a,b in zip(
            p.run(record, values).value.fractions(),
            p.transformed.read(record, values, units=p.units).value.fractions()))
            for record, values in inputs]
    def direct():
        return [p.verify(record, values)["residue"] for record, values in inputs]
    if baseline() != direct():
        raise RuntimeError("exact equivalence failed")
    samples = {"baseline": [], "direct": []}
    for i in range(repeats):
        arms = (("baseline", baseline), ("direct", direct))
        for name, fn in (arms if i % 2 == 0 else reversed(arms)):
            start = perf_counter_ns()
            fn()
            samples[name].append(perf_counter_ns()-start)
    return {"records": records, "repeats": repeats, "compile_ns": compile_ns,
            "exact_match": True, "samples_ns": samples,
            "median_ns": {k: median(v) for k,v in samples.items()},
            "scope": "warm linear sign-flip residue; not universal latency"}

if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2))
