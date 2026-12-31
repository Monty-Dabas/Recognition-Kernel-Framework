"""IWM finite replay: exact class masses, marginal weights and graph modules."""
import argparse,hashlib,json,random,statistics,time
from dataclasses import asdict,replace
from itertools import combinations,product
from pathlib import Path
from functools import lru_cache
from .nonlinear import Hold
from .complexity import problem,solve,verify
from .zero_recognition_replay import brute,pigeonhole,parity_or
from .adaptive_return_replay import dense
from .weighted_memory import (Block,Table,Bucket,Twin,CountProof,solve_weighted,verify_weighted,
    weighted_report,_contract,_value)

HERE=Path(__file__).resolve().parent
MASK=0x1b7d

def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def rejects(err,fn):
    try:fn()
    except err:return True
    return False

def graph_cnf(n,edges,*,k=4,masks=None):
    if masks is None:masks=(MASK,)*n
    v=tuple(range(1,k*n+1));blocks=tuple(tuple(range(k*i+1,k*i+k+1)) for i in range(n))
    denied=tuple(tuple(x for x in range(1<<k) if not m>>x&1) for m in masks)
    f=tuple(tuple(-t if (a|(b<<k))>>j&1 else t for j,t in enumerate(blocks[i]+blocks[l]))
        for i,l in edges for a in denied[i] for b in denied[l])
    return v,f,blocks

def independent_count(n,edges,weights):
    """Conventional weighted independent set include/exclude with bitmask cache.
    Given the logical graph and weights, does not discover the quotient."""
    adj=[0]*n
    for i,j in edges:adj[i]|=1<<j;adj[j]|=1<<i
    @lru_cache(None)
    def rec(mask):
        if not mask:return 1
        i=max((j for j in range(n) if mask>>j&1),key=lambda j:(adj[j]&mask).bit_count())
        other=mask^(1<<i);neighbors=adj[i]&other
        good,bad=weights[i]
        return good*rec(other)+bad*prod_good(neighbors)*rec(other&~neighbors)
    def prod_good(mask):
        v=1
        for j in range(n):
            if mask>>j&1:v*=weights[j][0]
        return v
    return rec((1<<n)-1)

def direct_graph(n,edges,w):
    return sum(__import__('math').prod(w[i][z>>i&1] for i in range(n)) for z in range(1<<n)
               if all(not (z>>i&1 and z>>j&1) for i,j in edges))

def decode(j):
    def table(x):return Table(tuple(x['scope']),tuple(x['values']))
    return CountProof(tuple(j['variables']),tuple(map(tuple,j['clauses'])),
        tuple(Block(tuple(b['variables']),tuple(b['labels']),tuple(b['reps']),tuple(b['weights'])) for b in j['blocks']),
        tuple(table(t) for t in j['quotient']),j['graph'],
        tuple(Twin(tuple(t['group']),t['clique'],tuple(t['weights'])) for t in j['twins']),
        tuple(Bucket(t['variable'],table(t['marginal'])) for t in j['buckets']),j['count'],
        tuple(j['witness']) if j['witness'] is not None else None)

