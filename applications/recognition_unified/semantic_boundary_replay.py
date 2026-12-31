"""Exact SRB certificates, adversarial obstruction and matched decision controls."""
import argparse,hashlib,json,random,statistics,time
from dataclasses import asdict,replace
from itertools import combinations,product
from pathlib import Path
from .nonlinear import Hold
from .complexity import canonical,problem,restrict
from .zero_recognition import GF2,parity,xor_combination,factors_for,projected
from .zero_recognition_replay import brute,parity_or,pigeonhole,xor_cnf
from .decision_seam import solve_seam,verify_seam,basis,checked_intersection
from .decision_seam_replay import decode as decode_dsc
from .semantic_boundary import (Return,SemanticResult,solve_semantic,verify_semantic,
    residual_formula,check_return,synthesize_return,system,semantic_report)

HERE=Path(__file__).resolve().parent
TABLE=0x99cbb003411fbd2a

def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def rejects(error,fn):
    try:fn()
    except error:return True
    return False

def dense(h,parity_pairs=True):
    if parity_pairs:
        v=tuple(range(1,2*h+1));f=tuple(c for i,j in combinations(range(h),2)
                       for c in parity_or((2*i+1,2*i+2,2*j+1,2*j+2)))
    else:v=tuple(range(1,h+1));f=tuple(combinations(v,2))
    return v,f

def obstruction():
    v=tuple(range(1,7))
    return v,tuple(tuple(-a if z>>i&1 else a for i,a in enumerate(v))
                   for z in range(64) if not TABLE>>z&1)

def sat_direct(v,f):
    """Conventional CNF DPLL decision only: unit propagation, pure literals,
    shortest-clause branching, early return; emits a checked SAT witness."""
    v,f=problem(v,f)
    def visit(c,assign):
        if c==((),):return None
        if not c:return assign
        units=[q[0] for q in c if len(q)==1]
        if units:
            a=units[0];return visit(restrict(c,a),assign+(a,))
        signs={a for q in c for a in q};pure=next((a for a in sorted(signs,key=lambda a:(abs(a),a)) if -a not in signs),None)
        if pure is not None:return visit(restrict(c,pure),assign+(pure,))
        a=min(c,key=lambda q:(len(q),q))[0]
        for l in (a,-a):
            y=visit(restrict(c,l),assign+(l,))
            if y is not None:return y
        return None
    a=visit(f,())
    if a is None:return False,None
    signs=set(a);w=tuple(x if x in signs else -x for x in v)
    ck(all(any(q in w for q in cl) for cl in f),'direct witness')
    return True,w

def decode(j):
    r=decode_dsc(j['residual']);p=j['initial']
    from .zero_recognition import Step
    from .decision_seam import Prep
    p=Prep(tuple(Step(**q) for q in p['steps']),p['contradiction'],p['x'],tuple(p['columns']))
    return SemanticResult(tuple(j['variables']),tuple(map(tuple,j['clauses'])),p,
        tuple(Return(**q) for q in j['returns']),r,j['attempts'],j['stopped'],j['satisfiable'],
        tuple(j['witness']) if j['witness'] is not None else None)

