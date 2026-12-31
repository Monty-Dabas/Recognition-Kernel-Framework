"""DWC exact replay, context-conditioned rational transfer and matched counts."""
import argparse,hashlib,json,random,statistics,time
from dataclasses import asdict,replace
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from .nonlinear import Hold
from .complexity import solve,verify
from .zero_recognition_replay import brute,pigeonhole,parity_or
from .weighted_memory import solve_weighted,verify_weighted,Block,Table,Bucket
from .weighted_memory_replay import graph_cnf,direct_graph,independent_count
from .dynamic_weighted import DynamicProof,Reduction,solve_dynamic,verify_dynamic,dynamic_report,_apply

HERE=Path(__file__).resolve().parent
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def rejects(err,fn):
    try:fn()
    except err:return True
    return False

def family(m,kind):
    e=tuple(combinations(range(m),2))+tuple((i,m+i) for i in range(m))
    if kind=='sun':e+=tuple(((i+1)%m,m+i) for i in range(m))
    return (*graph_cnf(2*m,e),e)
def family_count(m,kind,a=10,b=6):
    s=a+b
    return (a*s)**m+(m*b*a**m*s**(m-1) if kind=='leaf' else m*b*a**(m+1)*s**(m-2))

def decode(j):
    def table(x):return Table(tuple(x['scope']),tuple(x['values']))
    return DynamicProof(tuple(j['variables']),tuple(map(tuple,j['clauses'])),
        tuple(Block(tuple(b['variables']),tuple(b['labels']),tuple(b['reps']),tuple(b['weights'])) for b in j['blocks']),
        tuple(table(t) for t in j['quotient']),j['graph'],
        tuple(Reduction(t['kind'],tuple(t['group']),tuple(t['boundary']),tuple(map(tuple,t['updates'])),tuple(t['scale'])) for t in j['reductions']),
        tuple(Bucket(t['variable'],table(t['marginal'])) for t in j['buckets']),tuple(j['scale']),j['count'],
        tuple(j['witness']) if j['witness'] is not None else None)

def _adj(n,edges):
    a={i:set() for i in range(n)}
    for i,j in edges:a[i].add(j);a[j].add(i)
    return a
