"""Exact algebra and locked real-data replay. Run from repository root."""
import argparse
import hashlib
import json
import platform
import random
import time
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
from recognition_learning import (RecognitionLedger, MarginalLedger, probabilities,
    decision, brier, choose_role, reliability, subsets)

HERE = Path(__file__).resolve().parent
CERT = HERE / "recognition_learning_certificate.json"
BENCH = HERE / "recognition_learning_benchmark.json"
ROLES = ("global", "single", "pair", "quartet")
STRENGTH = 16


def rational(v):
    return str(v)


def rank(a):
    a = [[Q(x) for x in row] for row in a]
    r = 0
    for j in range(len(a[0])):
        p = next((i for i in range(r,len(a)) if a[i][j]),None)
        if p is None:
            continue
        a[r],a[p] = a[p],a[r]
        d = a[r][j]
        a[r] = [x/d for x in a[r]]
        for i in range(r+1,len(a)):
            if a[i][j]:
                d = a[i][j]
                a[i] = [x-d*y for x,y in zip(a[i],a[r])]
        r += 1
        if r == len(a):
            break
    return r


def algebra():
    checks = 0
    bits = tuple(product((0,1),repeat=3))
    labels = tuple(product(bits,range(2)))
    bank = tuple(subsets(range(3)))
    for mask in range(1 << len(bank)):
        cuts = tuple(s for i,s in enumerate(bank) if mask & (1<<i))
        model = RecognitionLedger(3,2,cuts)
        rows = [[int(tuple(x[j] for j in s)==v) for x in bits]
                for s in model.cuts for v in product((0,1),repeat=len(s))]
        assert rank(rows) == len(model.supports)
        checks += 1
    for a,b in product(labels,repeat=2):
        cutbanks = [((),(0,1),(1,2)),((),(0,),(1,),(2,)),((),(0,1,2))]
        for cuts in cutbanks:
            left = RecognitionLedger(3,2,cuts).extend([a])
            right = RecognitionLedger(3,2,cuts).extend([b])
            merged = left.merge(right)
            direct = RecognitionLedger(3,2,cuts).extend([a,b])
            assert merged.moments==direct.moments
            ref = MarginalLedger(3,2,cuts).extend([a,b])
            for x in bits:
                for s in cuts:
                    expected = tuple(sum(y == c and all(z[j]==x[j] for j in s) for z,y in (a,b)) for c in range(2))
                    assert merged.counts(x,s)==expected==ref.counts(x,s)
                    assert merged.probabilities(x,s)==ref.probabilities(x,s)
                    checks += 2
            checks += 1
    # Verify the completed-square objective exactly on a rational simplex grid.
    for counts in product(range(4),repeat=3):
        weights=[n+1 for n in counts]
        opt=probabilities(counts)
        optimal=sum(w*brier(opt,y) for y,w in enumerate(weights))
        for a in range(5):
            for b in range(5-a):
                trial=(Q(a,4),Q(b,4),Q(4-a-b,4))
                assert sum(w*brier(trial,y) for y,w in enumerate(weights))-optimal == sum(weights)*sum(
                    (v-z)**2 for v,z in zip(trial,opt))
                checks+=1
    # A hidden interaction cannot be reconstructed from single-coordinate cuts.
    even=[((0,0),0),((1,1),0)]
    odd=[((0,1),0),((1,0),0)]
    assert RecognitionLedger(2,2,[(0,),(1,)]).extend(even).moments == RecognitionLedger(2,2,[(0,),(1,)]).extend(odd).moments
    assert RecognitionLedger(2,2,[(0,1)]).extend(even).counts((0,0),(0,1)) != RecognitionLedger(2,2,[(0,1)]).extend(odd).counts((0,0),(0,1))
    checks+=2
    for remap in product(range(3),repeat=3):
        if len(set(remap))!=3:
            continue
        for prediction,truth in product(range(3),repeat=2):
            assert (prediction==truth)==(remap[prediction]==remap[truth])
            checks+=1
    for invalid in (lambda: RecognitionLedger(2,2,[(2,)]),
                    lambda: RecognitionLedger(2,2,[(0,)]).counts((0,0),(0,1)),
                    lambda: RecognitionLedger(2,2,[(0,)]).learn((0,2),0),
                    lambda: RecognitionLedger(2,2,[(0,)]).learn((0,1),2),
                    lambda: RecognitionLedger(2,2,[(0,)]).merge(RecognitionLedger(2,2,[(1,)]))):
        try:
            invalid()
        except ValueError:
            checks+=1
        else:
            raise AssertionError("invalid contract accepted")
    # Identical current probabilities do not imply identical learning memory.
    assert probabilities((1,1)) == probabilities((3,3))
    assert probabilities((2,1)) != probabilities((4,3))
    checks += 2
    for n in range(9):
        for s in range(n+1):
            for p in (Q(0),Q(1,3),Q(1)):
                w = Q(3)
                r = reliability(s,n,p,w)
                assert reliability(s+1,n+1,p,w)==((n+w)*r+1)/(n+w+1)
                assert reliability(s,n+1,p,w)==((n+w)*r)/(n+w+1)
                checks += 2
    # Negative transfer: cold selects role 1, wrong source makes warm choose 0.
    assert choose_role([0,1],1)==1
    assert choose_role([0,1],1,[Q(1),Q(0)],16)==0
    checks += 2
    return {"assertions":checks,"rank_schemas":256,"two_record_histories":256*3,
            "negative_transfer_control":"pass","same_probability_different_memory":"pass"}


