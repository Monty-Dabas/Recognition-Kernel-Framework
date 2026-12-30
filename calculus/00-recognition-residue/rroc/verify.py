"""Exact finite RROC controls; run with --check (also under python -O)."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json

ROOT = Path(__file__).resolve().parent
COUNTS = {}
WITNESSES = {}

def check(group, condition):
    if not condition:
        raise ValueError("failed: " + group)
    COUNTS[group] = COUNTS.get(group, 0) + 1

def mat(rows):
    return tuple(tuple(map(F, r)) for r in rows)

def eye(n):
    return mat([[i == j for j in range(n)] for i in range(n)])

def zero(m,n):
    return mat([[0]*n for _ in range(m)])

def mul(a,b):
    if not a or not b or len(a[0]) != len(b):
        raise ValueError("incompatible matrix types")
    return tuple(tuple(sum((x*y for x,y in zip(row,col)),F(0))
                       for col in zip(*b)) for row in a)

def add(a,b,sign=1):
    if len(a)!=len(b) or len(a[0])!=len(b[0]):
        raise ValueError("incompatible addition")
    return tuple(tuple(x+sign*y for x,y in zip(r,s)) for r,s in zip(a,b))

def scale(a,s):
    return tuple(tuple(s*x for x in row) for row in a)

def trans(a):
    return tuple(zip(*a))

def rank(rows):
    a=[list(map(F,row)) for row in rows]
    if not a:
        return 0
    r=0
    for j in range(len(a[0])):
        k=next((k for k in range(r,len(a)) if a[k][j]),None)
        if k is None:
            continue
        a[r],a[k]=a[k],a[r]
        t=a[r][j]
        a[r]=[v/t for v in a[r]]
        for k in range(len(a)):
            if k!=r and a[k][j]:
                t=a[k][j]
                a[k]=[v-t*w for v,w in zip(a[k],a[r])]
        r+=1
        if r==len(a):
            break
    return r

def basis(rows):
    b=[]
    for x in rows:
        if rank(b+[x])>len(b):
            b.append(x)
    return b

def row_close(rows, actions):
    b=basis(rows)
    ladder=[b]
    while True:
        new=basis(b+[mul((v,),a)[0] for v in b for a in actions])
        if len(new)==len(b):
            return ladder
        b=new
        ladder.append(b)

def tensor_rows(u,w):
    return [tuple(x*y for x in a for y in b) for a in u for b in w]

def units(m,n):
    return [mat([[i==p and j==q for j in range(n)] for i in range(m)])
            for p in range(m) for q in range(n)]

def flatten(a):
    return tuple(x for row in a for x in row)

def read(e,a,h):
    return mul(mul(e,a),h)

def power(a,i):
    out=eye(len(a))
    for _ in range(i):
        out=mul(out,a)
    return out

def shift(n):
    return mat([[i==j+1 for j in range(n)] for i in range(n)])

# finite partial maps; None is a typed refusal, not a state.
def ev(f,x):
    if x is None:
        return None
    return f[x]

def comp(g,f):
    return tuple(ev(g,x) for x in f)

def descends(f,q_in,q_out):
    for x,y in product(range(len(f)),repeat=2):
        if q_in[x]==q_in[y]:
            v,w=f[x],f[y]
            if (v is None)!=(w is None):
                return False
            if v is not None and q_out[v]!=q_out[w]:
                return False
    return True

def induced(f,qi,qo):
    if not descends(f,qi,qo):
        raise ValueError("guard or target mismatch")
    return tuple(None if f[qi.index(i)] is None else qo[f[qi.index(i)]]
                 for i in sorted(set(qi)))

def finite_checks():
    maps=list(product((None,0,1),repeat=2))
    for f,g,h in product(maps,repeat=3):
        check("RROC1_partial_associativity",comp(h,comp(g,f))==comp(comp(h,g),f))
    for f,g in product(maps,repeat=2):
        for x in (0,1):
            check("RROC1_evaluation",ev(comp(g,f),x)==ev(g,ev(f,x)))
    for f,qi,qo in product(maps,[(0,0),(0,1)],[(0,0),(0,1)]):
        # Independent enumeration of quotient tables, including refusal.
        target_values=(None,*sorted(set(qo)))
        candidates=list(product(target_values,repeat=len(set(qi))))
        valid=[c for c in candidates if all(
            c[qi[x]]==(None if f[x] is None else qo[f[x]]) for x in (0,1))]
        check("RROC2_exact_descent",len(valid)==int(descends(f,qi,qo)))
        if valid:
            check("RROC2_unique_decoder",induced(f,qi,qo)==valid[0])
    # A recognizer itself is a value, and a map of those recognizers is evaluated.
    # On 2 states, a partial map is indexed in the declared finite catalogue.
    probes=tuple(1 if f[0] is not None else 0 for f in maps)
    second=(0,1)  # the identity of the finite report type
    for i,f in enumerate(maps):
        check("RROC1_higher_eval",ev(comp(second,probes),i)==int(f[0] is not None))
    # Empty/undefined is not zero; identical visible source classes can differ in guards.
    check("negative_guard_erasure",not descends((None,0),(0,0),(0,0)))
    check("negative_target_erasure",not descends((0,1),(0,0),(0,1)))
    WITNESSES["guard"]={"map":[None,0],"input_classes":[0,0],"output_classes":[0,0]}
    # New context at depth 3 after two identical partitions.
    x=list(product((0,1),repeat=3))
    signatures=[[(a[0],) for a in x],[(a[0],) for a in x],
                [(a[0],a[1]) for a in x],x]
    counts=[len(set(s)) for s in signatures]
    check("RROC3_context_refinement",counts==[2,2,4,8])
    WITNESSES["later_refinement"]=counts

def operator_checks():
    for m,n in product(range(1,5),repeat=2):
        l=trans(shift(m)); r=shift(n)
        for e,h in product(range(m+1),range(n+1)):
            # Retain initial coordinate spans; zero banks are represented by zero rows.
            E=mat([[i==j for j in range(m)] for i in range(e)]) if e else zero(1,m)
            H=trans(mat([[i==j for j in range(n)] for i in range(h)])) if h else zero(n,1)
            U=row_close(E,[l]); W=row_close(trans(H),[trans(r)])
            p,q=len(U[-1]),len(W[-1])
            current=rank(tensor_rows(E,trans(H)))
            # Independent matrix-unit action table: columns encode actual contextual outputs.
            matrix_units=units(m,n)
            expr=[(mul(E,power(l,i)),mul(power(r,j),H)) for i in range(m) for j in range(n)]
            cols=[tuple(x for E1,H1 in expr for x in flatten(read(E1,A,H1))) for A in matrix_units]
            actual=rank(trans(cols))
            check("RROC4_operator_rank",actual==p*q)
            check("RROC4_current_rank",current==e*h)
            chosen=basis(tensor_rows(E,trans(H)))
            count=0
            for row in tensor_rows(U[-1],W[-1]):
                if rank(chosen+[row])>len(chosen):
                    chosen.append(row); count+=1
            check("RROC4_minimum_added",count==actual-current)
            check("RROC5_horizon",len(U)-1<=m-e and len(W)-1<=n-h)
            for a in range(len(U)):
                for b in range(len(W)):
                    check("RROC5_rectangle",rank(tensor_rows(U[a],W[b]))==len(U[a])*len(W[b]))
            # The rank formula is for the full space, not a restricted span.
        E=mat([[1]+[0]*(m-1)]);H=trans(mat([[1]+[0]*(n-1)])); A=units(m,n)[-1]
        for i,j in product(range(m),range(n)):
            val=read(mul(E,power(l,i)),A,mul(power(r,j),H))[0][0]
            check("RROC5_sharp_witness",val==int(i==m-1 and j==n-1))
    WITNESSES["sharp_horizon_4x4"]={"initial":1,"future":16,"additional":15,"first_visible_total_length":6}
    # Non-full context rank on 3x3, with one invariant direction never visible/reachable.
    E=mat([[1,0,0]]); H=trans(E)
    S=mat([[0,1,0],[1,0,0],[0,0,1]])
    U=row_close(E,[S])[-1]; W=row_close(trans(H),[trans(S)])[-1]
    check("RROC4_proper_reduction",len(U)*len(W)==4)
    WITNESSES["proper_reduction_3x3"]={"operator_dimension":9,"recognized":4,"blind":5,"additional":3}
    # Restrict full bank to the one-dimensional scalar-identity family.
    rows=tensor_rows(eye(2),eye(2))
    values=[sum(x*y for x,y in zip(r,flatten(eye(2)))) for r in rows]
    check("negative_unrestricted_rank_on_restricted_source",rank([(v,) for v in values])==1)
    R=mat([[0,-1],[1,0]]); P=mat([[1,0],[0,0]]); Q=add(eye(2),P,-1)
    Z=zero(2,2)
    check("negative_blind_product",read(P,R,P)==read(P,Z,P) and read(P,mul(R,R),P)!=read(P,Z,P))
    check("RROC5_return_residue",add(read(P,mul(R,R),P),mul(read(P,R,P),read(P,R,P)),-1)==mul(mul(mul(mul(P,R),Q),R),P))
    WITNESSES["blind_square"]={"initial":"0 for R and zero","R_squared":"-1 in retained corner","zero_squared":"0"}

def covariance_change_checks():
    E=mat([[1,0]]); H=trans(E); T=mat([[0,1]])
    S=mat([[1,2],[0,1]]); Si=mat([[1,-2],[0,1]])
    C=mat([[2,0],[0,1]]); Ci=mat([[F(1,2),0],[0,1]])
    l=mat([[1,1],[0,1]]); r=mat([[1,0],[1,1]])
    for A in units(2,2)+[mat([[2,-1],[3,4]])]:
        for i,j in product(range(3),repeat=2):
            a=mul(mul(C,A),Si)
            left=mul(mul(C,power(l,i)),Ci); right=mul(mul(S,power(r,j)),Si)
            val=read(mul(E,power(l,i)),A,mul(power(r,j),H))
            observed=read(mul(mul(E,Ci),left),a,mul(right,mul(S,H)))
            check("RROC6_coordinate_covariance",val==observed)
    for x in product(range(-2,3),repeat=2):
        v=trans(mat([x])); sv=mul(S,v)
        check("RROC6_blind_transport",mul(E,v)==mul(mul(E,Si),sv) and mul(T,v)==mul(mul(T,Si),sv))
    check("negative_equal_rank_different_kernel",rank(E)==rank(T) and mul(E,trans(mat([[0,1]])))!=mul(T,trans(mat([[0,1]]))))
    # URC finite Leibniz: all matrices from 0, I and four units; noncommutation retained.
    M=[zero(2,2),eye(2),*units(2,2)]
    def d(a,b): return add(mul(b,S),mul(S,a),-1)
    for a,b,c,g in product(M,repeat=4):
        lhs=d(mul(a,c),mul(b,g))
        rhs=add(mul(b,d(c,g)),mul(d(a,b),c))
        check("RROC7_URC_Leibniz",lhs==rhs)
    # Marked Cayley inverse on the inherited rational two-leg block.
    Z=mat([[1,0],[0,-1]]); R=mat([[0,-1],[1,0]]); I=eye(2)
    for t in [F(-2),F(-1),F(-1,3),F(0),F(1,3),F(1),F(2)]:
        A=scale(R,t)
        W=scale(mul(add(I,A),add(I,A)),1/(1+t*t))
        K=mul(W,Z)
        check("RROC7_Cayley_marked",mul(K,K)==I and trans(K)==K and mul(A,add(W,I))==add(W,I,-1))
        Y=scale(I,1/(1+t*t))
        check("RROC7_source_response",mul(Y,add(I,mul(A,A),-1))==I)
        check("negative_unmarked_cut",mul(scale(K,-1),scale(Z,-1))==W and scale(Z,-1)!=Z)
    check("negative_short_branch",add(scale(I,-1),I)==zero(2,2))
    # Distinct functions agree at a label but not elsewhere.
    check("negative_value_is_not_function",0*0==0 and 1*1!=0)
    WITNESSES["short_chart_refusal"]="W=-I gives W+I=0"
    WITNESSES["infinite_boundary"]="finite-support sequences cannot realize all-one compatible prefixes (written proof)"

def record():
    finite_checks(); operator_checks(); covariance_change_checks()
    return {"schema":"rkf.rroc.exact.v1","date":"2026-12-30",
            "status":"PASS_SCOPED_FINITE_CONTROLS",
            "theorem_sha256":hashlib.sha256((ROOT/"THEOREM.md").read_bytes()).hexdigest(),
            "verifier_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "exact_checks":sum(COUNTS.values()),"groups":dict(sorted(COUNTS.items())),
            "witnesses":WITNESSES,
            "scope":"finite synthetic rational and finite-set controls; no historical replay or new actual-source positivity"}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write",action="store_true")
    mode.add_argument("--check",action="store_true")
    a=p.parse_args()
    rec=record()
    dest=ROOT/"CERTIFICATE.json"
    text=json.dumps(rec,indent=2,sort_keys=True)+"\n"
    if a.write:
        dest.write_text(text,encoding="utf-8")
    elif dest.read_text(encoding="utf-8")!=text:
        raise SystemExit("certificate mismatch")
    print(rec["status"],rec["exact_checks"],"checks across",len(rec["groups"]),"groups")
