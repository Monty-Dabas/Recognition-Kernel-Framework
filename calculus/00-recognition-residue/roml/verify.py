"""Exact raw-trace learner replay. No hidden matrix is passed to learn_linear."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse, hashlib, json, random
from LEARNER import (LinearModel, learn_linear, learn_guarded, predict_guarded,
                     operation_algebra, words, eye, mm, rm, tr, flat, dot, rank, block)
ROOT=Path(__file__).resolve().parent
COUNTS={}; WITNESSES={}; BENCH=[]

def check(group, condition):
    if not condition: raise ValueError("failed: "+group)
    COUNTS[group]=COUNTS.get(group,0)+1

def rejects(fn):
    try: fn()
    except ValueError: return True
    return False

def mat(rows): return tuple(tuple(F(x) for x in row) for row in rows)
def vec(v): return tuple(F(x) for x in v)

def det(A):
    a=[list(row) for row in A]; n=len(a); d=F(1)
    for j in range(n):
        i=next((i for i in range(j,n) if a[i][j]),None)
        if i is None: return F(0)
        if i!=j: a[i],a[j]=a[j],a[i]; d=-d
        p=a[j][j];d*=p
        for i in range(j+1,n):
            s=a[i][j]/p
            for k in range(j,n): a[i][k]-=s*a[j][k]
    return d

def span(seed, actions):
    n=len(seed)
    if not any(seed): return []
    B=[seed];i=0
    while i<len(B):
        for A in actions:
            v=rm(B[i],A)
            if rank(B+[v],n)>len(B): B.append(v)
        i+=1
    return B

def true_rank(model):
    rows=span(model.alpha,list(model.operations.values()))
    cols=span(model.beta,[tr(A) for A in model.operations.values()])
    return rank([tuple(dot(x,y) for y in cols) for x in rows],len(cols)) if cols else 0

def equivalent(A,B):
    # Independent closure on the actual direct-sum hidden model, not a query horizon.
    seed=A.alpha+B.alpha; N=len(seed)
    if not any(seed): return True
    V=[seed]; i=0
    while i<len(V):
        x,y=V[i][:A.dimension],V[i][A.dimension:]
        if dot(x,A.beta)!=dot(y,B.beta): return False
        for a in A.alphabet:
            z=rm(x,A.operations[a])+rm(y,B.operations[a])
            if rank(V+[z],N)>len(V): V.append(z)
        i+=1
    return True

def combo(c, matrices):
    n=len(matrices[0])
    return tuple(tuple(sum((k*A[i][j] for k,A in zip(c,matrices)),F(0))
                       for j in range(n)) for i in range(n))

def algebra_checks(A,Z,deep=False):
    d=len(Z["basis"]); r=A.dimension
    check("ROML5_algebra_independent",d<=r*r and 
          (d==rank([flat(M) for M in Z["operators"]],r*r)))
    if not r:
        check("ROML5_zero_algebra",Z["unit_zero"] and not Z["basis"] and Z["right_relations"]==(((),()),))
        return
    check("ROML5_basis_words",all(A.operator(w)==M for w,M in zip(Z["basis"],Z["operators"])))
    check("ROML5_finite_basis_bound",max(map(len,Z["basis"]))<=d-1)
    for w,c in Z["right_relations"]:
        check("ROML5_complete_right_relations",A.operator(w)==combo(c,Z["operators"]))
    for i,j in product(range(d),repeat=2):
        check("ROML5_multiplication_table",mm(Z["operators"][i],Z["operators"][j])==
              combo(Z["multiplication"][i][j],Z["operators"]))
    if deep:
        for u,v in product(tuple(words(A.alphabet,r-1)),repeat=2):
            for w,c in Z["right_relations"]:
                check("ROML5_two_sided_context",A.predict(u+w+v)==sum((k*A.predict(u+s+v) for k,s in zip(c,Z["basis"])),F(0)))

def recover(hidden,cap,name=None,algebra=False):
    seen=[]
    def oracle(w):
        seen.append(w)
        return hidden.predict(w)
    out=learn_linear(hidden.alphabet,oracle,cap)
    m=out["model"]; r=true_rank(hidden)
    check("ROML2_all_depth_equivalence",out["status"]=="EXACT_UNDER_RANK_CAP" and equivalent(hidden,m))
    check("ROML1_minimum_memory",m.dimension==r)
    check("ROML3_actual_query_cache",len(seen)==len(set(seen))==len(out["bank"]) and
          all(out["bank"][w]==hidden.predict(w) for w in seen))
    P=[];Q=[]; old=F(1)
    for t in out["refinements"]:
        P.append(t["prefix"]);Q.append(t["suffix"])
        new=det(tuple(tuple(out["bank"][p+q] for q in Q) for p in P))
        check("ROML3_Schur_rank_innovation",new==old*t["schur"]!=0 and t["new_rank"]==len(P))
        old=new
    check("ROML3_rank_growth_terminates",len(P)==r and len(Q)==r)
    if algebra:
        Z=operation_algebra(m); algebra_checks(m,Z,deep=(name=="EMK_raw_token_discovery"))
    else:
        Z=None
    if name:
        full=sum(len(hidden.alphabet)**i for i in range(max(0,2*cap-1)+1))
        BENCH.append({"case":name,"hidden_dimension":hidden.dimension,"rank_cap":cap,
                      "learned_dimension":r,"actual_word_queries":len(seen),
                      "full_rectangle_horizon_words":full,"max_queried_length":max(map(len,seen),default=0),
                      "learned_algebra_dimension":None if Z is None else len(Z["basis"])})
    return out,Z

def linear_controls():
    for a,b,x,y in product((-1,0,1),repeat=4):
        m=LinearModel(("a","b"),vec([x]),{"a":mat([[a]]),"b":mat([[b]])},vec([y]))
        recover(m,1,algebra=True)
    rng=random.Random(20261230)
    for n in range(2,5):
        for i in range(16):
            alpha=vec([rng.randint(-2,2) for _ in range(n)])
            beta=vec([rng.randint(-2,2) for _ in range(n)])
            Ms={a:mat([[F(rng.randint(-2,2),rng.randint(1,3)) for _ in range(n)]
                       for _ in range(n)]) for a in ("x","y")}
            m=LinearModel(("x","y"),alpha,Ms,beta)
            recover(m,n,name=f"rational_{n}d_{i}" if i==0 else None,algebra=i<2 and (n<4 or i==0))
    # Hidden fifth dimension cannot be inferred from this mark and sensor.
    m=LinearModel(("x",),vec([1,0,0,0,0]),{"x":mat([[i+1 if i==j else 0 for j in range(5)] for i in range(5)])},vec([1,4,3,2,1]))
    recover(m,5,name="five_hidden_directions_one_reachable",algebra=True)
    m=LinearModel((),vec([2,1]),{},vec([3,4])); recover(m,2,name="empty_manifest",algebra=True)
    check("negative_cap_zero",rejects(lambda:learn_linear(("a",),lambda w:1,0)))
    check("negative_no_finite_contract",rejects(lambda:learn_linear(("a",),lambda w:0)))
    check("negative_duplicate_manifest",rejects(lambda:learn_linear(("a","a"),lambda w:0,1)))

def emk_controls():
    R=mat([[0,-1],[1,0]]); K=mat([[0,1],[1,0]])
    hidden=LinearModel(("r","k"),vec([1,0]),{"r":R,"k":K},vec([1,0]))
    out,Z=recover(hidden,2,name="EMK_raw_token_discovery",algebra=True)
    m=out["model"]; I=eye(2); X=m.operations["r"];Y=m.operations["k"]
    check("ROML6_discovered_EMK_algebra",len(Z["basis"])==4 and
          mm(X,X)==tuple(tuple(-u for u in row) for row in I) and mm(Y,Y)==I and
          mm(X,Y)==tuple(tuple(-u for u in row) for row in mm(Y,X)))
    check("negative_noncommuting_order",mm(X,Y)!=mm(Y,X))
    check("negative_unlearned_token",rejects(lambda:m.predict(("new",))))
    WITNESSES["EMK"]={"basis":Z["basis"],"learned_observation":m.beta,
                      "learned_operations":m.operations,"relations":Z["right_relations"],
                      "source_readings":[(w,v) for w,v in out["bank"].items()],
                      "rank":m.dimension,"operator_algebra_dimension":len(Z["basis"])}

def positive_sharpness():
    for r in range(1,9):
        ts=[F(i,2*r+1) for i in range(1,2*r+1)]
        c=[]
        for i,t in enumerate(ts):
            p=F(1)
            for j,s in enumerate(ts):
                if j!=i:p*=t-s
            c.append(1/p)
        S=sum((v for v in c if v>0),F(0))
        I=[i for i,v in enumerate(c) if v>0]; J=[i for i,v in enumerate(c) if v<0]
        def positive_model(ids):
            return LinearModel(("a",),vec([abs(c[i])/S for i in ids]),
                               {"a":mat([[ts[i] if i==j else 0 for j in ids] for i in ids])},
                               vec([1]*len(ids)))
        A=positive_model(I);B=positive_model(J)
        check("ROML4_strict_positive_atoms",len(I)==len(J)==r and A.predict(())==B.predict(())==1 and
              all(0<t<1 for t in ts) and true_rank(A)==true_rank(B)==r)
        for n in range(2*r-1):
            check("ROML4_sharp_matching_prefix",A.predict(("a",)*n)==B.predict(("a",)*n))
        delta=A.predict(("a",)*(2*r-1))-B.predict(("a",)*(2*r-1))
        check("ROML4_sharp_distinguishing_depth",delta==1/S>0)
        a,_=recover(A,r,name=f"positive_moment_rank_{r}_plus" if r in (4,8) else None)
        b,_=recover(B,r)
        check("ROML4_positive_models_distinguished",not equivalent(a["model"],b["model"]))
    WITNESSES["sharp_positive_horizon"]="rank R: normalized positive moment sources agree through 2R−2 and differ at 2R−1"
    # No cap, rank zero is provisional; delayed response gives finite indistinguishability.
    for L in range(1,9):
        z=learn_linear(("a",),lambda w:0,horizon=L)
        spike=lambda w:int(len(w)==L+1)
        late=learn_linear(("a",),spike,horizon=L)
        check("negative_unbounded_delayed_impulse",z["status"]==late["status"]=="PROVISIONAL" and
              z["bank"]==late["bank"] and late["model"].predict(("a",)*(L+1))!=spike(("a",)*(L+1)))
        # With explicit sufficient rank cap, the late finite source is recoverable.
        exact=learn_linear(("a",),spike,rank_cap=L+2)
        check("ROML4_delayed_impulse_recovered",exact["model"].dimension==L+2 and
              all(exact["model"].predict(("a",)*k)==spike(("a",)*k) for k in range(2*L+5)))
    WITNESSES["unbounded"]="zero and a finite delayed impulse match every queried word below its first return"
    # A new raw token invalidates completeness over the larger interface, even
    # if the old one is fully certified.
    old=learn_linear(("a",),lambda w:0,rank_cap=0)
    check("negative_unseen_manifest",old["status"]=="EXACT_UNDER_RANK_CAP" and
          rejects(lambda:old["model"].predict(("b",))) and (lambda w:int(w==("b",)))(("b",))==1)

def manifest_extension():
    H=LinearModel(("a","b"),vec([1,0]),{"a":mat([[1,0],[0,2]]),"b":mat([[0,1],[1,0]])},vec([1,0]))
    old=learn_linear(("a",),H.predict,rank_cap=2)
    calls=[]
    def raw(w): calls.append(w);return H.predict(w)
    new=learn_linear(("a","b"),raw,rank_cap=2,prior=old["bank"],basis=(old["P"],old["Q"]))
    A=old["model"];B=new["model"]
    check("ROML8_new_manifest_rank_growth",A.dimension==1 and B.dimension==2 and
          len(new["refinements"])==1 and equivalent(B,H))
    check("ROML8_retained_raw_records",all(new["bank"][w]==v for w,v in old["bank"].items()) and
          not set(calls).intersection(old["bank"]))
    check("ROML8_old_relation_refined",A.operations["a"]==eye(1) and
          B.operations["a"]!=eye(2) and B.predict(("b","a","b"))-B.predict(("b","b"))==1)
    check("negative_singular_seed",rejects(lambda:learn_linear(("a","b"),raw,2,basis=(((),()),((),())))))
    WITNESSES["manifest_extension"]={"old_rank":A.dimension,"enlarged_rank":B.dimension,
        "retained_raw_queries":len(old["bank"]),"new_raw_queries":len(calls),
        "old_relation":"a=I on old interface","new_witness":"f(bab)−f(bb)=1",
        "new_rank_innovations":len(new["refinements"])}
    
def guard_truth(alphabet,transitions,outputs,w):
    i=0
    for a in w:i=transitions[i][alphabet.index(a)]
    return outputs[i]

def guard_equal(A,B,alpha,transitions,outputs):
    queue=[(A["initial"],0)]; seen=set()
    while queue:
        i,j=queue.pop()
        if (i,j) in seen: continue
        seen.add((i,j))
        if A["outputs"][i]!=outputs[j]:return False
        for k in range(len(alpha)):
            queue.append((A["transitions"][i][k],transitions[j][k]))
    return True

def pair_distinguished(T,outputs,i,j):
    queue=[(i,j)];seen=set()
    while queue:
        u,v=queue.pop()
        if (u,v) in seen:continue
        seen.add((u,v))
        if outputs[u]!=outputs[v]:return True
        queue.extend(zip(T[u],T[v]))
    return False

def guard_case(alpha,T,outputs,refusal=None,record=False):
    seen=[]
    def oracle(w):
        seen.append(w);return guard_truth(alpha,T,outputs,w)
    z=learn_guarded(alpha,oracle,len(T),refusal); A=z["model"]
    check("ROML7_guarded_all_depth_equivalence",z["status"]=="EXACT_UNDER_STATE_CAP" and guard_equal(A,None,alpha,T,outputs))
    check("ROML7_minimal_guarded_classes",all(pair_distinguished(A["transitions"],A["outputs"],i,j)
           for i in range(len(A["outputs"])) for j in range(i)))
    check("ROML7_query_depth",len(seen)==len(set(seen)) and max(map(len,seen),default=0)<=2*len(T)-1)
    if record:
        WITNESSES["guarded_discovery"]={"model":A,"actual_query_count":len(seen)}
    return A

def guard_controls():
    for n,alpha in [(2,("x","y")),(3,("x",))]:
        for flatT in product(range(n),repeat=n*len(alpha)):
            T=tuple(tuple(flatT[i*len(alpha):(i+1)*len(alpha)]) for i in range(n))
            for out in product(("0","1"),repeat=n):
                guard_case(alpha,T,out)
    guard_case(("opaque0","opaque1"),((1,3),(2,0),(2,3),(3,3)),
               ("present","present","different","REFUSE"),"REFUSE",True)
    guard_case((),((),),("present",))
    check("negative_nonabsorbing_refusal",rejects(lambda:learn_guarded(("x",),lambda w:"REFUSE" if not w else "ok",2,"REFUSE")))
    check("negative_understated_state_cap",rejects(lambda:learn_guarded(("x",),lambda w:int(bool(w)),1)))

def jsonable(z):
    if isinstance(z,F):return str(z)
    if isinstance(z,dict):return {str(k):jsonable(v) for k,v in z.items()}
    if isinstance(z,(tuple,list)):return [jsonable(v) for v in z]
    return z

def record():
    linear_controls(); emk_controls(); positive_sharpness(); manifest_extension(); guard_controls()
    return jsonable({"schema":"rkf.roml.exact.v1","date":"2026-12-30",
        "status":"PASS_SCOPED_EXACT_CONTROLS","exact_checks":sum(COUNTS.values()),
        "groups":dict(sorted(COUNTS.items())),"query_benchmarks":BENCH,"witnesses":WITNESSES,
        "hashes":{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in
                   ("THEOREM.md","LEARNER.py","verify.py","../smrc/self_recognition.py")},
        "scope":"synthetic rational and symbolic raw oracles; caps are supplied scoped contracts, not learned from finite data; no actual source positivity or physical experiments"})

if __name__=="__main__":
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--write",action="store_true");g.add_argument("--check",action="store_true")
    a=p.parse_args(); z=record(); s=json.dumps(z,sort_keys=True,indent=2)+"\n"
    path=ROOT/"CERTIFICATE.json"
    if a.write:path.write_text(s,encoding="utf-8")
    elif path.read_text(encoding="utf-8")!=s:raise SystemExit("certificate mismatch")
    print(z["status"],z["exact_checks"],"checks across",len(z["groups"]),"groups")
    for b in z["query_benchmarks"]:
        print(b["case"],"learned",b["learned_dimension"],"queries", b["actual_word_queries"],"/",b["full_rectangle_horizon_words"],"max depth",b["max_queried_length"])
