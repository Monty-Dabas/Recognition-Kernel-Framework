"""DSC exact checks, portable proof and matched baselines."""
import argparse
import hashlib
import json
import random
import statistics
import time
from dataclasses import asdict,replace
from itertools import combinations
from pathlib import Path
from .nonlinear import Hold
from .complexity import solve,verify
from .zero_recognition import solve_zero,verify_zero,subspace,Step
from .zero_recognition_replay import brute,parity_or,pigeonhole,xor_cnf
from .decision_seam import (solve_seam,verify_seam,decision_report,basis,
    checked_intersection,Prep,Cut,Node,Result)

HERE=Path(__file__).resolve().parent
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def rejects(error,fn):
    try:fn()
    except error:return True
    return False

def chain(n,parity=False):
    v=tuple(range(1,n+1))
    if parity:
        if n%2:raise ValueError("even n")
        f=tuple(c for i in range(1,n-2,2) for c in parity_or(tuple(range(i,i+4))))
    else:f=tuple((i,i+1) for i in range(1,n))
    return v,f

def chain_count(n,parity=False):
    # Independent ordinary two-state recurrence: last logical bit false/true.
    # Each parity group has two preimages per logical value.
    m=n//2 if parity else n
    a,b=0,1
    for _ in range(m):a,b=b,a+b
    return (a+b)<<(m if parity else 0)

def example():
    v,f=chain(8,True)
    return asdict(solve_seam(v,f))

def decode(j):
    s=j["prep"]
    p=Prep(tuple(Step(**x) for x in s["steps"]),s["contradiction"],s["x"],tuple(s["columns"]))
    cs=tuple(Cut(tuple(c["rows"]),tuple(c["truth"])) for c in j["cuts"])
    ns=tuple(Node(n["leaf"],n["left"],n["right"],tuple(n["span"]),tuple(n["boundary"]),
        tuple(tuple(x) for x in n["table"])) for n in j["nodes"])
    return Result(tuple(j["variables"]),tuple(map(tuple,j["clauses"])),p,cs,ns,j["root"],j["width"],
        j["global_rank"],j["pairs"],j["decision_only"],j["satisfiable"],j["count"],
        tuple(j["witness"]) if j["witness"] is not None else None)

