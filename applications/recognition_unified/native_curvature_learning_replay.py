"""NCLE exact source identities, signed curvature training and exponential readout."""
from fractions import Fraction as Q
from itertools import product
from math import factorial
from statistics import median
from time import perf_counter_ns
from pathlib import Path
import argparse,hashlib,json,platform
import numpy as np
from adaptive_recognition_learning import fit_menu,encode,fit_tree,signature,gain,forest_predictions,pick,leaves
from recognition_learning_replay import split,digest
from joint_recognition_memory import JointSchema,JointMemory,layout,signature_for,compiled_scores,predict_compiled
from native_curvature_learning import (I,R,K,RK,mm,add,scale,comm,generator,cut_curvature,
    curvature_gain,conventional_gain,fit_curvature_tree,exponential_matrix,exp_coefficients,
    pair_operator,exponential_recognize,interval_mul,interval_add,interval_scale)

HERE=Path(__file__).resolve().parent
CERT=HERE/"native_curvature_learning_certificate.json"
BENCH=HERE/"native_curvature_learning_benchmark.json"
TREES=25


def check(v):
    if not v:raise AssertionError("native curvature learning check failed")
    return 1


def algebra():
    n=0
    for a,b in product([Q(-2),Q(-1),Q(-1,3),Q(0),Q(1,3),Q(1),Q(2)],repeat=2):
        X=generator(a,b);delta=b*b-a*a
        n+=check(mm(X,X)==scale(I,delta))
        n+=check(cut_curvature(a,b)==comm(scale(K,b),scale(R,a)))
        n+=check(mm(K,mm(cut_curvature(a,b),K))==scale(cut_curvature(a,b),-1))
        for t in (Q(-1),Q(0),Q(1,3),Q(1)):
            z=exponential_matrix(a,b,t,4)
            n+=check(z["status"]=="PASS")
            # Independently compute the entire 2x2 Taylor polynomial through 9.
            P=I;Y=I
            for k in range(1,10):
                P=mm(P,scale(X,t/k))
                Y=add(Y,P)
            # Both coefficients truncate at order 4: even terms through 8,
            # odd through 9. Independent matrix polynomial must lie in interval.
            n+=check(all(z["matrix"][i][j][0]<=Y[i][j]<=z["matrix"][i][j][1] for i in range(2) for j in range(2)))
            # More precise independently bounded Taylor, using row-sum norm.
            norm=max(sum(abs(v) for v in row) for row in X)*abs(t)
            P=I;Y=I
            for k in range(1,25):
                P=mm(P,scale(X,t/k));Y=add(Y,P)
            tail=2*norm**25/factorial(25)
            n+=check(norm<=Q(26,2))
            n+=check(all(max(z["matrix"][i][j][0],Y[i][j]-tail)<=min(z["matrix"][i][j][1],Y[i][j]+tail) for i in range(2) for j in range(2)))
            # Enclosed C^2-delta S^2=1 and inverse readout.
            inv=interval_add(interval_mul(z["C"],z["C"]),interval_scale(interval_mul(z["S"],z["S"]),-delta))
            n+=check(inv[0]<=1<=inv[1])
            neg=exponential_matrix(a,b,-t,4)["matrix"]
            for i,j in product(range(2),repeat=2):
                iv=interval_add(interval_mul(z["matrix"][i][0],neg[0][j]),interval_mul(z["matrix"][i][1],neg[1][j]))
                n+=check(iv[0]<=int(i==j)<=iv[1])
    for L,Rv in product(product(range(4),repeat=3),repeat=2):
        parent=tuple(a+b for a,b in zip(L,Rv));old=gain(parent,L,Rv) if sum(parent) else Q(0)
        a,b=curvature_gain(L,Rv);c,d=conventional_gain(L,Rv)
        n+=check(Q(a,b)==Q(c,d)==old)
        if sum(L) and sum(Rv):
            s=[Q(x,sum(L))-Q(y,sum(Rv)) for x,y in zip(L,Rv)]
            sumsq=sum((-2*v)**2 for v in s)
            n+=check(Q(sum(L)*sum(Rv),sum(parent))*sumsq/4==old)
            n+=check(all(cut_curvature(v,1)==scale(RK,-2*v) for v in s))
    # All 256 3-bit response masks: full trees, candidate order, gain match.
    b=np.array(list(product((0,1),repeat=3)),dtype=np.int64)
    for y in product((0,1),repeat=8):
        a,s=fit_curvature_tree(b,y,2,list(range(8)),depth=3,min_leaf=1)
        ref,r=fit_tree(b,y,2,list(range(8)),depth=3,min_leaf=1)
        opt,o=fit_curvature_tree(b,y,2,list(range(8)),depth=3,min_leaf=1,conventional=True)
        n+=check(signature(a)==signature(ref)==signature(opt))
        n+=check(s["gain"]==r["gain"]==o["gain"])
    # Exhaustive rational score pairs in all sectors, actual operator comparison.
    for u,v in product([Q(j,8) for j in range(-8,9)],repeat=2):
        t=pair_operator(u,v,order=1)
        n+=check(t["status"]=="PASS" and t["decision"]== (1 if u>v else -1 if u<v else 0))
        n+=check(t["delta"]==u*v)
        n+=check(t["signed_cut_loop"]==(u*u-v*v)/2)
    for a,b in product(range(9),repeat=2):
        if a+b>8:continue
        p=(Q(a,8),Q(b,8),Q(8-a-b,8))
        res=exponential_recognize(p)
        n+=check(res["status"]=="PASS" and res["winner"]==pick(p))
    # Negative controls: flat cut-loop is not zero generator; same even delta,
    # opposite directional read. Hyperbolic growth, exact nilpotent, budget HOLD.
    n+=check(cut_curvature(1,0)==scale(I,0) and generator(1,0)!=scale(I,0))
    n+=check(pair_operator(1,-1)["decision"]==1 and pair_operator(-1,1)["decision"]==-1)
    hyp=exponential_matrix(0,1,1,3)
    n+=check(hyp["matrix"][0][0][0]+hyp["matrix"][0][1][0]>1)
    nil=exponential_matrix(1,1,1,0)
    exact=add(I,generator(1,1))
    n+=check(all(nil["matrix"][i][j]==(exact[i][j],exact[i][j]) for i in range(2) for j in range(2)))
    n+=check(exp_coefficients(0,10,1,0)["status"]=="HOLD")
    for fn in (lambda:exponential_recognize([Q(1),Q(1)]),lambda:exp_coefficients(1,1,1,65)):
        try:fn()
        except ValueError:n+=1
        else:raise AssertionError("invalid input accepted")
    return {"checks":n,"response_masks":256,"curvature_sign_and_flat_controls":"pass","all_three_exponential_sectors":"pass","budget_hold":"pass"}


