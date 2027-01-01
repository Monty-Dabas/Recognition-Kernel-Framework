"""NRLE v0.7 source-bound finite tests and matched replay."""
from fractions import Fraction as Q
from itertools import product,combinations
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from math import floor
import argparse,hashlib,json,platform
import numpy as np
from adaptive_recognition_capacity import *
from intrinsic_exponential_memory import (positions,demand_plan,demand_recognize,
    compile_row_bank,compile_integer_bank,row_integer_gate,exact_integer_argmax,compiled_bytes,row_cache_bytes)
from native_exponential_learning import update_leaves,predict
from native_exponential_learning_replay import ck,sha,forward_bank,float_bank
from adaptive_recognition_learning import fit_menu,encode,leaves,probs,pick,signature
from native_curvature_learning import fit_curvature_tree
from joint_recognition_memory import layout,signature_for
from recognition_learning_replay import split,digest
HERE=Path(__file__).resolve().parent
CERT=HERE/"adaptive_recognition_capacity_certificate.json"
BENCH=HERE/"adaptive_recognition_capacity_benchmark.json"

def timed(fn,reps):
    ts=[]
    for _ in range(reps):
        t=perf_counter_ns();out=fn();ts.append(perf_counter_ns()-t)
    return out,int(median(ts))

def rescan(plans,labels,budget=None):
    """Independent slow normalized Fraction oracle for adaptive policy."""
    known={};trace=[];curve=[]
    while True:
        decisions=decisions_from_cache(plans,known)
        curve.append(sum(x is not None for x in decisions))
        if all(x is not None for x in decisions) or (budget is not None and len(trace)>=budget):
            return decisions,tuple(trace),tuple(curve)
        scores={}
        for q,(base,weights,D) in enumerate(plans):
            if decisions[q] is not None:continue
            for e,w in weights:
                if e not in known:scores[e]=scores.get(e,Q(0))+Q(w,D)
        e=max(scores,key=lambda i:(scores[i],-i));known[e]=labels[e];trace.append(e)

def algebra():
    n=0
    initial=((Q(1,2),Q(1,2)),(Q(2,3),Q(1,3)),(Q(1,3),Q(2,3)),(Q(1,4),Q(3,4)))
    schedule=((0,2),(1,2),(0,3),(1,3),(0,2))
    pos=positions(schedule,4);routes=tuple(product((0,1),(2,3)))
    for a,b in ((1,2),(3,4),(2,5)):
        rows=compile_rows(initial,pos,a,b)
        plans,count=compile_query_bank(routes+(routes[0],),rows)
        n+=ck(count==len(routes) and plans[0] is plans[-1])
        plans=plans[:-1]
        n+=ck(plans==tuple(demand_plan(s,initial,pos,a,b) for s in routes))
        for labels in product(range(2),repeat=len(schedule)):
            full=update_leaves(initial,tuple(zip(schedule,labels)),a,b)
            exact=tuple(pick(predict(s,full)) for s in routes)
            for budget in (0,1,2,3,4,5,None):
                for route,plan in zip(routes,plans):
                    material=demand_recognize(plan,lambda j:labels[j],budget)
                    lazy=lazy_recognize(route,rows,lambda j:labels[j],budget)
                    n+=ck(lazy[:3]==material)
                    if lazy[0] is not None:n+=ck(lazy[0]==exact[routes.index(route)])
                j=joint_acquire(plans,lambda e:labels[e],budget)
                n+=ck(j[:3]==rescan(plans,labels,budget))
                n+=ck(len(j[1])==len(set(j[1])) and j[0]==decisions_from_cache(plans,{e:labels[e] for e in j[1]}))
                n+=ck(all(p is None or p==k for p,k in zip(j[0],exact)))
                if budget is None:n+=ck(j[0]==exact)
                # All completions of unread labels: no false PASS.
                known={e:labels[e] for e in j[1]};missing=tuple(e for e in range(len(schedule)) if e not in known)
                for extra in product(range(2),repeat=len(missing)):
                    f=dict(known);f.update(zip(missing,extra))
                    x=decisions_from_cache(plans,f)
                    n+=ck(all(p is None or p==k for p,k in zip(j[0],x)))
            for policy in ("recent","static"):
                q=joint_acquire(plans,lambda e:labels[e],policy=policy)
                n+=ck(q[0]==exact and len(set(q[1]))==len(q[1]))
            for policy in ("mass","recent"):
                q=sequential_shared(plans,lambda e:labels[e],policy)
                n+=ck(q[0]==exact and len(set(q[1]))==len(q[1]))
    # A concrete valid r=3/4 one-leaf model where greedy largest mass
    # is NOT minimum actual label reads, despite the top-k mass theorem.
    p=((Q(4,5),Q(1,5)),);pos=((0,1),);labels=(0,1)
    plans=(demand_plan((0,),p,pos),)
    q=joint_acquire(plans,lambda e:labels[e])
    n+=ck(q[1]==(1,0) and decisions_from_cache(plans,{0:0})==(0,))
    # Equality of unseen threshold and candidate: distinct event ID ties
    # must reproduce deterministic mass order. Missing/small horizon.
    rows=compile_rows(((Q(1,2),Q(1,2)),)*2,((0,),(1,)))
    plan=compiled_plan((0,1),rows)
    n+=ck(lazy_recognize((0,1),rows,lambda e:e)[:3]==demand_recognize(plan,lambda e:e))
    for fn in (lambda:compile_rows(((Q(1),Q(0)),),((1,0),)),
        lambda:compiled_plan((0,0),rows),lambda:joint_acquire(plans,lambda e:3),
        lambda:lazy_recognize((0,),rows,lambda e:0,budget=-1)):
        try:fn()
        except ValueError:n+=1
        else:raise AssertionError("invalid input accepted")
    return n

