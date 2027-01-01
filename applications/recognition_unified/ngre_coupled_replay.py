"""Deterministic exact coupled proof and moment tests, including -O."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
from .ngre_coupled import *
from .ngre_learning import MomentFit,CompiledScores,MarginGate,decision
from .fast import Session

HERE=Path(__file__).resolve().parent

def run():
    counts={k:0 for k in ("pool","primal","rate","target","moments","ure","controls")}
    def check(k,p):
        if not p:raise RuntimeError(k)
        counts[k]+=1
    # Full actual skew coupling, rank deficient as well as full, mixed signs.
    for entries in product((-1,0,1),repeat=4):
        E=mat((entries[:2],entries[2:]))
        G=mm(tr(E),E);p=NormalPlan.compile(G);S=skew(E)
        check("target",pivot_psd_integer(G)==pivot_psd_rational(G))
        # Exact rational path and determinant identity at a genuinely rational scale.
        Gq=tuple(tuple(x/F(3) for x in row) for row in G)
        pq=NormalPlan.compile(Gq)
        check("target",pq.pivots==p.pivots and pq.delta==p.delta/3)
        M=full_pool(E);I=eye(4);W=sub(add(M,M),I)
        check("pool",mm(tr(W),W)==I)
        check("pool",mm(sub(I,S),M)==I)
        A=p.update()
        check("pool",tuple(tuple(M[i][j] for j in range(2)) for i in range(2))==A)
        u=Session(2,eye(2),eye(2),{"pool":A},(),{"pool":F(1)})
        if u.status!="PASS":raise RuntimeError("URE control refused")
        for b in product((-1,0,1),repeat=2):
            h=mv(tr(E),b)
            for x0 in ((0,0),(1,-1),(2,1)):
                t=exact_fit(E,b,x0);star=t["equilibrium"]
                check("target",mv(G,star)==h)
                check("target",t["status"]==("PASS_EXACT" if t["loss"]==0 else "HOLD_EXACT"))
                check("target",dot(t["residual"],b)==-t["loss"])
                # Independent null preservation: delta in row(E) for rank one,
                # nullspace coordinate witness via any nonzero row.
                d=vsub(star,x0)
                if len(p.pivots)==1:
                    a=next(r for r in E if any(r))
                    check("target",dot(d,(-a[1],a[0]))==0)
                if not p.pivots:check("target",star==x0)
                z=tuple(map(F,x0));u_z=u.acquire(vsub(z,star))
                old=dot(vsub(z,star),vsub(z,star))
                for n in range(5):
                    check("primal",p.jump(h,x0,n)==z)
                    check("ure",u.read(u_z)==vsub(z,star))
                    # Direct block step with the declared complementary reset.
                    f=mv(M,z+tuple(-x for x in b))
                    nz=f[:2]
                    check("primal",nz==mv(A,vadd(z,h)))
                    new=dot(vsub(nz,star),vsub(nz,star))
                    check("rate",new<=p.squared_rate_bound()*old)
                    old=new;z=nz;u_z=u.advance(u_z,"pool")
    # Rectangular coupled source and hidden/unattainable targets.
    E=((1,1,0),(1,1,0),(0,1,1),(1,0,-1))
    r=exact_fit(E,(1,2,0,3))
    check("controls",r["status"]=="HOLD_EXACT" and r["loss"]>0)
    check("controls",not any(mv(tr(mat(E)),r["residual"])))
    E=((1,1,0),(0,1,1))
    r=exact_fit(E,(2,4),(1,0,0))
    check("target",r["status"]=="PASS_EXACT" and dot(vsub(r["equilibrium"],(1,0,0)),(1,-1,1))==0)
    # Source-built moment ledger: every binary two-record history, cut schemas.
    records=list(product(product((0,1),repeat=3),range(2)))
    for a,b in product(records,repeat=2):
        for cuts in (((0,),(1,),(2,)),((0,1),(1,2)),((0,1,2),)):
            m=MomentFit(3,2,cuts).extend([a,b])
            merged=MomentFit(3,2,cuts).learn(*a).merge(MomentFit(3,2,cuts).learn(*b))
            check("moments",m.total==merged.total and m.byclass==merged.byclass)
            X=mat(tuple(m.feature(x) for x,y in (a,b)))
            Y=mat(tuple(tuple(int(y==j) for j in range(2)) for x,y in (a,b)))
            G,H=m.statistics()
            check("moments",G==mm(tr(X),X) and H==mm(tr(X),Y))
            W,p,loss=m.equilibrium()
            dif=sub(mm(X,W),Y)
            check("moments",loss==sum(dot(r,r) for r in dif))
            check("moments",mm(tr(X),dif)==tuple((F(0),F(0)) for _ in m.supports))
    # Matched integer prediction and robust multi-class gate, all 3-bit probes.
    m=MomentFit(3,3,((0,1),(1,2)))
    for bits in product((0,1),repeat=3):
        m.learn(bits,sum(bits)%3)
    W,_,_=m.equilibrium();compiled=CompiledScores(m,W)
    for bits in product((0,1),repeat=3):
        scores=m.scores(bits,W)
        check("moments",scores==compiled.exact_scores(bits))
        for scale in (1,4,16,256):
            status,label=MarginGate(m,W,scale).read(bits)
            check("controls",status=="HOLD" or label==decision(scores))
    zero=tuple((F(0),)*3 for _ in m.supports)
    check("controls",MarginGate(m,zero,256).read((0,0,0))==("HOLD",None))
    # Same NRLE singleton class moments, different hidden pair Gram.
    a=MomentFit(2,2,((0,),(1,))).extend([((0,0),0),((1,1),0)])
    b=MomentFit(2,2,((0,),(1,))).extend([((0,1),0),((1,0),0)])
    check("controls",a.byclass==b.byclass and a.statistics()[0]!=b.statistics()[0])
    for action in (lambda:NormalPlan.compile(((1,2),(2,1))),
                   lambda:NormalPlan.compile(((0,1),(1,0))),
                   lambda:NormalPlan.compile(((1,0),(1,1))),
                   lambda:NormalPlan.compile(((1,1),(1,1))).limit((1,0)),
                   lambda:MomentFit(2,2,((0,),)).learn((0,2),0),
                   lambda:MomentFit(2,2,((0,),)).merge(MomentFit(2,2,((1,),)))):
        try:action()
        except ValueError:check("controls",True)
        else:raise RuntimeError("invalid input accepted")
    return {"schema":"NGRE-0.2","status":"PASS_SCOPED","checks":sum(counts.values()),"counts":counts}

if __name__=="__main__":
    import sys
    r=run(); path=HERE/"NGRE_COUPLED_CERTIFICATE.json"
    if "--check" in sys.argv and json.loads(path.read_text())!=r:raise RuntimeError("certificate mismatch")
    print(json.dumps(r,indent=2,sort_keys=True))