def replay():
    stats={}
    def check(ok,key):ck(ok,key);stats[key]=stats.get(key,0)+1
    rng=random.Random(270101)
    pool=[(1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2)]
    cases=[((1,2),tuple(q for i,q in enumerate(pool) if mask>>i&1)) for mask in range(256)]
    for _ in range(250):
        n=rng.randrange(1,8);v=tuple(range(1,n+1))
        f=tuple(tuple(rng.choice(v)*rng.choice((-1,1)) for _ in range(rng.randrange(1,5)))
                for _ in range(rng.randrange(0,13)))
        cases.append((v,f))
    for _ in range(50):
        v=tuple(range(1,9));f=[]
        for _ in range(5):f.extend(parity_or(tuple(rng.sample(v,4))))
        if rng.randrange(2):f.extend(xor_cnf(tuple(rng.sample(v,3)),rng.randrange(2)))
        cases.append((v,tuple(f)))
    cases += [((),()),((),((),)),((9,3,10,2),((9,9,3),(-9,3),(2,-2))),pigeonhole(3,2),dense(4),obstruction()]
    for v,f in cases:
        want=bool(brute(v,f));p=solve_semantic(v,f)
        check(p.satisfiable==want and p.residual.count is None,'decision')
        check(verify_semantic(v,f,p)==want,'certificate')
        check(sat_direct(v,f)[0]==want,'conventional_decision')
        q=solve_seam(v,f,decision_only=True)
        check(verify_seam(v,f,q)==want,'DSC_decision')
        # Explicit global assignment replay of every accepted return on small systems.
        v0,c=problem(v,f);fs=factors_for(v0,c);s=system(len(v0),p.initial)
        for st in p.returns:
            x,cols=s.affine();points=tuple(x^xor_combination(z,cols) for z in range(1<<len(cols)))
            truth=lambda t:all(projected(t,g.scope) in g.allowed for g in fs)
            check(all(not truth(t) or truth(t if parity(t&st.row)==st.target else t^st.shift) for t in points),'global_retraction')
            check(check_return(s,fs,st),'local_retraction')
    # Exact fixed-direction synthesis against every linear anchor on
    # explicit small affine spaces, including arbitrary homogeneous shifts.
    for _ in range(200):
        n=rng.randrange(2,7);v=tuple(range(1,n+1));f=tuple(tuple(rng.choice(v)*rng.choice((-1,1)) for _ in range(rng.randrange(1,5))) for _ in range(8))
        v,c=problem(v,f);fs=factors_for(v,c);s=GF2(n)
        for _ in range(rng.randrange(0,n)):
            a=rng.randrange(1,1<<n);x,_=s.affine();s.insert(a,parity(a&x))
        x,cols=s.affine()
        if not cols:continue
        points=tuple(x^xor_combination(t,cols) for t in range(1<<len(cols)))
        h=xor_combination(rng.randrange(1,1<<len(cols)),cols)
        bad={t for t in points if any(projected(t,g.scope) in g.allowed and projected(t^h,g.scope) not in g.allowed for g in fs)}
        possible=[a for a in range(1,1<<n) if parity(a&h) and len({parity(t&a) for t in bad})<=1]
        got=synthesize_return(s,fs,h)
        expected='invariant' if not bad else 'return' if possible else 'obstructed'
        check(got.status==expected,'synthesis')
        if bad:
            base=min(bad);check(got.leakage_rank==len(basis(tuple(t^base for t in bad),n)),'leakage_rank')
        if got.choice:
            check(got.choice.row in possible and all(parity(t&got.choice.row)==got.choice.target for t in bad),'synthesis_anchor')
            check(check_return(s,fs,got.choice),'synthesis_return')
    # Exact boundary rank drop on quotient by a shared nonzero covector.
    for _ in range(400):
        n=rng.randrange(2,9);a=rng.randrange(1,1<<n)
        l=basis((a,)+tuple(rng.randrange(1<<n) for _ in range(rng.randrange(8))),n)
        r=basis((a,)+tuple(rng.randrange(1<<n) for _ in range(rng.randrange(8))),n)
        b=checked_intersection(l,r,n);pivot=a&-a
        q=lambda row:row^a if row&pivot else row
        lb=basis(tuple(map(q,l)),n);rb=basis(tuple(map(q,r)),n)
        check(len(checked_intersection(lb,rb,n))==len(b)-1,'seam_rank_drop')
    # Explicit obstruction, all 63 nonzero h and every anchor orientation.
    v,f=obstruction();fs=factors_for(v,f);A={x for x in range(64) if TABLE>>x&1}
    p=solve_semantic(v,f)
    check(not p.initial.steps and not p.returns and p.residual.global_rank==6 and p.satisfiable,'fixed_point')
    for h in range(1,64):
        bad={x for x in A if x^h not in A};b=min(bad)
        check(len(basis(tuple(x^b for x in bad),6))==6,'obstruction_span')
        check(synthesize_return(GF2(6),fs,h).status=='obstructed','obstruction_synthesis')
        for a in range(1,64):
            if parity(a&h):
                check({parity(a&x) for x in bad}=={0,1},'obstruction_anchor')
    cap=[]
    for h in (4,8,16,24):
        v,f=dense(h);p=solve_semantic(v,f)
        check(len(p.returns)==h-1 and p.residual.global_rank==p.residual.width==0 and not p.initial.steps,'dense_capacity')
        check(verify_semantic(v,f,p) and sat_direct(v,f)[0],'dense_decision')
        check(all(any(a in p.witness for a in c) for c in f),'dense_witness')
        cap.append(dict(logical=h,variables=len(v),clauses=len(f),returns=len(p.returns),seam_width=p.residual.width,rank=p.residual.global_rank,attempts=p.attempts))
    v,f=dense(24)
    check(rejects(Hold,lambda:solve_seam(v,f,decision_only=True)),'old_DSC_hold')
    check(rejects(Hold,lambda:solve_semantic(v,f,max_attempts=0)),'budget_hold')
    v,f=dense(4);p=solve_semantic(v,f)
    # 80 original assignments, 32 after fixing 3 parity rows: decision only.
    check(brute(v,f)==80 and brute(v,residual_formula(v,p.clauses,p.returns))==32,'count_not_preserved')
    a=p.returns[0]
    for st in (replace(a,target=1-a.target),replace(a,shift=0),replace(a,row=1<<len(v))):
        check(rejects(ValueError,lambda:verify_semantic(v,f,replace(p,returns=(st,)+p.returns[1:]))),'tamper')
    check(rejects(ValueError,lambda:verify_semantic(v,f,replace(p,returns=p.returns[:-1]))),'tamper')
    check(rejects(ValueError,lambda:verify_semantic(v,f,replace(p,satisfiable=False))),'tamper')
    check(rejects(ValueError,lambda:verify_semantic(v,f,replace(p,witness=tuple(-a for a in v)))),'tamper')
    check(semantic_report(v,f)['curvature_positive'] is True,'RIA')
    v,f=pigeonhole(3,2);check(semantic_report(v,f)['curvature_positive'] is False,'RIA')
    j=json.loads((HERE/'semantic_boundary_example.json').read_text());q=decode(j)
    check(j==json.loads(json.dumps(asdict(solve_semantic(q.variables,q.clauses)))) and verify_semantic(q.variables,q.clauses,q),'frozen')
    return stats,cap