def split(y,seed=20270101):
    groups = {}
    for i,label in enumerate(y):
        groups.setdefault(label,[]).append(i)
    rng = random.Random(seed)
    fit,dev,test = [],[],[]
    for label in sorted(groups):
        g=groups[label][:]
        rng.shuffle(g)
        a,b=len(g)//2,3*len(g)//4
        fit+=g[:a]; dev+=g[a:b]; test+=g[b:]
    for g in (fit,dev,test):
        rng.shuffle(g)
    assert set(fit).isdisjoint(dev) and set(fit).isdisjoint(test) and set(dev).isdisjoint(test)
    assert sorted(fit+dev+test)==list(range(len(y)))
    return fit,dev,test


def schema(x,y,fit,classes):
    thresholds=[sorted(float(x[i,j]) for i in fit)[(len(fit)-1)//2] for j in range(x.shape[1])]
    # Fit-only empirical squared-loss gain of one binary cut, exact integer ratios.
    def score(j):
        cells=[[0]*classes for _ in range(2)]
        for i in fit:
            cells[int(x[i,j]>thresholds[j])][y[i]]+=1
        return sum(Q(sum(v*v for v in cs),sum(cs)) for cs in cells if sum(cs))
    features=sorted(range(x.shape[1]),key=lambda j:(-score(j),j))[:8]
    bits=[tuple(int(row[j]>thresholds[j]) for j in features) for row in x]
    cuts=tuple(subsets(range(len(features)))) if len(features)<=4 else tuple(
        sorted({(),(0,1,2,3)} | set(combinations(range(len(features)),1)) |
               set(combinations(range(len(features)),2)),key=lambda s:(len(s),s)))
    roles=((),(0,),(0,1),(0,1,2,3))
    return features,[thresholds[j] for j in features],bits,cuts,roles


def exact_scores(model,bits,y,indices,cut):
    cs=0; loss=Q(0)
    for i in indices:
        p=model.probabilities(bits[i],cut)
        cs+=int(decision(p)==y[i]); loss+=brier(p,y[i])
    return {"correct":cs,"n":len(indices),"brier_mean":rational(loss/len(indices))}


def digest(x,y):
    h=hashlib.sha256()
    for row,label in zip(x,y):
        h.update((",".join(float(v).hex() for v in row)+":"+str(label)+"\n").encode())
    return h.hexdigest()


def time_pair(d,c,cuts,bits,y,fit,test,selected):
    # Warm interpreter, same records and queries, repeated median wall-clock ns.
    from statistics import median
    out={}
    for cls in (RecognitionLedger,MarginalLedger):
        train=[]; query=[]
        for _ in range(7):
            model=cls(d,c,cuts)
            t=time.perf_counter_ns()
            model.extend((bits[i],y[i]) for i in fit)
            train.append(time.perf_counter_ns()-t)
            t=time.perf_counter_ns()
            for i in test:
                model.probabilities(bits[i],selected)
            query.append(time.perf_counter_ns()-t)
        out[cls.__name__]={"fit_median_ns":int(median(train)),"query_median_ns":int(median(query))}
    return out


def real_data(benchmark=False):
    import numpy as np
    import sklearn
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.neural_network import MLPClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    import warnings
    from sklearn.exceptions import ConvergenceWarning
    data={}; exact={}; empirical={}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        x,raw_y=loader(return_X_y=True); y=[int(v) for v in raw_y]
        c=len(set(y)); fit,dev,test=split(y)
        features,thresholds,bits,cuts,roles=schema(x,y,fit,c)
        d=len(features)
        fit_model=RecognitionLedger(d,c,cuts).extend((bits[i],y[i]) for i in fit)
        # Source role calibration uses only development labels.
        source=[sum(decision(fit_model.probabilities(bits[i],s))==y[i] for i in dev) for s in roles]
        selected=min(cuts,key=lambda s:(sum(brier(fit_model.probabilities(bits[i],s),y[i]) for i in dev),len(s),s))
        train=fit+dev
        model=RecognitionLedger(d,c,cuts).extend((bits[i],y[i]) for i in train)
        ref=MarginalLedger(d,c,cuts).extend((bits[i],y[i]) for i in train)
        matched=sum(model.probabilities(bits[i],s)==ref.probabilities(bits[i],s) for i in test for s in cuts)
        assert matched==len(test)*len(cuts)
        check=exact_scores(model,bits,y,test,selected)
        assert check==exact_scores(ref,bits,y,test,selected)
        exact[name]={"sha256":digest(x,y),"rows":len(y),"original_features":x.shape[1],"classes":c,
          "split":{"fit":len(fit),"dev":len(dev),"test":len(test)},
          "split_indices_sha256":hashlib.sha256(json.dumps([fit,dev,test],separators=(",",":")).encode()).hexdigest(),
          "selected_features":features,"thresholds_hex":[v.hex() for v in thresholds],
          "selected_cut":list(selected),"cut_count":len(cuts),"recognition_scalar_slots":model.scalar_slots,
          "marginal_scalar_slots":ref.scalar_slots,"full_joint_scalar_slots":c*2**d,
          "matched_exact_queries":matched,"heldout":check,"source_dev_role_correct":source}
        data[name]=(bits,y,fit,dev,test,c,cuts,roles,source)
        if benchmark:
            empirical[name]={"matched_timing":time_pair(d,c,cuts,bits,y,train,test,selected),"raw_feature_baselines":{}}
            for label,est in (
                ("logistic",make_pipeline(StandardScaler(),LogisticRegression(max_iter=400,random_state=1))),
                ("random_forest",RandomForestClassifier(n_estimators=100,random_state=1,n_jobs=1)),
                ("mlp",make_pipeline(StandardScaler(),MLPClassifier(hidden_layer_sizes=(32,),max_iter=300,random_state=1)))):
                with warnings.catch_warnings(record=True) as ws:
                    warnings.simplefilter("always",ConvergenceWarning)
                    begin=time.perf_counter_ns(); est.fit(x[train],np.array(y)[train]); fit_ns=time.perf_counter_ns()-begin
                    begin=time.perf_counter_ns(); pred=est.predict(x[test]); predict_ns=time.perf_counter_ns()-begin
                empirical[name]["raw_feature_baselines"][label]={"correct":int(np.sum(pred==np.array(y)[test])),
                  "n":len(test),"fit_ns":fit_ns,"predict_ns":predict_ns,
                  "convergence_warning":any(issubclass(w.category,ConvergenceWarning) for w in ws)}
    transfer={}
    # Fixed source Iris, distinct target datasets; no target test labels before prediction.
    src=data["iris"]; prior=[Q(v,len(src[3])) for v in src[8]]
    for name in ("wine","breast_cancer","digits"):
        bits,y,fit,dev,test,c,cuts,roles,_=data[name]
        m=RecognitionLedger(len(bits[0]),c,cuts).extend((bits[i],y[i]) for i in fit)
        ref=MarginalLedger(len(bits[0]),c,cuts).extend((bits[i],y[i]) for i in fit)
        s=[0]*len(roles); totals={"cold":0,"warm":0,"frozen_source":0,"matched_warm":0}
        first={k:0 for k in totals}; switches=0
        for n,i in enumerate(test):
            p=[decision(m.probabilities(bits[i],cut)) for cut in roles]
            assert p==[decision(ref.probabilities(bits[i],cut)) for cut in roles]
            cold=choose_role(s,n)
            warm=choose_role(s,n,prior,STRENGTH)
            frozen=choose_role([0]*len(roles),0,prior,STRENGTH)
            conventional=max(range(len(roles)),key=lambda j:((Q(s[j])+STRENGTH*prior[j])/(n+STRENGTH),-j))
            assert warm==conventional
            switches+=int(warm!=cold)
            for k,j in (("cold",cold),("warm",warm),("frozen_source",frozen),("matched_warm",conventional)):
                hit=int(p[j]==y[i]);totals[k]+=hit
                if n<min(32,len(test)):first[k]+=hit
            # Full-information feedback, only now reveal target label.
            s=[v+int(pred==y[i]) for v,pred in zip(s,p)]
            m.learn(bits[i],y[i]);ref.learn(bits[i],y[i])
        transfer[name]={"n":len(test),"first_window_n":min(32,len(test)),"correct":totals,"first_window_correct":first,
                        "warm_cold_role_disagreements":switches,"target_dev_unused":True}
    result={"schema":"NRLE-0.1","data_loader":"scikit-learn "+sklearn.__version__,
      "roles":list(ROLES),"fixed_source":"iris","prior_strength":STRENGTH,"source_role_rates":[str(p) for p in prior],
      "algebra":algebra(),"datasets":exact,"prequential_transfer":transfer}
    return result,{"python":platform.python_version(),"sklearn":sklearn.__version__,"platform":platform.platform(),
                  "notes":"Timing is observational, not a frozen correctness assertion; raw baselines receive all original features.",
                  "datasets":empirical}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--write",action="store_true")
    p.add_argument("--benchmark",action="store_true")
    a=p.parse_args()
    result,bench=real_data(a.benchmark)
    if a.write:
        CERT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        if a.benchmark:BENCH.write_text(json.dumps(bench,indent=2,sort_keys=True)+"\n")
    else:
        assert json.loads(CERT.read_text())==result,"exact certificate mismatch"
    print(json.dumps({"algebra":result["algebra"],"heldout":{k:v["heldout"]["correct"] for k,v in result["datasets"].items()},
                      "transfer":result["prequential_transfer"]},indent=2))
    if a.benchmark: print(json.dumps(bench,indent=2))
if __name__=="__main__":
    main()
