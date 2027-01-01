"""NIGR reproducible exact regression, invalidation controls and benchmarks."""
import argparse,hashlib,json,random,statistics,time
from dataclasses import asdict,replace
from fractions import Fraction
from itertools import combinations,product
from pathlib import Path
from unittest.mock import patch
from .complexity import problem,solve,verify
from .nonlinear import Hold
from .weighted_memory import _quotient,_graph
from .weighted_memory_replay import direct_graph,graph_cnf
from .zero_recognition_replay import brute,pigeonhole,parity_or
from .dynamic_weighted_replay import ck,rejects,_adj
from .recursive_separator import (_find,_run_graph,_components,Budget,Separator,
    solve_recursive,verify_recursive)
from .recursive_separator_replay import family,expected,given_graph_count,decode,meta
from .incremental_graph import (Work,RecognitionMemory,_Meter,_Index,_key,
    _child,_valid,_articulations,_strict_equal,solve_incremental,verify_incremental,
    verify_indexed,incremental_report)

HERE=Path(__file__).resolve().parent

class ScanBudget(Budget):
    def __init__(self):
        super().__init__();self.visits=0
    def visit(self,adj):
        super().visit(adj);self.visits+=1

def full_graph(v,f,blocks=None):
    v,c=problem(v,f);bs,qs=_quotient(v,c,blocks)
    return _graph(bs,qs)

def conventional_cnf(v,f,blocks=None):
    a,w,_,_=full_graph(v,f,blocks)
    ids=tuple(sorted(a));ix={i:j for j,i in enumerate(ids)}
    e=tuple((ix[i],ix[j]) for i in ids for j in a[i] if i<j)
    return given_graph_count(len(ids),e,tuple(w[i] for i in ids))

def edited_fixture():
    v,f,e,w=family(21,'pair',2);blocks=tuple(tuple(range(2*i+1,2*i+3)) for i in range(len(w)))
    g=f+((blocks[21][0],),);weights=list(w);weights[21]=(1,1)
    return v,f,g,blocks,e,w,tuple(weights)