def replay():
    stats={}
    def check(ok,key):ck(ok,key);stats[key]=stats.get(key,0)+1
    rng=random.Random(270101)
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
    cases += [((),()),((),((),)),((9,3,10,2),((9,9,3),(-9,3),(2,-2))),pigeonhole(3,2),dense(2)]
    for v,f in cases:
        want=brute(v,f);p=solve_weighted(v,f)
        check(p.count==want and verify_weighted(v,f,p)==want,'count_certificate')
        r=solve(v,f);check(verify(v,f,r)==want,'RCE_count')
        # An arbitrary supplied block partition must also give exact counts.
        a=list(v);rng.shuffle(a);blocks=tuple(tuple(a[i:i+2]) for i in range(0,len(a),2))
        z=solve_weighted(v,f,blocks=blocks,use_graph=False)
        check(z.count==want and verify_weighted(v,f,z)==want,'manual_partition')
        # Independent direct truth check of every original assignment
        # against the quotient, plus each integer class mass.
        dims={i:len(b.reps) for i,b in enumerate(p.blocks)}
        for i,b in enumerate(p.blocks):
            check(tuple(b.labels.count(j) for j in range(len(b.reps)))==b.weights,'class_mass')
        for bits in product((False,True),repeat=len(v)):
            x=dict(zip(v,bits,strict=True));signs={i if x[i] else -i for i in v}
            code={i:b.labels[sum(x[a]<<j for j,a in enumerate(b.variables))] for i,b in enumerate(p.blocks)}
            check(all(any(l in signs for l in q) for q in f)==all(_value(t,code,dims)>0 for t in p.quotient),'pointwise_quotient')
    # All 64 four-vertex exclusion graphs, nonuniform two-bit profiles.
    es=tuple(combinations(range(4),2));masks=(0b0001,0b0111,0b1001,0b1101)
    weights=tuple((m.bit_count(),4-m.bit_count()) for m in masks)
    for bit in range(1<<len(es)):
        edges=tuple(e for i,e in enumerate(es) if bit>>i&1)
        v,f,blocks=graph_cnf(4,edges,k=2,masks=masks)
        a=direct_graph(4,edges,weights);p=solve_weighted(v,f,blocks=blocks)
        check(a==brute(v,f)==p.count==verify_weighted(v,f,p),'graph_count')
        check(independent_count(4,edges,weights)==a,'graph_baseline')
        q=solve_weighted(v,f,blocks=blocks,use_graph=False)
        check(q.count==verify_weighted(v,f,q)==a,'generic_weighted')
    # Independent module count equality under arbitrary zero/nonzero masses,
    # both true and false twins, with outside contexts.
    for _ in range(200):
        n=5;g=(0,1,2);clique=bool(rng.randrange(2));ext={i for i in (3,4) if rng.randrange(2)}
        es={(i,j) for i in g for j in ext}
        if clique:es|=set(combinations(g,2))
        if rng.randrange(2):es.add((3,4))
        w=tuple((rng.randrange(5),rng.randrange(5)) for _ in range(n));adj={i:set() for i in range(n)}
        for i,j in es:adj[i].add(j);adj[j].add(i)
        weights=dict(enumerate(w));p,_=_contract(adj,weights,g,clique)
        ids=tuple(sorted(adj));ix={a:i for i,a in enumerate(ids)}
        after=tuple((ix[i],ix[j]) for i in ids for j in sorted(adj[i]) if i<j)
        check(direct_graph(n,es,w)==direct_graph(len(ids),after,tuple(weights[i] for i in ids)),'module_context')
    cap=[]
    for h in (4,8,20):
        v,f=dense(h);p=solve_weighted(v,f);want=10**h+h*6*10**(h-1)
        check(len(p.blocks)==h and all(sorted(b.weights)==[6,10] for b in p.blocks),'dense_profile')
        check(p.graph and len(p.twins)==1 and p.twins[0].clique and len(p.buckets)==1,'clique_memory')
        check(p.count==verify_weighted(v,f,p)==want==independent_count(h,tuple(combinations(range(h),2)),((10,6),)*h),'dense_count')
        cap.append(dict(topology='clique',variables=len(v),clauses=len(f),blocks=h,twins=len(p.twins),buckets=len(p.buckets),model_count=want))
    v,f=dense(20);check(rejects(Hold,lambda:solve_weighted(v,f,use_graph=False)),'generic_width_hold')
    # Equality has distinct cofactor profiles for all 16 states per fixed block.
    v=tuple(range(1,9));f=tuple(tuple(-a if z>>i&1 else a for i,a in enumerate(v))
                                for z in range(256) if z&15!=z>>4)
    p=solve_weighted(v,f,blocks=(v[:4],v[4:]),use_graph=False)
    check(tuple(len(b.reps) for b in p.blocks)==(16,16) and all(all(w==1 for w in b.weights) for b in p.blocks),'profile_obstruction')
    check(p.count==verify_weighted(v,f,p)==16,'profile_obstruction_count')
    # Clique with one private leaf per vertex: no initial twins; current
    # graph contractions precede bucket elimination, so the width cap holds.
    for m in (4,17):
        v=tuple(range(1,2*m+1));f=tuple(combinations(range(1,m+1),2))+tuple((i,m+i) for i in range(1,m+1))
        if m==4:
            p=solve_weighted(v,f)
            check(p.graph and not p.twins and p.count==verify_weighted(v,f,p)==(m+2)*2**(m-1),'private_leaf_count')
        else:check(rejects(Hold,lambda:solve_weighted(v,f)),'private_leaf_hold')
    for name,edges in (('path',tuple((i,i+1) for i in range(63))),('star',tuple((0,i) for i in range(1,64)))):
        v,f,_=graph_cnf(64,edges);p=solve_weighted(v,f)
        if name=='path':
            a,b=1,0
            for _ in range(64):a,b=10*(a+b),6*a
            want=a+b
        else:want=10*16**63+6*10**63
        check(p.count==verify_weighted(v,f,p)==want,'capacity_256')
        check(len(p.blocks)==64 and all(sorted(b.weights)==[6,10] for b in p.blocks),'capacity_256_profile')
        check((len(p.twins),len(p.buckets))==((0,64) if name=='path' else (2,1)),'capacity_256_memory')
        cap.append(dict(topology=name,variables=len(v),clauses=len(f),blocks=len(p.blocks),twins=len(p.twins),buckets=len(p.buckets),model_count=want))
    v,f=dense(4);p=solve_weighted(v,f);b=p.blocks[0];t=p.quotient[0];st=p.twins[0];k=p.buckets[0]
    check(rejects(ValueError,lambda:verify_weighted(v,f,replace(p,blocks=(replace(b,weights=(11,5)),)+p.blocks[1:]))),'tamper')
    check(rejects(ValueError,lambda:verify_weighted(v,f,replace(p,blocks=(replace(b,labels=tuple(1-z for z in b.labels)),)+p.blocks[1:]))),'tamper')
    check(rejects(ValueError,lambda:verify_weighted(v,f,replace(p,quotient=(replace(t,values=tuple(1-z for z in t.values)),)+p.quotient[1:]))),'tamper')
    check(rejects(ValueError,lambda:verify_weighted(v,f,replace(p,twins=(replace(st,weights=(1,1)),)))),'tamper')
    check(rejects(ValueError,lambda:verify_weighted(v,f,replace(p,twins=(replace(st,clique=False),)))),'tamper')
    check(rejects(ValueError,lambda:verify_weighted(v,f,replace(p,buckets=(replace(k,marginal=replace(k.marginal,values=(p.count+1,))),)))),'tamper')
    check(rejects(ValueError,lambda:verify_weighted(v,f,replace(p,count=p.count+1))),'tamper')
    check(rejects(ValueError,lambda:verify_weighted(v,f,replace(p,witness=tuple(-x for x in p.witness)))),'tamper')
    check(rejects(ValueError,lambda:solve_weighted(v,f,blocks=((1,),))),'partition_reject')
    check(weighted_report(v,f)['model_count']==p.count,'RIA_count')
    v,f=pigeonhole(3,2);check(weighted_report(v,f)['model_count']==0,'RIA_count')
    raw=json.loads((HERE/'weighted_memory_example.json').read_text());p=decode(raw)
    check(raw==json.loads(json.dumps(asdict(solve_weighted(p.variables,p.clauses)))) and verify_weighted(p.variables,p.clauses,p)==p.count,'frozen')
    return stats,cap

