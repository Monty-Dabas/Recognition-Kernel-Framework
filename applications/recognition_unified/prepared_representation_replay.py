"""RIP v0.2 prepared continuation. Exact frozen certificates; measured timings separate."""
from argparse import ArgumentParser
from collections import deque
from fractions import Fraction as Q
from itertools import product
from math import lcm
from pathlib import Path
from random import Random
from time import perf_counter_ns
from statistics import median
import json, platform, hashlib
from .representation import Axis, Schema, View, compile_prepared, geometric, spectral
from .representation_replay import ck, rejects, digest, load_rows, prepare, contiguous, MANIFEST
from .fast import Vector, normalize
from .engine import mv

HERE=Path(__file__).resolve().parent
CERT=HERE/"prepared_representation_certificate.json"
BENCH=HERE/"prepared_representation_benchmark.json"

def schema(tag,n,u="u"):
    return Schema(tag,tuple(Axis(str(i),u) for i in range(n)))

def declare(B,O,A,unit="u"):
    n=len(B);p=len(B[0]);o=len(O)
    s,i,y=schema("state",n,unit),schema("input",p,unit),schema("output",o,unit)
    return View(i,s,B),View(s,y,O),{k:View(s,s,a) for k,a in A.items()}

def compile_model(B,O,A,unit="u"):
    return compile_prepared(*declare(B,O,A,unit))

def plus(a,b):return tuple(x+y for x,y in zip(a,b,strict=True))

def rank(a):
    # Independent verifier-only exact column-pivot Gauss elimination.
    a=[list(map(Q,r)) for r in a]
    if not a:return 0
    i=0
    for j in range(len(a[0])):
        k=next((k for k in range(i,len(a)) if a[k][j]),None)
        if k is None:continue
        a[i],a[k]=a[k],a[i]
        for k in range(i+1,len(a)):
            z=a[k][j]/a[i][j]
            a[k]=[v-z*w for v,w in zip(a[k],a[i])]
        i+=1
        if i==len(a):break
    return i

def dotrow(r,x):return sum((a*b for a,b in zip(r,x,strict=True)),Q(0))
def raw_mv(A,x):return tuple(dotrow(r,x) for r in A)
def evolve(A,w,x):
    for k in w:x=raw_mv(A[k],x)
    return x

