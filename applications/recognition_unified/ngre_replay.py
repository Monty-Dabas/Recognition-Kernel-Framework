"""Deterministic exact evidence, no Python assert dependencies in verdicts."""
import hashlib
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from .ngre import Return, ugd_mark, gate_packet, gate_decision, eg, ugd, tvsp_source
from .fast import Session

HERE = Path(__file__).resolve().parent
I = ((1,0),(0,1))


def check(cond, message):
    if not cond:
        raise RuntimeError(message)


def norm(v):
    return sum(x*x for x in v)


def matvec(A, v):
    return tuple(sum(a*b for a,b in zip(row,v,strict=True)) for row in A)


def reference(s, v, n):
    v = tuple(map(F,v))
    for _ in range(n):
        v = matvec(s.matrix, v)
    return v


def main():
    counts = dict(geometry=0, ure=0, sequential=0, norm=0, earliest=0,
                  ugd=0, gate=0, controls=0, source_pins=0)
    def verify(key, condition):
        check(condition, key)
        counts[key] += 1

    pins = json.loads((HERE/"ngre_sources"/"PINS.json").read_text())
    for name, pin in pins.items():
        data = (HERE/"ngre_sources"/name).read_bytes()
        sha = hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        verify("source_pins", sha == pin["git_blob"])
    for t in (F(0),F(1,10),F(-1,2),F(1),F(4,3),F(-4,3),F(3)):
        s=Return(t)
        W,M=s.rotation,s.matrix
        # Explicit TV-role interchange X and original parity K for the
        # unit slope; other slopes are marked IDS graph comparisons.
        for v in ((1,0),(0,1),(2,-3),(-4,2),(0,0)):
            w=matvec(W,v)
            d=tuple(x-y for x,y in zip(v,w))
            verify("geometry",norm(w)==norm(v))
            verify("geometry",norm(d)==s.curvature*norm(v))
            verify("geometry",matvec(M,v)==tuple((a+b)/2 for a,b in zip(map(F,v),w)))
            verify("geometry",norm(matvec(M,v))==s.ratio*norm(v))
        u=Session(2,I,I,{"pool":M},(),{"pool":s.ratio})
        verify("ure",u.status=="PASS" and u.rank==2)
        for v in product(range(-2,3),repeat=2):
            z=u.acquire(v)
            r=tuple(map(F,v))
            for n in range(33):
                q=s.jump(v,n)
                verify("ure",u.read(z)==q)
                verify("sequential",r==q)
                verify("norm",norm(q)==s.residual_sq(v,n))
                if n < 32:
                    z=u.advance(z,"pool")
                    r=matvec(M,r)
        for v in ((0,0),(1,2),(-2,1),(1,0)):
            for err in (F(0),F(1,32),F(1,3),F(2)):
                for cap in (0,1,6,32):
                    r=tuple(map(F,v))
                    expected=None
                    for n in range(cap+1):
                        if norm(r)<=err*err:
                            expected=n
                            break
                        r=matvec(M,r)
                    verify("earliest",s.first_certified(v,err,cap)==expected)
    for mu in (F(-5),F(-1,2),F(0),F(1),F(5)):
        s,Fsv,coeff=tvsp_source(mu)
        reverse,Fvs,revcoeff=tvsp_source(mu,True)
        expected=tuple(tuple(F(x,324)*mu*mu for x in row) for row in ((5,25),(-10,-5)))
        verify("geometry",Fsv==expected)
        verify("geometry",coeff==(0,F(-5,108)*mu*mu))
        verify("geometry",s.slope==coeff[1] and reverse.slope==-s.slope)
        verify("geometry",Fvs==tuple(tuple(-x for x in row) for row in Fsv))
        verify("geometry",s.curvature==reverse.curvature)
        u=Session(2,I,I,{"pool":s.matrix},(),{"pool":s.ratio})
        verify("ure",u.status=="PASS")
        for n in (0,1,4,20):
            v=(2,-3);z=u.acquire(v)
            for _ in range(n):
                z=u.advance(z,"pool")
            verify("ure",u.read(z)==s.jump(v,n))
            verify("norm",norm(s.jump(v,n))==s.residual_sq(v,n))
    state=ugd.digit(0,0,0,K=4)
    mark=ugd.digit(0,0,1,K=4)
    for n in range(1001):
        verify("ugd",state==ugd_mark(n))
        verify("ugd",state.total_seam()==n)
        state=ugd.add_digits(state,mark)

    s=Return(F(4,3))
    model=gate_packet()
    for a,b in product([F(0),F(1,4),F(3,4),F(1)],repeat=2):
        for v in ((1,2),(-2,1),(1,0),(0,0)):
            result=gate_decision(model,a,b,s,v,64)
            verify("gate",result["status"]=="PASS_MODEL" and result["bit"]==int(a>=F(3,4) and b>=F(3,4)))
            n=result["steps"]
            verify("gate",result["residue"]==reference(s,v,n) and result["ugd_total"]==n)
            verify("gate",norm(result["residue"])<=F(1,32)**2)

    verify("controls",Return(0).first_certified((1,0),F(1,32),100) is None)
    verify("controls",s.first_certified((1,0),0,100) is None)
    verify("controls",s.first_certified((1,0),F(1,32),0) is None)
    verify("controls",s.jump((1,0),100)!=(0,0))
    verify("controls",Return(F(4,3)).rotation!=Return(F(-4,3)).rotation)
    verify("controls",Return(F(4,3)).curvature==Return(F(-4,3)).curvature)
    verify("controls",s.jump((1,0),1)!=s.jump((0,0),1))
    verify("controls",gate_decision(model,F(1,2),1,s,(1,0),64)["status"]=="HOLD")
    verify("controls",gate_decision(model,1,1,s,(1,0),0)["status"]=="HOLD")
    bad=gate_packet(); bad["after"]["winding"]+=1
    verify("controls",gate_decision(bad,1,1,s,(1,0),64)["status"]=="HOLD")
    bad=gate_packet(); bad["L"][0][0]=3
    verify("controls",gate_decision(bad,1,1,s,(1,0),64)["status"]=="HOLD")
    bad=gate_packet(); bad["decoder"]=[1,1,0,0]
    verify("controls",gate_decision(bad,1,1,s,(1,0),64)["status"]=="HOLD")
    bad=gate_packet(); bad["defects"]=[[1,0,0,0]]
    verify("controls",gate_decision(bad,1,1,s,(1,0),64)["status"]=="HOLD")
    bad=gate_packet(); bad["threshold"]="3/2"
    verify("controls",gate_decision(bad,1,1,s,(1,0),64)["status"]=="HOLD")
    # UGD A0 strict nonassociativity must remain visible.
    x,y,z=(ugd.digit(0,0,t,K=4) for t in (-1,1,1))
    lhs=ugd.add_digits(ugd.add_digits(x,y),z);rhs=ugd.add_digits(x,ugd.add_digits(y,z))
    verify("controls",lhs!=rhs and lhs.total_seam()==rhs.total_seam()==1)
    verify("controls",ugd.add_digits_broken_carry(y,z).total_seam()!=2)
    # TET and RC-1: a coherent rotation is norm preserving, not a decay.
    v=(F(2),F(-1)); r=v
    for _ in range(100):
        r=matvec(s.rotation,r)
    verify("controls",norm(r)==norm(v)>0)
    # Rank-two swap is a reflection, not the pooled operator.
    verify("controls",matvec(((0,1),(1,0)),(1,2))==(2,1) and s.jump((1,2),1)!=(2,1))
    return dict(version="NGRE-v0.1",status="PASS_SCOPED",counts=counts,
                checks=sum(counts.values()),source="RC-1 + IDS-1 + EG-v5 + UGD-A0",
                claim_boundary="declared rational rank-two pooled return; not physical decay or universal speed")


if __name__=="__main__":
    import sys
    result=main()
    path=HERE/"NGRE_CERTIFICATE.json"
    out=json.dumps(result,indent=2,sort_keys=True)+"\n"
    if "--check" in sys.argv:
        check(path.read_text()==out,"certificate mismatch")
    else:
        print(out,end="")