def replay():
    rng=random.Random(270101);stats={};capacity=[]
    def check(ok,key):ck(ok,key);stats[key]=stats.get(key,0)+1
    pool=((1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2))
    cases=[((1,2),tuple(q for i,q in enumerate(pool) if mask>>i&1)) for mask in range(256)]
    for _ in range(220):
        n=rng.randrange(1,9);v=tuple(range(1,n+1))
        f=tuple(tuple(rng.choice(v)*rng.choice((-1,1)) for _ in range(rng.randrange(0,5))) for _ in range(rng.randrange(0,15)))
        cases.append((v,f))
    for _ in range(40):
        v=tuple(range(1,9));f=[]
        for _ in range(4):f.extend(parity_or(tuple(rng.sample(v,4))))
        cases.append((v,tuple(f)))
    cases += [((),()),((),((),)),((9,3,10,2),((9,9,3),(-9,3),(2,-2))),pigeonhole(3,2)]
    memory=RecognitionMemory()
    for v,f in cases:
        p=solve_incremental(v,f,memory=memory);want=brute(v,f)
        check(p.count==verify_incremental(v,f,p)==verify_indexed(v,f,p)==want,'exact_CNF')
        q=solve_recursive(v,f);check(q.count==verify_recursive(v,f,q)==want,'old_RSR')
    # Complete five-vertex graph census: exact separators and lowlink cuts.
    E=tuple(combinations(range(5),2));v=tuple(range(1,6))
    for bits in range(1<<len(E)):
        es=tuple(e for i,e in enumerate(E) if bits>>i&1);adj=_adj(5,es)
        for exclude in (None,)+tuple(adj):
            ex=() if exclude is None else (exclude,)
            n=len(_components(adj,ex));want=tuple(i for i in adj if i!=exclude and len(_components(adj,ex+(i,)))>n)
            check(_articulations(adj,exclude)==want,'lowlink_census')
        w=Work();x=_Index().find(adj,_Meter(w),w);old=_find(adj,Budget())
        check((old is None or x is not None) and (x is None or _valid(adj,x[0],w)==x),'separator_gate_census')
        f=tuple((i+1,j+1) for i,j in es);p=solve_incremental(v,f,blocks=tuple((a,) for a in v),memory=memory)
        check(p.count==verify_incremental(v,f,p)==verify_indexed(v,f,p)==direct_graph(5,es,((1,1),)*5),'graph_census')
    # 220 exact weighted child proof reuses with relabeling. A local edit
    # changes the key, and both weight and edge changes are checked.
    for _ in range(220):
        n=rng.randrange(2,8);es=tuple(e for e in combinations(range(n),2) if rng.randrange(2))
        w=tuple((rng.randrange(5),rng.randrange(5)) for i in range(n));adj=_adj(n,es);mem=RecognitionMemory()
        s=Work();m=_Meter(s);p=_child({i:set(x) for i,x in adj.items()},dict(enumerate(w)),mem,m,s)
        check(p.count==direct_graph(n,es,w),'weighted_count')
        ids=tuple(10+3*i for i in range(n));aa={ids[i]:{ids[j] for j in adj[i]} for i in adj};ww=dict(zip(ids,w))
        s=Work();q=_child({i:set(x) for i,x in aa.items()},dict(ww),mem,_Meter(s),s)
        check(s.cache_hits==1 and q.count==_run_graph(aa,ww,Budget(),q).count==p.count,'renamed_proof')
        ww=list(w);ww[0]=(w[0][0]+1,w[0][1]);ww=tuple(ww)
        s=Work();q=_child({i:set(x) for i,x in adj.items()},dict(enumerate(ww)),mem,_Meter(s),s)
        check(s.cache_misses==1 and q.count==direct_graph(n,es,ww),'weight_invalidates')
        es2=tuple(sorted(set(es)^{(0,1)}));aa=_adj(n,es2)
        s=Work();q=_child({i:set(x) for i,x in aa.items()},dict(enumerate(w)),mem,_Meter(s),s)
        check(s.cache_misses==1 and q.count==direct_graph(n,es2,w),'edge_invalidates')
    # Graph-null observable: equality of the whole admissible interface table
    # iff equality under every delta outside context; local exact enumeration.
    for k in range(3):
        contexts=(0,)+tuple(1<<i for i in range(k))
        for a in product(range(3),repeat=k+1):
            for b in product(range(3),repeat=k+1):
                values=[sum((a[j]-b[j])*int(t==u) for j,t in enumerate(contexts)) for u in contexts]
                check((a==b)==all(x==0 for x in values),'boundary_null_equivalence')
    # Outside topology edit preserves exact child input, while a cross-edge
    # or lost clique edge invalidates the retained region.
    R=(2,3,4,5,6);B=(0,1);es=((0,1),(0,2),(1,3),(2,3),(3,4),(4,5),(5,6),(6,2))
    a=_adj(9,es);s=Work()
    check(_valid(a,R,s)==(R,B),'region_gate')
    def conditioned(adj,weights,j):
        rr=set(R);return ({i:adj[i]&rr for i in R},{i:(weights[i][0],0) if j in adj[i] else weights[i] for i in R})
    weights={i:(2,3) for i in a};keys=tuple(_key(*conditioned(a,weights,j))[1] for j in (None,)+B)
    a[7].add(8);a[8].add(7);weights[0]=(9,1);weights[8]=(4,5)
    check(_valid(a,R,s)==(R,B) and keys==tuple(_key(*conditioned(a,weights,j))[1] for j in (None,)+B),'outside_edit_reuse')
    a[0].remove(1);a[1].remove(0);check(_valid(a,R,s) is None,'lost_clique')
    a[0].add(1);a[1].add(0);a[2].add(7);a[7].add(2);check(_valid(a,R,s) is None,'cross_edge')
    # Retained hints are rechecked even if a prior graph produced them.
    ind=_Index((R,));ans=ind.find(a,_Meter(s),s);check(ans is None or ans[0]!=R,'stale_hint')
    # Keep the original capacity fixtures with independent matched baselines.
    for kind,m,k in (('single',4,1),('single',17,1),('single',26,1),('pair',17,1),('pair',26,1),('pair',21,2),('pair',10,4)):
        v,f,E,W=family(m,kind,k);want=expected(m,kind,W[0]);mem=RecognitionMemory()
        a,w,_,_=full_graph(v,f);base=ScanBudget();old=_run_graph(a,w,base)
        cold=Work();p=solve_incremental(v,f,memory=mem,work=cold)
        verify_work=Work()
        check(old.count==p.count==verify_incremental(v,f,p)==verify_indexed(v,f,p,work=verify_work)==want,'capacity')
        check(conventional_cnf(v,f)==given_graph_count(len(W),E,W)==want,'matched_count')
        warm=Work();q=solve_incremental(v,f,memory=mem,work=warm)
        check(q.count==verify_indexed(v,f,q)==verify_incremental(v,f,q)==want and warm.profile_hits==1,'warm_count')
        check(cold.cache_hits>0 and verify_work.cache_hits>0 and warm.cache_hits>0,'reuse')
        if m>=17:check(cold.scans<base.visits and cold.scan_proxy<base.scan,'scan_reduction')
        capacity.append(dict(kind=kind,centers=m,bits=k,variables=len(v),clauses=len(f),count=want,
            old_scans=base.visits,old_scan_proxy=base.scan,cold=asdict(cold),warm=asdict(warm),verifier=asdict(verify_work)))
    # Genuine changed-CNF workload, not same-query answer caching.
    v,f,g,part,E,W,W2=edited_fixture();mem=RecognitionMemory();before=Work()
    p=solve_incremental(v,f,blocks=part,memory=mem,work=before)
    edit=Work();q=solve_incremental(v,g,blocks=part,memory=mem,work=edit)
    want=given_graph_count(len(W2),E,W2)
    check(q.count!=p.count and q.count==verify_incremental(v,g,q)==verify_indexed(v,g,q)==want,'edited_count')
    check(edit.profile_hits==0 and edit.cache_hits>0 and edit.cache_misses>0 and edit.retained_regions>0,'edited_reuse')
    cold=Work();p2=solve_incremental(v,g,blocks=part,work=cold)
    check(p2.count==want and edit.cache_misses<cold.cache_misses,'edit_vs_cold')
    capacity.append(dict(kind='changed_CNF',variables=len(v),clauses=len(g),count=want,retained=asdict(edit),cold=asdict(cold)))
    # Genuine topology edit: add an edge between two existing private rings.
    v,f,E,W=family(4,'pair',2);n=len(W);part=tuple(tuple(range(2*i+1,2*i+3)) for i in range(n))
    mem=RecognitionMemory();solve_incremental(v,f,blocks=part,memory=mem)
    E2=E+((4,9),);v2,g,part2=graph_cnf(n,E2,k=2,masks=(0b0111,)*n)
    w=Work();q=solve_incremental(v2,g,blocks=part2,memory=mem,work=w)
    check(q.count==verify_incremental(v2,g,q)==verify_indexed(v2,g,q)==given_graph_count(n,E2,W),'edited_topology')
    # Old RSR fallback preserves coverage if a new planning route exhausts.
    v,f,_,_=family(4,'pair');w=Work()
    with patch.object(_Index,'find',side_effect=Hold("injected planner budget")):
        p=solve_incremental(v,f,work=w)
    check(w.fallback==1 and verify_indexed(v,f,p)==verify_incremental(v,f,p)==solve_recursive(v,f).count,'fallback')
    v,f,_,_=family(17,'triple');check(rejects(Hold,lambda:solve_incremental(v,f)),'three_interface_hold')
    # Tampered proof on a repeated child must not be accepted by either route.
    v,f,_,_=family(4,'pair');p=solve_incremental(v,f);g=p.graph
    ss=[i for i,t in enumerate(g.steps) if isinstance(t,Separator)];j=ss[1];st=g.steps[j]
    def change(t):return replace(p,graph=replace(g,steps=g.steps[:j]+(t,)+g.steps[j+1:]))
    for bad in (replace(st,boundary=()),replace(st,scale=(1,17)),replace(st,updates=()),replace(st,children=st.children[:-1]),
                replace(st,children=(replace(st.children[0],count=st.children[0].count+1),)+st.children[1:]),
                replace(st,children=(replace(st.children[0],witness=()),)+st.children[1:])):
        wrong=change(bad)
        check(rejects(ValueError,lambda:verify_incremental(v,f,wrong)) and rejects(ValueError,lambda:verify_indexed(v,f,wrong)),'tamper')
    # Type-exact memo hit rule (a Boolean is not a proof integer).
    check(not _strict_equal((1,),(True,)),'typed_cache_gate')
    check(rejects(ValueError,lambda:verify_indexed(v,f,replace(p,count=p.count+1))),'tamper')
    check(rejects(ValueError,lambda:verify_indexed(v,f,replace(p,witness=tuple(-a for a in p.witness)))),'tamper')
    mem=RecognitionMemory();solve_incremental((1,),(),blocks=((1,),),memory=mem)
    check(rejects(ValueError,lambda:solve_incremental((1,),(),blocks=((True,),),memory=mem)),'typed_profile_gate')
    check(incremental_report(v,f)['model_count']==p.count,'RIA_count')
    v,f=pigeonhole(3,2);check(incremental_report(v,f)['model_count']==0,'RIA_count')
    raw=json.loads((HERE/'incremental_graph_example.json').read_text());p=decode(raw)
    check(raw==json.loads(json.dumps(asdict(solve_incremental(p.variables,p.clauses)))) and verify_indexed(p.variables,p.clauses,p)==verify_incremental(p.variables,p.clauses,p)==p.count,'frozen')
    return stats,capacity