def algebra():
    rng=Random(20270101);counts={"systems":0,"hankel_ranks":0,"reachable_ranks":0,"prefix_matches":0}
    for n in range(1,5):
        words=tuple(w for j in range(n) for w in product(("a","b"),repeat=j))
        for _ in range(32):
            def mat(h,w):return tuple(tuple(rng.randrange(-1,2) for _ in range(w)) for _ in range(h))
            p=1+rng.randrange(2);o=1+rng.randrange(2)
            B,O,A=mat(n,p),mat(o,n),{"a":mat(n,n),"b":mat(n,n)}
            c=compile_model(B,O,A);source=tuple(tuple(x) for x in zip(*B))
            R=[evolve(A,w,x) for w in words for x in source]
            H=[tuple(raw_mv(O,evolve(A,w,x))[j] for x in R) for w in words for j in range(o)]
            ck(rank(R)==c.reachable_rank,"prepared reach rank");ck(rank(H)==c.rank,"Hankel rank")
            counts["systems"]+=1;counts["hankel_ranks"]+=1;counts["reachable_ranks"]+=1
            for trial in range(4):
                u=tuple(Q(rng.randrange(-4,5),rng.randrange(1,5)) for _ in range(p))
                x=raw_mv(B,u);z=c.prepare(u)
                ck(c.read(z).fractions()==raw_mv(O,x));counts["prefix_matches"]+=1
                for _ in range(8):
                    k=rng.choice(("a","b"));u=tuple(Q(rng.randrange(-4,5),rng.randrange(1,5)) for _ in range(p))
                    x=plus(raw_mv(A[k],x),raw_mv(B,u));z=c.step(z,k,u)
                    ck(c.read(z).fractions()==raw_mv(O,x));counts["prefix_matches"]+=1
    # Raw hidden bypass: the old one-dimensional quotient is invalid after swap.
    A=((1,0),(1,1));K=((0,1),(1,0));B=((1,),(0,));O=((1,0),)
    c=compile_model(B,O,{"a":A});e=compile_model(B,O,{"a":A,"k":K})
    ck((c.reachable_rank,c.rank,e.rank)==(2,1,2))
    rejects(lambda:c.step(c.prepare([1]),"k",[0]))
    # False prepared initialization / zero rank / dimension and schema failures.
    z=compile_model(((0,),(0,)),O,{"a":A});ck(z.reachable_rank==z.rank==0)
    ck(z.read(z.step(z.prepare([12]),"a",[7])).fractions()==(0,))
    rejects(lambda:c.step(Vector.from_values([1,2]),"a",[0]))
    rejects(lambda:c.step(c.prepare([1]),"a",[0,0]))
    b,o,acts=declare(B,O,{"a":A})
    wrong=View(o.source,Schema("foreign",o.source.axes),A)
    rejects(lambda:compile_prepared(b,o,{"a":wrong}))
    rejects(lambda:compile_prepared(b,o,{}))
    # Genuine R,K ordered return: both hidden sign channels visible at depth 2.
    R=((0,-1),(1,0));K=((0,1),(1,0));c=compile_model(B,O,{"R":R,"K":K})
    ck(c.rank==2)
    for w in (("R","R"),("K","K"),("R","K"),("K","R")):
        z=c.prepare([1])
        for k in w:z=c.step(z,k,[0])
        ck(c.read(z).fractions()==raw_mv(O,evolve({"R":R,"K":K},w,(1,0))))
    # Port-only nonlinear deterministic feedback; hidden internal states not queried.
    c=compile_model(B,O,{"a":A});d=compile_model(B,O,{"a":((2,0),(-1,1))})
    x=(Q(1),Q(0));y=(Q(2),Q(0));z=c.prepare([1]);w=d.prepare([2])
    for _ in range(8):
        a,b=c.read(z).fractions()[0],d.read(w).fractions()[0]
        ck((a,b)==(x[0],y[0]));v=(b%5,);u=((a*a)%7,)
        z,w=c.step(z,"a",v),d.step(w,"a",u)
        x=plus(raw_mv(A,x),raw_mv(B,v));y=plus(raw_mv(((2,0),(-1,1)),y),raw_mv(B,u))
    ck((c.read(z).fractions()[0],d.read(w).fractions()[0])==(x[0],y[0]))
    # All full ports exposed: rank 1+1, coupled via B F O.
    D=((1,0,1,0),(1,1,0,0),(2,0,2,0),(0,0,-1,1))
    BC=((1,0),(0,0),(0,1),(0,0));OC=((1,0,0,0),(0,0,1,0))
    cc=compile_model(BC,OC,{"a":D});ck(cc.reachable_rank==4 and cc.rank==2)
    # All hidden directions of a cyclic cut return; no arbitrary truncation.
    delays=[]
    for n in range(2,9):
        A=tuple(tuple(int(i==(j+1)%n) for j in range(n)) for i in range(n))
        B=tuple((int(j==0),) for j in range(n));O=(tuple(int(j==0) for j in range(n)),)
        c=compile_model(B,O,{"cycle":A});ck(c.rank==n)
        z=c.prepare([1]);seen=[]
        for j in range(n):
            z=c.step(z,"cycle",[0]);seen.append(c.read(z).fractions()[0])
        ck(seen==[0]*(n-1)+[1]);delays.append(n)
    # Existing RIP views are admitted only if they descend the actual actions.
    b,o,acts=declare(((0,),(1,)),((0,1),),{"append":((0,1),(0,0))})
    minimal=compile_prepared(b,o,acts,retained_view=o)
    full=compile_prepared(b,o,acts,retained_view=geometric(b.target))
    ck((minimal.minimum_rank,minimal.rank,full.minimum_rank,full.rank)==(1,1,1,2))
    ck(compile_prepared(b,o,acts,retained_view=spectral(b.target)).rank==2)
    b,o,acts=declare(((0,),(1,)),((1,1),),{"append":((0,1),(0,0))})
    rejects(lambda:compile_prepared(b,o,acts,retained_view=o))
    counts.update({"view_admission":{"rank_one":1,"geometric_extra":2,"spectral_full":2,"nonclosed_rejected":True},
                   "raw_bypass_ranks":[1,2],"zero_rank":0,"emk_rank":2,"emk_words":4,
                   "nonlinear_feedback_prefixes":9,"linear_feedback_rank":2,"late_return_lengths":delays,
                   "negative_controls":6})
    return counts

def segments(series,cad):
    series=sorted(series);ck(len({t for t,_ in series})==len(series))
    seg=[]
    for t,v in series:
        if seg and not contiguous((seg[-1][0],t),cad):
            yield tuple(v for _,v in seg);seg=[]
        seg.append((t,v))
    if seg:yield tuple(v for _,v in seg)

