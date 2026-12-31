"""Exact independent v0.3 replay and matched (non-normative) timings."""
import argparse
import hashlib
import json
import random
import statistics
import time
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
from .nonlinear import Hold, apply_rows, evaluate as direct_evaluate
from .adaptive_nonlinear import compile_adaptive,compile_memory
from .adaptive_nonlinear_replay import check,raises,var,plus,scale,evaluate,apply,rank,system
from .nonlinear_integer import IntVector,IntegerKernel,FastAdaptive,FastMemory
from .demand_nonlinear import compile_demand

HERE=Path(__file__).resolve().parent

# Deliberately independent direct substitution oracle: ordinary repeated
# multiplication, no frontier, sparse echelon, power squaring or compiled rows.
def oracle_pull(p,a,n):
    out={}
    for e,c in p.items():
        t={(0,)*n:Q(c)}
        for f,k in zip(a,e,strict=True):
            for _ in range(k):
                r={}
                for u,v in t.items():
                    for w,z in f.items():
                        key=tuple(i+j for i,j in zip(u,w,strict=True))
                        r[key]=r.get(key,Q(0))+v*z
                t=r
        out=plus(out,t)
    return out

def words(nodes,edges,node,h):
    yield from nodes[node][1]
    if h:
        for _,(i,j,a) in edges.items():
            if i==node:
                for p in words(nodes,edges,j,h-1):
                    yield oracle_pull(p,a,nodes[node][0])

def typed():
    x,y=var(2,0),var(2,1);u=var(1,0)
    nodes={'a':(2,[y,plus(x,y)]),'b':(1,[u]),'dead':(1,[u])}
    edges={'ab':('a','b',[plus(x,var(2,1,2))]),
           'ba':('b','a',[u,var(1,0,2)]),
           'aa':('a','a',[y,plus(x,y)]),
           'bb':('b','b',[plus(u,{(0,):Q(1,2)})]),
           'dead':('dead','dead',[var(1,0,2)])}
    return nodes,edges

