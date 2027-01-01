"""Independent exact residual projection certificates; active under python -O."""
import hashlib,json,random,sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from .ngre_adaptive import MomentLedger,LazySelector,dense_reference
from .ngre_coupled import mat,mm,tr,sub,solve_pivoted,dot

HERE=Path(__file__).resolve().parent
def check(ok,msg):
    if not ok: raise RuntimeError(msg)

def direct(E,Y,ids):
    """Conventional explicit sample-space projection, independent of update."""
    if not ids: return E,Y
    X=tuple(tuple(row[i] for i in ids) for row in E)
    G=mm(tr(X),X)
    A=solve_pivoted(G,mm(tr(X),E))
    B=solve_pivoted(G,mm(tr(X),Y))
    return sub(E,mm(X,A)),sub(Y,mm(X,B))

def run():
    rng=random.Random(68031)
    cases=[]
    # Exhaust all scalar binary labelings on the complete 2-bit cube.
    cube=list(product((0,1),repeat=2))
    for y in product((0,1),repeat=4): cases.append((2,cube,[(v,) for v in y]))
    # Exhaust all nonempty multisets with up to 2 copies of each observation;
    # two integer targets with signed, exactly correlated components.
    for counts in product(range(3),repeat=4):
        X=[b for b,n in zip(cube,counts) for _ in range(n)]
        if X: cases.append((2,X,[(a-b,2*(a^b)-1) for a,b in X]))
    # Sparse/constant/duplicate columns and conflicting labels.
    for d in (1,2,3,4,5):
        for _ in range(18):
            X=[tuple(rng.randrange(2) for _ in range(d)) for _ in range(rng.randrange(1,12))]
            Y=[tuple(rng.randrange(-3,4) for _ in range(2)) for x in X]
            cases.append((d,X,Y))
    counts={k:0 for k in ("cases","moments","candidate_witnesses","column_witnesses","chosen","normal_solution","dense_path","merge")}
    h=hashlib.sha256()
    for d,X,Y in cases:
        m=MomentLedger(d,len(Y[0])).extend(zip(X,Y))
        n=len(X);q=n//2
        merge=MomentLedger(d,len(Y[0])).extend(zip(X[:q],Y[:q])).merge(MomentLedger(d,len(Y[0])).extend(zip(X[q:],Y[q:])))
        check((merge.total,merge.cross,merge.yy)==(m.total,m.cross,m.yy),"merge")
        counts["merge"]+=1
        E=mat(tuple(tuple(int(m.mask(x)&s==s) for s in m.supports) for x in X));T=mat(Y)
        G,H=m.normal(range(len(m.supports)))
        check((mat(G),mat(H))==(mm(tr(E),E),mm(tr(E),T)),"direct moments")
        counts["moments"]+=1
        se=LazySelector(m);trace=[]
        while True:
            Z,R=direct(E,T,se.selected)
            resG=mm(tr(Z),Z);resH=mm(tr(Z),R)
            loss=sum(dot(row,row) for row in R)
            check(se.loss==loss,"sample objective")
            for i in se.active:
                a=resG[i][i];b=resH[i]
                check(F(se.diag[i],se.d)==a and tuple(F(v,se.d) for v in se.b[i])==b,"exact residual Gram and cross")
                check(se.gain(i)==(dot(b,b)/a if a else 0),"exact innovation")
                check(a!=0 or not any(b),"null witness")
                counts["candidate_witnesses"]+=1
                col=se.column(i)
                for j in se.active:
                    check(F(col[j],se.d)==resG[j][i],"lazy column")
                    counts["column_witnesses"]+=1
            if not se.selected: best=0
            else:
                gains={i:dot(resH[i],resH[i])/resG[i][i] for i in se.active if resG[i][i]}
                best=max(gains,key=lambda i:(gains[i],-i),default=None)
                if best is not None and gains[best]==0:best=None
                check(se.best()==best,"global one-step greedy choice")
            if best is None:
                # All remaining features orthogonal to target residual, including
                # zero diagonal. Current projection is the entire bank optimum.
                check(all(not any(resH[i]) for i in se.active),"full bank at STOP")
                break
            before=se.loss;gain=se.accept(best)
            check(se.loss==before-gain,"exact loss drop")
            trace.append((tuple(se.selected),se.loss))
            w=m.weights(se.selected)
            A=tuple(tuple(row[i] for i in se.selected) for row in E)
            R=sub(T,mm(A,w))
            check(sum(dot(row,row) for row in R)==se.loss,"coupled equilibrium")
            check(not any(v for row in mm(tr(A),R) for v in row),"normal equation")
            counts["chosen"]+=1;counts["normal_solution"]+=1
        check(tuple(trace)==dense_reference(m,len(m.supports)),"matched dense path")
        counts["dense_path"]+=1;counts["cases"]+=1
        h.update(repr(trace).encode())
    # Bad masks, invalid target, empty, dependent pivot. Don't accept
    # empirical validation as a proof of physical curvature.
    failures=0
    for fn in (lambda:MomentLedger(2,1).learn((0,2),(1,)),
               lambda:MomentLedger(2,1).learn((0,1),(1.0,)),
               lambda:LazySelector(MomentLedger(2,1)),
               lambda:MomentLedger(2,1).merge(MomentLedger(3,1))):
        try:fn()
        except ValueError:failures+=1
        else:raise RuntimeError("bad input accepted")
    m=MomentLedger(2,1).learn((1,1),(1,));s=LazySelector(m);s.accept(0)
    try:s.accept(1)
    except ValueError:failures+=1
    else:raise RuntimeError("dependent pivot accepted")
    check(s.best() is None,"constant projection")
    # XOR: zero singleton gains do not justify eliminating the pair.
    m=MomentLedger(2,1).extend((x,(x[0]^x[1],)) for x in cube)
    s=LazySelector(m);s.accept(0)
    check(s.gain(1)==s.gain(2)==0 and s.gain(3)>0,"hidden nonlinear innovation")
    frozen=LazySelector(m);before=LazySelector(m).path(4)
    m.learn((1,1),(20,))
    check(frozen.path(4)==before,"snapshot excludes later observations")
    return {"schema":"NGRE-0.3-EXACT","counts":counts,"invalid_input_controls":failures,"snapshot_control":True,
            "xor_control":True,"trace_sha256":h.hexdigest()}

if __name__=="__main__":
    cert=run();path=HERE/"NGRE_ADAPTIVE_CERTIFICATE.json"
    if "--check" in sys.argv:check(json.loads(path.read_text())==cert,"certificate mismatch")
    else:path.write_text(json.dumps(cert,indent=2,sort_keys=True)+"\n")
    print(json.dumps(cert,indent=2,sort_keys=True))
