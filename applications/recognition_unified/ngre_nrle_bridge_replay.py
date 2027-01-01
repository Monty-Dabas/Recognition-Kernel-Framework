"""Exact cross-branch verification. No new statistical training choices."""
import argparse,hashlib,importlib,json,random,sys,types
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import numpy as np
import sklearn
from adaptive_recognition_learning import fit_menu,encode,signature,leaves,probs,pick
from native_curvature_learning import curvature_gain,conventional_gain,fit_curvature_tree
from native_exponential_learning import update_leaves,predict
from native_exponential_learning_replay import sha
from intrinsic_exponential_memory import positions,demand_plan,demand_recognize
import intrinsic_exponential_memory_replay as archived_replay
from joint_recognition_memory import layout,signature_for
from recognition_learning_replay import split,digest
from ngre_nrle_lazy_bridge import CompiledCutBank,LazyDemandCompiler,schur_pair

HERE=Path(__file__).resolve().parent
PIN="3ac5411ea0bc73a68993d86b41495d4447d98322"
BASE="0561b1391fc2c5a4eff57e927d478c589895c450"
SOURCE_BLOBS={"intrinsic_exponential_memory.py":"5c89428ed5b0a1352bd6767e549d314fc515cc8e",
              "native_curvature_learning.py":"974c094fa17caa16719883dcb3dc85eb4bae3d7e",
              "intrinsic_exponential_memory_certificate.json":"d60eb3106291a9ebd4d1fed533868012583e3fe2",
              "native_exponential_learning_certificate.json":"59c0156b339904500749c9374bca0be555d92208",
              "intrinsic_exponential_memory_replay.py":"56a3ff2d26b5e0d6a8df36ae904e50ffe1f16e58"}
NGRE_BLOB="38125862e060e391aa1ae212b6083c66dd57afd1"

def check(ok,msg):
    if not ok:raise RuntimeError(msg)
def blob(path):
    data=path.read_bytes()
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def load_ngre(source):
    check(blob(source/"ngre_adaptive.py")==NGRE_BLOB,"NGRE source not pinned")
    # Import the actual previous experimental solver, not a rewritten surrogate.
    pkg=types.ModuleType("pinned_ngre")
    pkg.__path__=[str(source.resolve())];sys.modules[pkg.__name__]=pkg
    return importlib.import_module("pinned_ngre.ngre_adaptive").LazySelector

class IntersectionMoments:
    """Frozen lazy moment map supplied to original LazySelector.
    Unlike dense pair table, computes only the union moment actually requested.
    """
    def __init__(self,masks,root):
        self.masks=tuple(masks);self.root=root
    def copy(self):return self
    def __getitem__(self,key):
        out=self.root
        while key:
            bit=key&-key;out&=self.masks[bit.bit_length()-1];key-=bit
        return out.bit_count()

class NodeLedger:
    def __init__(self,bank,mask,min_leaf):
        self.root=mask;self.yy=mask.bit_count()
        self.ids=tuple(i for i,x in enumerate(bank.columns)
                        if min((mask&x).bit_count(),self.yy-(mask&x).bit_count())>=min_leaf)
        self.supports=(0,)+tuple(1<<j for j in range(len(self.ids)))
        cuts=tuple(bank.columns[i] for i in self.ids)
        self.total=IntersectionMoments(cuts,mask)
        self.cross=tuple(tuple((mask&c&x).bit_count() for c in bank.class_masks) for x in (mask,)+cuts)
    def gram(self,i,j):return self.total[self.supports[i]|self.supports[j]]
    def rhs(self,i):return self.cross[i]

def generic_root(bank,solver,min_leaf=2,verify=False):
    ledger=NodeLedger(bank,bank.root,min_leaf)
    s=solver(ledger);s.accept(0)
    if verify:
        H=ledger.cross[0]
        for i,L in enumerate(ledger.cross[1:],1):
            n,d=schur_pair(H,L);R=tuple(h-l for h,l in zip(H,L,strict=True))
            check(s.gain(i)==Q(n,ledger.yy*d)==Q(*curvature_gain(L,R))==Q(*conventional_gain(L,R)),
                  "generic/specialized candidate gain")
    q=s.best()
    if q is None:return None,Q(0),len(ledger.ids)
    gain=s.accept(q)
    return ledger.ids[q-1],gain,len(ledger.ids)

def verify_tree(a,b):
    check(signature(a[0])==signature(b[0]) and a[1]==b[1],"tree or exact stats mismatch")