def fit_forest(b,y,c,train,mode):
    trees=[];stats=[]
    for j in range(TREES):
        kwargs={"seed":20270101+j,"depth":13,"min_leaf":2,"mtry":None if j==0 else 48}
        if mode=="fraction":t,s=fit_tree(b,y,c,train,**kwargs)
        else:t,s=fit_curvature_tree(b,y,c,train,conventional=(mode=="integer"),**kwargs)
        trees.append(t);stats.append(s)
    return trees,stats


def timed(fn,repeats):
    times=[];out=None
    for _ in range(repeats):
        begin=perf_counter_ns();out=fn();times.append(perf_counter_ns()-begin)
    return out,int(median(times))


def trial(x,y,seed,locked,benchmark,raw_target=None):
    c=len(set(y));fit,dev,test=split(y,seed);train=fit+dev
    check(len(set(fit)&set(dev))==len(set(fit)&set(test))==len(set(dev)&set(test))==0)
    fs=set(fit);ts=set(train)
    fy=[v if i in fs else 0 for i,v in enumerate(y)];ty=[v if i in ts else 0 for i,v in enumerate(y)]
    menu=fit_menu(x,fy,fit);b=encode(x,menu)
    rep=3 if benchmark and locked else 1
    (trees,stats),tn=timed(lambda:fit_forest(b,ty,c,train,"native"),rep)
    (old,os),to=timed(lambda:fit_forest(b,ty,c,train,"fraction"),rep)
    (opt,cs),tc=timed(lambda:fit_forest(b,ty,c,train,"integer"),rep)
    check(all(signature(a)==signature(z)==signature(k) for a,z,k in zip(trees,old,opt)))
    check(all(a["gain"]==z["gain"]==k["gain"] and a["candidate_checks"]==z["candidate_checks"]==k["candidate_checks"] for a,z,k in zip(stats,os,cs)))
    ends,maps=layout(trees);tr=[signature_for(trees,maps,b[i]) for i in train]
    schema=JointSchema(ends,tr);m=JointMemory(schema,c)
    for s,i in zip(tr,train):m.learn(s,y[i])
    counts=m.counts();check(counts==tuple(tuple(n.counts) for t in trees for n in leaves(t)))
    k=compiled_scores(counts);sigs=[signature_for(trees,maps,b[i]) for i in test]
    p=[predict_compiled(s,k) for s in sigs]
    ref=forest_predictions(old,b,test)
    check(p==ref)
    decisions,operator_ns=timed(lambda:[exponential_recognize(v) for v in p],3 if benchmark and locked else 1)
    baseline,order_ns=timed(lambda:[pick(v) for v in p],3 if benchmark and locked else 1)
    check(all(o["status"]=="PASS" and o["winner"]==z for o,z in zip(decisions,baseline)))
    sectors={s:sum(o["sectors"][s] for o in decisions) for s in ("circular","hyperbolic","parabolic")}
    split_sha=hashlib.sha256(json.dumps([fit,dev,test],separators=(",",":")).encode()).hexdigest()
    outcome={"rows":len(y),"classes":c,"data_sha256":digest(x,y),"split_sha256":split_sha,
       "fit":len(fit),"dev":len(dev),"test":len(test),"seed":seed,
       "correct":sum(z==y[i] for z,i in zip(baseline,test)),"matched_exact_vectors":len(test),
       "exact_trees_matched":TREES,"curvature_candidate_checks":sum(s["candidate_checks"] for s in stats),
       "joint_rank_slots":schema.rank*c,"operator_decisions_matched":len(test),"sectors":sectors,
       "operator_ties":sum(o["ties"] for o in decisions),"operator_hold":0,
       "menu_sha256":hashlib.sha256(json.dumps(menu,separators=(",",":")).encode()).hexdigest()}
    if raw_target is not None:
        outcome["original_regression_target_sha256"]=hashlib.sha256(",".join(float(v).hex() for v in raw_target).encode()).hexdigest()
        outcome["task"]="artificial binary threshold >=150 on original longitudinal target; not a clinical diagnosis"
    measure={"curvature_fit_ns":tn,"old_fraction_fit_ns":to,"conventional_integer_fit_ns":tc,
             "exponential_tournament_ns":operator_ns,"direct_argmax_ns":order_ns,"repeats":rep}
    return outcome,measure