def benchmark(repeats=3):
    def med(fn,want):
        times=[]
        for _ in range(repeats):
            t=time.perf_counter_ns();got=fn();times.append((time.perf_counter_ns()-t)/1e6);ck(got==want,'benchmark count')
        return round(statistics.median(times),6)
    out=[]
    for kind,m,k in (('single',2,1),('pair',4,1),('single',17,1),('pair',26,1),('pair',21,2),('pair',10,4)):
        v,f,E,W=family(m,kind,k);old=solve_recursive(v,f);p=solve_incremental(v,f);want=expected(m,kind,W[0])
        mem=RecognitionMemory();solve_incremental(v,f,memory=mem)
        methods=dict(RSR_build=lambda:solve_recursive(v,f).count,RSR_verify=lambda:verify_recursive(v,f,old),
            NIGR_cold_build=lambda:solve_incremental(v,f).count,
            NIGR_warm_build=lambda:solve_incremental(v,f,memory=mem).count,
            NIGR_indexed_verify=lambda:verify_indexed(v,f,p),
            NIGR_frozen_RSR_verify=lambda:verify_incremental(v,f,p),
            conventional_CNF_shared_quotient_count=lambda:conventional_cnf(v,f),
            conventional_given_graph_count=lambda:given_graph_count(len(W),E,W))
        if len(v)<=24:
            r=solve(v,f);methods['RCE_build']=lambda:solve(v,f).count;methods['RCE_verify']=lambda:verify(v,f,r)
        # Deterministically interleave methods to reduce load/order bias.
        rng=random.Random(270103);samples={name:[] for name in methods}
        for _ in range(repeats):
            order=list(methods);rng.shuffle(order)
            for name in order:
                t=time.perf_counter_ns();got=methods[name]();samples[name].append((time.perf_counter_ns()-t)/1e6);ck(got==want,'benchmark count')
        times={name:round(statistics.median(ts),6) for name,ts in samples.items()}
        out.append(dict(kind=kind,centers=m,bits=k,variables=len(v),clauses=len(f),count=want,median_ms=times))
    v,f,g,part,E,W,W2=edited_fixture();want=given_graph_count(len(W2),E,W2)
    # Interleave retained and cold edit measurements. The retained path is
    # primed with the *old* CNF each time, untimed; never by the changed CNF.
    rng=random.Random(270102);samples={"NIGR_retained_edit_build":[],"NIGR_cold_build":[],"RSR_build":[]}
    for _ in range(repeats):
        order=list(samples);rng.shuffle(order)
        for name in order:
            if name=="NIGR_retained_edit_build":
                mem=RecognitionMemory();solve_incremental(v,f,blocks=part,memory=mem)
                fn=lambda:solve_incremental(v,g,blocks=part,memory=mem)
            elif name=="NIGR_cold_build":fn=lambda:solve_incremental(v,g,blocks=part)
            else:fn=lambda:solve_recursive(v,g,blocks=part)
            t=time.perf_counter_ns();got=fn();samples[name].append((time.perf_counter_ns()-t)/1e6);ck(got.count==want,'edit')
    p=solve_incremental(v,g,blocks=part);q=solve_recursive(v,g,blocks=part)
    edit=dict(kind='changed_CNF',variables=len(v),clauses=len(g),count=want,median_ms=dict(
        **{name:round(statistics.median(ts),6) for name,ts in samples.items()},
        RSR_verify=med(lambda:verify_recursive(v,g,q),want),
        NIGR_indexed_verify=med(lambda:verify_indexed(v,g,p),want),
        conventional_CNF_shared_quotient_count=med(lambda:conventional_cnf(v,g,part),want),
        conventional_given_graph_count=med(lambda:given_graph_count(len(W2),E,W2),want)))
    out.append(edit);return dict(repeats=repeats,results=out)

def certificate():
    stats,cap=replay()
    old=json.loads((HERE/'recursive_separator_certificate.json').read_text())
    names=tuple(old['sha256'])+('recursive_separator_certificate.json','incremental_graph.py','incremental_graph_replay.py','incremental_graph_example.json','INCREMENTAL_GRAPH.md')
    return dict(schema='NIGR-1',checks=stats,total=sum(stats.values()),capacity=cap,
        sha256={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in names})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--benchmark',action='store_true');a.add_argument('--repeats',type=int,default=3);x=a.parse_args()
    if x.benchmark:print(json.dumps(benchmark(x.repeats),indent=2))
    else:
        c=certificate()
        if x.verify:ck(c==json.loads((HERE/'incremental_graph_certificate.json').read_text()),'frozen certificate')
        print(json.dumps(c,indent=2,sort_keys=True))
