"""Exact proofs replay, independent controls, matched benchmarks, no assert."""
import argparse
import hashlib
import json
import random
import statistics
import time
from dataclasses import replace, asdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product, combinations
from pathlib import Path
from .nonlinear import Hold
from .adaptive_nonlinear_replay import check,raises,var,plus,apply,evaluate
from .demand_nonlinear import compile_demand
from .compositional import Circuit,compile_trace
from .complexity import solve,verify,frontier_width,Node,Result,grid_family,grid_midpoint_witness
from .ria import recognize,recognize_traces

HERE=Path(__file__).resolve().parent

def brute(v,f):
    answer=0
    for bits in product((False,True),repeat=len(v)):
        chosen={x if b else -x for x,b in zip(v,bits,strict=True)}
        answer+=all(any(l in chosen for l in c) for c in f)
    return answer

def conventional(v,f):
    """Independent conventional memoized DPLL with unit propagation and
    incidence decomposition. Count only, not a proof artifact."""
    fs=frozenset(frozenset(c) for c in f if not any(-l in c for l in c))
    def co(f,l):
        return frozenset(c-{ -l } for c in f if l not in c)
    @lru_cache(None)
    def visit(s,f):
        if frozenset() in f:return 0
        if not f:return 2**len(s)
        used=frozenset(abs(l) for c in f for l in c)
        if used!=s:return 2**len(s-used)*visit(used,f)
        units=sorted(next(iter(c)) for c in f if len(c)==1)
        if units:
            l=units[0];return visit(s-{abs(l)},co(f,l))
        # Independent union-by-overlap decomposition.
        remaining=set(f);parts=[]
        while remaining:
            first=remaining.pop();cc={first};vv=set(map(abs,first))
            while True:
                touch={a for a in remaining if vv.intersection(map(abs,a))}
                if not touch:break
                remaining-=touch;cc|=touch;vv.update(abs(l) for a in touch for l in a)
            parts.append((frozenset(vv),frozenset(cc)))
        if len(parts)>1:
            val=1
            for a,b in parts:val*=visit(a,b)
            return val
        freq={x:sum(x in c or -x in c for c in f) for x in s}
        x=min(s,key=lambda x:(-freq[x],x))
        return visit(s-{x},co(f,-x))+visit(s-{x},co(f,x))
    return visit(frozenset(v),fs)

def pairs(m,interleaved=True):
    v=tuple(x for i in range(1,m+1) for x in (i,m+i)) if interleaved else tuple(range(1,2*m+1))
    return v,tuple((-i,m+i) for i in range(1,m+1))

def polynomial_system():
    x=var(1,0);f={(2,):Q(1),(0,):Q(-2)}
    return {'x':(1,[x])},{'q':('x','x',[f])}

def sources():
    a=(HERE/'ria_bell_source.json').read_bytes();b=(HERE/'ria_orq_source.json').read_bytes()
    def gitblob(x):return hashlib.sha1(b'blob '+str(len(x)).encode()+b'\0'+x).hexdigest()
    check(gitblob(a)=='1456189d52c432108df42aeef2a8338cee44753c','pinned quantum source')
    check(gitblob(b)=='cb945d0e7f67b91c488e8375bb40328e6356d6a4','pinned AI source')
    return json.loads(a),json.loads(b)

def frozen_examples():
    cases=[('ordered_7_pairs',*pairs(7)),('contradictory_units',(1,),[(1,),(-1,)])]
    return [{'name':name,'variables':v,'clauses':f,'proof':asdict(solve(v,f,mode='ordered'))} for name,v,f in cases]

def decode_example(obj):
    raw=obj['proof']
    nodes=tuple(Node(tuple(n['scope']),tuple(tuple(c) for c in n['cnf']),n['rule'],
                     n['choice'],tuple(n['children']),n['count']) for n in raw['nodes'])
    return Result(nodes,raw['root'],raw['hits'],raw['mode'])

