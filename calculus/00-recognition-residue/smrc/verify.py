"""Exact deterministic SMRC controls; no network or third-party dependencies."""
from fractions import Fraction as F
from itertools import product, combinations
from functools import lru_cache
from pathlib import Path
import argparse, hashlib, json
from self_recognition import (rank,nullspace,dot,audit,blindness,innovation,repair,
                             minimum_plan,rectangle_change,tensor_rows,psd_recover)
ROOT=Path(__file__).resolve().parent
COUNTS={}; WITNESSES={}; BENCH=[]

def check(group, condition):
    if not condition: raise ValueError("failed: "+group)
    COUNTS[group]=COUNTS.get(group,0)+1

def refusion(fn):
    try: fn()
    except ValueError: return True
    return False

def unit(n,i):
    return tuple(F(int(j==i)) for j in range(n))

def banks(n):
    rows=[unit(n,i) for i in range(n)]+[tuple(F(1) for _ in range(n))]
    if n>1: rows.append(tuple(F(i-1) for i in range(n)))
    return [()]+[(a,) for a in rows]+list(combinations(rows,2))

def image_rank(rows, domain_basis):
    if not domain_basis or not rows: return 0
    return rank([tuple(dot(row,x) for x in domain_basis) for row in rows],len(domain_basis))

def linear_checks():
    n=3; BKS=banks(n)
    for i,B in enumerate(BKS):
        for j,T in enumerate(BKS):
            A=BKS[(i*7+j*11)%len(BKS)]
            K=nullspace(B,n); K1=nullspace(B+A,n); KT=nullspace(B+T,n)
            expected=image_rank(T,K)-image_rank(T,K1)
            obs=innovation(B,T,A,n)
            check("SMRC1_blind_space",blindness(B,T,n)[0]==image_rank(T,K))
            check("SMRC2_innovation_exact_sequence",obs["new"]==image_rank(A,K) and
                  obs["learned"]==expected and obs["nuisance"]==image_rank(A,KT) and
                  obs["new"]==obs["learned"]+obs["nuisance"])
            x=(F(1,2),F(-2),F(3))
            values=tuple(dot(b,x) for b in B)
            q=audit(B,values,T,n)
            if q["status"]=="resolved":
                check("SMRC1_decoder",q["target"]==tuple(dot(t,x) for t in T))
            else:
                a,b=q["witness"]
                check("SMRC1_blind_witness",all(dot(t,a)==dot(t,b)==y for t,y in zip(B,values))
                      and any(dot(t,a)!=dot(t,b) for t in T))
            B1=B+A; T1=T+BKS[(i*13+j*3+1)%len(BKS)]
            def c(B,T): return rank(B+T,n)-rank(B,n)
            ab=rank(B+T1,n)-rank(B+T,n)
            ab1=rank(B1+T1,n)-rank(B1+T,n)
            gm=c(B,T)-c(B1,T); gm1=c(B,T1)-c(B1,T1)
            overlap=rank(B1+T,n)+rank(B+T1,n)-rank(B1+T1,n)-rank(B+T,n)
            check("SMRC3_moving_target_balance",c(B1,T1)==c(B,T)+ab-gm1==c(B,T)-gm+ab1)
            check("SMRC3_overlap",ab-ab1==gm1-gm==overlap and overlap>=0)
            # Recoverable portion of the missing target through a free probe space S=A.
            free=rank(B+T,n)+rank(B+A,n)-rank(B+A+T,n)-rank(B,n)
            check("SMRC2_measurable_target_intersection",free==expected)
    check("negative_empty_fibre",refusion(lambda:audit(((1,0),(1,0)),(0,1),((1,0),),2)))
    catalogue=((1,1),(0,1));T=((1,0),)
    for a in catalogue:
        check("negative_single_probe_greedy",innovation((),T,(a,),2)["learned"]==0)
    plan=minimum_plan((),T,catalogue,(1,1),2)
    check("SMRC5_joint_probe_plan",plan["cost"]==2 and plan["indices"]==(0,1))
    actual=(F(3,2),F(-4))
    calls=[]
    def query(i): calls.append(i); return dot(catalogue[i],actual)
    out=repair((),(),T,catalogue,(1,1),2,query)
    check("SMRC7_repair_uses_oracle",out["target"]==(actual[0],) and calls==[0,1] and out["steps"][0]["remaining"]==1 and out["steps"][1]["remaining"]==0)
    impossible=repair((),(),T,((0,1),),(1,),2,lambda i: (_ for _ in ()).throw(RuntimeError("should not query")))
    x,y=impossible["witness"]
    check("SMRC5_catalogue_refusal",impossible["status"]=="impossible" and x[1]==y[1] and x[0]!=y[0])
    WITNESSES["greedy_stall"]={"target":"x","catalogue":["x+y","y"],"single_gain":[0,0],"joint_cost":2}
    WITNESSES["target_change"]={"old_target":"x","new_target":"(x,y)","acquired":"y","overlap":1}

