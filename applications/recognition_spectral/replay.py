"""Deterministic exact checks, independent direct baseline and diagnostic FFT."""
from fractions import Fraction as F
from itertools import product
import cmath
import json
import math
from pathlib import Path
from .engine import Sample, prepare, compile_bank, QUARTER

CHECKS = 0


def check(ok, label):
    global CHECKS
    CHECKS += 1
    if not ok:
        raise RuntimeError(label)


def direct(samples, u, q=F(1), center=0):
    """Independent linear repeated rotation: no grouping, pruning or engine pow."""
    a,b = map(F,u)
    result = [F(0),F(0)]
    for s in samples:
        x,y = F(1),F(0)
        sign = 1 if s.index >= 0 else -1
        for _ in range(abs(s.index)):
            x,y = a*x-sign*b*y, sign*b*x+a*y
        w = F(q)**((s.index-center)**2)*(F(s.measured)-F(s.background))
        result[0] += w*x
        result[1] += w*y
    return tuple(result)


def fft(v):
    if len(v) == 1:
        return [complex(v[0])]
    a,b = fft(v[::2]), fft(v[1::2])
    p = [cmath.exp(-2j*math.pi*k/len(v))*b[k] for k in range(len(a))]
    return [x+y for x,y in zip(a,p)]+[x-y for x,y in zip(a,p)]


def run():
    global CHECKS
    CHECKS = 0
    phases = QUARTER + ((F(3,5),F(4,5)), (F(3,5),F(-4,5)))
    # Exact group sums, support with negative indices, error balls and uncertainty.
    for values in product((-1,0,1), repeat=4):
        samples = [Sample(i,F(v)) for i,v in zip((-2,-1,0,2),values)]
        samples += [Sample(-1,F(10)),Sample(-1,F(0),F(10),F(1,7))]
        for q,budget in product((F(1),F(2,3)),(F(0),F(1,2),F(2))):
            out = prepare(samples,q=q,budget=budget)
            check(out.omitted_mass <= budget,"budget")
            check(out.input_radius == q*F(1,7),"noise cannot cancel")
            for u in phases:
                exact = direct(samples,u,q)
                r = out.at(u)
                delta = sum((x-y)**2 for x,y in zip(exact,r))
                check(delta <= out.omitted_mass**2,"exact nominal disk")
                # Perturb one recorded row at either endpoint of its error.
                for err in (-F(1,7),F(1,7)):
                    p = samples[:-1]+[Sample(-1,err,F(10))]
                    actual = direct(p,u,q)
                    check(sum((a-b)**2 for a,b in zip(actual,r)) <= out.error**2,
                          "uncertain disk")
            weighted = sorted(abs(sum(F(s.measured)-F(s.background) for s in samples
                                      if s.index == i)*q**(i*i))
                              for i in {-2,-1,0,2})
            m = 4-len(out.retained)
            check(sum(weighted[:m]) <= budget and
                  (m == 4 or sum(weighted[:m+1]) > budget),"optimal omitted count")
    # Exact row compression: direct independent evaluation of 6 complex queries.
    idx = tuple(range(-2,4))
    bank = compile_bank(idx, phases)
    for v in product((-1,0,1),repeat=len(idx)):
        samples = [Sample(i,F(x)) for i,x in zip(idx,v)]
        check(bank.reconstruct(bank.recognize(v)) == tuple(direct(samples,u) for u in phases),
              "bank reconstruction")
    quarter = compile_bank(range(16),QUARTER)
    check(quarter.rank == 4,"four independent quarter-turn real channels")
    check(compile_bank(range(4),((1,0),)).rank == 1,"DC rank")
    check(compile_bank(range(2),QUARTER).rank == 2,"support rank ceiling")
    check(compile_bank([],QUARTER).rank == 0,"empty support")
    repeated = compile_bank(range(8),QUARTER*3)
    check(repeated.rank == 4,"repeated query rank unchanged")
    # Negative control: invisible at selected queries does not mean zero signal.
    alias = [Sample(0,F(1)),Sample(4,F(-1))]
    check(all(prepare(alias).at(u)==(0,0) for u in QUARTER),"quarter-grid alias")
    check(prepare(alias).at((F(3,5),F(4,5)))!=(0,0),"off-grid detects alias")
    noise = prepare([Sample(3,F(5),F(5),F(1,9))])
    check(not noise.retained and noise.error == F(1,9),"zero nominal not proof of zero")
    for bad in (lambda: prepare([Sample(1,0.1)]),lambda: prepare([],q=0),
                lambda: prepare([Sample(1,F(0),radius=F(-1))]),
                lambda: prepare([],budget=-1),lambda: compile_bank([1,1],QUARTER),
                lambda: prepare([]).at((1,1))):
        try:
            bad()
        except ValueError:
            check(True,"rejected malformed contract")
        else:
            check(False,"invalid accepted")
    # Structured synthetic result: background + signal; exact direct and matched sparse.
    samples = [Sample(i,F(1000000)+(F(3) if i in (5,13,29) else F(0)), F(1000000))
               for i in range(64)]
    sparse = prepare(samples,q=F(1))
    raw = [F(s.measured)-F(s.background) for s in samples]
    fb = fft([float(a) for a in raw])
    max_diff = 0.0
    for k,u in zip((0,16,32,48),QUARTER):
        exact = direct(samples,u)
        check(exact==sparse.at(u),"matched direct")
        # Matched conventional sparse summation has precisely the same support.
        nz = [s for s in samples if s.measured != s.background]
        check(direct(nz,u)==exact,"matched sparse")
        diff = abs(fb[k]-complex(*map(float,exact)))
        max_diff = max(max_diff,diff)
        check(diff < 1e-10,"diagnostic FFT check")
    # Dense input/no saving and positive pruning loss witnessed.
    dense = [Sample(i,F(1)) for i in range(64)]
    check(len(prepare(dense).retained)==64,"dense no pruning gain")
    prune = prepare(dense,budget=2)
    check(prune.at((1,0)) != direct(dense,(1,0)) and prune.error==2,"pruning costs accuracy")
    return {"status":"PASS","exact_and_diagnostic_checks":CHECKS,
            "synthetic":{"raw_indices":64,"retained_nonzero":len(sparse.retained),
                         "direct_terms_4_queries":256,"sparse_terms_4_queries":12,
                         "matched_sparse_terms_4_queries":12,"discard_error":"0",
                         "quarter_bank_channels":quarter.rank,"repeated_query_output_scalars":24,
                         "repeated_query_channels":repeated.rank,
                         "fft_diagnostic_max_absolute_error":format(max_diff,".3g")},
            "limits":["term and channel counts, not bytes or hardware measurements",
                      "no novelty claim over standard residual sparsity, rank or FFT",
                      "finite queries can miss signals; no RH inference"]}


if __name__ == "__main__":
    import sys
    payload = json.dumps(run(),indent=2,sort_keys=True)+"\n"
    if "--verify" in sys.argv:
        # Float FFT is diagnostic and may vary slightly across architectures.
        got = json.loads(payload)
        expected = json.loads(Path(__file__).with_name("CERTIFICATE.json").read_text())
        for r in (got,expected):
            del r["synthetic"]["fft_diagnostic_max_absolute_error"]
        if got != expected:
            raise SystemExit("frozen exact replay mismatch")
    print(payload,end="")