def algebra(solver):
    counts=dict(gain_cases=0,tree_cases=0,generic_candidates=0,demand_plans=0,read_traces=0,negative_controls=0)
    for H in product(range(4),repeat=3):
        if not sum(H):continue
        for L in product(*(range(v+1) for v in H)):
            R=tuple(h-l for h,l in zip(H,L,strict=True));n,d=schur_pair(H,L)
            check(Q(n,sum(H)*d)==Q(*curvature_gain(L,R))==Q(*conventional_gain(L,R)),"gain identity")
            counts["gain_cases"]+=1
    cube=np.asarray(list(product((0,1),repeat=3)),dtype=np.int64)
    cases=[(cube,list(y),2,list(range(8))) for y in product(range(2),repeat=8)]
    rng=random.Random(80631)
    for _ in range(96):
        n=rng.randrange(3,21);d=rng.randrange(1,9);c=rng.randrange(2,5)
        b=np.asarray([[rng.randrange(2) for _ in range(d)] for i in range(n)],dtype=np.int64)
        if d>1:b[:,1]=b[:,0] # duplicates, tie controls
        y=[rng.randrange(c) for i in range(n)]
        indices=[rng.randrange(n) for _ in range(rng.randrange(2,2*n))] # multiset
        cases.append((b,y,c,indices))
    for b,y,c,idx in cases:
        bank=CompiledCutBank(b,y,c,idx);min_leaf=1+(len(idx)%2)
        k,g,n=generic_root(bank,solver,min_leaf,True)
        root=bank.fit(depth=1,min_leaf=min_leaf)
        check(root[0].cut==k and Q(root[1]["gain"])==g,"generic cut")
        counts["generic_candidates"]+=n
        for depth,mtry in ((1,None),(3,2),(4,None)):
            opts=dict(seed=812,depth=depth,min_leaf=min_leaf,mtry=mtry)
            old=fit_curvature_tree(b,y,c,idx,**opts)
            verify_tree(old,bank.fit(**opts))
            verify_tree(old,bank.fit(**opts,conventional=True))
            counts["tree_cases"]+=1

    # Real v0.6 complete plan equality, including denominator and event ordering.
    for a,b in ((1,2),(3,4),(2,5),(4,6)):
        for c in (2,3,5):
            for _ in range(20):
                L=rng.randrange(2,8);m=rng.randrange(0,15)
                initial=[]
                for i in range(L):
                    h=[rng.randrange(1,8) for j in range(c)]
                    initial.append(tuple(Q(v,sum(h)) for v in h))
                schedule=tuple(tuple(sorted(rng.sample(range(L),rng.randrange(1,L+1)))) for i in range(m))
                pos=positions(schedule,L);labels=[rng.randrange(c) for _ in range(m)]
                compilers=[LazyDemandCompiler(initial,pos,a,b,cap=z) for z in (0,1,3,None)]
                eager=LazyDemandCompiler(initial,pos,a,b,cap=None).eager()
                for _ in range(5):
                    s=tuple(rng.sample(range(L),rng.randrange(1,L+1)))
                    old=demand_plan(s,initial,pos,a,b)
                    for comp in compilers+[eager]:
                        new=comp.plan(s);check(new==old,"literal demand plan")
                        counts["demand_plans"]+=1
                        for budget in (0,1,3,None):
                            for recent in (False,True):
                                check(demand_recognize(new,lambda j:labels[j],budget,recent)
                                      ==demand_recognize(old,lambda j:labels[j],budget,recent),"read trace")
                                counts["read_traces"]+=1
                check(len(compilers[1].cache)<=1 and len(compilers[2].cache)<=3,"LRU bound")
    for fn in (lambda:schur_pair((1,2),(2,0)),
               lambda:CompiledCutBank(np.array([[2]]),[0],2,[0]),
               lambda:CompiledCutBank(np.array([[0]]),[0],2,[-1]),
               lambda:LazyDemandCompiler(((Q(1,2),Q(1,2)),),((1,0),)),
               lambda:LazyDemandCompiler(((Q(1,2),Q(1,2)),),((0,),),cap=-1),
               lambda:LazyDemandCompiler(((Q(1,2),Q(1,2)),),((0,),)).plan((0,0)),
               lambda:LazyDemandCompiler(((Q(1,2),Q(1,2)),),((0,),)).column(-1),
               lambda:LazyDemandCompiler(((Q(1),Q(1)),),((0,),)).plan((0,))):
        try:fn()
        except ValueError:counts["negative_controls"]+=1
        else:raise RuntimeError("invalid input accepted")
    initial=[[Q(1,3),Q(2,3)],[Q(1,2),Q(1,2)]]
    pos=[[0,2],[1,2]]
    frozen=LazyDemandCompiler(initial,pos,cap=1)
    prior=frozen.plan((0,1))
    initial[0][0]=Q(4,5);pos[0].append(4)
    check(frozen.plan((0,1))==prior,"frozen snapshot")
    counts["snapshot_controls"]=1
    return counts