def replay():
    counts=dict(circuit=0,trace=0,identity=0,solver=0,proof=0,width=0,ria=0,negative=0)
    def ck(ok,key):
        check(ok,key);counts[key]+=1
    # Canonical structural identities and exact algebraic fallback.
    c=Circuit(2);x,y=c.variables
    ck(c.add(x,y)==c.add(y,x),'identity')
    ck(c.mul(x,y)==c.mul(y,x),'identity')
    ck(c.add(x,x)==c.mul(c.const(2),x),'identity')
    a=c.pow(c.add(x,y),2)
    b=c.add(c.add(c.pow(x,2),c.mul(c.const(2),c.mul(x,y))),c.pow(y,2))
    ck(c.compare(a,b).status=='EQUAL','identity')
    ck(c.compare(a,c.add(b,c.one),probes=[(0,0)]).status=='DISTINCT','identity')
    z=c.pow(c.add(x,y),128)
    r=c.pow(c.add(y,c.add(x,c.zero)),128)
    ck(c.compare(z,r,degree_cap=0).method=='structural','identity')
    distinct=c.add(z,c.one)
    ck(c.compare(z,distinct,degree_cap=0).status=='HOLD','identity')
    ck(c.compare(z,distinct,degree_cap=0,probes=[(0,0)]).status=='DISTINCT','identity')
    # Equal on all listed probes is not equality evidence.
    p=c.mul(x,c.add(x,c.const(-1)))
    ck(c.compare(p,c.zero,degree_cap=0,probes=[(0,0),(1,0)]).status=='HOLD','identity')
    rng=random.Random(20261231)
    for _ in range(200):
        p={}
        for i in range(5):
            e=(rng.randrange(4),rng.randrange(4));p[e]=Q(rng.randrange(-5,6),rng.randrange(1,6))
        a=c.from_polynomial(p)
        for _ in range(3):
            xx=tuple(Q(rng.randrange(-3,4),3) for _ in range(2))
            ck(c.evaluate((a,),xx)==(evaluate(p,xx),),'circuit')
        ck(c.expand((a,))[0]=={e:v for e,v in p.items() if v},'circuit')
    # Typed rectangular and switched actual words: direct prefix oracle.
    x,y=var(2,0),var(2,1);u=var(1,0)
    nodes={'a':(2,[x,y]),'b':(1,[u])}
    edges={'ab':('a','b',[plus(x,var(2,1,2))]),'ba':('b','a',[u,var(1,0,2)]),
           'aa':('a','a',[y,plus(x,y)]),'bb':('b','b',[plus(u,{(0,):Q(1,2)})])}
    def visit(start,state,word,node,z,expected,h):
        t=compile_trace(nodes,edges,start,word)
        ck(t.evaluate(state)==tuple(expected),'trace')
        if h:
            for label,(i,j,act) in edges.items():
                if i==node:
                    w=apply(act,z)
                    visit(start,state,word+(label,),j,w,expected+[tuple(evaluate(p,w) for p in nodes[j][1])],h-1)
    for start,(n,ps) in nodes.items():
        for seed in range(-2,3):
            state=tuple(Q(seed+j,3) for j in range(n))
            visit(start,state,(),start,state,[tuple(evaluate(p,state) for p in ps)],4)
    nodes,edges=polynomial_system();t=compile_trace(nodes,edges,'x',('q',)*20)
    ck(t.circuit.degree_bound(t.output_roots[-1])==(2**20,),'trace')
    ck(t.circuit.size<=45,'trace')
    ck(t.evaluate([2])==((Q(2),),)*21,'trace')
    ck(t.evaluate([-2])==((Q(-2),),)+((Q(2),),)*20,'trace')
    ck(raises(Hold,lambda:t.circuit.expand(t.output_roots[-1],degree_cap=1024)),'negative')
    ck(raises(Hold,lambda:t.evaluate([3])),'negative')
    ck(raises(ValueError,lambda:compile_trace(nodes,edges,'x',['BAD'])),'negative')
    ck(raises(Hold,lambda:compile_trace(nodes,edges,'x',['q']*33)),'negative')
    ck(raises(Hold,lambda:compile_trace(nodes,edges,'x',['q']*20,max_nodes=10)),'negative')
    # Exhaust all 256 two-variable normalized formula subsets plus random.
    pool=[(1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2)]
    cases=[((1,2),[a for i,a in enumerate(pool) if mask>>i&1]) for mask in range(256)]
    for _ in range(300):
        n=rng.randrange(1,7);v=tuple(range(1,n+1))
        f=[tuple(rng.choice(v)*rng.choice((-1,1)) for _ in range(rng.randrange(0,5))) for _ in range(rng.randrange(0,12))]
        cases.append((v,f))
    for v,f in cases:
        expected=brute(v,f)
        ck(conventional(v,f)==expected,'solver')
        for mode in ('ordered','adaptive'):
            r=solve(v,f,mode=mode)
            ck(r.count==expected and r.sat==(expected>0),'solver')
            ck(verify(v,f,r)==expected,'proof')
    # Arbitrary labels/order, unused variables, tautologies, duplicate literals.
    v=(9,2,5,8);f=[(9,9,2),(5,-5),(-9,2)]
    r=solve(v,f)
    ck(r.count==brute(v,f)==8 and verify(v,f,r)==8,'proof')
    # Worked complexity obstruction: distinct midpoint residuals (not a lower
    # bound on arbitrary algorithms). Each sorted true-a subset maps to units.
    for m in range(1,9):
        v,f=pairs(m,False);r=solve(v,f,mode='ordered')
        mids={n.cnf for n in r.nodes if n.scope==tuple(range(m+1,2*m+1))}
        expected={tuple((m+i,) for i in range(1,m+1) if mask>>(i-1)&1) for mask in range(2**m)}
        ck(mids==expected and len(mids)==2**m,'width')
        ck(frontier_width(v,f)==m and verify(v,f,r)==3**m,'width')
        v,f=pairs(m);r=solve(v,f,mode='ordered')
        ck(frontier_width(v,f)==1 and len(r.nodes)<=4*m+1 and verify(v,f,r)==3**m,'width')
    # Every balanced cut of 2x2 and 4x4, not merely a sampled variable order.
    # Confirm greedy crossing induced matching and the direct distinguishing
    # assignment for each subset of its assigned endpoints.
    for side in (2,4,6,8):
        v,edges=grid_family(side);half=len(v)//2
        cuts=combinations(v,half) if side<=4 else (rng.sample(v,half) for _ in range(48))
        original={frozenset(e) for e in edges}
        for cut in cuts:
            a=set(cut);b=set(v)-a
            cross,matching=grid_midpoint_witness(side,cut)
            ck(len(cross)>=side//2 and len(matching)*40>=len(cross),'width')
            ck(set(cross)=={(u,w) if u in a else (w,u) for u,w in edges if (u in a)!=(w in a)},'width')
            endpoints=[x for edge in matching for x in edge]
            ck(len(endpoints)==len(set(endpoints)) and all(u in a and w in b and frozenset((u,w)) in original for u,w in matching)
               and {e for e in original if e<=set(endpoints)}=={frozenset(e) for e in matching},'width')
            # For selected f_a=false, evaluating at a future assignment with
            # only matched b_j false distinguishes whether a_j was selected.
            # Test the empty subset, singletons, full subset, and all subsets
            # for exhaustive small grids; large sampled cuts use signed masks.
            masks=range(1<<len(matching)) if side<=4 else [0,(1<<len(matching))-1]+[1<<i for i in range(len(matching))]
            for mask in masks:
                false_a={u for i,(u,w) in enumerate(matching) if mask>>i&1}
                for i,(u,w) in enumerate(matching):
                    false_set=false_a|{w}
                    truth=all(not (s in false_set and t in false_set) for s,t in edges)
                    ck(truth==(not bool(mask>>i&1)),'width')
    v,f=pairs(6);r=solve(v,f,mode='ordered');tree=solve(v,f,mode='ordered',memo=False)
    ck(r.count==tree.count and len(r.nodes)<len(tree.nodes) and verify(v,f,tree)==r.count,'proof')
    # Tampered counts/edges/formula and resource gates.
    bad=replace(r,nodes=r.nodes[:-1]+(replace(r.nodes[-1],count=r.count+1),))
    ck(raises(ValueError,lambda:verify(v,f,bad)),'negative')
    bad=replace(r,nodes=r.nodes[:-1]+(replace(r.nodes[-1],children=(r.root,r.root)),))
    ck(raises(ValueError,lambda:verify(v,f,bad)),'negative')
    ck(raises(ValueError,lambda:verify(v,[(v[0],)],r)),'negative')
    ck(raises(ValueError,lambda:solve([1],[(2,)])),'negative')
    ck(raises(Hold,lambda:solve(v,f,mode='ordered',max_nodes=1)),'negative')
    frozen=json.loads((HERE/'pnp_example_proofs.json').read_text())
    ck(frozen==json.loads(json.dumps(frozen_examples())),'proof')
    for obj in frozen:
        r=decode_example(obj)
        ck(verify(obj['variables'],obj['clauses'],r)==r.count==brute(tuple(obj['variables']),obj['clauses']),'proof')
    # RIA: real pinned ideal calculator signatures and existing AI synthetic
    # observation fixture; SAT selector agrees with direct filtering.
    bell,orq=sources();probes=bell['probe_order'];table=bell['signatures']
    iz=probes.index('ZZ')
    for name,row in table.items():
        for columns in [(iz,),tuple(range(len(probes)))]:
            obs=tuple((j,row[j]) for j in columns)
            p=recognize(table,obs,source='pinned Bell ideal simulation')
            expected=tuple(k for k,r in table.items() if all(r[j]==x for j,x in obs))
            ck(p.compatible==expected and p.count==len(expected),'ria')
        ck(recognize(table,tuple(enumerate(row)),source='Bell').status=='UNIQUE','ria')
    ck(recognize(table,[(iz,9)],source='Bell').status=='CONFLICT','ria')
    rows=orq['circles']['traces']
    signatures={k:tuple(Q(x)**2+Q(y)**2 for x,y in v) for k,v in rows.items()}
    for k,r in signatures.items():
        p=recognize(signatures,[(0,r[0])],source='ORQ controlled circle records')
        ck(p.compatible==(k,) and p.status=='UNIQUE','ria')
    ck(recognize(signatures,[],source='ORQ').status=='AMBIGUOUS','ria')
    ck(recognize(signatures,[(0,2)],source='ORQ').status=='CONFLICT','ria')
    # End-to-end trace -> exact observations -> RCE proof, and ECC-only high-degree path.
    nd={'x':(1,[var(1,0)])}
    ed={'s':('x','x',[var(1,0,2)]),'a':('x','x',[plus(var(1,0),{(0,):1})])}
    choices={'ss':['s','s'],'aa':['a','a'],'sa':['s','a'],'as':['a','s']}
    p=recognize_traces(nd,ed,'x',[2],choices,[(2,0,5)],source='declared trace')
    ck(p.dnrc_crosschecked and p.recognition.compatible==('sa',),'ria')
    p=recognize_traces(nd,ed,'x',[1],choices,[(0,0,1)],source='declared trace')
    ck(p.dnrc_crosschecked and p.recognition.count==4,'ria')
    # Deliberate high degree forces DNRC term/degree refusal while ECC remains exact.
    # Use sparse input with degree beyond v0.3's total degree boundary on second composition.
    huge=1<<40
    ed={'p':('x','x',[{(huge,):1}])}
    p=recognize_traces(nd,ed,'x',[1],{'pp':['p','p']},[(2,0,1)],source='declared high degree')
    ck(not p.dnrc_crosschecked and p.recognition.compatible==('pp',),'ria')
    return counts

def benchmark(repeats=5,m=7,h=7):
    def timeit(fn,expected):
        ts=[]
        for _ in range(repeats):
            t=time.perf_counter();value=fn();ts.append(1000*(time.perf_counter()-t))
            check(value==expected,'matched output')
        return round(statistics.median(ts),6)
    v,f=pairs(m);want=3**m
    a=solve(v,f,mode='ordered');b=solve(v,f,mode='ordered',memo=False);d=solve(v,f)
    sat={'pairs':m,'variables':2*m,'count':want,'ordered_width':frontier_width(v,f),
         'proof_nodes':{'recognition_dag':len(a.nodes),'uncached_tree':len(b.nodes),'adaptive_dag':len(d.nodes)},
         'median_ms':{
            'recognition_dag_build':timeit(lambda:solve(v,f,mode='ordered').count,want),
            'uncached_tree_build':timeit(lambda:solve(v,f,mode='ordered',memo=False).count,want),
            'adaptive_proof_build':timeit(lambda:solve(v,f).count,want),
            'recognition_dag_verify':timeit(lambda:verify(v,f,a),want),
            'tree_verify':timeit(lambda:verify(v,f,b),want),
            'conventional_cached_count_only':timeit(lambda:conventional(v,f),want),
            'truth_table_count_only':timeit(lambda:brute(v,f),want)}}
    # Connected 3-CNF with deterministic seed and an independent pigeonhole
    # UNSAT control (five pigeons, four holes). Count/proof contracts separated.
    rng=random.Random(163)
    vv=tuple(range(1,13))
    ff=[tuple(x*rng.choice((-1,1)) for x in rng.sample(vv,3)) for _ in range(36)]
    # Guarantee connected incidence without conditioning on satisfiability.
    ff += [(i,i+1) for i in range(1,12)]
    def pigeonhole(pigeons,holes):
        idx=lambda i,j:i*holes+j+1
        f=[tuple(idx(i,j) for j in range(holes)) for i in range(pigeons)]
        f += [(-idx(i,j),-idx(k,j)) for j in range(holes) for i in range(pigeons) for k in range(i+1,pigeons)]
        return tuple(range(1,pigeons*holes+1)),f
    vv2,ff2=pigeonhole(5,4)
    controls={}
    for name,vs,fs in [('connected_3cnf',vv,ff),('pigeonhole_unsat',vv2,ff2)]:
        expected=conventional(vs,fs);proof=solve(vs,fs);check(verify(vs,fs,proof)==expected,'control proof')
        if name=='connected_3cnf':check(brute(vs,fs)==expected,'connected brute')
        else:check(expected==0,'pigeonhole')
        controls[name]={'variables':len(vs),'clauses':len(fs),'count':expected,'proof_nodes':len(proof.nodes),
                        'median_ms':{'adaptive_proof_build':timeit(lambda:solve(vs,fs).count,expected),
                                     'proof_verify':timeit(lambda:verify(vs,fs,proof),expected),
                                     'conventional_cached_count_only':timeit(lambda:conventional(vs,fs),expected)}}
    sat['controls']=controls
    nd,ed=polynomial_system();word=('q',)*h;state=(Q(3),)
    def direct():
        x=state[0];out=[(x,)]
        for _ in word:x=x*x-2;out.append((x,))
        return tuple(out)
    expected=direct();t=compile_trace(nd,ed,'x',word)
    def lift():
        p=compile_demand(nd,ed,h,starts=['x']);b=p.encode('x',state);out=[p.read(b)]
        for label in word:b=p.advance(b,label);out.append(p.read(b))
        return tuple(out)
    trace={'horizon':h,'nodes':t.circuit.size,'degree_bound':t.circuit.degree_bound(t.output_roots[-1])[0],
           'median_ms':{'dag_compile_and_evaluate':timeit(lambda:compile_trace(nd,ed,'x',word).evaluate(state),expected),
                        'dag_warm_evaluate':timeit(lambda:t.evaluate(state),expected),
                        'v03_compile_and_evaluate':timeit(lift,expected),
                        'direct_recurrence':timeit(direct,expected)}}
    return {'repeats':repeats,'sat':sat,'compositional':trace}

def certificate():
    c=replay()
    files=('nonlinear.py','nonlinear_integer.py','demand_nonlinear.py','compositional.py','complexity.py',
           'ria.py','pnp_algebra_replay.py','ria_bell_source.json','ria_orq_source.json','pnp_example_proofs.json')
    return {'schema':'recognition-pnp-algebra-1','checks':c,'total':sum(c.values()),
            'sha256':{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in files}}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--verify',action='store_true');parser.add_argument('--benchmark',action='store_true')
    parser.add_argument('--repeats',type=int,default=5);parser.add_argument('--pairs',type=int,default=7)
    parser.add_argument('--horizon',type=int,default=7);a=parser.parse_args()
    if a.benchmark:print(json.dumps(benchmark(a.repeats,a.pairs,a.horizon),indent=2));return
    c=certificate()
    if a.verify:check(c==json.loads((HERE/'pnp_algebra_certificate.json').read_text()),'frozen certificate')
    print(json.dumps(c,indent=2,sort_keys=True))
if __name__=='__main__':main()
