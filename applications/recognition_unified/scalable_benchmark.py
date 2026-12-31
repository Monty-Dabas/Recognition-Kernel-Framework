"""Same input, exact output, full norm/consistency gates, optimized conventional baselines.
Synthetic declared row-monomial workloads, not hardware energy measurements.
"""
from .scalable import compile_sparse,MonoKernel
from .scalable_replay import make,observation,check
from .fast import Vector,normalize
from fractions import Fraction as F
from math import lcm
from statistics import median
from time import perf_counter_ns
import argparse,json,tracemalloc,platform
from collections import defaultdict

def independent_kernel(rows,width):
    # Conventional sparse gather, same optimized integer execution, independently encoded.
    d=lcm(*(F(v).denominator for r in rows for j,v in r))
    return MonoKernel(width,d,tuple((-1,0) if not r else (r[0][0],int(F(r[0][1])*d)) for r in rows))

def conventional(n,S,E,A,C,L,reduced):
    """Independent optimized coordinate observability for the benchmark input class.
    All coordinates are installed, plus known redundant and zero channel.
    Full norm checked from every column. No acquisition cost omitted.
    """
    check(S==tuple(((i,1),) for i in range(n))+(((0,2),),()) and not C)
    for name,rows in A.items():
        squares=defaultdict(F)
        for row in rows:
            for j,v in row:squares[j]+=F(v)*F(v)
        check(max(squares.values(),default=F(0))<=L[name])
    if reduced:
        # Standard reachability on output dependency graph (independent DFS).
        seen=set();todo=[r[0][0] for r in E if r]
        while todo:
            j=todo.pop()
            if j in seen:continue
            seen.add(j)
            todo.extend(a[j][0][0] for a in A.values() if a[j] and a[j][0][0] not in seen)
        B=tuple(sorted(seen))
    else:B=tuple(range(n))
    idx={j:i for i,j in enumerate(B)}
    def row(r):return () if not r else ((idx[r[0][0]],r[0][1]),)
    acts={k:independent_kernel([row(a[j]) for j in B],len(B)) for k,a in A.items()}
    out=independent_kernel([row(r) for r in E],len(B))
    def acquire(y):
        x=Vector.from_values(y);p=x.numerators
        if len(p)!=n+2 or p[-2]!=2*p[0] or p[-1]!=0:raise ValueError("inconsistent observation")
        return normalize(tuple(p[j] for j in B),x.denominator)
    def advance(z,a):
        if a not in acts:raise ValueError("undeclared action")
        return acts[a].apply(z)
    return B,acquire,advance,lambda z:out.apply(z).fractions()

def work(n,connected,steps,repeats):
    args=make(n,connected)
    def compile_one(k):
        if k=="ure":return compile_sparse(n,*args)
        return conventional(n,*args,k=="reduced")
    kinds=("ure","full","reduced")
    times={k:[] for k in kinds};plans={}
    for rep in range(repeats):
        for k in kinds[rep%3:]+kinds[:rep%3]:
            t=perf_counter_ns();plans[k]=compile_one(k);times[k].append(perf_counter_ns()-t)
    p=plans["ure"];check(p.status=="PASS" and p.retained==plans["reduced"][0])
    x=tuple(F((i%19)-9,7) for i in range(n));y=observation(x)
    def replay(k):
        if k=="ure":acquire,advance,read=p.acquire,p.advance,p.read
        else:_,acquire,advance,read=plans[k]
        z=acquire(y);out=[]
        for t in range(steps):
            out.append(read(z));z=advance(z,"walk" if t%3 else "flip")
        return out
    ref=replay("full")
    for k in kinds:check(replay(k)==ref)
    # Both conventional and URE refuse an inconsistent acquisition.
    for k in kinds:
        acquire=p.acquire if k=="ure" else plans[k][1]
        try:acquire(y[:-1]+(F(1),))
        except ValueError:pass
        else:raise RuntimeError("baseline skipped consistency")
    rt={k:[] for k in kinds};mem={}
    for rep in range(repeats):
        for k in kinds[rep%3:]+kinds[:rep%3]:
            t=perf_counter_ns();replay(k);rt[k].append(perf_counter_ns()-t)
    for k in kinds:
        tracemalloc.start();replay(k);mem[k]=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
    return {"dimension":n,"connected_cycle":connected,"retained":len(p.retained),"steps":steps,"matched_scalar_outputs":sum(map(len,ref)),
      "compile_median_ns":{k:median(v) for k,v in times.items()},"acquire_update_read_median_ns":{k:median(v) for k,v in rt.items()},"replay_peak_python_bytes":mem}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--steps",type=int,default=100);ap.add_argument("--repeats",type=int,default=3);args=ap.parse_args()
    if args.steps<1 or args.repeats<1:raise ValueError("positive benchmark size")
    results=[work(n,c,args.steps,args.repeats) for n,c in ((1024,False),(4096,False),(8192,False),(1024,True))]
    print(json.dumps({"python":platform.python_version(),"machine":platform.machine(),"steps":args.steps,"repeats":args.repeats,"cases":results,"physical_joules_measured":False},indent=2,sort_keys=True))
if __name__=="__main__":main()
