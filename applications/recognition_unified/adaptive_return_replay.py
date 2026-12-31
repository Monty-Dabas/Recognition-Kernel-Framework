"""ANR exact replay, nonlinear-degree certificates and matched decision pilot."""
import argparse,hashlib,json,random,statistics,time
from collections import Counter
from dataclasses import asdict,replace
from itertools import combinations
from pathlib import Path
from .nonlinear import Hold
from .complexity import problem
from .zero_recognition import GF2,parity
from .zero_recognition_replay import brute,pigeonhole,parity_or
from .decision_seam import solve_seam,verify_seam,basis
from .decision_seam_replay import decode as decode_dsc
from .semantic_boundary_replay import sat_direct,obstruction
from .semantic_boundary import synthesize_return
from .zero_recognition import factors_for
from .adaptive_return import (compile_return,replay_return,solve_adaptive,verify_adaptive,
    solve_count_step,verify_count_step,minimal_selector,AdaptiveResult,Step,adaptive_report)

HERE=Path(__file__).resolve().parent
TABLE=0x1b7d

def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def rejects(err,fn):
    try:fn()
    except err:return True
    return False
def table_formula(n,mask):
    v=tuple(range(1,n+1))
    return v,tuple(tuple(-a if z>>i&1 else a for i,a in enumerate(v)) for z in range(1<<n) if not mask>>z&1)
def dense(h):
    v=tuple(range(1,4*h+1));bad=[x for x in range(16) if not TABLE>>x&1]
    f=tuple(tuple(-t if x>>k&1 else t for k,t in enumerate(tuple(range(4*i+1,4*i+5))+tuple(range(4*j+1,4*j+5))))
        for i,j in combinations(range(h),2) for a in bad for b in bad for x in [a|(b<<4)])
    return v,f

def holds(f,signs):
    return all(any(l in signs for l in q) for q in f)
def branches(v,f,h,pivot,y):
    qv=tuple(x for x in v if x!=pivot)
    ones={a for j,a in enumerate(qv) if y>>j&1}
    return tuple(holds(f,{a if ((a in ones)^bool(t and a in h)) else -a for a in v}) for t in (0,1))

def decode(j):
    return AdaptiveResult(tuple(j['variables']),tuple(map(tuple,j['clauses'])),
        tuple(Step(tuple(s['shift']),s['pivot'],s['clauses_in'],s['clauses_out'],s['conflicts'],s['pair_checks']) for s in j['steps']),
        decode_dsc(j['residual']),j['satisfiable'],tuple(j['witness']) if j['witness'] is not None else None)