def setup(unit,short):
    n=8
    A=tuple(tuple(int(j==i+1) for j in range(n)) for i in range(n))
    B=tuple((int(i==n-1),) for i in range(n))
    O=((0,)*7+(1,), (0,)*6+(-1,1)) if short else (
        (0,)*7+(1,), (1,)*8, (-1,)+(0,)*6+(1,), (0,)*4+(1,)*4)
    b,o,acts=declare(B,O,{"append":A},unit)
    c=compile_prepared(b,o,acts)
    if short:
        admitted=compile_prepared(b,o,acts,retained_view=o)
        ck(admitted.rank==2 and admitted.minimum_rank==2)
    else:rejects(lambda:compile_prepared(b,o,acts,retained_view=o))
    return c

def run_prepared(c,seq,d):
    out=[]
    for a in seq:
        z=c.prepare((Q(0),))
        for i,v in enumerate(a):
            z=c.step(z,"append",Vector((v,),d))
            if i>=7:out.append(c.read(z))
    return tuple(out)

def direct(seq,d,short):
    out=[]
    for a in seq:
        if short:
            # Best task-specific baseline, not a forced eight-coordinate FIFO.
            prev=0
            for i,v in enumerate(a):
                if i>=7:out.append(normalize((v,v-prev),d))
                prev=v
        else:
            w=deque(maxlen=8);s=0;tail=0
            for i,v in enumerate(a):
                if len(w)==8:s-=w[0]
                if len(w)>=4:tail-=w[-4]
                w.append(v);s+=v;tail+=v
                if i>=7:out.append(normalize((v,s,v-w[0],tail),d))
    return tuple(out)

def direct_window(seq,d,short):
    out=[]
    for a in seq:
        for i in range(7,len(a)):
            w=a[i-7:i+1]
            out.append(normalize((w[-1],w[-1]-w[-2]) if short else
                                 (w[-1],sum(w),w[-1]-w[0],sum(w[-4:])),d))
    return tuple(out)

def timed(fn,reps):
    t=[]
    for _ in range(reps):
        start=perf_counter_ns();result=fn();t.append(perf_counter_ns()-start)
    return result,int(median(t))

def dataset(spec,cache,reps):
    raw=load_rows(spec,cache);series,unit,cad,_=prepare(spec["id"],raw)
    groups=tuple(segments(series,cad));d=lcm(*(v.denominator for a in groups for v in a))
    seq=tuple(tuple(v.numerator*(d//v.denominator) for v in a) for a in groups)
    result={"rows":sum(map(len,seq)),"segments":len(seq),"windows":sum(max(0,len(a)-7) for a in seq),
            "unit":unit,"tasks":{}}
    times={}
    for name,short in (("rolling_four",False),("last_and_change",True)):
        c,compile_ns=timed(lambda:setup(unit,short),reps)
        ck(c.reachable_rank==8 and c.rank==(2 if short else 8))
        z,t=timed(lambda:run_prepared(c,seq,d),reps)
        v,baseline=timed(lambda:direct(seq,d,short),reps)
        w,window=timed(lambda:direct_window(seq,d,short),reps)
        ck(z==v==w and len(z)==result["windows"],"archive streaming mismatch")
        result["tasks"][name]={"reachable_rank":c.reachable_rank,"future_rank":c.rank,
          "instantaneous_view_future_closed":short,"matches":len(z),"digest":digest([(x.numerators,x.denominator) for x in z])}
        times[name]={"compile_ns":compile_ns,"prepared_ns":t,"direct_incremental_ns":baseline,
                     "direct_window_ns":window,"speedup_vs_best_direct":min(baseline,window)/t}
    return result,times

def main():
    p=ArgumentParser();p.add_argument("--cache",type=Path,default=Path(".representation-data"));p.add_argument("--write",action="store_true");a=p.parse_args()
    result={"schema":"RIP-0.2-prepared","source_manifest_sha256":hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),"algebra":algebra(),"datasets":{}}
    timing={"python":platform.python_version(),"scope":"median of 3 writing runs; normalized exact Vector outputs; same pinned input rows, no IO/parse; compile separate; specialized direct incremental and raw-window baselines","datasets":{}}
    for s in json.loads(MANIFEST.read_text()):
        result["datasets"][s["id"]],timing["datasets"][s["id"]]=dataset(s,a.cache,3 if a.write else 1)
        print(s["id"],result["datasets"][s["id"]]["windows"],flush=True)
    if a.write:
        CERT.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
        BENCH.write_text(json.dumps(timing,sort_keys=True,indent=2)+"\n")
    else:ck(result==json.loads(CERT.read_text()),"frozen prepared certificate mismatch")
    print("RIP-0.2 exact prepared replay PASS",digest(result),flush=True)
if __name__=="__main__":main()
