"""Exact finite harmonic and collision-scale negative controls."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
from .information import report

QUARTER=((1,0),(0,1),(-1,0),(0,-1))
CHECKS=0


def check(ok,msg):
    global CHECKS
    CHECKS+=1
    if not ok:
        raise RuntimeError(msg)


def independent(samples,r,order):
    # Independent iterative powers, no grouping and no engine phase-power.
    vals=[(F(1),F(0)) for _ in samples]
    acc=F(0)
    for m in range(1,order+1):
        nextv=[]
        for (a,b),(_,u,_) in zip(vals,samples):
            c,d=map(F,u)
            nextv.append((a*c-b*d,a*d+b*c))
        vals=nextv
        x=sum((F(w)*a for (_,_,w),(a,b) in zip(samples,vals)),F(0))
        y=sum((F(w)*b for (_,_,w),(a,b) in zip(samples,vals)),F(0))
        acc+=r**(2*m)*(x*x+y*y)
    return acc


def run():
    global CHECKS
    CHECKS=0
    for weights in product(range(3),repeat=4):
        if not any(weights):
            continue
        samples=[(str(i),u,w) for i,(u,w) in enumerate(zip(QUARTER,weights))]
        for r,order in product((F(1,4),F(1,2),F(3,4)),(0,1,4,12)):
            d=report(samples,r,order=order)
            check(d["truncated"]==independent(samples,r,order),"direct harmonic oracle")
            check(d["truncated"]<=d["all_harmonic_weighted_energy"]<=d["truncated"]+d["tail_upper"],"series enclosure")
            l,u=d["shannon_deficit_interval"]
            check(0<=l<=u,"entropy bound ordering")
            c=d["label_collision"]
            lo,hi=d["collision_scaled_interval"]
            check((lo,hi)==(l/c,u/c),"collision scale")
            check(d["wrapped_collision"]==d["label_collision"],"distinct phase collision")
            check(d["status"]==("PASS" if hi<=1 else "FAIL" if lo>1 else "HOLD"),"threshold classification")
    arbitrary=[("a",(F(3,5),F(4,5)),F(7,3)),("b",(F(-3,5),F(4,5)),F(2,7)),("c",(1,0),F(11,5))]
    for r in (F(1,7),F(5,7)):
        d=report(arbitrary,r,order=12)
        check(d["truncated"]==independent(arbitrary,r,12),"non-quarter phases")
    # Exact closed form for one phase: all harmonics have mass squared.
    single=report([("x",(1,0),F(3))],F(1,2),order=8)
    check(single["all_harmonic_weighted_energy"]==3,"single phase geometric identity")
    # Uniform four-point measure cancels harmonic 1 but not harmonic 4.
    uniform=report([(str(i),u,1) for i,u in enumerate(QUARTER)],F(1,2))
    check(uniform["first_collision_ratio"]==0 and uniform["all_harmonic_weighted_energy"]>0,"first-mode blindness")
    # Same observed circular distribution and normalized first moment;
    # distinct label conventions change the intrinsic collision scale.
    two=[("a",(1,0),501),("b",(-1,0),499)]
    split=[(f"p{i}",(1,0),F(501,1000)) for i in range(1000)]+[(f"n{i}",(-1,0),F(499,1000)) for i in range(1000)]
    a=report(two,F(1,2),threshold=1)
    b=report(split,F(1,2),threshold=1)
    check(a["first_normalized_sq"]==b["first_normalized_sq"],"identical relative moment")
    check(a["shannon_deficit_interval"]==b["shannon_deficit_interval"],"identical normalized phase measure")
    check(a["wrapped_collision"]==b["wrapped_collision"] and a["label_collision"]==1000*b["label_collision"],"label collision distinction")
    check(b["first_collision_ratio"]==1000*a["first_collision_ratio"],"absolute ratio changes")
    check(a["first_collision_ratio"]<F(1,1000)<b["first_collision_ratio"],"same relative, different first-ratio tolerance")
    check(b["status"]=="FAIL" and a["status"]!="FAIL","absolute information control")
    for bad in (lambda:report([],F(1,2)),lambda:report([("a",(1,0),-1)],F(1,2)),
                lambda:report([("a",(1,0),1),("a",(0,1),1)],F(1,2)),
                lambda:report([("a",(1,1),1)],F(1,2)),lambda:report(two,1),
                lambda:report(two,F(1,2),threshold=-1)):
        try:
            bad()
        except ValueError:
            check(True,"malformed rejected")
        else:
            check(False,"invalid accepted")
    return {"status":"PASS","checks":CHECKS,"quarter_weight_patterns":80,
            "split_control":{"labels":[a["labels"],b["labels"]],"phase_classes":2,
                             "same_normalized_first_sq":str(a["first_normalized_sq"]),
                             "first_ratios":[str(a["first_collision_ratio"]),str(b["first_collision_ratio"])],
                             "scale_factor":1000,"entropy_verdicts":[a["status"],b["status"]]},
            "limits":"Exact rational finite phase measure and fixed label convention; no thermodynamic entropy, infinite prime inference or field performance claim."}


if __name__=="__main__":
    import sys
    out=json.dumps(run(),sort_keys=True,indent=2)+"\n"
    if "--verify" in sys.argv:
        check(out==Path(__file__).with_name("INFORMATION_CERTIFICATE.json").read_text(),"receipt mismatch")
    print(out,end="")