def _after(adj,w):
    ids=tuple(sorted(adj));ix={a:i for i,a in enumerate(ids)}
    return direct_graph(len(ids),tuple((ix[i],ix[j]) for i in ids for j in adj[i] if i<j),tuple(w[i] for i in ids))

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
        want=brute(v,f);p=solve_dynamic(v,f)
        check(p.count==want and verify_dynamic(v,f,p)==want,'count_certificate')
        q=solve_weighted(v,f);check(q.count==verify_weighted(v,f,q)==want,'IWM_count')
        r=solve(v,f);check(verify(v,f,r)==want,'RCE_count')
    # All 1024 labeled simple five-vertex exclusion graphs.
    E=tuple(combinations(range(5),2));v=tuple(range(1,6))
    for bit in range(1<<len(E)):
        es=tuple(e for i,e in enumerate(E) if bit>>i&1);f=tuple((i+1,j+1) for i,j in es)
        p=solve_dynamic(v,f,blocks=tuple((i,) for i in v))
        check(p.count==verify_dynamic(v,f,p)==direct_graph(5,es,((1,1),)*5),'five_vertex_graph')
    # 64 weighted four-vertex graphs, heterogeneous masks on two-bit blocks.
    E=tuple(combinations(range(4),2));masks=(0b0001,0b0111,0b1001,0b1101)
    w=tuple((a.bit_count(),4-a.bit_count()) for a in masks)
    for bit in range(1<<len(E)):
        es=tuple(e for i,e in enumerate(E) if bit>>i&1);v,f,bs=graph_cnf(4,es,k=2,masks=masks)
        p=solve_dynamic(v,f,blocks=bs)
        check(p.count==verify_dynamic(v,f,p)==direct_graph(4,es,w),'heterogeneous_graph')
    # Independent context-conditioned transfer: enumerate all outside states
    # on small graphs with planted simplicial vertices and arbitrary masses.
    for _ in range(240):
        n=6;N=set(rng.sample(range(1,n),rng.randrange(n)))
        es=set(combinations(sorted(N),2))|{(0,i) for i in N}
        es|={e for e in combinations(range(1,n),2) if rng.randrange(2)}
        old=tuple((rng.randrange(5),rng.randrange(5)) for _ in range(n))
        if not sum(old[0]):old=((1,0),)+old[1:]
        a=_adj(n,es);b=dict(enumerate(old));s=Fraction(rng.randrange(1,5),rng.randrange(1,5))
        st,_,s1=_apply(a,b,s,'simplicial',(0,))
        aa=_adj(n,es);bb=dict(enumerate(old));rs,_,s2=_apply(aa,bb,s,'simplicial',(0,),replay=True)
        check(st==rs and s1==s2 and a==aa and b==bb,'rational_replay')
        check(s1*_after(a,b)==s*direct_graph(n,es,old),'simplicial_context_count')
        for mask in range(1<<(n-1)):
            if any(i and j and (mask>>(i-1)&1) and (mask>>(j-1)&1) for i,j in es):continue
            choose={i for i in range(1,n) if mask>>(i-1)&1}
            physical=__import__('math').prod(old[i][int(i in choose)] for i in range(1,n))
            term=old[0][0]+(old[0][1] if not (choose&N) else 0)
            transformed=__import__('math').prod(b[i][int(i in choose)] for i in range(1,n))
            check(s*physical*term==s1*transformed,'pointwise_context')
    # Exact zero mass propagation, including simultaneous adjacent forced bad.
    for force,weights in (('force_good',((3,0),(1,2),(4,5))),('force_bad',((0,2),(3,4),(5,6))),('force_bad',((0,2),(0,4),(5,6))),('force_good',((0,0),(3,4),(5,6)))):
        es=((0,1),(1,2));a=_adj(3,es);w=dict(enumerate(weights))
        _,_,s=_apply(a,w,Fraction(1),force,(0,))
        check(s*_after(a,w)==direct_graph(3,es,weights),'zero_propagation')
    # Random graphs built by adding a simplicial vertex to a clique.
    # Reverse construction order is a perfect elimination order.
    for _ in range(80):
        n=rng.randrange(3,14);es=set()
        for j in range(1,n):
            S=[]
            for i in rng.sample(range(j),j):
                if rng.randrange(2) and all((min(i,k),max(i,k)) in es for k in S):S.append(i)
            es.update((i,j) for i in S)
        v=tuple(range(1,n+1));f=tuple((i+1,j+1) for i,j in sorted(es))
        p=solve_dynamic(v,f,blocks=tuple((a,) for a in v))
        check(not p.buckets and p.count==verify_dynamic(v,f,p)==independent_count(n,es,((1,1),)*n),'perfect_order')
    # C5: no simplicial or twin reduction, generic residual proof still exact.
    v=(1,2,3,4,5);f=((1,2),(2,3),(3,4),(4,5),(5,1));p=solve_dynamic(v,f)
    check(not p.reductions and len(p.buckets)==5 and p.count==verify_dynamic(v,f,p)==11,'residual_cycle')
    cap=[]
    for kind,m in (('leaf',4),('leaf',20),('sun',4),('sun',18)):
        v,f,bs,es=family(m,kind);p=solve_dynamic(v,f);want=family_count(m,kind)
        check(p.graph and not p.buckets and p.count==verify_dynamic(v,f,p)==want,'hidden_clique_count')
        check(any(t.kind=='simplicial' for t in p.reductions) and any(t.kind=='clique_twin' for t in p.reductions),'interleaved')
        check(independent_count(2*m,es,((10,6),)*(2*m))==want,'family_baseline')
        if m>=17:check(rejects(Hold,lambda:solve_weighted(v,f)),'old_IWM_hold')
        if kind=='sun':
            check(any(t.kind=='simplicial' and len(t.boundary)>=2 for t in p.reductions),'degree_two')
            if m>=17:check(any(t.scale[1]>1 for t in p.reductions),'noninteger_scale')
        cap.append(dict(topology=kind,variables=len(v),clauses=len(f),blocks=len(p.blocks),reductions=len(p.reductions),
                        buckets=len(p.buckets),count=want))
    # Remaining explicit obstruction: private C5 attachments are neither
    # simplicial nor twins; initial closure stops and the core clique exceeds
    # bucket cap even though a separator-aware classical method can help.
    m=17;v=tuple(range(1,6*m+1));f=list(combinations(range(1,m+1),2))
    for i in range(m):
        ring=tuple(range(m+5*i+1,m+5*i+6));f.append((i+1,ring[0]));f.extend((ring[j],ring[(j+1)%5]) for j in range(5))
    check(rejects(Hold,lambda:solve_dynamic(v,f)),'private_cycle_hold')
    v,f,_,_=family(4,'sun');p=solve_dynamic(v,f);st=p.reductions[0]
    check(rejects(ValueError,lambda:verify_dynamic(v,f,replace(p,reductions=(replace(st,scale=(1,7)),)+p.reductions[1:]))),'tamper')
    check(rejects(ValueError,lambda:verify_dynamic(v,f,replace(p,reductions=(replace(st,boundary=()),)+p.reductions[1:]))),'tamper')
    check(rejects(ValueError,lambda:verify_dynamic(v,f,replace(p,reductions=(replace(st,updates=()),)+p.reductions[1:]))),'tamper')
    check(rejects(ValueError,lambda:verify_dynamic(v,f,replace(p,scale=(p.count+1,1)))),'tamper')
    check(rejects(ValueError,lambda:verify_dynamic(v,f,replace(p,count=p.count+1))),'tamper')
    check(rejects(ValueError,lambda:verify_dynamic(v,f,replace(p,witness=tuple(-a for a in p.witness)))),'tamper')
    check(dynamic_report(v,f)['model_count']==p.count,'RIA_count')
    v,f=pigeonhole(3,2);check(dynamic_report(v,f)['model_count']==0,'RIA_count')
    raw=json.loads((HERE/'dynamic_weighted_example.json').read_text());p=decode(raw)
    check(raw==json.loads(json.dumps(asdict(solve_dynamic(p.variables,p.clauses)))) and verify_dynamic(p.variables,p.clauses,p)==p.count,'frozen')
    return stats,cap