def rectangle_checks():
    for m,n in [(2,2),(3,2),(2,3)]:
        ub=banks(m); wb=banks(n)
        for i,U in enumerate(ub):
            for j,W in enumerate(wb):
                for k in range(3):
                    U1=ub[(i*7+j*11+k)%len(ub)]
                    W1=wb[(i*3+j*5+2*k)%len(wb)]
                    p,q,p1,q1=rank(U,m),rank(W,n),rank(U1,m),rank(W1,n)
                    a=p+p1-rank(U+U1,m); b=q+q1-rank(W+W1,n)
                    R=tensor_rows(U,W); R1=tensor_rows(U1,W1)
                    actual_intersection=rank(R,m*n)+rank(R1,m*n)-rank(R+R1,m*n)
                    check("SMRC4_tensor_intersection",actual_intersection==a*b)
                    z=rectangle_change(U,W,U1,W1,m,n)
                    check("SMRC4_migration",z["forward"]==p1*q1-a*b and z["reverse"]==p*q-a*b and z["joint"]==p*q+p1*q1-a*b)
                    check("SMRC4_mixed_deficit",z["mixed"]==(p-a)*(q1-b)+(p1-a)*(q-b))
    e0,e1=unit(2,0),unit(2,1)
    z=rectangle_change((e0,),(e0,),(e1,),(e1,),2,2)
    check("negative_joint_not_rectangle",z=={"forward":1,"reverse":1,"joint":2,"mixed":2})
    WITNESSES["mixed_context"]={"old":"A11","new":"A22","joint_rank":2,"missing":["A12","A21"]}

# Independent finite decision-tree and subset enumeration. These modular examples
# are algebraic controls, not a claim that finite fields are the native cut field.
def finite_optimum(worlds, probes, target, costs):
    n=len(probes); worlds=tuple(worlds)
    @lru_cache(None)
    def adaptive(C, remaining):
        if len({target[x] for x in C})<=1: return 0
        best=None
        for j in remaining:
            parts={}
            for x in C: parts.setdefault(probes[j][x],[]).append(x)
            if len(parts)==1: continue
            tails=[adaptive(tuple(part),tuple(k for k in remaining if k!=j)) for part in parts.values()]
            if any(v is None for v in tails): continue
            cost=costs[j]+max(tails)
            if best is None or cost<best: best=cost
        return best
    best=None
    for k in range(n+1):
        for S in combinations(range(n),k):
            signatures={}; valid=True
            for x in worlds:
                sig=tuple(probes[j][x] for j in S)
                if sig in signatures and signatures[sig]!=target[x]: valid=False;break
                signatures[sig]=target[x]
            if valid:
                cost=sum(costs[j] for j in S)
                if best is None or cost<best: best=cost
    return best,adaptive(worlds,tuple(range(n)))

def finite_controls():
    for p in (2,3):
        for n in (2,3):
            allx=list(product(range(p),repeat=n))
            rows=[a for a in product(range(p),repeat=n) if any(a)]
            for i in range(min(len(rows),8)):
                B=rows[i]
                for b in range(p):
                    # Every initial slice is a complete affine fibre, not a bounded grid.
                    X=[x for x in allx if sum(t*v for t,v in zip(B,x))%p==b]
                    targetrow=rows[(3*i+b+1)%len(rows)]
                    for j in range(4):
                        cat=[rows[(i+3*k+2*j)%len(rows)] for k in range(4)]
                        probes=[{x:sum(t*v for t,v in zip(a,x))%p for x in X} for a in cat]
                        target={x:sum(t*v for t,v in zip(targetrow,x))%p for x in X}
                        costs=[1,2,1+j,3]
                        s,a=finite_optimum(X,probes,target,costs)
                        check("SMRC5_affine_policy_equivalence",s==a)
    X=(0,1,2,3)
    probes=[dict(zip(X,v)) for v in [(0,0,1,1),(0,1,0,0),(0,0,0,1)]]
    static,adaptive=finite_optimum(X,probes,{x:x for x in X},[1,1,1])
    check("negative_nonaffine_adaptive_boundary",(static,adaptive)==(3,2))
    WITNESSES["nonaffine_boundary"]={"fixed":static,"adaptive":adaptive}

def gram(rows):
    rows=[tuple(F(x) for x in row) for row in rows]
    return tuple(tuple(dot(x,y) for y in rows) for x in rows)

def recover_checked(G,cap,label=None):
    n=len(G); calls=[]
    def query(i,j):
        calls.append((i,j)); return G[i][j]
    z=psd_recover(n,query,cap); k=rank(G,n)
    bound=n+k*n-k*(k+1)//2
    check("SMRC6_exact_gram_recovery",z["matrix"]==G and z["rank"]==k)
    check("SMRC6_query_bound",len(calls)==z["queries"]==len(set(calls)) and z["queries"]<=bound)
    check("SMRC6_residual_rank_progress",len(z["trace"])==k and len({r["pivot"] for r in z["trace"]})==k)
    if label:
        fixed=n*(n+1)//2
        BENCH.append({"case":label,"dimension":n,"rank":k,"rank_cap":cap,"fixed_coordinate_min":fixed,
                      "adaptive_actual":len(calls),"adaptive_bound_actual_rank":bound,
                      "avoided_queries":fixed-len(calls)})
    return z

