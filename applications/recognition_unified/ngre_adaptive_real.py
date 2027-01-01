"""Frozen v0.3 exploratory test plan; fresh split of known data + diabetes.
No test labels used for ranking, support selection, or rank choice.
"""
from fractions import Fraction as F
import json,random,sys
from pathlib import Path
from .ngre_adaptive import MomentLedger,LazySelector,dense_reference,SelectedView
from .ngre_learning import MomentFit,CompiledScores,MarginGate,decision
from .ngre_coupled import NormalPlan
from .ngre_real_data import digest,median,ordinary_exact,schema as old_schema,check

HERE=Path(__file__).resolve().parent
SEED=20270103
BUDGET=32
RANKS=(1,2,4,8,12,16,24,32)
MAX_FEATURES=12

def dj(x):return digest(json.dumps(x,separators=(",",":")).encode())
def split(y,classification):
    rng=random.Random(SEED);groups={}
    for i,v in enumerate(y):groups.setdefault(v if classification else 0,[]).append(i)
    a=[];b=[];c=[]
    for k in sorted(groups):
        g=groups[k][:];rng.shuffle(g)
        p=len(g)//2;q=3*len(g)//4
        a+=g[:p];b+=g[p:q];c+=g[q:]
    for x in (a,b,c):rng.shuffle(x)
    check(sorted(a+b+c)==list(range(len(y))),"partition")
    return a,b,c