def replay():
    stats={}
    def check(ok,key):
        ck(ok,key);stats[key]=stats.get(key,0)+1
    rng=random.Random(270101)
    pool=[(1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2)]
    cases=[((1,2),tuple(q for i,q in enumerate(pool) if mask>>i&1)) for mask in range(256)]
    for _ in range(300):
        n=rng.randrange(1,8);v=tuple(range(1,n+1))
        f=tuple(tuple(rng.choice(v)*rng.choice((-1,1)) for _ in range(rng.randrange(0,5)))
                for _ in range(rng.randrange(0,13)))
        cases.append((v,f))
    cases += [((),()),((),((),)),((9,3,10,2),((9,9,3),(-9,3),(2,-2))),
              pigeonhole(3,2),chain(8),chain(8,True)]
    # Nontrivial coupled parity factors with arbitrary overlapping scopes.
    for _ in range(100):
        v=tuple(range(1,9));f=[]
        for _ in range(5):
            q=tuple(rng.sample(v,4))
            f.extend(parity_or(q))
        if rng.randrange(2):f.extend(xor_cnf(tuple(rng.sample(v,3)),rng.randrange(2)))
        cases.append((v,tuple(f)))
    for v,f in cases:
        expected=brute(v,f);p=solve_seam(v,f);s=solve_seam(v,f,decision_only=True)
        check(p.count==expected and p.satisfiable==bool(expected),'count')
        check(verify_seam(v,f,p)==expected,'count_certificate')
        check(s.count is None and s.satisfiable==bool(expected),'decision')
        check(verify_seam(v,f,s)==bool(expected),'decision_certificate')
        q=solve(v,f);check(verify(v,f,q)==expected,'RCE')
        if p.cuts:
            order=list(range(len(p.cuts)));rng.shuffle(order)
            q=solve_seam(v,f,order=order)
            check(verify_seam(v,f,q)==expected,'permuted')
    # Independent explicit subspace intersection oracle.
    for _ in range(400):
        d=rng.randrange(1,7)
        a=tuple(rng.randrange(1<<d) for _ in range(rng.randrange(8)))
        b=tuple(rng.randrange(1<<d) for _ in range(rng.randrange(8)))
        check(subspace(checked_intersection(a,b,d))==subspace(a)&subspace(b),'intersection')
    cap=[]
    for parity in (False,True):
        for n in (16,32,64,128,256):
            v,f=chain(n,parity);p=solve_seam(v,f);s=solve_seam(v,f,decision_only=True)
            val=chain_count(n,parity)
            check(p.global_rank==n//2 if parity else p.global_rank==n,'capacity_rank')
            check(p.width==2 and not p.prep.steps and p.pairs<=16*len(p.cuts),'capacity_width')
            check(p.count==val and verify_seam(v,f,p)==val,'capacity_count')
            check(s.count is None and verify_seam(v,f,s) is True,'capacity_decision')
            if p.global_rank>18:check(rejects(Hold,lambda:solve_zero(v,f)),'global_rank_hold')
            cap.append(dict(n=n,parity=parity,rank=p.global_rank,width=p.width,
                            factors=len(p.cuts),pairs=p.pairs,entries=sum(len(t.table) for t in p.nodes),count=val))
    v,f=chain(8,True);p=solve_seam(v,f)
    check(rejects(Hold,lambda:solve_seam(v,f,max_width=0)),'negative')
    check(rejects(ValueError,lambda:solve_seam(v,f,order=[0]*len(p.cuts))),'negative')
    check(rejects(ValueError,lambda:verify_seam(v,f,replace(p,count=p.count+1))),'negative')
    check(rejects(ValueError,lambda:verify_seam(v,f,replace(p,witness=tuple(-v for v in v)))),'negative')
    nde=p.nodes[0]
    check(rejects(ValueError,lambda:verify_seam(v,f,replace(p,nodes=(replace(nde,boundary=()),)+p.nodes[1:]))),'negative')
    check(rejects(ValueError,lambda:verify_seam(v,f,replace(p,nodes=(replace(nde,table=()),)+p.nodes[1:]))),'negative')
    check(rejects(ValueError,lambda:verify_seam(v,f,replace(p,cuts=(replace(p.cuts[0],truth=()),)+p.cuts[1:]))),'negative')
    check(rejects(ValueError,lambda:verify_seam(v,f,replace(p,prep=replace(p.prep,contradiction=0)))),'negative')
    check(decision_report(v,f)['curvature_positive'] is True,'report')
    # Small unsatisfiable nonlinear case: no affine contradiction.
    v,f=pigeonhole(3,2);p=solve_seam(v,f,decision_only=True)
    check(p.prep.contradiction is None and verify_seam(v,f,p) is False,'nonlinear_unsat')
    check(decision_report(v,f)['curvature_positive'] is False,'report')
    # Complete graph lower bound for every balanced edge cut (n=4,5)
    # and fixed-seed balanced edge cuts (larger n).
    for n in (4,5,6,8,10):
        es=tuple(combinations(range(n),2));m=len(es)
        subsets=(r for k in range((m+2)//3,2*m//3+1) for r in combinations(es,k)) if n<=5 else (
            tuple(rng.sample(es,rng.randrange((m+2)//3,2*m//3+1))) for _ in range(100))
        for r in subsets:
            b=set(es)-set(r);a0={i for e in r for i in e};b0={i for e in b for i in e}
            w=len(a0&b0)
            rows=checked_intersection(tuple(1<<i for i in sorted(a0)),tuple(1<<i for i in sorted(b0)),n)
            check(len(rows)==w and 3*w*(w-1)>=n*(n-1),'dense_obstruction')
    j=json.loads((HERE/'decision_seam_example.json').read_text())
    p=decode(j)
    check(json.loads(json.dumps(example()))==j and verify_seam(p.variables,p.clauses,p)==chain_count(8,True),'frozen_proof')
    return stats,cap

def benchmark(repeats=5):
    def med(fn,expected):
        samples=[]
        for _ in range(repeats):
            t=time.perf_counter_ns();result=fn();samples.append((time.perf_counter_ns()-t)/1e6)
            ck(result==expected,'benchmark exact count')
        return round(statistics.median(samples),6)
    results=[]
    for n,parity in ((16,False),(16,True),(64,False),(64,True),(256,False),(256,True)):
        v,f=chain(n,parity);val=chain_count(n,parity);p=solve_seam(v,f)
        times={'DSC_count_build':med(lambda:solve_seam(v,f).count,val),
               'DSC_count_verify':med(lambda:verify_seam(v,f,p),val),
               'conventional_known_chain_count':med(lambda:chain_count(n,parity),val)}
        rce_status='NOT_RUN'
        if n<=64:
            try:
                q=solve(v,f)
                times['RCE_count_build']=med(lambda:solve(v,f).count,val)
                times['RCE_count_verify']=med(lambda:verify(v,f,q),val)
                rce_status='EXACT'
            except Hold as ex:rce_status='HOLD: '+str(ex)
        if n==16:
            q=solve_zero(v,f);times['NZR_count_build']=med(lambda:solve_zero(v,f).count,val)
            times['NZR_count_verify']=med(lambda:verify_zero(v,f,q),val)
            times['brute_truth_count']=med(lambda:brute(v,f),val)
        results.append(dict(n=n,parity=parity,rank=p.global_rank,width=p.width,pairs=p.pairs,count=val,rce_status=rce_status,median_ms=times))
    return dict(repeats=repeats,results=results)

def certificate():
    checks,cap=replay()
    fs=('nonlinear.py','nonlinear_integer.py','demand_nonlinear.py','compositional.py','complexity.py',
        'prime_curvature.py','zero_recognition.py','zero_recognition_replay.py','decision_seam.py',
        'decision_seam_replay.py','decision_seam_example.json','DECISION_SEAM_COMPRESSION.md')
    return dict(schema='DSC-1',checks=checks,total=sum(checks.values()),capacity=cap,
        sha256={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in fs})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--benchmark',action='store_true')
    a.add_argument('--repeats',type=int,default=3);x=a.parse_args()
    if x.benchmark:print(json.dumps(benchmark(x.repeats),indent=2))
    else:
        c=certificate()
        if x.verify:ck(c==json.loads((HERE/'decision_seam_certificate.json').read_text()),'frozen certificate')
        print(json.dumps(c,indent=2,sort_keys=True))
