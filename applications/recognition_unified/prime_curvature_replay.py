"""PRCL exact certificate: formal jets, actual critical-line rational intervals,
and proof-resource comparison. No numerical zeta or claimed Millennium solution."""
import argparse
import hashlib
import json
import random
import statistics
import time
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from dataclasses import replace
from .nonlinear import Hold
from .complexity import solve
from .prime_curvature import (compile_prime_curvature,prime_label,prime_intervals,
                              critical_line_bounds,prime_observe,first_primes,describe_projector)

HERE=Path(__file__).resolve().parent

def check(ok,msg):
    if not ok:raise AssertionError(msg)

def raises(err,fn):
    try:fn()
    except err:return True
    return False

def independent(v,f,w,l):
    """Direct truth table and independent weight / log-moment formula."""
    out=[Q(0)]*3;count=0
    for bits in product((False,True),repeat=len(v)):
        chosen={x if b else -x for x,b in zip(v,bits,strict=True)}
        if not all(any(z in chosen for z in c) for c in f):continue
        count+=1;a=w[0];b=l[0]
        for i,x in enumerate(bits,1):
            if x:a*=w[i];b+=l[i]
        out[0]+=a;out[1]+=a*b;out[2]+=a*b*b
    return tuple(out),count

def replay():
    c=dict(formal=0,sign=0,interval=0,labels=0,source=0,projector=0,negative=0)
    def ck(ok,key):
        check(ok,key);c[key]+=1
    rng=random.Random(20261231)
    pool=[(1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2)]
    cases=[((1,2),tuple(a for i,a in enumerate(pool) if mask>>i&1)) for mask in range(256)]
    for _ in range(192):
        n=rng.randrange(1,7);v=tuple(range(1,n+1))
        f=tuple(tuple(rng.choice(v)*rng.choice((-1,1)) for _ in range(rng.randrange(0,5)))
                  for _ in range(rng.randrange(0,10)))
        cases.append((v,f))
    cases += [((),()),((),((),)),((9,2,5),((9,9,2),(-9,2),(5,-5)))]
    for v,f in cases:
        k=len(v)+1
        w=tuple(Q(rng.randrange(-5,6),rng.randrange(1,6)) for _ in range(k))
        l=tuple(Q(rng.randrange(-5,6),rng.randrange(1,6)) for _ in range(k))
        expected,count=independent(v,f,w,l)
        projector=describe_projector(v,f);popcount=0
        for bits in product((-1,1),repeat=len(v)):
            a=tuple(x*b for x,b in zip(v,bits,strict=True))
            actual=projector.diagonal_entry(a)
            ck(actual==int(all(any(j in a for j in clause) for clause in f)),'projector')
            popcount+=actual
        ck(popcount==count,'projector')
        for mode in ('ordered','adaptive'):
            p=compile_prime_curvature(v,f,mode=mode)
            ck(p.formal_moments(w,l)==expected,'formal')
            ck(p.proof.count==count and p.positive()==(bool(count),)*3,'sign')
    for n in range(0,11):
        v=tuple(range(1,n+1));labels=set()
        for bits in product((-1,1),repeat=n):
            a=tuple(b*x for b,x in zip(bits,v,strict=True))
            y=prime_label(v,a)
            ck(y%2==0 and y not in labels,'labels');labels.add(y)
        ck(len(labels)==1<<n,'labels')
    # Exact critical-line enclosures compared with a distinct truth-table
    # computation at the rational enclosure endpoints; nested refinement.
    for v,f in cases[::19]:
        p=compile_prime_curvature(v,f)
        last=None
        for precision,terms in ((12,5),(24,9),(36,15)):
            bounds=critical_line_bounds(p,precision=precision,terms=terms)
            data=tuple(prime_intervals(x,precision=precision,terms=terms) for x in p.primes)
            w0=tuple(w[0] for w,l in data);w1=tuple(w[1] for w,l in data)
            l0=tuple(l[0] for w,l in data);l1=tuple(l[1] for w,l in data)
            for prime,(a,b),(u,z) in ((prime,*d) for prime,d in zip(p.primes,data,strict=True)):
                ck(0<a<=b and a*a*prime<=1<=b*b*prime and 0<u<=z,'interval')
            a,_=independent(v,f,w0,l0);b,_=independent(v,f,w1,l1)
            ck(bounds==tuple(zip(a,b,strict=True)),'interval')
            ck((bounds[2][0]>0)==bool(p.proof.count) and (bounds[2][1]==0)==(p.proof.count==0),'interval')
            if last is not None:ck(all(x<=u<=z<=y for (x,y),(u,z) in zip(last,bounds,strict=True)),'interval')
            last=bounds
    # All-false solution: without anchor, log moment vanishes; anchor recovers.
    p=compile_prime_curvature((1,2),[(-1,),(-2,)])
    ck(p.formal_moments([1,1,1],[0,1,1])[2]==0,'sign')
    ck(p.positive()[2] and critical_line_bounds(p)[2][0]>0,'sign')
    v=(1,2);f=[(1,2),(-1,2)]
    r=prime_observe(v,f)
    ck(r['status']=='SAT' and r['model_count']==2 and r['prime_label']==prime_label(v,r['witness']),'source')
    r=prime_observe((1,),[(1,),(-1,)])
    ck(r['status']=='UNSAT' and r['prime_label'] is None and r['curvature'].positive()==(False,False,False),'source')
    r=solve(v,f)
    bad=replace(r,nodes=r.nodes[:-1]+(replace(r.nodes[-1],count=r.count+1),))
    ck(raises(ValueError,lambda:compile_prime_curvature(v,f,proof=bad)),'negative')
    ck(raises(Hold,lambda:compile_prime_curvature(tuple(range(1,33)),[])),'negative')
    ck(raises(Hold,lambda:compile_prime_curvature(v,f,max_nodes=5)),'negative')
    ck(raises(ValueError,lambda:prime_intervals(2,precision=0)),'negative')
    ck(raises(ValueError,lambda:prime_label(v,[1,1])),'negative')
    return c

