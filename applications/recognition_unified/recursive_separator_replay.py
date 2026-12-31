"""Exact recursive-interface replay, falsification controls and matched counts."""
import argparse,hashlib,json,random,statistics,time
from dataclasses import asdict,replace
from fractions import Fraction
from functools import lru_cache
from itertools import combinations,product
from math import prod
from pathlib import Path
from .complexity import solve,verify
from .nonlinear import Hold
from .weighted_memory import Table,Bucket,Block
from .dynamic_weighted import Reduction,solve_dynamic,verify_dynamic
from .recursive_separator import (GraphProof,RecursiveProof,Separator,Budget,
    _run_graph,_transfer,_interface,solve_recursive,verify_recursive,recursive_report)
from .weighted_memory_replay import graph_cnf,direct_graph
from .zero_recognition_replay import brute,pigeonhole,parity_or
from .dynamic_weighted_replay import ck,rejects,_adj,_after

HERE=Path(__file__).resolve().parent

def given_graph_count(n,edges,weights):
    """Conventional include/exclude with component split and bitmask cache.
    Supplied weighted graph; does not discover profiles from original CNF."""
    adj=[0]*n
    for i,j in edges:adj[i]|=1<<j;adj[j]|=1<<i
    def ids(mask):
        while mask:
            a=mask&-mask;yield a.bit_length()-1;mask^=a
    @lru_cache(None)
    def rec(mask):
        if not mask:return 1
        part=0;todo=mask&-mask
        while todo:
            part|=todo
            todo=__import__('functools').reduce(int.__or__,(adj[j] for j in ids(todo)),0)&mask&~part
        if part!=mask:return rec(part)*rec(mask^part)
        i=max(ids(mask),key=lambda j:(adj[j]&mask).bit_count())
        other=mask^(1<<i);neighbors=adj[i]&other
        a,b=weights[i]
        return a*rec(other)+b*prod(weights[j][0] for j in ids(neighbors))*rec(other&~neighbors)
    return rec((1<<n)-1)

def family(m,kind,k=1):
    size=3 if kind=='triple' else 5
    E=list(combinations(range(m),2))
    for i in range(m):
        r=tuple(range(m+size*i,m+size*i+size))
        E.append((i,r[0]));E.extend((r[j],r[(j+1)%size]) for j in range(size))
        if kind!='single':E.append(((i+1)%m,r[1]))
        if kind=='triple':E.append(((i+2)%m,r[2]))
    n=m*(size+1)
    if k==1:v=tuple(range(1,n+1));f=tuple((i+1,j+1) for i,j in E);w=(1,1)
    else:
        mask=0b0111 if k==2 else 0x1b7d
        v,f,_=graph_cnf(n,E,k=k,masks=(mask,)*n);w=(mask.bit_count(),(1<<k)-mask.bit_count())
    return v,f,tuple(E),(w,)*n

def expected(m,kind,w):
    a,b=w
    # Independently count C5 by size of independent set: 1,5,5.
    A=a**5+5*a**4*b+5*a**3*b*b
    # If one attachment is blocked, count path4: 1,4,3.
    B=a*(a**4+4*a**3*b+3*a*a*b*b)
    t=1 if kind=='single' else 2
    return a**m*A**m+m*a**(m-1)*b*B**t*A**(m-t)

def meta(p):
    seps=[];reductions=0;buckets=0;nodes=0;depth=0
    def visit(q,d):
        nonlocal reductions,buckets,nodes,depth
        nodes+=1;depth=max(depth,d);buckets+=len(q.buckets)
        for s in q.steps:
            if isinstance(s,Separator):
                seps.append(len(s.boundary))
                for ch in s.children:visit(ch,d+1)
            else:reductions+=1
    visit(p.graph,1)
    return dict(separators=len(seps),pair_interfaces=seps.count(2),single_interfaces=seps.count(1),
                proof_nodes=nodes,depth=depth,reductions=reductions,total_buckets=buckets,root_buckets=len(p.graph.buckets))