def prep(X,Y,fit):
    n=len(fit);c=len(Y[0])
    th=[sorted(float(X[i,j]) for i in fit)[(n-1)//2] for j in range(X.shape[1])]
    def score(j):
        sums=[[0]*c for _ in range(2)];counts=[0,0]
        for i in fit:
            b=int(X[i,j]>th[j]);counts[b]+=1
            for k,y in enumerate(Y[i]):sums[b][k]+=y
        return sum(F(sum(v*v for v in t),r) for t,r in zip(sums,counts) if r)
    features=sorted(range(X.shape[1]),key=lambda j:(-score(j),j))[:MAX_FEATURES]
    bits=[tuple(int(row[j]>th[j]) for j in features) for row in X]
    return features,[th[j].hex() for j in features],bits

def metric(scores,y,classification):
    if classification:return sum(decision(s)==v for s,v in zip(scores,y,strict=True))
    return sum((s[0]-v)**2 for s,v in zip(scores,y,strict=True))/len(y)

def utility(scores,y,classification):
    m=metric(scores,y,classification)
    return m if classification else -m

def predict(m,ids,rows,W=None):
    p=m.compile(ids,W)
    return [p.exact_scores(x) for x in rows]

def float_path(D,T,budget):
    """Fast conventional numerical orthogonal forward selection.
    Approximate tie and zero semantics; same objective and bank.
    """
    import numpy as np
    Z=D.astype(float).copy();R=T.astype(float).copy()
    ids=[];p=Z.shape[1]
    for _ in range(budget):
        diag=np.sum(Z*Z,axis=0);corr=Z.T@R
        numerator=np.sum(corr*corr,axis=1)
        gain=np.divide(numerator,diag,out=np.zeros_like(diag),where=diag>1e-10)
        if ids:
            gain[ids]=-1
            best=float(np.max(gain))
            if best<=1e-10:break
            q=int(np.flatnonzero(gain>=best-1e-10*max(1,best))[0])
        else:q=0
        z=Z[:,q].copy();den=float(z@z)
        if den<=1e-10:break
        Z-=np.outer(z,(z@Z)/den)
        R-=np.outer(z,(z@R)/den)
        ids.append(q)
    return tuple(ids)

def run(benchmark):
    import numpy as np, sklearn, sympy
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits,load_diabetes
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression,Ridge
    check(sklearn.__version__=="1.8.0","dataset pin")
    rows={};timing={}
    for name,loader,cl in (("iris",load_iris,True),("wine",load_wine,True),
            ("breast_cancer",load_breast_cancer,True),("digits",load_digits,True),
            ("diabetes",load_diabetes,False)):
        X,y0=loader(return_X_y=True);y=[int(v) for v in y0]
        check(all(float(a)==b for a,b in zip(y0,y)),"integer dataset targets")
        c=len(set(y)) if cl else 1
        Y=[tuple(int(v==j) for j in range(c)) if cl else (v,) for v in y]
        h=digest("".join(",".join(float(v).hex() for v in row)+":"+str(label)+"\n" for row,label in zip(X,y)).encode())
        fit,dev,test=split(y,cl);train=fit+dev
        features,thresholds,bits=prep(X,Y,fit);d=len(features)
        def ledger(indices):return MomentLedger(d,c).extend((bits[i],Y[i]) for i in indices)
        m=ledger(fit)
        budget=min(BUDGET,len(m.supports))
        path=LazySelector(m).path(budget)
        refpath=dense_reference(m,budget)
        check(path==refpath,"dense exact full path equality")
        D=np.asarray([[int(m.mask(x)&s==s) for s in m.supports] for x in bits],dtype=np.int64)
        T=np.asarray(Y,dtype=np.int64)
        check(m.normal(range(len(m.supports)))==(tuple(map(tuple,(D[fit].T@D[fit]).tolist())),tuple(map(tuple,(D[fit].T@T[fit]).tolist()))),"sample moments")
        # Only dev determines rank; no choices use heldout labels.
        candidates=[ids for ids,loss in path if len(ids) in RANKS or len(ids)==len(path)]
        development=[]
        for ids in candidates:
            val=predict(m,ids,[bits[i] for i in dev])
            development.append((utility(val,[y[i] for i in dev],cl),ids))
        dev_score,ids=max(development,key=lambda item:(item[0],-len(item[1])))
        ref_ids=ids # exact same independently matched path and dev service
        merged=m.merge(ledger(dev));direct=ledger(train)
        check((merged.total,merged.cross,merged.yy)==(direct.total,direct.cross,direct.yy),"merged moments")
        G,H=merged.normal(ids);W=merged.weights(ids);ref=ordinary_exact(G,H)
        check(W==ref,"independent exact selected coefficient")
        # All-bank v0.2-type equilibrium on same 12-or-fewer feature bank.
        allids=tuple(range(len(m.supports)))
        fullG,fullH=merged.normal(allids)
        fullplan=NormalPlan.compile(fullG)
        fullW=fullplan.limit_many(fullH)
        full_loss=F(merged.yy)-sum(sum(x*y for x,y in zip(a,b)) for a,b in zip(fullW,fullH))
        selected_loss=F(merged.yy)-sum(sum(x*y for x,y in zip(a,b)) for a,b in zip(W,H))
        check(full_loss<=selected_loss,"full bank training bound")
        # Independent conventional direct exact score check on every heldout entry.
        testrows=[bits[i] for i in test]
        native=predict(merged,ids,testrows,W)
        refscores=[tuple(sum((F(int(D[i,j]))*ref[k][l] for k,j in enumerate(ref_ids)),F(0))
                         for l in range(c)) for i in test]
        check(native==refscores,"heldout exact score comparisons")
        full=predict(merged,allids,testrows,fullW)
        yy=[y[i] for i in test]
        if cl:
            oldf,oldth,oldbits,oldcuts=old_schema(X,y,fit,c)
            old=MomentFit(len(oldf),c,oldcuts).extend((oldbits[i],y[i]) for i in train)
            oldw,_,_=old.equilibrium()
            oldcomp=CompiledScores(old,oldw)
            old_res=sum(oldcomp.predict(oldbits[i])==y[i] for i in test)
            gate=MarginGate(SelectedView(merged,ids),W,256)
            gates=[gate.read(b) for b in testrows]
            check(all(status=="HOLD" or v==decision(s) for (status,v),s in zip(gates,native)),"guard false pass")
            guard_pass=sum(status=="PASS" for status,v in gates)
        else:old_res=guard_pass=None
        float_ids=float_path(D[fit],T[fit],budget)
        # Raw full-feature conventional fixed models. Neither tuned nor exact.
        raw=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,C=1.0) if cl else Ridge(alpha=1.0))
        raw.fit(X[train],np.asarray(y)[train]);rawpred=raw.predict(X[test])
        rawmetric=float(np.mean(rawpred==np.asarray(yy))) if cl else float(np.mean((rawpred-np.asarray(yy))**2))
        M=metric(native,yy,cl);N=metric(full,yy,cl)
        rows[name]={"task":"classification" if cl else "regression","rows":len(y),"fit":len(fit),"dev":len(dev),"test":len(test),
          "data_sha256":h,"split_sha256":dj([fit,dev,test]),"features":features,"thresholds_hex":thresholds,
          "bank_width":len(m.supports),"full_rank":len(fullplan.pivots),"selected_rank":len(ids),"selected_masks":[m.supports[i] for i in ids],
          "full_path_masks":[m.supports[i] for i in path[-1][0]],"path_loss_sha256":dj([str(loss) for _,loss in path]),
          "dev_utility_by_rank":{str(len(i)):str(s) for s,i in development},
          "adaptive_test_metric":str(M),"matched_exact_test_metric":str(metric(refscores,yy,cl)),
          "full_bank_test_metric":str(N),"old_v02_test_correct":old_res,
          "adaptive_train_loss":str(selected_loss),"full_bank_train_loss":str(full_loss),
          "guard_pass":guard_pass,"score_checks":len(test)*c,"weights_sha256":dj([[str(v) for v in s] for s in W]),"predictions_sha256":dj([[str(v) for v in s] for s in native]),
          "ledger_scalar_slots":m.slots,"dense_gram_cross_slots":len(m.supports)*(len(m.supports)+1)//2+len(m.supports)*c+1}
        if benchmark:
            timing[name]={"lazy_integer_selection_ms":median(lambda:LazySelector(m).path(budget)),
                          "dense_integer_selection_ms":median(lambda:dense_reference(m,budget)),
                          "float_sample_selection_ms":median(lambda:float_path(D[fit],T[fit],budget)),
                          "float_path_same":float_ids==path[-1][0],
                          "raw_full_feature_metric":rawmetric,"raw_metric_unit":"accuracy_fraction" if cl else "MSE",
                          "full_bank_exact_fit_ms":median(lambda:fullplan.limit_many(fullH)),
                          "adaptive_exact_refit_ms":median(lambda:merged.weights(ids)),
                          "adaptive_exact_query_ms":median(lambda:predict(merged,ids,testrows,W)),
                          "full_bank_exact_query_ms":median(lambda:predict(merged,allids,testrows,fullW))}
        print(name,len(ids),"/",len(m.supports),"adaptive",float(M),"full",float(N),"n",len(test),"old",old_res,file=sys.stderr,flush=True)
    return {"schema":"NGRE-0.3-REAL","seed":SEED,"budget":BUDGET,"ranks":RANKS,
            "datasets":rows,"total_exact_heldout_scores":sum(r["score_checks"] for r in rows.values())},{
            "python":sys.version.split()[0],"sklearn":sklearn.__version__,"sympy":sympy.__version__,
            "notes":"median three; selection timings use same fit ledger and exact path, float alternative approximate; raw feature models not matched representation. Query includes compile and cold cache. Full bank refit timing excludes precompiled NormalPlan.",
            "datasets":timing}

if __name__=="__main__":
    b="--benchmark" in sys.argv
    a,t=run(b);a=json.loads(json.dumps(a))
    path=HERE/"NGRE_ADAPTIVE_REAL_CERTIFICATE.json"
    if "--check" in sys.argv:check(json.loads(path.read_text())==a,"real certificate mismatch")
    else:path.write_text(json.dumps(a,indent=2,sort_keys=True)+"\n")
    if b:(HERE/"NGRE_ADAPTIVE_BENCHMARK_LOCAL.json").write_text(json.dumps(t,indent=2,sort_keys=True)+"\n")
    print(json.dumps(a,indent=2,sort_keys=True))