def replay():
    stats={}
    def check(ok,key):ck(ok,key);stats[key]=stats.get(key,0)+1
    rng=random.Random(270101)
    pool=((1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2))
    cases=[((1,2),tuple(q for i,q in enumerate(pool) if mask>>i&1)) for mask in range(256)]
    for _ in range(220):
        n=rng.randrange(1,8);v=tuple(range(1,n+1))
        f=tuple(tuple(rng.choice(v)*rng.choice((-1,1)) for _ in range(rng.randrange(0,5))) for _ in range(rng.randrange(0,14)))
        cases.append((v,f))
    for _ in range(40):
        v=tuple(range(1,9));f=[]
        for _ in range(4):f.extend(parity_or(tuple(rng.sample(v,4))))
        cases.append((v,tuple(f)))
    cases += [((9,3,10,2),((9,9,3),(-9,3),(2,-2))),pigeonhole(3,2),table_formula(4,TABLE),obstruction(),dense(2),
              ((1,2,3),((1,2),(-1,3))),((1,),()),((1,),((),))]
    for v,f in cases:
        want=brute(v,f);p=solve_adaptive(v,f)
        check(p.satisfiable==bool(want) and verify_adaptive(v,f,p)==bool(want),'adaptive_decision')
        check(sat_direct(v,f)[0]==bool(want),'direct_baseline')
        h=tuple(a for a in v if rng.randrange(2)) or (v[0],)
        j=rng.choice(h);q=compile_return(v,f,h,j,count=True)
        check(q==replay_return(v,f,h,j,count=True),'independent_projection')
        a=b=0
        for y in range(1<<len(q.variables)):
            f0,f1=branches(v,f,h,j,y)
            signs={x if y>>i&1 else -x for i,x in enumerate(q.variables)}
            check(holds(q.support,signs)==(f0 or f1),'orbit_support')
            check(holds(q.both,signs)==(f0 and f1),'orbit_both')
            a+=f0 or f1;b+=f0 and f1
        check(a+b==want,'orbit_count')
        r=solve_count_step(v,f,h,j)
        check(r.count==want and verify_count_step(v,f,r)==want,'count_certificate')
    for v,f in (((),()),((),((),))):
        p=solve_adaptive(v,f);check(verify_adaptive(v,f,p)==bool(brute(v,f)),'empty')
    # Conflict guard: eliminating x from (x OR a) AND (NOT x OR b)
    v=(1,2,3);f=((1,2),(-1,3));p=compile_return(v,f,(1,),1,count=True)
    check(p.support==((2,3),),'conflict_shape')
    check(p.conflicts==1 and brute(p.variables,p.both)==1 and brute(p.variables,p.support)==3,'conflict_count')
    # Full linear obstruction of two small masks, but exact minimal nonlinear degree.
    degrees={}
    for n,M in ((4,TABLE),(6,0x99cbb003411fbd2a)):
        v,f=table_formula(n,M);fs=factors_for(v,f)
        allowed={a for a in range(1<<n) if M>>a&1}
        check(len(basis(tuple(x^min(allowed) for x in allowed),n))==n,'full_affine_hull')
        ns=Counter()
        for h in range(1,1<<n):
            L={x for x in allowed if x^h not in allowed}
            D=GF2(n)
            for x in L:D.insert(x^min(L))
            check(bool(L) and not D.insert(h),'linear_obstruction')
            check(synthesize_return(GF2(n),fs,h).status=='obstructed','SRB_obstruction')
            sh=tuple(a for i,a in enumerate(v) if h>>i&1);pivot=sh[0]
            q=compile_return(v,f,sh,pivot,count=True)
            check(q.conflicts==0,'nonlinear_compatibility')
            deg,poly=minimal_selector(v,f,sh,pivot);ns[deg]+=1
            check(deg>=2,'nonlinear_degree')
            for y in range(1<<(n-1)):
                f0,f1=branches(v,f,sh,pivot,y)
                t=sum((m&y)==m for m in poly)%2
                check(not (f0 or f1) or (f0,f1)[t],'selector')
            # Exact count identity for every direction of both obstruction masks.
            check(brute(q.variables,q.support)+brute(q.variables,q.both)==len(allowed),'obstruction_count')
        degrees[str(n)]=dict(sorted(ns.items()))
    check(degrees=={'4':{2:15},'6':{2:37,3:26}},'degree_distribution')
    # For the four-variable block, removing any coordinate leaves exactly
    # seven possible values; eliminating another coordinate fills the cube.
    A={x for x in range(16) if TABLE>>x&1}
    for i in range(4):
        check(len({x&~(1<<i) for x in A})==7,'block_projection')
        for j in range(4):
            if i!=j:check(len({x&~((1<<i)|(1<<j)) for x in A})==4,'block_completion')
    cap=[]
    for h in (2,4,8,12,20):
        v,f=dense(h);p=solve_adaptive(v,f)
        check(len(p.steps)==2*(h-1) and p.residual.clauses==() and p.residual.width==p.residual.global_rank==0,'dense_capacity')
        check(all(s.conflicts==0 for s in p.steps),'dense_no_conflict')
        check(verify_adaptive(v,f,p) and sat_direct(v,f)[0],'dense_decision')
        check(holds(f,set(p.witness)),'dense_witness')
        cap.append(dict(logical=h,variables=len(v),clauses=len(f),steps=len(p.steps),residual_width=p.residual.width,
                        residual_clauses=len(p.residual.clauses),pair_checks=sum(s.pair_checks for s in p.steps)))
    v,f=dense(8)
    check(rejects(Hold,lambda:solve_seam(v,f,decision_only=True)),'DSC_hold')
    check(rejects(Hold,lambda:solve_adaptive(v,f,max_steps=0)),'budget_hold')
    v,f=table_formula(4,TABLE);p=solve_adaptive(v,f)
    check(rejects(ValueError,lambda:verify_adaptive(v,f,replace(p,steps=(replace(p.steps[0],conflicts=1),)+p.steps[1:]))),'tamper')
    check(rejects(ValueError,lambda:verify_adaptive(v,f,replace(p,witness=tuple(-a for a in p.witness)))),'tamper')
    q=solve_count_step(v,f,(1,),1)
    check(q.count==10 and q.support.count==7 and q.both.count==3,'count_restoration')
    check(rejects(ValueError,lambda:verify_count_step(v,f,replace(q,count=q.count+1))),'tamper')
    check(rejects(ValueError,lambda:compile_return(v,f,(1,),2)),'tamper')
    v=tuple(range(1,16));f=((1,2,3,4,5,6,7,8),(-1,9,10,11,12,13,14,15))
    check(rejects(Hold,lambda:compile_return(v,f,(1,),1)),'arity_hold')
    v,f=table_formula(4,TABLE);check(adaptive_report(v,f)['curvature_positive'] is True,'RIA')
    v,f=pigeonhole(3,2);check(adaptive_report(v,f)['curvature_positive'] is False,'RIA')
    raw=json.loads((HERE/'adaptive_return_example.json').read_text());q=decode(raw)
    check(raw==json.loads(json.dumps(asdict(solve_adaptive(q.variables,q.clauses)))) and verify_adaptive(q.variables,q.clauses,q),'frozen')
    return stats,cap,degrees