def replay():
    c=dict(kernel=0,adaptive=0,repair=0,memory=0,rank=0,trajectory=0,negative=0,high_degree=0)
    def ck(ok,key):
        check(ok,key);c[key]+=1
    rng=random.Random(372)
    for width in (0,1,2,9,32):
        for _ in range(80):
            rows=tuple(tuple((rng.randrange(width),Q(rng.randint(-4,4),rng.randint(1,7)))
                      for _ in range(rng.randrange(9))) if width else () for _ in range(rng.randrange(8)))
            x=tuple(Q(rng.randint(-8,8),rng.randint(1,9)) for _ in range(width))
            z=IntVector.from_exact(x)
            k=IntegerKernel.compile(rows,width)
            ck(z.exact()==x and k.apply(z).exact()==apply_rows(rows,x),'kernel')
    for width in (1,4,32,1024):
        x=tuple(Q(i-4,7) for i in range(width))
        r=tuple(((i,(-1)**i),) for i in reversed(range(width)))+((),)
        ck(IntegerKernel.compile(r,width).apply(IntVector.from_exact(x)).exact()==apply_rows(r,x),'kernel')
    for m in (2,3,5,8):
        fs,actions=system(m);p=compile_adaptive(2*m,[fs[0]],actions,2)
        f=FastAdaptive.compile(p);d=len(p.layers)-1
        mm=compile_memory(p);fm=FastMemory.compile(mm)
        cm=compile_memory(p,coherent_only=True);fc=FastMemory.compile(cm)
        for seed in range(-2,3):
            x=tuple(Q(i+seed,3) for i in range(2*m))
            for word in product(actions,repeat=5):
                a=p.encode(x,d);b=f.encode(x,d);z=mm.encode(a.values);w=fm.encode(a.values)
                s=cm.seed((Q(seed,3),));t=fc.seed((Q(seed,3),))
                for label in word:
                    a=p.advance(a,label);b=f.advance(b,label)
                    ck(a.values==b.values.exact() and p.read(a)==f.read(b),'adaptive')
                    z=mm.advance(z,label);w=fm.advance(w,label)
                    s=cm.advance(s,label);t=fc.advance(t,label)
                    ck(z==w.exact() and s==t.exact() and fm.read(w)==z[:mm.cut_width],'memory')
            a=p.encode(x,0);b=f.encode(x,0);target=min(1,d)
            offers=[(dict(v),2) for v in p.basis[p.width(0):p.width(target)]]
            offers += [(scale(v,2),1) for v,_ in offers.copy()]
            ot=p.plan_repair(a,target,offers);nr=f.compile_repair(0,target,offers);nt=f.bind_repair(b,nr)
            readings=tuple(evaluate(offers[i][0],x) for i in ot.chosen)
            r=f.complete_repair(b,nt,readings)
            ck(nt.chosen==ot.chosen and nt.cost==ot.cost and nt.extra_rank==ot.extra_rank,'repair')
            ck(r.values.exact()==p.complete_repair(a,ot,readings).values,'repair')
            ck(f.drop(r,0).values==b.values,'repair')
            ck(raises(ValueError,lambda:f.complete_repair(f.encode(x,0),nt,readings)),'negative')
        ck(raises(ValueError,lambda:fc.encode((1,)*p.rank)),'negative')
    # Rectangular, noncommuting, genuine nonlinear typed graph. Verify every
    # compiled layer against an independent full legal-word row-rank oracle.
    nodes,edges=typed();p=compile_demand(nodes,edges,4,starts=['a','b'])
    ck(all(l.node!='dead' for l in p.layers),'negative')
    for l in p.layers:
        ps=list(words(nodes,edges,l.node,l.horizon))
        ck(l.rank==rank(ps)==rank(ps+[dict(q) for q in l.basis]),'rank')
    def visit(b,x):
        ck(p.read(b)==tuple(evaluate(q,x) for q in nodes[b.node][1]),'trajectory')
        if b.remaining:
            for label,(i,j,a) in edges.items():
                if i==b.node:
                    visit(p.advance(b,label),apply(a,x))
        else:
            ck(raises(Hold,lambda:p.advance(b,'aa')),'negative')
    for i in ('a','b'):
        for seed in range(-3,4):
            x=tuple(Q(seed+k,3) for k in range(nodes[i][0]))
            visit(p.encode(i,x),x)
    ck(raises(ValueError,lambda:p.advance(p.encode('a',[1,2]),'ba')),'negative')
    ck(raises(Hold,lambda:p.encode('dead',[1])),'negative')
    ck(raises(ValueError,lambda:p.encode('a',[1.0,2])),'negative')
    ck(raises(ValueError,lambda:p.read(compile_demand(nodes,edges,1).encode('a',[1,2]))),'negative')
    # Expanding degree, but only one new independent monomial per step.
    nodes={'x':(1,[var(1,0)])};edges={'s':('x','x',[var(1,0,2)])}
    p=compile_demand(nodes,edges,20)
    for h in range(21):
        l=p.layer('x',h)
        ck(l.rank==h+1 and {e[0] for v in l.basis for e,_ in v}=={2**k for k in range(h+1)},'high_degree')
    for seed in (Q(-2,3),Q(3,2),Q(0),Q(1),Q(-1)):
        b=p.encode('x',[seed],8);x=seed
        for _ in range(8):
            ck(p.read(b)==(x,),'trajectory');b=p.advance(b,'s');x=x*x
        ck(p.read(b)==(x,),'trajectory')
    b=p.encode('x',[-1])
    for i in range(21):
        ck(p.read(b)==(Q(-1 if i==0 else 1),),'high_degree')
        if i<20:b=p.advance(b,'s')
    for error,fn in [
        (Hold,lambda:compile_adaptive(1,[var(1,0)],{'s':(var(1,0,2),)},12)),
        (Hold,lambda:compile_demand(nodes,edges,20,max_degree=100)),
        (Hold,lambda:p.encode('x',[2])),
        (Hold,lambda:p.advance(b,'s')),
        (ValueError,lambda:IntegerKernel.compile([[(0,1)]],0)),
        (ValueError,lambda:IntVector.from_exact([0.1])),
        (ValueError,lambda:IntVector.make([1],0)),
    ]: ck(raises(error,fn),'negative')
    # Rank zero targets and empty action graph.
    p=compile_demand({'z':(1,[{}])},{},2)
    ck(p.layer('z',2).rank==0 and p.read(p.encode('z',[4]))==(Q(0),),'rank')
    return c

