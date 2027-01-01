"""Cross-branch comparison: pinned NRLE v0.2 vs frozen NGRE v0.3 protocol.
Same observations/partition; different model menus, capacity and outputs.
External pinned source checkout is explicit, never fetched by this script.
"""
import argparse,hashlib,importlib.util,json,sys
from fractions import Fraction as F
from pathlib import Path
from .ngre_adaptive import MomentLedger,LazySelector
from .ngre_adaptive_real import split,prep,predict,utility,RANKS,BUDGET,dj
from .ngre_real_data import check,median,digest
from .ngre_learning import decision

HERE=Path(__file__).resolve().parent
PIN="ef0751f41d8fa51d834f7635e5945a71b7b9614b"
SOURCE_SHA="f6b6b4c1419f4b0e2b63796754f10cc77580152f834e4287f90a6bb9c242eb75"

def read_control(path):
    check(hashlib.sha256(path.read_bytes()).hexdigest()==SOURCE_SHA,"NRLE source hash")
    spec=importlib.util.spec_from_file_location("ngre_pinned_nrle",path)
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    return mod

def run(source,benchmark):
    import numpy as np,sklearn
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    check(sklearn.__version__=="1.8.0","dataset pin")
    n=read_control(source)
    cert=json.loads((HERE/"NGRE_ADAPTIVE_REAL_CERTIFICATE.json").read_text())
    rows={};bench={}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        X,raw=loader(return_X_y=True);y=[int(v) for v in raw];c=len(set(y))
        Y=[tuple(int(v==j) for j in range(c)) for v in y]
        fit,dev,test=split(y,True);train=fit+dev
        check(dj([fit,dev,test])==cert["datasets"][name]["split_sha256"],"same split")
        data_sha=digest("".join(",".join(float(v).hex() for v in row)+":"+str(label)+"\n" for row,label in zip(X,y)).encode())
        check(data_sha==cert["datasets"][name]["data_sha256"],"same data")
        f=set(fit);tr=set(train);fy=[v if i in f else 0 for i,v in enumerate(y)];ty=[v if i in tr else 0 for i,v in enumerate(y)]
        def train_nrle():
            menu=n.fit_menu(X,fy,fit);enc=n.encode(X,menu)
            trees=[n.fit_tree(enc,ty,c,train,seed=20270101+j,depth=13,min_leaf=2,
                              mtry=None if j==0 else 48)[0] for j in range(25)]
            return menu,enc,trees
        def train_ngre():
            features,threshold,bits=prep(X,Y,fit);d=len(features)
            m=MomentLedger(d,c).extend((bits[i],Y[i]) for i in fit)
            path=LazySelector(m).path(min(BUDGET,len(m.supports)))
            choices=[ids for ids,_ in path if len(ids) in RANKS or len(ids)==len(path)]
            ids=max(choices,key=lambda i:(utility(predict(m,i,[bits[j] for j in dev]),[y[j] for j in dev],True),-len(i)))
            m=m.merge(MomentLedger(d,c).extend((bits[i],Y[i]) for i in dev))
            return m,ids,m.compile(ids),bits
        menu,enc,trees=train_nrle()
        m,ids,reader,bits=train_ngre()
        ns=n.forest_predictions(trees,enc,test)
        gs=[reader.exact_scores(bits[i]) for i in test]
        check(dj([[str(z) for z in s] for s in gs])==cert["datasets"][name]["predictions_sha256"],"same NGRE output")
        npred=[n.pick(s) for s in ns];gpred=[decision(s) for s in gs]
        rows[name]={"test":len(test),"data_sha256":data_sha,
                    "split_sha256":cert["datasets"][name]["split_sha256"],
                    "nrle_correct":sum(a==y[i] for a,i in zip(npred,test)),
                    "ngre_correct":sum(a==y[i] for a,i in zip(gpred,test)),
                    "nrle_tree_count":len(trees),"nrle_menu_width":len(menu[0])+len(menu[1]),
                    "nrle_leaf_count_slots":sum(len(n.leaves(t))*c for t in trees),
                    "ngre_bank_width":len(m.supports),"ngre_selected_rank":len(ids),
                    "ngre_coefficient_slots":len(ids)*c,"ngre_adaptive_ledger_slots":m.slots,
                    "nrle_predictions_sha256":dj([[str(z) for z in s] for s in ns])}
        if benchmark:
            # Complete fit pipeline includes encoding, selector/dev choice/refit
            # for NGRE, and menu/25 trees for NRLE. Query exact score service
            # with frozen models; include NGRE cold cache via fresh compilation.
            weights=tuple(tuple(F(v,reader.den) for v in row) for row in reader.rows)
            bench[name]={"ngre_train_ms":median(train_ngre),"nrle_train_ms":median(train_nrle),
                         "ngre_exact_query_ms":median(lambda:[r.exact_scores(bits[i]) for r in [m.compile(ids,weights=weights)] for i in test]),
                         "nrle_exact_query_ms":median(lambda:n.forest_predictions(trees,enc,test))}
        print(name,rows[name]["ngre_correct"],rows[name]["nrle_correct"],file=sys.stderr,flush=True)
    return {"schema":"NGRE-v0.3-NRLE-v0.2-COMPARISON","control_commit":PIN,"control_source_sha256":SOURCE_SHA,
            "datasets":rows}, {"python":sys.version.split()[0],"notes":"same data and seed, different feature/menu, capacity, objectives and outputs; median three, not same exact service or byte memory",
            "datasets":bench}

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("source",type=Path);a.add_argument("--check",action="store_true");a.add_argument("--benchmark",action="store_true");args=a.parse_args()
    r,b=run(args.source,args.benchmark);p=HERE/"NGRE_BRANCH_COMPARISON_CERTIFICATE.json"
    if args.check:check(json.loads(p.read_text())==r,"branch comparison certificate")
    else:p.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    if args.benchmark:(HERE/"NGRE_BRANCH_COMPARISON_BENCHMARK_LOCAL.json").write_text(json.dumps(b,indent=2,sort_keys=True)+"\n")
    print(json.dumps(r,indent=2,sort_keys=True))