def pair_problem(m):
    return tuple(x for i in range(1,m+1) for x in (i,m+i)),tuple((-i,m+i) for i in range(1,m+1))

def benchmark(m=7,repeats=3):
    v,f=pair_problem(m);k=len(v)+1
    w=tuple(Q(1,i+2) for i in range(k));l=tuple(Q(i+1) for i in range(k))
    expected,count=independent(v,f,w,l)
    ordered=compile_prime_curvature(v,f,mode='ordered')
    adaptive=compile_prime_curvature(v,f)
    # Conventional factorized numeric moment multiplication for known pairs
    # (independent code): allowed assignments 00,01,11, then multiply jets.
    def conventional():
        a,b,c=w[0],w[0]*l[0],w[0]*l[0]**2
        for i in range(m):
            ii=2*i+1;jj=ii+1
            z=[(Q(1),Q(0)),(w[jj],l[jj]),(w[ii]*w[jj],l[ii]+l[jj])]
            aa=sum((u for u,x in z),Q(0));bb=sum((u*x for u,x in z),Q(0));cc=sum((u*x*x for u,x in z),Q(0))
            a,b,c=a*aa,a*bb+b*aa,a*cc+2*b*bb+c*aa
        return a,b,c
    def ms(fn,target):
        tt=[]
        for _ in range(repeats):
            start=time.perf_counter();res=fn();tt.append((time.perf_counter()-start)*1000)
            check(res==target,'matched moment output')
        return round(statistics.median(tt),6)
    return {'pairs':m,'variables':len(v),'repeats':repeats,'model_count':count,
            'proof_nodes':{'ordered':len(ordered.proof.nodes),'adaptive':len(adaptive.proof.nodes)},
            'moment_dag_nodes':{'ordered':ordered.nodes,'adaptive':adaptive.nodes},
            'rational_surrogate_median_ms':{
                'ordered_compile_verify_evaluate':ms(lambda:compile_prime_curvature(v,f,mode='ordered').formal_moments(w,l),expected),
                'adaptive_compile_verify_evaluate':ms(lambda:compile_prime_curvature(v,f).formal_moments(w,l),expected),
                'warm_adaptive_evaluate':ms(lambda:adaptive.formal_moments(w,l),expected),
                'direct_assignment_enumeration':ms(lambda:independent(v,f,w,l)[0],expected),
                'conventional_factorized':ms(conventional,expected)},
            'actual_critical_line_rational_bounds':{
                'precision_bits':24,'log_terms':12,
                'verified_positive':adaptive.positive()[2],
                'median_ms':ms(lambda:critical_line_bounds(adaptive),critical_line_bounds(adaptive))}}

def certificate():
    c=replay();fs=('nonlinear.py','demand_nonlinear.py','compositional.py','complexity.py',
                   'prime_curvature.py','prime_curvature_replay.py')
    return {'schema':'PRCL-1','checks':c,'total':sum(c.values()),
            'sha256':{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in fs}}
def main():
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--benchmark',action='store_true')
    a.add_argument('--pairs',type=int,default=7);a.add_argument('--repeats',type=int,default=3);p=a.parse_args()
    if p.benchmark:print(json.dumps(benchmark(p.pairs,p.repeats),indent=2));return
    c=certificate()
    if p.verify:check(c==json.loads((HERE/'prime_curvature_certificate.json').read_text()),'frozen certificate')
    print(json.dumps(c,indent=2,sort_keys=True))
if __name__=='__main__':main()