def replay(benchmark):
    import sklearn
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits,load_diabetes
    prev=json.loads((HERE/"adaptive_recognition_learning_certificate.json").read_text())
    v1=json.loads((HERE/"recognition_learning_certificate.json").read_text())
    result={"locked":{},"new_partition":{}}
    measured={"locked":{},"new_partition":{}}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        x,raw=loader(return_X_y=True);y=list(map(int,raw))
        for group,seed in (("locked",20270101),("new_partition",20270107)):
            a,b=trial(x,y,seed,group=="locked",benchmark)
            if group=="locked":
                check(a["correct"]==prev["datasets"][name]["ensemble"]["correct"])
                check(a["split_sha256"]==v1["datasets"][name]["split_indices_sha256"])
                check(a["data_sha256"]==prev["datasets"][name]["data_sha256"] and a["menu_sha256"]==prev["datasets"][name]["menu_sha256"])
            result[group][name]=a;measured[group][name]=b
    x,raw=load_diabetes(return_X_y=True);y=[int(v>=150) for v in raw]
    a,b=trial(x,y,20270107,False,benchmark,raw_target=raw)
    result["new_partition"]["diabetes_threshold"]=a;measured["new_partition"]["diabetes_threshold"]=b
    return {"schema":"NRLE-0.4","sklearn":sklearn.__version__,"prior_sha256":hashlib.sha256((HERE/"adaptive_recognition_learning_certificate.json").read_bytes()).hexdigest(),"algebra":algebra(),"datasets":result}, {"platform":platform.platform(),"python":platform.python_version(),"timing_note":"Paired medians of three for locked fit and gate comparisons; single observation on new partitions. No timing-based correctness assertion.","datasets":measured}


def main():
    p=argparse.ArgumentParser();p.add_argument("--write",action="store_true");p.add_argument("--benchmark",action="store_true");a=p.parse_args()
    result,bench=replay(a.benchmark)
    if a.write:
        CERT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        if a.benchmark:BENCH.write_text(json.dumps(bench,indent=2,sort_keys=True)+"\n")
    else:check(json.loads(CERT.read_text())==result)
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