def benchmark(repeats=3):
    def med(fn,want):
        times=[]
        for _ in range(repeats):
            t=time.perf_counter_ns();a=fn();times.append((time.perf_counter_ns()-t)/1e6);ck(a==want,'benchmark')
        return round(statistics.median(times),6)
    out=[]
    for kind,m in (('leaf',2),('leaf',4),('sun',4),('leaf',20),('sun',18)):
        v,f,_,es=family(m,kind);p=solve_dynamic(v,f);want=p.count
        times=dict(DWC_build=med(lambda:solve_dynamic(v,f).count,want),DWC_verify=med(lambda:verify_dynamic(v,f,p),want),
                   conventional_given_graph_count=med(lambda:independent_count(2*m,es,((10,6),)*(2*m)),want))
        status='NOT_RUN';rs='NOT_RUN'
        try:
            q=solve_weighted(v,f)
            times['IWM_build']=med(lambda:solve_weighted(v,f).count,want);times['IWM_verify']=med(lambda:verify_weighted(v,f,q),want);status='EXACT'
        except Hold as ex:status='HOLD: '+str(ex)
        if len(v)<=16:
            try:
                q=solve(v,f);times['RCE_build']=med(lambda:solve(v,f).count,want);times['RCE_verify']=med(lambda:verify(v,f,q),want);rs='EXACT'
            except Hold as ex:rs='HOLD: '+str(ex)
        out.append(dict(topology=kind,centers=m,variables=len(v),clauses=len(f),count=want,IWM=status,RCE=rs,median_ms=times))
    return dict(repeats=repeats,results=out)

def certificate():
    stats,cap=replay()
    names=('nonlinear.py','nonlinear_integer.py','demand_nonlinear.py','compositional.py','complexity.py','prime_curvature.py','zero_recognition.py','zero_recognition_replay.py','decision_seam.py','decision_seam_replay.py','semantic_boundary.py','semantic_boundary_replay.py','adaptive_return.py','adaptive_return_replay.py','weighted_memory.py','weighted_memory_replay.py','dynamic_weighted.py','dynamic_weighted_replay.py','dynamic_weighted_example.json','DYNAMIC_WEIGHTED.md')
    return dict(schema='DWC-1',checks=stats,total=sum(stats.values()),capacity=cap,
                sha256={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in names})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--benchmark',action='store_true');a.add_argument('--repeats',type=int,default=3);x=a.parse_args()
    if x.benchmark:print(json.dumps(benchmark(x.repeats),indent=2))
    else:
        c=certificate()
        if x.verify:ck(c==json.loads((HERE/'dynamic_weighted_certificate.json').read_text()),'frozen certificate')
        print(json.dumps(c,indent=2,sort_keys=True))