def benchmark(repeats=3):
    def med(fn):
        times=[]
        for _ in range(repeats):
            t=time.perf_counter_ns();q=fn();times.append((time.perf_counter_ns()-t)/1e6);ck(q is True,'benchmark')
        return round(statistics.median(times),6)
    out=[]
    for h,parity in ((8,False),(8,True),(16,True),(24,True)):
        v,f=dense(h,parity);p=solve_semantic(v,f)
        times=dict(SRB_build=med(lambda:solve_semantic(v,f).satisfiable),SRB_verify=med(lambda:verify_semantic(v,f,p)),conventional_DPLL_decision_checked_witness=med(lambda:sat_direct(v,f)[0]))
        try:
            q=solve_seam(v,f,decision_only=True)
            times['DSC_build']=med(lambda:solve_seam(v,f,decision_only=True).satisfiable)
            times['DSC_verify']=med(lambda:verify_seam(v,f,q));status='EXACT'
        except Hold as e:status='HOLD: '+str(e)
        out.append(dict(logical=h,parity_pairs=parity,variables=len(v),clauses=len(f),DSC=status,returns=len(p.returns),width=p.residual.width,median_ms=times))
    return dict(repeats=repeats,results=out)

def certificate():
    stats,cap=replay()
    files=('nonlinear.py','nonlinear_integer.py','demand_nonlinear.py','compositional.py','complexity.py','prime_curvature.py','zero_recognition.py','zero_recognition_replay.py','decision_seam.py','decision_seam_replay.py','semantic_boundary.py','semantic_boundary_replay.py','semantic_boundary_example.json','SEMANTIC_BOUNDARY.md')
    return dict(schema='SRB-1',checks=stats,total=sum(stats.values()),capacity=cap,
        sha256={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in files})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--benchmark',action='store_true')
    a.add_argument('--repeats',type=int,default=3);x=a.parse_args()
    if x.benchmark:print(json.dumps(benchmark(x.repeats),indent=2))
    else:
        c=certificate()
        if x.verify:ck(c==json.loads((HERE/'semantic_boundary_certificate.json').read_text()),'frozen certificate')
        print(json.dumps(c,indent=2,sort_keys=True))