def timecall(fn,reps):
    vals=[]
    for _ in range(reps):
        t=perf_counter_ns();result=fn();vals.append((perf_counter_ns()-t)/1e6)
    return result,round(median(vals),6)

def real(solver,bench):
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    oldpath=Path(archived_replay.__file__).resolve().parent
    for name,expected in SOURCE_BLOBS.items():
        check(blob(oldpath/name)==expected,"v0.6 source drift: "+name)
    old=json.loads((oldpath/"intrinsic_exponential_memory_certificate.json").read_text())
    v05=json.loads((oldpath/"native_exponential_learning_certificate.json").read_text())
    rows={};measure={}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        x,yy=loader(return_X_y=True);y=list(map(int,yy));fit,dev,test=split(y,20270101)
        c=len(set(y));fs=set(fit);fy=[v if i in fs else 0 for i,v in enumerate(y)]
        check(digest(x,y)==v05["datasets"][name]["data_sha256"],"same real source")
        menu=fit_menu(x,fy,fit);b=encode(x,menu)
        def reference(conventional=False):
            return tuple(fit_curvature_tree(b,fy,c,fit,seed=20270101+j,depth=13,min_leaf=2,
                       mtry=None if j==0 else 48,conventional=conventional) for j in range(25))
        def lazy(conventional=False):
            return CompiledCutBank(b,fy,c,fit).forest(conventional=conventional)
        reps=3 if bench else 1
        orig,ot=timecall(reference,reps)
        conv,ct=timecall(lambda:reference(True),reps)
        new,nt=timecall(lazy,reps)
        bit,tbt=timecall(lambda:lazy(True),reps)
        for a,z,w,v in zip(orig,new,conv,bit,strict=True):
            verify_tree(a,z);verify_tree(a,w);verify_tree(a,v)
        bank=CompiledCutBank(b,fy,c,fit)
        # Actual generic lazy Schur machinery vs one-rank specialization on full root.
        generic,gt=timecall(lambda:generic_root(bank,solver,2),reps)
        root,rt=timecall(lambda:bank.fit(depth=1,min_leaf=2),reps)
        check(generic[0]==root[0].cut and generic[1]==Q(root[1]["gain"]),"root generic solver")
        check(generic==generic_root(bank,solver,2,True),"every root gain")
        trees=tuple(t for t,_ in new)
        check(sha([signature(t) for t in trees])==v05["datasets"][name]["routing_sha256"],"v0.5 frozen tree hash")
        ends,maps=layout(trees)
        initial=tuple(probs(n.counts) for t in trees for n in leaves(t))
        schedule=tuple(signature_for(trees,maps,b[i]) for i in dev)
        tests=tuple(signature_for(trees,maps,b[i]) for i in test)
        labels=tuple(y[i] for i in dev);pos=positions(schedule,len(initial))
        full=update_leaves(initial,tuple(zip(schedule,labels)))
        exact=tuple(predict(s,full) for s in tests)
        check(sha([[str(q) for q in p] for p in exact])==v05["datasets"][name]["probability_sha256"],
              "v0.6 exact endpoint")
        baseplans,pt=timecall(lambda:tuple(demand_plan(s,initial,pos) for s in tests),reps)
        def cold(cap,eager=False):
            comp=LazyDemandCompiler(initial,pos,cap=cap)
            if eager:comp.eager()
            plans=tuple(comp.plan(s) for s in tests)
            return plans,comp.stats()
        def warm(cap):
            comp=LazyDemandCompiler(initial,pos,cap=cap)
            before=tuple(comp.plan(s) for s in tests)
            check(before==baseplans,"warmup plan mismatch")
            p,tm=timecall(lambda:tuple(comp.plan(s) for s in tests),reps)
            return p,tm,comp.stats()
        demandtiming={};coldstats={}
        for cap in (0,128,512,None):
            p,t=timecall(lambda:cold(cap),reps)
            check(p[0]==baseplans,"all literal route plans")
            key=str(cap);coldstats[key]=p[1]
            demandtiming[key]={"cold_plan_batch_ms":t,"cold_stats":p[1]}
            if cap!=0:
                plan,tm,stats=warm(cap);check(plan==baseplans,"warm plans")
                demandtiming[key].update(warm_plan_batch_ms=tm,warm_stats=stats)
        p,et=timecall(lambda:cold(None,True),reps)
        check(p[0]==baseplans,"eager baseline")
        demandtiming["eager"]={"cold_plan_batch_ms":et,"cold_stats":p[1]}
        # One complete real plan/read verification for all budgets. Plan bytes
        # equality makes the original v0.6 gate mathematically identical.
        lazy_comp=LazyDemandCompiler(initial,pos,cap=512)
        reads=0;read_checks=0
        for s,base,pref in zip(tests,baseplans,exact,strict=True):
            newplan=lazy_comp.plan(s)
            check(newplan==base,"plan")
            for budget in (0,8,None):
                for recent in (False,True):
                    a=demand_recognize(base,lambda j:labels[j],budget,recent)
                    z=demand_recognize(newplan,lambda j:labels[j],budget,recent)
                    check(a==z and (z[0] is None or z[0]==pick(pref)),"exact read trace")
                    read_checks+=1
            reads+=len(demand_recognize(base,lambda j:labels[j])[1])
        # Exercise the ENTIRE original v0.6 trial with only its tree and
        # demand-plan providers substituted. All archived fields must match.
        original_fit=archived_replay.fit_curvature_tree
        original_plan=archived_replay.demand_plan
        frozen={};cached={}
        def fit_adapter(B,Y,C,indices,**kwargs):
            if "bank" not in frozen:
                frozen.update(bank=CompiledCutBank(B,Y,C,indices),B=B,Y=Y,ids=tuple(indices),C=C)
            check(B is frozen["B"] and Y is frozen["Y"] and tuple(indices)==frozen["ids"] and C==frozen["C"],"fit adapter scope")
            return frozen["bank"].fit(**kwargs)
        def plan_adapter(route,prior,positions,a=3,b=4):
            if not cached:
                cached.update(comp=LazyDemandCompiler(prior,positions,a,b,cap=512),prior=prior,pos=positions,a=a,b=b)
            check(prior is cached["prior"] and positions is cached["pos"] and a==cached["a"] and b==cached["b"],"plan adapter scope")
            return cached["comp"].plan(route)
        try:
            archived_replay.fit_curvature_tree=fit_adapter
            archived_replay.demand_plan=plan_adapter
            outcome,_=archived_replay.trial(x,y,name,1)
        finally:
            archived_replay.fit_curvature_tree=original_fit
            archived_replay.demand_plan=original_plan
        check(outcome==old["datasets"][name],"full archived v0.6 outcome mismatch")
        rows[name]={"fit":len(fit),"dev":len(dev),"test":len(test),"menu_width":b.shape[1],"trees":len(trees),
                    "routing_sha256":v05["datasets"][name]["routing_sha256"],
                    "probability_sha256":v05["datasets"][name]["probability_sha256"],
                    "tree_stats_checks":len(trees)*3,
                    "matched_exact_scalar_probabilities":len(test)*c,"generic_root_candidate_checks":generic[2],
                    "literal_demand_plans":len(tests),"read_trace_checks":read_checks,"mass_order_reads":reads,
                    "archived_v06_full_outcome_match":True,"exact_correct":sum(pick(p)==y[i] for i,p in zip(test,exact)),
                    "leaf_count":len(initial),"mask_payload_bytes_upper_bound":bank.mask_payload_bytes,
                    "cold_cache_stats":coldstats}
        measure[name]={"nrle_v06_curvature_forest_ms":ot,"nrle_conventional_exact_forest_ms":ct,
                       "matched_popcount_curvature_forest_ms":tbt,"lazy_schur_popcount_forest_ms":nt,
                       "actual_ngre_generic_root_ms":gt,"local_specialized_root_ms":rt,
                       "nrle_original_demand_plan_batch_ms":pt,"demand_compilers":demandtiming}
        print(name,len(tests),"exact", "tree ms",ot,nt,"plan ms",pt,demandtiming["512"]["cold_plan_batch_ms"],flush=True,file=sys.stderr)
    return rows,measure


