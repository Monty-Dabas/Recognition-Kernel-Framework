"""NRLE v0.2 Python 3.12 frozen proofs/real-data replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import hashlib
import json
import platform
from pathlib import Path
from time import perf_counter_ns

import numpy as np
from recognition_learning_replay import split, digest
from adaptive_recognition_learning import (Node, scatter,gain,probs,pick,fit_menu,encode,
    leaves,signature,route,learn,merge,return_children,fit_tree,tree_predictions,
    forest_predictions,atom_bound,defect,atom_return,close_atoms)

HERE=Path(__file__).resolve().parent
CERT=HERE/"adaptive_recognition_learning_certificate.json"
BENCH=HERE/"adaptive_recognition_learning_benchmark.json"
TREES=25
DEPTH=13
MTRY=48


def check(ok):
    if not ok:raise AssertionError("exact verification failed")
    return 1


def algebra():
    n=0
    for l,r in product(product(range(4),repeat=3),repeat=2):
        parent=tuple(a+b for a,b in zip(l,r));g=gain(parent,l,r)
        n+=check(return_children(parent,l)==(l,r));n+=check(g>=0)
        if sum(l) and sum(r):
            f=Q(sum(l)*sum(r),sum(parent))*sum((Q(a,sum(l))-Q(b,sum(r)))**2 for a,b in zip(l,r))
            n+=check(f==g)
            n+=check((g==0)==all(a*sum(r)==b*sum(l) for a,b in zip(l,r)))
    # All 256 binary response masks on the three-bit cube. Compare direct tree,
    # full atom oracle, exact closure, incremental and merged leaf state.
    b=np.array(list(product((0,1),repeat=3)),dtype=np.int64)
    for labels in product((0,1),repeat=8):
        idx=list(range(8));root,s=fit_tree(b,labels,2,idx,depth=2,min_leaf=1)
        direct,_=fit_tree(b,labels,2,idx,depth=2,min_leaf=1,direct=True)
        n+=check(signature(root)==signature(direct))
        n+=check(tree_predictions(root,b,idx)==tree_predictions(direct,b,idx))
        bound,k=atom_bound(b,labels,idx,2)
        parent=scatter([labels.count(0),labels.count(1)])
        n+=check(Q(s["gain"])==bound-parent-defect(root,bound))
        w=atom_return(root,b,labels,idx,2)
        n+=check((w["status"]=="CLOSED")== (defect(root,bound)==0))
        closed,ext,added,report=close_atoms(root,b,labels,idx,2,max_additions=8)
        n+=check(report["status"]=="CLOSED" and defect(closed,bound)==0)
        n+=check(all(pick(probs(route(closed,ext[i]).counts))==labels[i] for i in idx))
        from copy import deepcopy
        a=deepcopy(closed);bb=deepcopy(closed);allzero=deepcopy(closed)
        for tree in (a,bb,allzero):
            for node in leaves(tree):node.counts=[0,0]
        for i in idx:
            learn(a if i<4 else bb,ext[i],labels[i]);learn(allzero,ext[i],labels[i])
        n+=check(signature(merge(a,bb))==signature(allzero)==signature(closed))
    # Walsh/XOR blind to singleton cuts; one degree-2 nonlinear cut resolves.
    z=np.array(list(product((0,1),repeat=2)),dtype=np.int64)
    labels=[int(x^y) for x,y in z];idx=list(range(4))
    root,s=fit_tree(z,labels,2,idx,min_leaf=1)
    n+=check(root.cut is None and s["gain"]=="0")
    bound,_=atom_bound(z,labels,idx,2)
    n+=check(defect(root,bound)==2)
    n+=check(close_atoms(root,z,labels,idx,2,max_additions=0)[3]["status"]=="HOLD")
    xr=np.column_stack((z,z[:,0]^z[:,1]))
    t,_=fit_tree(xr,labels,2,idx,min_leaf=1)
    n+=check(t.cut==2 and defect(t,bound)==0)
    # Identical dictionary atom with contradictory labels: closure != perfect accuracy.
    same=np.array([[0],[0]],dtype=np.int64)
    t,_=fit_tree(same,[0,1],2,[0,1],min_leaf=1)
    bound,_=atom_bound(same,[0,1],[0,1],2)
    n+=check(defect(t,bound)==0 and atom_return(t,same,[0,1],[0,1],2)["status"]=="CLOSED")
    n+=check(sum(pick(p)==y for p,y in zip(tree_predictions(t,same,[0,1]),[0,1]))==1)
    # Labels beyond the training index set cannot affect the learned structure.
    a,_=fit_tree(z,[0,1,0,0],2,[0,1],min_leaf=1)
    b2,_=fit_tree(z,[0,1,1,1],2,[0,1],min_leaf=1)
    n+=check(signature(a)==signature(b2))
    # Two histories with equal parent counts, different children.
    n+=check(return_children((1,1),(1,0))!=return_children((1,1),(0,1)))
    for fn in (lambda:return_children((1,1),(2,0)),
               lambda:atom_return(Node(counts=[2,1]),z,labels,idx,2),
               lambda:merge(Node(counts=[1,1]),Node(0,Node(counts=[1,1]),Node(counts=[1,1])))):
        try:fn()
        except ValueError:n+=1
        else:raise AssertionError("bad contract accepted")
    return {"checks":n,"boolean_response_masks":256,"xor_blindness_and_repair":"pass",
            "historical_return_nonidentifiability":"pass","budget_hold":"pass"}


def scores(ps,y,ix):
    from recognition_learning import brier
    return {"correct":sum(pick(p)==y[i] for p,i in zip(ps,ix)),"n":len(ix),
            "brier":str(sum((brier(p,y[i]) for p,i in zip(ps,ix)),Q(0))/len(ix))}


def forest(b,y,c,train,direct):
    trees=[];stats=[]
    # All trees use identical training labels (no bootstrap), different deterministic
    # candidate subsamples. One strong full-menu tree is also included.
    for j in range(TREES):
        t,s=fit_tree(b,y,c,train,seed=20270101+j,depth=DEPTH,min_leaf=2,
                     mtry=None if j==0 else MTRY,direct=direct)
        trees.append(t);stats.append(s)
    return trees,stats


def internal_cuts(t):
    if t.cut is None:return []
    return [t.cut]+internal_cuts(t.yes)+internal_cuts(t.no)


def replay(benchmark=False):
    import sklearn
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.ensemble import RandomForestClassifier
    old=json.loads((HERE/"recognition_learning_certificate.json").read_text())
    oldbench=json.loads((HERE/"recognition_learning_benchmark.json").read_text())
    results={};measure={}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        x,raw=loader(return_X_y=True);y=[int(z) for z in raw];c=len(set(y))
        fit,dev,test=split(y);train=fit+dev
        check(digest(x,y)==old["datasets"][name]["sha256"])
        check(hashlib.sha256(json.dumps([fit,dev,test],separators=(",",":")).encode()).hexdigest()==old["datasets"][name]["split_indices_sha256"])
        # Mask labels outside each training contract; holdout labels exist only for scoring.
        fit_set=set(fit);train_set=set(train)
        fit_y=[z if i in fit_set else 0 for i,z in enumerate(y)]
        train_y=[z if i in train_set else 0 for i,z in enumerate(y)]
        start=perf_counter_ns();menu=fit_menu(x,fit_y,fit);b=encode(x,menu);compile_ns=perf_counter_ns()-start
        t=perf_counter_ns();trees,stats=forest(b,train_y,c,train,False);native_fit=perf_counter_ns()-t
        t=perf_counter_ns();ref,rs=forest(b,train_y,c,train,True);direct_fit=perf_counter_ns()-t
        check(all(signature(a)==signature(z) for a,z in zip(trees,ref)))
        check(all(s["gain"]==r["gain"] and s["candidate_checks"]==r["candidate_checks"] for s,r in zip(stats,rs)))
        t=perf_counter_ns();p=forest_predictions(trees,b,test);native_query=perf_counter_ns()-t
        t=perf_counter_ns();q=forest_predictions(ref,b,test);direct_query=perf_counter_ns()-t
        check(p==q)
        for a,z in zip(trees,ref):
            check(tree_predictions(a,b,test)==tree_predictions(z,b,test))
        atom_score,k=atom_bound(b,train_y,train,c)
        root=trees[0];remain=defect(root,atom_score)
        parent=scatter(np.bincount(np.array(y)[train],minlength=c).tolist())
        check(Q(stats[0]["gain"])==atom_score-parent-remain)
        closed,ext,added,report=close_atoms(root,b,train_y,train,c,max_additions=4)
        check((report["status"]=="CLOSED")== (defect(closed,atom_score)==0))
        check(remain-defect(closed,atom_score)>=0)
        cuts=[z for tree in trees for z in internal_cuts(tree)]
        slots=sum(len(leaves(tree))*c for tree in trees)
        # Explicit comparison to redundant parent+child storage, not to v0.1's
        # different query bank or to actual object/byte memory.
        full_slots=sum((2*len(leaves(tree))-1)*c for tree in trees)
        results[name]={"rows":len(y),"data_sha256":digest(x,y),"split":old["datasets"][name]["split"],
            "axis_cuts":len(menu[0]),"xor_cuts":len(menu[1]),"menu_sha256":hashlib.sha256(json.dumps(menu,separators=(",",":")).encode()).hexdigest(),
            "trees":TREES,"tree_depth_cap":DEPTH,"candidate_subsample":MTRY,
            "single_tree":scores(tree_predictions(root,b,test),y,test),"ensemble":scores(p,y,test),
            "matched_ensemble_vectors":len(test),"matched_individual_vectors":len(test)*TREES,
            "v0_1_heldout":old["datasets"][name]["heldout"],"observed_atoms":k,"all_tree_leaf_slots":slots,
            "redundant_all_node_slots":full_slots,"xor_internal_splits":sum(k>=len(menu[0]) for k in cuts),
            "total_internal_splits":len(cuts),"candidate_checks":sum(s["candidate_checks"] for s in stats),
            "complement_returns":sum(s["complement_returns"] for s in stats),
            "root_tree_empirical_defect":str(remain),"budgeted_atom_repair":{k:v for k,v in report.items() if k!="witness"},
            "repaired_tree_heldout_diagnostic":scores(tree_predictions(closed,ext,test),y,test)}
        if benchmark:
            baseline={}
            for label,est,X in (
                ("same_encoded_sklearn_tree",DecisionTreeClassifier(max_depth=DEPTH,min_samples_leaf=2,random_state=1),b),
                ("same_encoded_sklearn_forest",RandomForestClassifier(n_estimators=TREES,max_depth=DEPTH,min_samples_leaf=2,max_features=min(MTRY,b.shape[1]),bootstrap=False,random_state=1,n_jobs=1),b),
                ("raw_sklearn_tree",DecisionTreeClassifier(max_depth=DEPTH,min_samples_leaf=2,random_state=1),x)):
                t=perf_counter_ns();est.fit(X[train],np.array(y)[train]);fit_time=perf_counter_ns()-t
                t=perf_counter_ns();pred=est.predict(X[test]);query_time=perf_counter_ns()-t
                baseline[label]={"correct":int(np.sum(pred==np.array(y)[test])),"n":len(test),"fit_ns":fit_time,"query_ns":query_time}
            measure[name]={"compile_ns":compile_ns,"native_fit_ns":native_fit,"direct_fit_ns":direct_fit,
                 "native_predict_ns":native_query,"direct_predict_ns":direct_query,"sklearn":baseline,
                 "v0_1_archived_raw_feature_baselines":oldbench["datasets"][name]["raw_feature_baselines"]}
    return {"schema":"NRLE-0.2","algebra":algebra(),"datasets":results,"scikit_learn":sklearn.__version__,
            "reference_nrle_v0_1_sha256":hashlib.sha256((HERE/"recognition_learning_certificate.json").read_bytes()).hexdigest()},            {"platform":platform.platform(),"python":platform.python_version(),"timing_note":"Single paired observational run, compile separate, no speed promise.","datasets":measure}


def main():
    parser=argparse.ArgumentParser();parser.add_argument("--write",action="store_true");parser.add_argument("--benchmark",action="store_true");args=parser.parse_args()
    result,bench=replay(args.benchmark)
    if args.write:
        CERT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        if args.benchmark:BENCH.write_text(json.dumps(bench,indent=2,sort_keys=True)+"\n")
    elif json.loads(CERT.read_text())!=result:raise AssertionError("frozen certificate mismatch")
    print(json.dumps({"algebra":result["algebra"],"results":{k:{i:v[i] for i in ("ensemble","single_tree","v0_1_heldout","budgeted_atom_repair","xor_internal_splits","matched_individual_vectors")} for k,v in result["datasets"].items()}},indent=2))
if __name__=="__main__":main()