def benchmark(repeats=3):
    def med(fn):
        times=[]
        for _ in range(repeats):
            t=time.perf_counter_ns();ans=fn();times.append((time.perf_counter_ns()-t)/1e6);ck(ans is True,'benchmark')
        return round(statistics.median(times),6)
    out=[]
    for h in (2,4,8,20):
        v,f=dense(h);p=solve_adaptive(v,f)
        a=dict(ANR_build=med(lambda:solve_adaptive(v,f).satisfiable),ANR_verify=med(lambda:verify_adaptive(v,f,p)),
               conventional_DPLL_checked_witness=med(lambda:sat_direct(v,f)[0]))
        status='NOT_RUN'
        if h<=8:
            try:
                q=solve_seam(v,f,decision_only=True)
                a['DSC_build']=med(lambda:solve_seam(v,f,decision_only=True).satisfiable)
                a['DSC_verify']=med(lambda:verify_seam(v,f,q));status='EXACT'
            except Hold as ex:status='HOLD: '+str(ex)
        out.append(dict(blocks=h,variables=len(v),clauses=len(f),steps=len(p.steps),DSC=status,median_ms=a))
    return dict(repeats=repeats,results=out)

def certificate():
    stats,cap,degrees=replay()
    files=('nonlinear.py','nonlinear_integer.py','demand_nonlinear.py','compositional.py','complexity.py','prime_curvature.py','zero_recognition.py','zero_recognition_replay.py','decision_seam.py','decision_seam_replay.py','semantic_boundary.py','semantic_boundary_replay.py','adaptive_return.py','adaptive_return_replay.py','adaptive_return_example.json','ADAPTIVE_RETURN.md')
    return dict(schema='ANR-1',checks=stats,total=sum(stats.values()),capacity=cap,selector_degrees=degrees,
                sha256={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in files})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--benchmark',action='store_true');a.add_argument('--repeats',type=int,default=3);x=a.parse_args()
    if x.benchmark:print(json.dumps(benchmark(x.repeats),indent=2))
    else:
        c=certificate()
        if x.verify:ck(json.loads(json.dumps(c))==json.loads((HERE/'adaptive_return_certificate.json').read_text()),'frozen certificate')
        print(json.dumps(c,indent=2,sort_keys=True))
