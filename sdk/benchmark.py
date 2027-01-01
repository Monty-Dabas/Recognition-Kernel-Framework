"""Matched, bounded exact benchmarks. No timing-based CI pass criterion."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import platform
import random
import statistics
import sys
import time
import tracemalloc
from unittest.mock import patch

import recognition_sdk as sdk
from applications.recognition_unified import representation as rep
from applications.recognition_unified import purpose_network as pn
from applications.recognition_unified.fast import Vector


def elapsed(call):
    start = time.perf_counter_ns()
    value = call()
    return time.perf_counter_ns() - start, value


def digest(result):
    data = json.dumps(tuple(tuple(str(v) for v in row) for row in result),
                      separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def measure(arms, expected, repeats, *, with_memory=True):
    names = tuple(arms)
    timed = {name: [] for name in names}
    # Warm all routines once; alternate call order, including cold compile
    # arms which always build a new compiled object for each invocation.
    for call in arms.values():
        if call() != expected:
            raise RuntimeError("warmup mismatch")
    for rep_index in range(repeats):
        ordered = names[rep_index % len(names):] + names[:rep_index % len(names)]
        if rep_index % 2:
            ordered = ordered[::-1]
        for name in ordered:
            ns, result = elapsed(arms[name])
            if result != expected:
                raise RuntimeError(f"exact mismatch: {name}")
            timed[name].append(ns)
    response = {}
    for name, call in arms.items():
        samples = timed[name]
        result = {"samples_ns": samples, "median_ns": int(statistics.median(samples))}
        if with_memory:
            tracemalloc.start()
            try:
                got = call()
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            if got != expected:
                raise RuntimeError("memory pass output mismatch")
            result["python_peak_traced_bytes"] = peak
        response[name] = result
    return response


def design(n, seed, mixed=False):
    rng = random.Random(seed)
    carrier = sdk.Schema(f"benchmark-{n}", tuple(sdk.Axis(f"x{i}", "count") for i in range(n)))
    source = sdk.identity_view(carrier)
    target = sdk.make_view(carrier, "selected", (sdk.Axis("a","count"),sdk.Axis("b","count")),
                           (tuple(int(i==0) for i in range(n)),
                            tuple(int(i==n//2) for i in range(n))))
    cycle = sdk.View(carrier, carrier, tuple(tuple(int(j==(i+1)%n) for j in range(n))
                                             for i in range(n)))
    signs = sdk.View(carrier, carrier, tuple(tuple(((-1 if i%2 else 1) if i==j else 0)
                                                   for j in range(n)) for i in range(n)))
    actions = {"cycle": cycle, "signs": signs}
    if mixed:
        # Non-permutation actions exercise the general rational compiler.
        actions["shear"] = sdk.View(carrier,carrier,
            tuple(tuple(Fraction(int(i==j)) + (Fraction(1,3) if (i,j)==(0,1) else 0)
                        for j in range(n)) for i in range(n)))
    return source,target,actions,rng


def input_records(rng, n, count):
    return tuple(tuple(Fraction(rng.randrange(-100,101),rng.choice((1,2,3,5,7)))
                       for _ in range(n)) for _ in range(count))


def transfer_case(n, count, repeats):
    source,target,actions,rng = design(n, 120+n)
    values = input_records(rng,n,count)
    units = ("count",)*n
    ids = tuple(f"row{i}" for i in range(count))
    def observed(i,x):
        return rep.Encoded(source, ids[i], Vector.from_values(x))
    def cold():
        return tuple(rep.transfer(source,target).apply(observed(i,x)).value.fractions()
                     for i,x in enumerate(values))
    existing = rep.transfer(source,target)
    compiled = sdk.compile_readout(source,target)
    def direct():
        return tuple(existing.apply(observed(i,x)).value.fractions() for i,x in enumerate(values))
    def sdk_reused():
        return tuple(compiled.read(ids[i],x,units=units).value.fractions() for i,x in enumerate(values))
    def sdk_cold():
        return tuple(sdk.compile_readout(source,target).read(ids[i],x,units=units).value.fractions()
                     for i,x in enumerate(values))
    expected = tuple((x[0],x[n//2]) for x in values)
    return {"dimension":n,"records":count,"output_sha256":digest(expected),
            "median_by_arm":measure({"recompile_per_record":cold,"existing_compiled_transfer":direct,
                                     "sdk_compiled_readout":sdk_reused,"sdk_compile_per_record":sdk_cold},
                                     expected,repeats)}


def word_case(n,length,count,repeats,mixed=False):
    source,target,actions,rng = design(n, 420+n+length,mixed)
    values = input_records(rng,n,count)
    word = tuple(tuple(actions)[i%len(actions)] for i in range(length))
    units = ("count",)*n
    ids = tuple(f"record{i}" for i in range(count))
    def forward_compile():
        kernels = {k: action.kernel() for k,action in actions.items()}
        return tuple(kernels[k] for k in word),target.kernel()
    def purpose_compile():
        purpose=pn.compile_purpose(target,actions)
        # identity observation is available; pull it into the exact retained bank.
        from applications.recognition_unified.fast import Kernel
        acquire=Kernel.compile(purpose.required,n)
        return acquire, tuple(purpose.world[k] for k in word),purpose.read,purpose.rank
    def pull_compile():
        return sdk.compile_word_readout(source,target,actions,word)
    def generic_pull_compile():
        # Candidate before the guard, using the canonical general composition
        # and decoder; same source input & target output.
        pulled=target
        for name in reversed(word):
            pulled=rep.compose(actions[name],pulled)
        return sdk.Readout(source,pulled,rep.transfer(source,pulled))
    def pack_run(setup, records):
        steps, read = setup
        out=[]
        for x in records:
            v=Vector.from_values(x)
            for step in steps:
                v=step.apply(v)
            out.append(read.apply(v).fractions())
        return tuple(out)
    def purpose_run(setup, records):
        acquire,steps,read,_=setup
        out=[]
        for x in records:
            v=acquire.apply(Vector.from_values(x))
            for step in steps:
                v=step.apply(v)
            out.append(read.apply(v).fractions())
        return tuple(out)
    def sdk_run(setup, records):
        return tuple(setup.read(ids[i],x,units=units).value.fractions()
                     for i,x in enumerate(records))
    compilers={"full_forward":forward_compile,"purpose_forward":purpose_compile,
               "fixed_word_pullback":pull_compile,"general_pullback":generic_pull_compile}
    runners={"full_forward":pack_run,"purpose_forward":purpose_run,
             "fixed_word_pullback":sdk_run,"general_pullback":sdk_run}
    prepared={name:call() for name,call in compilers.items()}
    expected=pack_run(prepared["full_forward"],values)
    warm={name:(lambda name=name: runners[name](prepared[name],values)) for name in compilers}
    total={name:(lambda name=name: runners[name](compilers[name](),values)) for name in compilers}
    single=values[:1]
    cold_one={name:(lambda name=name: runners[name](compilers[name](),single)) for name in compilers}
    return {"dimension":n,"action_word_length":length,"records":count,
            "action_family":"mixed rational" if mixed else "signed permutation",
            "purpose_rank":prepared["purpose_forward"][-1],
            "output_sha256":digest(expected),
            "warm_batch":measure(warm,expected,repeats),
            "compile_plus_batch":measure(total,expected,repeats,with_memory=False),
            "compile_plus_one":measure(cold_one,expected[:1],repeats,with_memory=False)}


def coordinate_case(n,repeats,mixed=False):
    source,target,actions,_=design(n,19+n,mixed)
    def generic():
        with patch.object(pn,"_coordinate_purpose",return_value=None):
            return pn.compile_purpose(target,actions)
    def guarded():
        return pn.compile_purpose(target,actions)
    expected=generic()
    # Same complete core Purpose object, exact matrices included.
    return {"dimension":n,"action_family":"mixed rational fallback" if mixed else "signed permutation",
            "rank":expected.rank,"compile_only":measure({"general":generic,"existing_guarded":guarded},
                                                       expected,repeats,with_memory=False)}


def run(repeats,quick=False):
    return {
        "scope":"Local CPython exact finite synthetic contracts; matched same outputs. No physical/simulation/hardware advantage, no external truth. Timings not CI gates; traced allocations exclude native/RSS and are a separate invocation.",
        "python":sys.version.split()[0],"platform":platform.platform(),
        "repeats":repeats,"quick":quick,
        "transfer":[transfer_case(6 if quick else 8,8 if quick else 24,repeats)],
        "fixed_word":[word_case(6 if quick else 8,1,8 if quick else 64,repeats),
                      word_case(6 if quick else 8,24,8 if quick else 64,repeats),
                      word_case(6 if quick else 16,32,8 if quick else 256,repeats),
                      word_case(4 if quick else 6,12,8 if quick else 64,repeats,True)],
        "coordinate":[coordinate_case(6 if quick else 8,repeats),
                      coordinate_case(6 if quick else 16,repeats),
                      coordinate_case(4 if quick else 6,repeats,True)],
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repeats",type=int,default=5)
    p.add_argument("--quick",action="store_true")
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    if not 3<=args.repeats<=11:
        p.error("repeats must be 3..11")
    result=run(args.repeats,args.quick)
    text=json.dumps(result,indent=2,sort_keys=True)+"\n"
    if args.out:
        with args.out.open("x",encoding="utf-8") as file:
            file.write(text)
    else:
        print(text)

if __name__=="__main__":
    main()