def decode(j):
    def table(x):return Table(tuple(x['scope']),tuple(x['values']))
    def buckets(x):return tuple(Bucket(t['variable'],table(t['marginal'])) for t in x)
    def node(x):
        if x is None:return None
        def step(a):
            if 'kind' in a:return Reduction(a['kind'],tuple(a['group']),tuple(a['boundary']),tuple(map(tuple,a['updates'])),tuple(a['scale']))
            return Separator(tuple(a['region']),tuple(a['boundary']),tuple(node(c) for c in a['children']),tuple(map(tuple,a['updates'])),tuple(a['scale']))
        return GraphProof(tuple(step(a) for a in x['steps']),buckets(x['buckets']),tuple(x['scale']),x['count'],
            tuple(map(tuple,x['witness'])) if x['witness'] is not None else None)
    return RecursiveProof(tuple(j['variables']),tuple(map(tuple,j['clauses'])),
        tuple(Block(tuple(b['variables']),tuple(b['labels']),tuple(b['reps']),tuple(b['weights'])) for b in j['blocks']),
        tuple(table(t) for t in j['quotient']),node(j['graph']),buckets(j['buckets']),j['count'],
        tuple(j['witness']) if j['witness'] is not None else None)

def replay():
    stats={}
    def check(ok,key):ck(ok,key);stats[key]=stats.get(key,0)+1
    rng=random.Random(270101)
    pool=((1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2))
    cases=[((1,2),tuple(q for i,q in enumerate(pool) if mask>>i&1)) for mask in range(256)]
    for _ in range(200):
        n=rng.randrange(1,9);v=tuple(range(1,n+1))
        f=tuple(tuple(rng.choice(v)*rng.choice((-1,1)) for _ in range(rng.randrange(0,5))) for _ in range(rng.randrange(0,15)))
        cases.append((v,f))
    for _ in range(40):
        v=tuple(range(1,9));f=[]
        for _ in range(4):f.extend(parity_or(tuple(rng.sample(v,4))))
        cases.append((v,tuple(f)))
    cases += [((),()),((),((),)),((9,3,10,2),((9,9,3),(-9,3),(2,-2))),pigeonhole(3,2)]
    for v,f in cases:
        p=solve_recursive(v,f);want=brute(v,f)
        check(p.count==verify_recursive(v,f,p)==want,'CNF_count')
        q=solve_dynamic(v,f);check(q.count==verify_dynamic(v,f,q)==want,'DWC_count')
    E=tuple(combinations(range(5),2));v=tuple(range(1,6))
    for bit in range(1<<len(E)):
        es=tuple(e for i,e in enumerate(E) if bit>>i&1);f=tuple((i+1,j+1) for i,j in es)
        p=solve_recursive(v,f,blocks=tuple((i,) for i in v))
        check(p.count==verify_recursive(v,f,p)==direct_graph(5,es,((1,1),)*5),'five_vertex_census')
    # Exact weighted transfer, random internal/external graph and zero masses.
    # Independently enumerate the conditional partition per outside assignment.
    for _ in range(240):
        r=rng.randrange(1,5);k=rng.randrange(3);n=r+k+2
        R=tuple(range(r));B=tuple(range(r,r+k));outside=tuple(range(r,n))
        E=set(combinations(B,2))
        E|={e for e in combinations(R,2) if rng.randrange(2)}
        E|={e for e in combinations(outside,2) if rng.randrange(2)}
        for j in B:
            E.add((rng.choice(R),j))
            E|={(i,j) for i in R if rng.randrange(2)}
        orig=tuple((rng.randrange(5),rng.randrange(5)) for _ in range(n))
        a=_adj(n,E);w=dict(enumerate(orig));s=Fraction(rng.randrange(1,5),rng.randrange(1,5))
        children=[]
        for j in (None,)+B:
            aa={i:a[i]&set(R) for i in R}
            ww={i:(w[i][0],0) if j in a[i] else w[i] for i in R}
            p=_run_graph(aa,ww,Budget())
            aa={i:a[i]&set(R) for i in R}
            ww={i:(w[i][0],0) if j in a[i] else w[i] for i in R}
            check(_run_graph(aa,ww,Budget(),p)==p,'child_replay');children.append(p)
        st,s1=_transfer(a,w,s,R,B,tuple(children))
        aa=_adj(n,E);ww=dict(enumerate(orig))
        st2,s2=_transfer(aa,ww,s,R,B,tuple(children),replay=True)
        check((st,s1,a,w)==(st2,s2,aa,ww),'rational_normalization')
        check(s1*_after(a,w)==s*direct_graph(n,E,orig),'global_context_count')
        for outside_bits in product((0,1),repeat=len(outside)):
            bits=dict(zip(outside,outside_bits,strict=True))
            if any(i in bits and j in bits and bits[i] and bits[j] for i,j in E):continue
            total=0
            for z in product((0,1),repeat=r):
                full=bits|dict(zip(R,z,strict=True))
                if not any(full[i] and full[j] for i,j in E):total+=prod(orig[i][full[i]] for i in R)
            key=next((i+1 for i,j in enumerate(B) if bits[j]),0)
            check(total==children[key].count,'conditional_message')
            check(s*total*prod(orig[i][bits[i]] for i in outside)==s1*prod(w[i][bits[i]] for i in outside),'pointwise_transfer')
    # Non-clique interface produces a genuinely coupled message: (2,1,1,1).
    # Its determinant is nonzero, so no scalar times unary factors can fit.
    a=_adj(3,((0,1),(0,2)));w={i:(1,1) for i in a}
    check(2*1!=1*1 and rejects(ValueError,lambda:_transfer(a,w,Fraction(1),(0,),(1,2),())),'nonclique_reject')
    cap=[]
    for kind,m,k in (('single',4,1),('single',17,1),('single',26,1),('pair',17,1),('pair',26,1),('pair',21,2),('pair',10,4)):
        v,f,E,W=family(m,kind,k);p=solve_recursive(v,f);want=expected(m,kind,W[0]);d=meta(p)
        check(p.count==verify_recursive(v,f,p)==want,'large_count')
        check(given_graph_count(len(W),E,W)==want,'conventional_count')
        check(d['separators']>0 and (kind!='pair' or d['pair_interfaces']>0),'interface_recognition')
        if m>=17:check(rejects(Hold,lambda:solve_dynamic(v,f)),'old_DWC_hold')
        cap.append(dict(topology=kind,centers=m,bits_per_block=k,variables=len(v),clauses=len(f),count=want,**d))
    # A region containing a further articulation invokes a nested child proof.
    v,f,E,W=family(17,'single');n=len(W);ring=tuple(range(n,n+5));E=E+((17,ring[0]),)+tuple((ring[j],ring[(j+1)%5]) for j in range(5))
    v=tuple(range(1,n+6));f=tuple((i+1,j+1) for i,j in E);p=solve_recursive(v,f)
    check(meta(p)['depth']>=3 and p.count==verify_recursive(v,f,p)==given_graph_count(n+5,E,W+((1,1),)*5),'nested_return')
    # 3-connected triangle attachments cannot be separated by <=2 vertices.
    v,f,E,W=family(17,'triple');check(rejects(Hold,lambda:solve_recursive(v,f)),'three_interface_hold')
    v,f,_,_=family(4,'pair');p=solve_recursive(v,f);q=p.graph
    j=next(i for i,t in enumerate(q.steps) if isinstance(t,Separator));st=q.steps[j]
    def change(t):return replace(p,graph=replace(q,steps=q.steps[:j]+(t,)+q.steps[j+1:]))
    for wrong in (replace(st,boundary=()),replace(st,region=st.region[:-1]),replace(st,scale=(1,17)),
                  replace(st,children=st.children[:-1]),replace(st,children=(replace(st.children[0],count=st.children[0].count+1),)+st.children[1:]),
                  replace(st,updates=())):
        check(rejects(ValueError,lambda:verify_recursive(v,f,change(wrong))),'tamper')
    check(rejects(ValueError,lambda:verify_recursive(v,f,replace(p,count=p.count+1))),'tamper')
    check(rejects(ValueError,lambda:verify_recursive(v,f,replace(p,witness=tuple(-a for a in p.witness)))),'tamper')
    check(recursive_report(v,f)['model_count']==p.count,'RIA_count')
    v,f=pigeonhole(3,2);check(recursive_report(v,f)['model_count']==0,'RIA_count')
    raw=json.loads((HERE/'recursive_separator_example.json').read_text());p=decode(raw)
    check(raw==json.loads(json.dumps(asdict(solve_recursive(p.variables,p.clauses)))) and verify_recursive(p.variables,p.clauses,p)==p.count,'frozen')
    return stats,cap