def e2e():
    """Additional end-to-end demand-API timings; full bank query separate."""
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    from intrinsic_exponential_memory import compile_integer_bank, exact_integer_argmax
    oldpath=Path(archived_replay.__file__).resolve().parent
    check(all(blob(oldpath/f)==h for f,h in SOURCE_BLOBS.items()),"v0.6 pin")
    records=json.loads((HERE/"NGRE_NRLE_BRIDGE_CERTIFICATE.json").read_text())["datasets"]
    out={}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        x,yy=loader(return_X_y=True);y=list(map(int,yy));fit,dev,test=split(y,20270101)
        fs=set(fit);fy=[v if i in fs else 0 for i,v in enumerate(y)]
        b=encode(x,fit_menu(x,fy,fit));c=len(set(y))
        trees=tuple(t for t,_ in CompiledCutBank(b,fy,c,fit).forest())
        ends,maps=layout(trees);initial=tuple(probs(n.counts) for t in trees for n in leaves(t))
        schedule=tuple(signature_for(trees,maps,b[i]) for i in dev)
        tests=tuple(signature_for(trees,maps,b[i]) for i in test)
        pos=positions(schedule,len(initial));labels=tuple(y[i] for i in dev)
        full=update_leaves(initial,tuple(zip(schedule,labels)))
        exact=tuple(predict(route,full) for route in tests)
        check(sha([[str(v) for v in p] for p in exact])==records[name]["probability_sha256"],"e2e source")
        def run(provider):
            return tuple(demand_recognize(provider(s),lambda j:labels[j]) for s in tests)
        base,base_ms=timecall(lambda:run(lambda s:demand_plan(s,initial,pos)),3)
        v={"v06_demand_end_to_end_ms":base_ms}
        for cap in (512,None):
            def cold():
                return run(LazyDemandCompiler(initial,pos,cap=cap).plan)
            got,t=timecall(cold,3);check(got==base,"cold end-to-end")
            comp=LazyDemandCompiler(initial,pos,cap=cap)
            check(run(comp.plan)==base,"warmup end-to-end")
            got,tw=timecall(lambda:run(comp.plan),3);check(got==base,"warm end-to-end")
            v[str(cap)]={"cold_ms":t,"warm_ms":tw}
        glob,compile_ms=timecall(lambda:compile_integer_bank(tuple((p,Q(0)) for p in full)),3)
        pred,query_ms=timecall(lambda:tuple(exact_integer_argmax(s,glob) for s in tests),3)
        check(pred==tuple(z[0] for z in base),"full-bank alternative")
        v["ordinary_full_exact_bank"]={"compile_ms":compile_ms,"warm_query_ms":query_ms,
             "different_service":"full endpoint probability bank already retained; no demand source-read trace"}
        check(sum(len(z[1]) for z in base)==records[name]["mass_order_reads"],"e2e archived reads")
        out[name]=v
        print("end-to-end",name,v,flush=True,file=sys.stderr)
    return {"python":sys.version.split()[0],"notes":"same exact demand read service incl plan, label callback and gate; local in-memory callbacks; medians three; full endpoint argmax is a different service", "datasets":out}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--ngre-source",type=Path,required=True)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--benchmark",action="store_true")
    parser.add_argument("--algebra-only",action="store_true")
    parser.add_argument("--e2e-only",action="store_true")
    args=parser.parse_args()
    check(sklearn.__version__=="1.8.0","dataset pin")
    s=load_ngre(args.ngre_source)
    if args.e2e_only:
        result=e2e()
        (HERE/"NGRE_NRLE_BRIDGE_E2E_BENCHMARK_LOCAL.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        print(json.dumps(result,indent=2,sort_keys=True));sys.exit(0)
    a=algebra(s)
    if args.algebra_only:
        check(json.loads((HERE/"NGRE_NRLE_BRIDGE_CERTIFICATE.json").read_text())["algebra"]==a,"frozen algebra counters")
        print(json.dumps(a,sort_keys=True));sys.exit(0)
    r,t=real(s,args.benchmark)
    cert={"schema":"NGRE-NRLE-v06-LAZY-BRIDGE","nrle_base":BASE,"ngre_pin":PIN,
          "ngre_solver_blob":NGRE_BLOB,"nrle_source_blobs":SOURCE_BLOBS,"algebra":a,"datasets":r}
    certpath=HERE/"NGRE_NRLE_BRIDGE_CERTIFICATE.json"
    if args.check:check(json.loads(certpath.read_text())==cert,"frozen bridge replay")
    else:certpath.write_text(json.dumps(cert,indent=2,sort_keys=True)+"\n")
    if args.benchmark:
        (HERE/"NGRE_NRLE_BRIDGE_BENCHMARK_LOCAL.json").write_text(json.dumps(
          {"python":sys.version.split()[0],"sklearn":sklearn.__version__,"notes":"median three; forest timings exclude common menu encoding but include bitset compilation; demand cold includes cache construction, warm includes lookup; root shared compiled bit bank; exact identical outputs, no hardware/general advantage guarantee",
           "datasets":t},indent=2,sort_keys=True)+"\n")
    print(json.dumps(cert,indent=2,sort_keys=True))