def trial(x,y,name,reps):
    v05=json.loads((HERE/"native_exponential_learning_certificate.json").read_text())["datasets"][name]
    v06=json.loads((HERE/"intrinsic_exponential_memory_certificate.json").read_text())["datasets"][name]
    fit,dev,test=split(y,20270101);c=len(set(y));fs=set(fit)
    fy=[v if i in fs else 0 for i,v in enumerate(y)]
    menu=fit_menu(x,fy,fit);b=encode(x,menu)
    trees=[fit_curvature_tree(b,fy,c,fit,seed=20270101+j,depth=13,min_leaf=2,
           mtry=None if j==0 else 48)[0] for j in range(25)]
    ends,maps=layout(trees);initial=tuple(probs(n.counts) for t in trees for n in leaves(t))
    schedule=tuple(signature_for(trees,maps,b[i]) for i in dev)
    labels=tuple(y[i] for i in dev);tests=tuple(signature_for(trees,maps,b[i]) for i in test)
    events=tuple(zip(schedule,labels));pos=positions(schedule,len(initial))
    ck(sha([signature(t) for t in trees])==v05["routing_sha256"] and digest(x,y)==v05["data_sha256"])
    full,tfull=timed(lambda:update_leaves(initial,events),reps)
    exact_v=tuple(predict(s,full) for s in tests)
    ck(sha([[str(v) for v in p] for p in exact_v])==v05["probability_sha256"])
    exact=tuple(pick(v) for v in exact_v)
    # Full-source exact integer argmax baseline, including update + cache.
    basecache,tbasecompile=timed(lambda:compile_integer_bank(tuple((p,Q(0)) for p in full)),reps)
    basepred,tbasequery=timed(lambda:tuple(exact_integer_argmax(s,basecache) for s in tests),reps)
    ck(basepred==exact)
    old,told=timed(lambda:tuple(demand_plan(s,initial,pos) for s in tests),reps)
    # Strong plan-preparation control: v0.6 with the SAME duplicate route cache.
    def conventional_cached_plan():
        cache={}
        for s in tests:
            if s not in cache:cache[s]=demand_plan(s,initial,pos)
        return tuple(cache[s] for s in tests)
    oldcache,toldcache=timed(conventional_cached_plan,reps)
    ck(oldcache==old)
    rows,trows=timed(lambda:compile_rows(initial,pos),reps)
    # Strong ordinary full-source exact baseline uses the SAME row
    # compilation and one pass of integer accumulation, no demand plans.
    frows,tfrows=timed(lambda:full_integer_rows(rows,labels),reps)
    ck(tuple(tuple(Q(v,d) for v in p) for d,p,_ in frows)==full)
    fpred,tfpred=timed(lambda:tuple(row_integer_gate(s,frows,exact=True) for s in tests),reps)
    fglobal,tfglobal=timed(lambda:full_global_cache(frows),reps)
    fgp,tfgp=timed(lambda:tuple(exact_integer_argmax(s,fglobal) for s in tests),reps)
    ck(fpred==fgp==exact)
    fc,tforward=timed(lambda:forward_bank(initial,events),reps)
    ck(fc==full)
    fl,tfloat=timed(lambda:float_bank(initial,events),reps)
    ck(float(np.max(np.abs(fl-np.array(full,dtype=float))))<1e-12)
    (plans,unique),tplan=timed(lambda:compile_query_bank(tests,rows),reps)
    ck(plans==old)
    # Direct argmax with only the union of required rows and source IDs.
    # No uncertainty scheduler; duplicate query routes share exact readouts.
    def demanded_direct():
        used=sorted({i for s in tests for i in s})
        ids=tuple(sorted({e for i in used for e,_ in rows[i].descending}))
        known={e:labels[e] for e in ids}
        D=lcm(*(rows[i].d for i in used))
        bank={}
        for i in used:
            row=rows[i];lo=list(row.prior)
            for e,w in row.descending:lo[known[e]]+=w
            bank[i]=tuple(v*(D//row.d) for v in lo)
        cache={}
        for s in tests:
            if s not in cache:
                cache[s]=max(range(c),key=lambda k:(sum(bank[i][k] for i in s),-k))
        return tuple(cache[s] for s in tests),ids
    (ddpred,ddids),tdd=timed(demanded_direct,reps)
    ck(ddpred==exact and set(ddids)=={e for p in plans for e,_ in p[1]})
    # Equal trace of per-query materialized and lazy demand recognition.
    read=lambda e:labels[e]
    mat,tmat=timed(lambda:tuple(demand_recognize(p,read) for p in plans),reps)
    lazy,tlazy=timed(lambda:tuple(lazy_recognize(s,rows,read) for s in tests),reps)
    ck(tuple(v[:3] for v in lazy)==mat and tuple(v[0] for v in mat)==exact)
    ck(sum(len(v[1]) for v in mat)==v06["demand_driven"]["mass_order"]["total_label_reads"])
    # All-demand batch, shared budget and exact gate in every policy.
    policies={};timings={};frontier_stats={}
    for policy in ("adaptive","recent","static"):
        v,t=timed(lambda:joint_acquire(plans,read,policy=policy),reps)
        ck(v[0]==exact and len(set(v[1]))==len(v[1]))
        ck(tuple(evaluate_prefix(plans,v[1],labels,len(v[1])))==exact)
        policies[policy]=v[1];timings[policy]=t;frontier_stats[policy]=v[3]
    for policy in ("mass","recent"):
        v,t=timed(lambda:sequential_shared(plans,read,policy),reps)
        ck(v[0]==exact and len(set(v[1]))==len(v[1]))
        policies["sequential_"+policy]=v[1];timings["sequential_"+policy]=t
    budgets=sorted({0,len(labels)//10,len(labels)//4,len(labels)//2,3*len(labels)//4,len(labels)})
    result={}
    for policy,trace in policies.items():
        curve={}
        for cap in budgets:
            dec=evaluate_prefix(plans,trace,labels,cap)
            ck(all(v is None or v==x for v,x in zip(dec,exact)))
            curve[str(cap)]={"pass":sum(x is not None for x in dec),"hold":sum(x is None for x in dec)}
            # Budgeted fresh run must have same acquisition prefix. One
            # nontrivial cap is independently executed, not just replayed.
            if cap==len(labels)//4:
                if policy.startswith("sequential_"):
                    actual=sequential_shared(plans,read,policy.removeprefix("sequential_"),cap)
                else:actual=joint_acquire(plans,read,cap,policy)
                ck(actual[0]==dec and actual[1]==trace[:cap])
        result[policy]={"unique_label_reads":len(trace),"curve":curve,
                        "trace_sha256":sha(trace)}
    coeff=sum(len(p[1]) for p in plans)
    out={"rows":len(y),"classes":c,"leaves":len(rows),"fit":len(fit),"dev":len(dev),"test":len(test),
         "routing_sha256":v05["routing_sha256"],"probability_sha256":v05["probability_sha256"],
         "unique_query_routes":unique,"ordinary_demanded_unique_reads":len(ddids),"label_reads_independent":sum(len(p[1]) for p in mat),
         "lazy_exact_trace_matches":len(lazy),"full_relevant_coefficients":coeff,
         "full_row_occurrences":sum(sum(len(pos[i]) for i in s) for s in tests),
         "lazy_discovered_coefficients":sum(p[3]["discovered_events"] for p in lazy),
         "lazy_row_entries_scanned":sum(p[3]["row_entries_scanned"] for p in lazy),
         "compiled_row_payload_bytes":row_bytes(rows),"materialized_query_payload_bytes":plan_bytes(plans),
         "batch_policies":result,"frontier_stats":frontier_stats}
    # A declared repeated-request stress test (same heldout feature routes,
    # no new independent statistical examples). Compares four repetitions
    # with cache vs repeated v0.6 plans (no artificial training changes).
    repeated=tests*4
    (repeatplans,repeatunique),tr=timed(lambda:compile_query_bank(repeated,rows),reps)
    ck(repeatplans==plans*4 and repeatunique==unique)
    out["repeated_route_control"]={"requests":len(repeated),"compiled_distinct":repeatunique}
    times={"v06_plan_ns":told,"v06_same_route_cache_plan_ns":toldcache,"row_compile_ns":trows,"compiled_plan_ns":tplan,
           "compiled_recognition_ns":tmat,"lazy_recognition_including_plan_ns":tlazy,
           "full_update_ns":tfull,"full_integer_compile_ns":tbasecompile,"full_integer_query_ns":tbasequery,
           "ordinary_forward_integer_update_ns":tforward,"ordinary_float_update_ns":tfloat,
           "ordinary_integer_row_cache_bytes":row_cache_bytes(frows),"ordinary_integer_row_accumulate_ns":tfrows,"ordinary_integer_row_query_ns":tfpred,
           "ordinary_demanded_direct_ns":tdd,"ordinary_integer_global_compile_ns":tfglobal,"ordinary_integer_global_query_ns":tfgp,
           "batch_policy_ns":timings,"repeated_compile_ns":tr,"full_compiled_cache_bytes":compiled_bytes(basecache)}
    return out,times

def main():
    import sklearn
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    parser=argparse.ArgumentParser();parser.add_argument("--write",action="store_true");args=parser.parse_args()
    result={"schema":"NRLE-0.7","sklearn":sklearn.__version__,"algebra_checks":algebra(),
            "v06_certificate_sha256":hashlib.sha256((HERE/"intrinsic_exponential_memory_certificate.json").read_bytes()).hexdigest(),
            "datasets":{}}
    timing={"python":platform.python_version(),"platform":platform.platform(),
            "scope":"local paired medians 3; shared frozen training/routing excluded; source read=local indexing; cache construction and exact baseline separated",
            "datasets":{}}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        x,y=loader(return_X_y=True);r,t=trial(x,list(map(int,y)),name,3 if args.write else 1)
        result["datasets"][name]=r;timing["datasets"][name]=t
        print(name,"plans ms",round(t["v06_plan_ns"]/1e6,3),round((t["row_compile_ns"]+t["compiled_plan_ns"])/1e6,3),
              "lazy discovered",r["lazy_discovered_coefficients"],"/",r["full_relevant_coefficients"],
              "batch reads",[(k,v["unique_label_reads"]) for k,v in r["batch_policies"].items()],flush=True)
    if args.write:
        CERT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        BENCH.write_text(json.dumps(timing,indent=2,sort_keys=True)+"\n")
    else:ck(result==json.loads(CERT.read_text()))
    print("exact replay PASS",result["algebra_checks"],flush=True)
if __name__=="__main__":main()