def benchmark(repeats=3):
    def med(fn,want):
        times=[]
        for _ in range(repeats):
            t=time.perf_counter_ns();a=fn();times.append((time.perf_counter_ns()-t)/1e6);ck(a==want,'count benchmark')
        return round(statistics.median(times),6)
    out=[]
    for h in (2,4,8,20):
        v,f=dense(h);p=solve_weighted(v,f);want=p.count;edges=tuple(combinations(range(h),2))
        a=dict(IWM_build=med(lambda:solve_weighted(v,f).count,want),IWM_verify=med(lambda:verify_weighted(v,f,p),want),
               conventional_given_graph_count=med(lambda:independent_count(h,edges,((10,6),)*h),want))
        gs='NOT_RUN';rs='NOT_RUN'
        try:
            q=solve_weighted(v,f,use_graph=False)
            a['generic_quotient_build']=med(lambda:solve_weighted(v,f,use_graph=False).count,want)
            a['generic_quotient_verify']=med(lambda:verify_weighted(v,f,q),want);gs='EXACT'
        except Hold as ex:gs='HOLD: '+str(ex)
        if h<=4:
            try:
                r=solve(v,f)
                a['RCE_build']=med(lambda:solve(v,f).count,want);a['RCE_verify']=med(lambda:verify(v,f,r),want);rs='EXACT'
            except Hold as ex:rs='HOLD: '+str(ex)
        out.append(dict(blocks=h,variables=len(v),clauses=len(f),count=want,generic=gs,RCE=rs,median_ms=a))
    return dict(repeats=repeats,results=out)

def certificate():
    stats,cap=replay()
    names=('nonlinear.py','nonlinear_integer.py','demand_nonlinear.py','compositional.py','complexity.py','prime_curvature.py','zero_recognition.py','zero_recognition_replay.py','decision_seam.py','decision_seam_replay.py','semantic_boundary.py','semantic_boundary_replay.py','adaptive_return.py','adaptive_return_replay.py','weighted_memory.py','weighted_memory_replay.py','weighted_memory_example.json','WEIGHTED_MEMORY.md')
    return dict(schema='IWM-1',checks=stats,total=sum(stats.values()),capacity=cap,
                sha256={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in names})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--benchmark',action='store_true');a.add_argument('--repeats',type=int,default=3);x=a.parse_args()
    if x.benchmark:print(json.dumps(benchmark(x.repeats),indent=2))
    else:
        c=certificate()
        if x.verify:ck(c==json.loads((HERE/'weighted_memory_certificate.json').read_text()),'frozen certificate')
        print(json.dumps(c,indent=2,sort_keys=True))
