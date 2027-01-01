"""Matched real-data NGRE equilibrium vs NRLE, exact conventional and numeric baselines.

Same locked split and features as NRLE v0.1. No clinical use.
Run: python -m applications.recognition_unified.ngre_real_data --check
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import hashlib,json,random,statistics,time,sys
from .ngre_learning import MomentFit,CompiledScores,MarginGate,decision
from .recognition_learning import RecognitionLedger, subsets, decision as nrle_decision
from .ngre_coupled import mat,mm,tr,dot,sub

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"recognition_learning_certificate.json"

def check(ok,msg):
    if not ok:raise RuntimeError(msg)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def split(y):
    group={}
    for i,c in enumerate(y):group.setdefault(c,[]).append(i)
    rng=random.Random(20270101);fit=[];dev=[];test=[]
    for label in sorted(group):
        g=group[label][:];rng.shuffle(g);a,b=len(g)//2,3*len(g)//4
        fit+=g[:a];dev+=g[a:b];test+=g[b:]
    for g in (fit,dev,test):rng.shuffle(g)
    check(sorted(fit+dev+test)==list(range(len(y))),"split")
    return fit,dev,test

def schema(X,y,fit,c):
    thresholds=[sorted(float(X[i,j]) for i in fit)[(len(fit)-1)//2] for j in range(X.shape[1])]
    def score(j):
        cells=[[0]*c for _ in range(2)]
        for i in fit:cells[int(X[i,j]>thresholds[j])][y[i]]+=1
        return sum(F(sum(v*v for v in cs),sum(cs)) for cs in cells if sum(cs))
    features=sorted(range(X.shape[1]),key=lambda j:(-score(j),j))[:8]
    bits=[tuple(int(row[j]>thresholds[j]) for j in features) for row in X]
    d=len(features)
    cuts=tuple(subsets(range(d))) if d<=4 else tuple(sorted({(),(0,1,2,3)}|set(combinations(range(d),1))|set(combinations(range(d),2)),key=lambda s:(len(s),s)))
    return features,[thresholds[j].hex() for j in features],bits,cuts

def ordinary_exact(G,H):
    """Independent exact conventional normal-equation solve; explicit nullspace correction."""
    import sympy as sp
    A,B=sp.Matrix(G),sp.Matrix(H)
    n=A.rows
    W,params=A.gauss_jordan_solve(B)
    W=W.subs({p:0 for p in params})
    N=A.nullspace()
    if N:
        N=sp.Matrix.hstack(*N)
        W-=N*((N.T*N).inv(method="DM")*(N.T*W))
    return tuple(tuple(F(int(W[i,j].p),int(W[i,j].q)) for j in range(W.cols)) for i in range(n))

def median(fn,repeats=3):
    times=[]
    for _ in range(repeats):
        start=time.perf_counter_ns();fn();times.append(time.perf_counter_ns()-start)
    return round(statistics.median(times)/1e6,6)

def run(benchmark):
    import numpy as np
    import sklearn,sympy
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    check(sklearn.__version__=="1.8.0","dataset loader pin")
    raw=SOURCE.read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    check(blob=="81c58b6d20e86abd9ba30ab75997efb7d8d0fd18","frozen NRLE cert pin")
    saved=json.loads(raw)["datasets"]
    result={};bench={}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        X,Y=loader(return_X_y=True);y=[int(v) for v in Y];c=len(set(y))
        source="".join(",".join(float(v).hex() for v in row)+":"+str(label)+"\n" for row,label in zip(X,y)).encode()
        old=saved[name];check(digest(source)==old["sha256"],"dataset pin")
        fit,dev,test=split(y);train=fit+dev
        check(digest(json.dumps([fit,dev,test],separators=(",",":")).encode())==old["split_indices_sha256"],"split pin")
        features,th,bits,cuts=schema(X,y,fit,c);d=len(features)
        check(features==old["selected_features"] and th==old["thresholds_hex"],"fit-only schema pin")
        def fit_moment():return MomentFit(d,c,cuts).extend((bits[i],y[i]) for i in train)
        m=fit_moment()
        half=len(train)//2
        merged=MomentFit(d,c,cuts).extend((bits[i],y[i]) for i in train[:half]).merge(
            MomentFit(d,c,cuts).extend((bits[i],y[i]) for i in train[half:]))
        check(m.statistics()==merged.statistics(),"partitioned moment mismatch")
        G,H=m.statistics()
        # int64 multiplication exact: entries in {0,1}, sums <= train count.
        D=np.asarray([m.feature(b) for b in bits],dtype=np.int64)
        T=np.eye(c,dtype=np.int64)[y]
        def direct_stats():
            a=D[train];b=T[train]
            return tuple(map(tuple,(a.T@a).tolist())),tuple(map(tuple,(a.T@b).tolist()))
        check((G,H)==direct_stats(),"conventional normal statistics")
        W,plan,loss=m.equilibrium()
        ref=ordinary_exact(G,H)
        check(W==ref,"exact conventional coefficient disagreement")
        check(mm(mat(G),W)==mat(H),"normal equation")
        check(loss>=0,"nonnegative loss")
        # Verify the original objective, not merely a normal residual.
        train_loss=F(0)
        for i in train:
            train_loss+=sum((x-int(y[i]==j))**2 for j,x in enumerate(m.scores(bits[i],W)))
        check(train_loss==loss,"objective check")
        nrle=RecognitionLedger(d,c,cuts).extend((bits[i],y[i]) for i in train)
        cut=tuple(old["selected_cut"])
        nrle_correct=sum(nrle_decision(nrle.probabilities(bits[i],cut))==y[i] for i in test)
        check(nrle_correct==old["heldout"]["correct"],"NRLE heldout replay")
        compiled=CompiledScores(m,W)
        native_scores=[compiled.exact_scores(bits[i]) for i in test]
        ref_scores=[tuple(dot(col,m.feature(bits[i])) for col in tr(ref)) for i in test]
        check(native_scores==ref_scores,"exact heldout score agreement")
        pred=[compiled.predict(bits[i]) for i in test]
        ref_pred=[decision(s) for s in ref_scores]
        check(pred==ref_pred,"exact heldout prediction agreement")
        # Optimized conventional dense integer readout: same common denominator
        # and same exact score service, without native active-mask cache.
        intcols=tr(compiled.rows)
        def dense_exact():
            return [tuple(F(sum(a*b for a,b in zip(col,row,strict=True)),compiled.den)
                          for col in intcols) for row in (D[i].tolist() for i in test)]
        check(dense_exact()==native_scores,"dense integer readout")
        gate_coverage={}
        for scale in (16,64,256,1024):
            gate=MarginGate(m,W,scale)
            decisions=[gate.read(bits[i]) for i in test]
            check(all(status=="HOLD" or label==expected for (status,label),expected in zip(decisions,pred,strict=True)),"gate false PASS")
            gate_coverage[str(scale)]=sum(status=="PASS" for status,label in decisions)
        # Numerical comparator is not the same exact service near ties.
        def numerical():return np.linalg.lstsq(D[train].astype(float),T[train].astype(float),rcond=None)[0]
        wnum=numerical();num_scores=D[test]@wnum
        exact_ties=0
        for i in test:
            s=m.scores(bits[i],W); exact_ties+=sum(x==max(s) for x in s)>1
        num_pred=np.argmax(num_scores,axis=1).tolist()
        result[name]={"rows":len(y),"fit":len(fit),"dev":len(dev),"test":len(test),
            "data_sha256":old["sha256"],"split_sha256":old["split_indices_sha256"],
            "features":features,"cut_supports":len(m.supports),"union_supports":len(m.unions),
            "rank":len(plan.pivots),"moment_scalar_slots":m.scalar_slots,
            "full_gram_cross_scalar_slots":len(m.supports)**2+c*len(m.supports),
            "symmetric_gram_cross_scalar_slots":len(m.supports)*(len(m.supports)+1)//2+c*len(m.supports),
            "loss":str(loss),"nrle_correct":nrle_correct,
            "ngre_correct":sum(a==y[i] for a,i in zip(pred,test)),
            "matched_exact_correct":sum(a==y[i] for a,i in zip(ref_pred,test)),
            "exact_score_comparisons":len(test)*c,"exact_top_ties":exact_ties,"guard_pass_by_scale":gate_coverage,
            "weights_sha256":digest(json.dumps([[str(q) for q in row] for row in W],separators=(",",":")).encode()),
            "predictions_sha256":digest(json.dumps(pred,separators=(",",":")).encode())}
        if benchmark:
            gate=MarginGate(m,W,256)
            def guarded_labels():
                out=[]
                for i in test:
                    status,label=gate.read(bits[i])
                    out.append(label if status=="PASS" else compiled.predict(bits[i]))
                return out
            check(guarded_labels()==pred,"guarded fallback mismatch")
            bench[name]={"guarded_label_query_ms":median(guarded_labels),
                         "exact_integer_label_query_ms":median(lambda:[compiled.predict(bits[i]) for i in test]),
                         "moment_fit_ms":median(fit_moment),"numpy_exact_stats_ms":median(direct_stats),
                         "ngre_exact_equilibrium_ms":median(m.equilibrium),
                         "sympy_exact_equilibrium_ms":median(lambda:ordinary_exact(G,H)),
                         "numpy_numeric_fit_ms":median(numerical),
                         "ngre_fraction_query_ms":median(lambda:[m.scores(bits[i],W) for i in test]),
                         "ngre_integer_compile_ms":median(lambda:CompiledScores(m,W)),
                         "ngre_integer_cold_query_ms":median(lambda:[p.exact_scores(bits[i]) for p in [CompiledScores(m,W)] for i in test]),
                         "ngre_integer_warm_query_ms":median(lambda:[compiled.exact_scores(bits[i]) for i in test]),
                         "conventional_dense_integer_query_ms":median(dense_exact),
                         "numpy_numeric_query_ms":median(lambda:D[test]@wnum),
                         "numeric_correct":sum(a==y[i] for a,i in zip(num_pred,test)),
                         "numeric_exact_prediction_disagreements":sum(a!=b for a,b in zip(num_pred,pred))}
        print(name,result[name]["ngre_correct"],"/",len(test),"NRLE",nrle_correct,"rank",len(plan.pivots),file=sys.stderr,flush=True)
    return {"schema":"NGRE-0.2-REAL","source_blob":blob,"datasets":result,
            "total_rows":sum(v["rows"] for v in result.values()),"exact_heldout_scores":sum(v["exact_score_comparisons"] for v in result.values())}, {"python":sys.version.split()[0],"sklearn":sklearn.__version__,"sympy":sympy.__version__,"datasets":bench,"notes":"same design, min-norm exact least squares; timing medians of three, no general advantage; NumPy float is approximate"}

if __name__=="__main__":
    b="--benchmark" in sys.argv
    cert,bench=run(b)
    out=json.dumps(cert,indent=2,sort_keys=True)+"\n"
    path=HERE/"NGRE_REAL_CERTIFICATE.json"
    if "--check" in sys.argv:check(json.loads(path.read_text())==cert,"real certificate mismatch")
    else:path.write_text(out)
    if b:(HERE/"NGRE_REAL_BENCHMARK_LOCAL.json").write_text(json.dumps(bench,indent=2,sort_keys=True)+"\n")
    print(out,end="")