def gram_controls():
    for n in range(1,6):
        for x in product((-1,0,1),repeat=n):
            z=recover_checked(gram([(a,) for a in x]),1)
            s=sum(a!=0 for a in x)
            check("SMRC6_rank_one_diagonal_first",z["queries"]==n+max(0,s-1))
    for n in range(2,9):
        for r in range(1,min(n,4)+1):
            for j in range(5):
                rows=[tuple(F(((a+1)**(b+1)+j*b)%7-3,b+1) if (a+j)%5 else F(0)
                           for b in range(r)) for a in range(n)]
                recover_checked(gram(rows),r)
    for n,r in [(8,1),(8,2),(16,1),(16,2),(16,4),(32,4)]:
        rows=[tuple(F(i+1)**j for j in range(r)) for i in range(n)]
        G=gram(rows); recover_checked(G,r,f"rational_Vandermonde_Gram_{n}x{n}_rank_{r}")
    # Native AEG adapter: construct marked positive Gram directly from a
    # declared self-adjoint family on P plus two complementary directions.
    n=16; V=[(F(1),F(i+1)) for i in range(n)]
    letters=[((F(0),a,b),(a,F(0),F(0)),(b,F(0),F(0))) for a,b in V]
    e0=(F(1),F(0),F(0))
    E=[tuple(dot(row,e0) for row in A)[1:] for A in letters]
    G=tuple(tuple(dot(x,y) for y in E) for x in E)
    check("SMRC6_native_AEG_Gram",G==gram(V) and rank(G,n)==2)
    recover_checked(G,2,"AEG_marked_16_letters_2_complement_directions")
    # Every omitted coordinate has an indistinguishable rank <= 1 source pair.
    for n in range(1,9):
        keys=[(i,j) for i in range(n) for j in range(i,n)]
        for i,j in keys:
            x=[0]*n; y=[0]*n
            if i==j: x[i]=1
            else: x[i]=x[j]=y[i]=1; y[j]=-1
            A=gram([(v,) for v in x]); C=gram([(v,) for v in y])
            check("SMRC6_fixed_coordinate_lower_bound",A[i][j]!=C[i][j] and
                  all(A[k][l]==C[k][l] for k,l in keys if (k,l)!=(i,j)) and rank(A,n)<=1 and rank(C,n)<=1)
    check("negative_nonpositive_diag",refusion(lambda:psd_recover(1,lambda i,j:-1,1)))
    check("negative_rank_cap_violation",refusion(lambda:psd_recover(2,lambda i,j:int(i==j),1)))
    check("negative_schur_inconsistent",refusion(lambda:psd_recover(2,lambda i,j:1 if i==j else 2,2)))
    # Intentional violation of the PSD contract. Sparse reads cannot distinguish
    # this indefinite matrix from zero; check the failure, not a valid recovery.
    indefinite=((F(0),F(1)),(F(1),F(0)))
    z=psd_recover(2,lambda i,j:indefinite[i][j],2)
    check("negative_PSD_promise_needed",z["matrix"]!=indefinite and z["queries"]==2)
    WITNESSES["PSD_promise_needed"]={"matrix":[[0,1],[1,0]],"observed_diagonal":[0,0],
                                    "status":"out_of_contract; no positive completion guarantee"}

def record():
    linear_checks(); rectangle_checks(); finite_controls(); gram_controls()
    return {"schema":"rkf.smrc.exact.v1","date":"2026-12-30",
            "status":"PASS_SCOPED_EXACT_CONTROLS","exact_checks":sum(COUNTS.values()),
            "groups":dict(sorted(COUNTS.items())),"witnesses":WITNESSES,"query_benchmarks":BENCH,
            "hashes":{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                      for name in ("THEOREM.md","self_recognition.py","verify.py")},
            "scope":"finite synthetic rational/finite-field controls, exact ideal coordinate queries; no new actual-source positivity or hardware tests"}

if __name__=="__main__":
    p=argparse.ArgumentParser(); m=p.add_mutually_exclusive_group(required=True)
    m.add_argument("--write",action="store_true"); m.add_argument("--check",action="store_true")
    a=p.parse_args(); z=record(); s=json.dumps(z,sort_keys=True,indent=2)+"\n"
    dest=ROOT/"CERTIFICATE.json"
    if a.write: dest.write_text(s,encoding="utf-8")
    elif dest.read_text(encoding="utf-8")!=s: raise SystemExit("certificate mismatch")
    print(z["status"],z["exact_checks"],"checks across",len(z["groups"]),"groups")
    for b in z["query_benchmarks"]:
        print(b["case"],b["adaptive_actual"],"/",b["fixed_coordinate_min"])
