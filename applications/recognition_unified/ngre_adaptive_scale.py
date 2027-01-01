"""Synthetic sparse-bank scale audit; deterministic, no external packages."""
import json,random,statistics,sys,time
from pathlib import Path
from fractions import Fraction as F
from .ngre_adaptive import MomentLedger,LazySelector,dense_reference
from .ngre_coupled import dot

HERE=Path(__file__).resolve().parent
def check(ok,msg):
    if not ok:raise RuntimeError(msg)
def median(fn):
    t=[]
    for _ in range(3):
        a=time.perf_counter_ns();fn();t.append((time.perf_counter_ns()-a)/1e6)
    return round(statistics.median(t),6)

def run(benchmark):
    out={};bench={}
    for d in (8,12,16,24):
        rng=random.Random(6381+d)
        records=[]
        for _ in range(512):
            b=tuple(int(rng.randrange(4)==0) for _ in range(d))
            y=(5*b[0]*b[1]+3*b[2]-2*b[3]*b[4]+rng.randrange(-1,2),
               2*b[4]*b[5]-3*b[6]+rng.randrange(-1,2))
            records.append((b,y))
        m=MomentLedger(d,2).extend(records)
        p=len(m.supports);budget=16
        path=LazySelector(m).path(budget)
        check(path==dense_reference(m,budget),"dense matched path")
        ids,loss=path[-1];r=len(ids)
        w=m.weights(ids);pred=m.compile(ids,w)
        direct=sum(sum((a-b)**2 for a,b in zip(pred.exact_scores(x),y,strict=True)) for x,y in records)
        check(direct==loss,"direct objective")
        # Exact counts of dense triangular Gram updates (including diagonal),
        # versus lazy reconstruction divisions and separate diagonal updates.
        # Cross-target updates and selection comparisons are not counted.
        dense=sum((p-k-1)*(p-k)//2 for k in range(r))
        lazy=sum(k*(p-k) for k in range(r))
        out[str(d)]={"candidate_width":p,"union_slots":len(m.unions),"r":r,
                     "dense_residual_gram_update_count":dense,"lazy_column_reconstruction_divisions":lazy,
                     "lazy_diagonal_updates":sum(p-k-1 for k in range(r)),
                     "dense_gram_cells_allocated":p*p,"lazy_history_cells_allocated":p*r,
                     "loss":str(loss),"selected_masks":[m.supports[i] for i in ids]}
        if benchmark:
            bench[str(d)]={"lazy_ms":median(lambda:LazySelector(m).path(budget)),
                           "dense_ms":median(lambda:dense_reference(m,budget))}
    return {"schema":"NGRE-0.3-SCALE","datasets":out},{"python":sys.version.split()[0],
            "timings_ms":bench,"notes":"same exact path, cached input ledger; median three; bit complexity not unit cost"}

if __name__=="__main__":
    a,b=run("--benchmark" in sys.argv)
    p=HERE/"NGRE_ADAPTIVE_SCALE_CERTIFICATE.json"
    if "--check" in sys.argv:check(json.loads(p.read_text())==a,"scale certificate")
    else:p.write_text(json.dumps(a,indent=2,sort_keys=True)+"\n")
    if "--benchmark" in sys.argv:(HERE/"NGRE_ADAPTIVE_SCALE_BENCHMARK_LOCAL.json").write_text(json.dumps(b,indent=2,sort_keys=True)+"\n")
    print(json.dumps(a,indent=2,sort_keys=True))