def benchmark(repeats=3):
    def med(fn,want):
        times=[]
        for _ in range(repeats):
            t=time.perf_counter_ns();got=fn();times.append((time.perf_counter_ns()-t)/1e6);ck(got==want,'benchmark')
        return round(statistics.median(times),6)
    out=[]
    for kind,m,k in (('single',2,1),('pair',4,1),('single',17,1),('pair',26,1),('pair',21,2),('pair',10,4)):
        v,f,E,W=family(m,kind,k);p=solve_recursive(v,f);want=p.count
        times=dict(RSR_build=med(lambda:solve_recursive(v,f).count,want),RSR_verify=med(lambda:verify_recursive(v,f,p),want),
                   conventional_given_graph_count=med(lambda:given_graph_count(len(W),E,W),want))
        try:
            q=solve_dynamic(v,f);times['DWC_build']=med(lambda:solve_dynamic(v,f).count,want);times['DWC_verify']=med(lambda:verify_dynamic(v,f,q),want);ds='EXACT'
        except Hold as ex:ds='HOLD: '+str(ex)
        rs='NOT_RUN'
        if len(v)<=24:
            try:
                q=solve(v,f);times['RCE_build']=med(lambda:solve(v,f).count,want);times['RCE_verify']=med(lambda:verify(v,f,q),want);rs='EXACT'
            except Hold as ex:rs='HOLD: '+str(ex)
        out.append(dict(topology=kind,centers=m,bits_per_block=k,variables=len(v),clauses=len(f),count=want,DWC=ds,RCE=rs,median_ms=times))
    return dict(repeats=repeats,results=out)

def certificate():
    stats,cap=replay()
    names=('nonlinear.py','nonlinear_integer.py','demand_nonlinear.py','compositional.py','complexity.py','prime_curvature.py','zero_recognition.py','zero_recognition_replay.py','decision_seam.py','decision_seam_replay.py','semantic_boundary.py','semantic_boundary_replay.py','adaptive_return.py','adaptive_return_replay.py','weighted_memory.py','weighted_memory_replay.py','dynamic_weighted.py','dynamic_weighted_replay.py','recursive_separator.py','recursive_separator_replay.py','recursive_separator_example.json','RECURSIVE_SEPARATOR.md')
    return dict(schema='RSR-1',checks=stats,total=sum(stats.values()),capacity=cap,
                sha256={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in names})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--benchmark',action='store_true');a.add_argument('--repeats',type=int,default=3);x=a.parse_args()
    if x.benchmark:print(json.dumps(benchmark(x.repeats),indent=2))
    else:
        c=certificate()
        if x.verify:ck(c==json.loads((HERE/'recursive_separator_certificate.json').read_text()),'frozen certificate')
        print(json.dumps(c,indent=2,sort_keys=True))