def benchmark(steps=64,repeats=5):
    # Matched 64 physical variables, exactly the same state and output
    # sequence at every step. Compile and end-to-end execute separately.
    n=64;fs,actions=system(n//2,False);x=tuple(Q(i-5,3) for i in range(n))
    t=time.perf_counter();p=compile_adaptive(n,[fs[0]],actions,2);tc=time.perf_counter()-t
    t=time.perf_counter();m=compile_memory(p);mc=time.perf_counter()-t
    t=time.perf_counter();f=FastMemory.compile(m);fc=time.perf_counter()-t
    def old():
        z=m.encode(p.encode(x,len(p.layers)-1).values);out=[]
        for _ in range(steps):
            z=m.advance(z,'forward');out.append(z[:1])
        return out
    def fast():
        z=f.encode(p.encode(x,len(p.layers)-1).values);out=[]
        for _ in range(steps):
            z=f.advance(z,'forward');out.append(f.read(z))
        return out
    def direct():
        z=x;out=[]
        for _ in range(steps):
            z=tuple(direct_evaluate(q,z) for q in actions['forward']);out.append((direct_evaluate(fs[0],z),))
        return out
    def specialized():
        z=tuple(x[i+32]+x[i]*x[i] for i in range(32))
        return [(z[i%32],) for i in range(1,steps+1)]
    def timed(fns):
        expected=next(iter(fns.values()))(); result={}
        for name,fn in fns.items():
            times=[]
            for _ in range(repeats):
                start=time.perf_counter();out=fn();times.append(1000*(time.perf_counter()-start))
                check(out==expected,'matched benchmark '+name)
            result[name]=round(statistics.median(times),6)
        return result
    # Warm data plane: both start from the same acquired exact feature chain.
    z0=m.encode(p.encode(x,len(p.layers)-1).values);w0=IntVector.from_exact(z0)
    def old_warm():
        z=z0;out=[]
        for _ in range(steps):
            z=m.advance(z,'forward');out.append(z[:1])
        return out
    def fast_warm():
        z=w0;out=[]
        for _ in range(steps):
            z=f.advance(z,'forward');out.append(f.read(z))
        return out
    # Matched cached repair (same chosen offers, source snapshot and readings).
    fa=FastAdaptive.compile(p);a=p.encode(x,0);b=fa.encode(x,0)
    offers=[(scale(dict(v),2),1) for v in p.basis[p.width(0):p.width(1)]]
    ar=p.compile_repair(0,1,offers);br=fa.compile_repair(0,1,offers)
    readings=tuple(evaluate(offers[i][0],x) for i in ar.chosen)
    def old_repair():
        out=[]
        for _ in range(steps):
            r=p.complete_repair(a,p.bind_repair(a,ar),readings);out.append(r.values)
        return out
    def fast_repair():
        out=[]
        for _ in range(steps):
            r=fa.complete_repair(b,fa.bind_repair(b,br),readings);out.append(r.values.exact())
        return out
    # Demand-only example with actual expanding nonlinear degrees (safe horizon).
    h=min(steps,8)
    nd={'x':(1,[var(1,0)])};ed={'s':('x','x',[var(1,0,2)])}
    t=time.perf_counter();dp=compile_demand(nd,ed,h);dc=time.perf_counter()-t
    def demand_integer():
        b=dp.encode('x',[Q(2,3)]);out=[]
        for _ in range(h):
            b=dp.advance(b,'s');out.append(dp.read(b))
        return out
    def demand_fraction():
        l=dp.layer('x',h);z=dp.encode('x',[Q(2,3)]).values.exact();out=[]
        for i in range(h):
            z=apply_rows(l.transitions[0].rows,z);l=dp.layer('x',h-i-1)
            out.append(apply_rows(l.outputs,z))
        return out
    def square_direct():
        x=Q(2,3);out=[]
        for _ in range(h):
            x=x*x;out.append((x,))
        return out
    # 1024-coordinate exact sparse plane (not a 1024-physical-variable
    # polynomial compilation). Verify final full vector and all readbacks.
    width=1024;ns=min(steps,16)
    rr=tuple((((i+1)%width,Q((-1)**i)),) for i in range(width))
    kk=IntegerKernel.compile(rr,width);zz=tuple(Q(i-2,3) for i in range(width))
    vv=IntVector.from_exact(zz)
    def wide_fraction():
        z=zz;out=[]
        for _ in range(ns):
            z=apply_rows(rr,z);out.append(z[:1])
        return out+[z]
    def wide_integer():
        z=vv;out=[]
        for _ in range(ns):
            z=kk.apply(z);out.append(z.prefix(1).exact())
        return out+[z.exact()]
    def wide_specialized():
        z=zz;out=[]
        for _ in range(ns):
            z=tuple(z[(i+1)%width] if i%2==0 else -z[(i+1)%width] for i in range(width))
            out.append(z[:1])
        return out+[z]
    return {'steps':steps,'repeats':repeats,'physical_variables':n,'memory_width':m.cut_width+m.memory_rank,
            'compile_ms':{k:round(v*1000,6) for k,v in [('adaptive',tc),('memory',mc),('integer',fc),('demand',dc)]},
            'matched_median_ms':timed({'v02_fraction':old,'v03_integer':fast,'direct_full':direct,'hand_specialized':specialized}),
            'warm_median_ms':timed({'fraction':old_warm,'integer':fast_warm}),
            'cached_repair_median_ms':timed({'fraction':old_repair,'integer':fast_repair}),
            'wide_width':width,'wide_steps':ns,'wide_median_ms':timed({'fraction_rows':wide_fraction,'integer_rows':wide_integer,'specialized':wide_specialized}),
            'demand_horizon':h,'demand_median_ms':timed({'fraction_same_rows':demand_fraction,'integer_same_rows':demand_integer,'direct_square':square_direct})}

def certificate():
    counts=replay()
    return {'schema':'nonlinear-demand-v0.3','checks':counts,'total':sum(counts.values()),
            'sha256':{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in
                       ('nonlinear.py','adaptive_nonlinear.py','nonlinear_integer.py','demand_nonlinear.py','demand_nonlinear_replay.py')}}
def main():
    p=argparse.ArgumentParser();p.add_argument('--verify',action='store_true');p.add_argument('--benchmark',action='store_true')
    p.add_argument('--steps',type=int,default=64);p.add_argument('--repeats',type=int,default=5);a=p.parse_args()
    if a.benchmark:
        print(json.dumps(benchmark(a.steps,a.repeats),indent=2));return
    c=certificate()
    if a.verify: check(c==json.loads((HERE/'demand_nonlinear_certificate.json').read_text()),'frozen certificate drift')
    print(json.dumps(c,indent=2,sort_keys=True))
if __name__=='__main__':main()
