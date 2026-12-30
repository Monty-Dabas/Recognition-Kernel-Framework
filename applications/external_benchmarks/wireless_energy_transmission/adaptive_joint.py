"""Exact joint passive-coordinate comparison for the frozen WPT-02 model."""
from fractions import Fraction as F
from itertools import product, combinations
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import argparse
import sys

from wireless_power import (ROOT, EPS, AUX, DELIVERY, COMMANDS, require, ratio,
                            lattice, powers, first_max, cut_repair)
from adaptive import stop_real


def clamp(x, lo, hi):
    return min(max(x,lo),hi)


def norm2(v):
    return sum(x*x for x in v)


def dot(c,v):
    return sum(x*y for x,y in zip(c,v,strict=True))


def closest(box):
    return tuple(clamp(F(0),lo,hi) for lo,hi in box)


@lru_cache(maxsize=65536)
def robust(box, r2, c):
    """True iff c.v >= 0 on rectangle intersect passive disk, exactly.

    False returns an existence result, not a fabricated source reading.
    """
    require(all(lo<=hi for lo,hi in box) and norm2(closest(box))<=r2,
            "inconsistent observation contract")
    v=closest(box)
    corner=tuple(lo if x>=0 else hi for x,(lo,hi) in zip(c,box,strict=True))
    if dot(c,corner)>=0:
        return True
    if dot(c,v)<0:
        return False
    # Closest point in the box subject to c.v<=0 is on c.v=0.
    # Parameterize the line by t*(-c_y,c_x); all endpoints rational.
    direction=(-c[1],c[0])
    lows, highs=[],[]
    for a,(lo,hi) in zip(direction,box,strict=True):
        if not a:
            require(lo<=0<=hi,"no line intersection despite sign change")
        else:
            low,high=sorted((F(lo)/a,F(hi)/a))
            lows.append(low); highs.append(high)
    lo,hi=max(lows),min(highs)
    require(lo<=hi,"empty line intersection despite sign change")
    t=clamp(F(0),lo,hi)
    # Equality permits only the unique closest point, at zero difference.
    return t*t*norm2(direction)>=r2


@lru_cache(maxsize=65536)
def conventional_convex(box,r2,c):
    """Independent conventional polygon/disk feasibility baseline."""
    corners=list(product(*[(lo,hi) for lo,hi in box]))
    if min(dot(c,p) for p in corners)>=0:
        return True
    vertices=[p for p in corners if dot(c,p)<=0]
    for a,b in combinations(corners,2):
        da,db=dot(c,a),dot(c,b)
        if da*db<0:
            t=F(da)/(da-db)
            vertices.append(tuple(x+t*(y-x) for x,y in zip(a,b,strict=True)))
    candidates=list(vertices)
    if all(lo<=0<=hi for lo,hi in box):
        candidates.append((F(0),F(0)))
    for a,b in combinations(vertices,2):
        v=tuple(y-x for x,y in zip(a,b,strict=True))
        if norm2(v):
            t=clamp(-dot(a,v)/norm2(v),F(0),F(1))
            candidates.append(tuple(x+t*y for x,y in zip(a,v,strict=True)))
    minimum=min(candidates,key=norm2)
    # Strictly negative points approach the closed polygon minimum; if
    # exactly tangent, strict convexity gives only that unique minimum.
    return not (norm2(minimum)<r2 or (norm2(minimum)==r2 and dot(c,minimum)<0))


def contrast(j,k):
    return tuple(a-b for a,b in zip(COMMANDS[j],COMMANDS[k],strict=True))


def select(r2, a_hat=None, b_hat=None, eps=F(0), compare=robust):
    require(r2>=0 and eps>=0,"invalid passive bound or error")
    bounds=((-F(1),F(1)) if a_hat is None else (a_hat-eps,a_hat+eps),
            (-F(1),F(1)) if b_hat is None else (b_hat-eps,b_hat+eps))
    require(norm2(closest(bounds))<=r2,"inconsistent passive observations")
    # Query-specific full optimum, before asking for more coordinates.
    for j in range(4):
        if all(compare(bounds,r2,contrast(j,k)) for k in range(4)):
            return j,True
    if a_hat is None or b_hat is None:
        return None,False
    # Choose the best estimated command that is provably no worse than fixed.
    scores=[dot(c,(a_hat,b_hat)) for c in COMMANDS]
    eligible=[j for j in range(4) if compare(bounds,r2,contrast(j,0))]
    return max(eligible,key=lambda j:(scores[j],-j)),False


def interval_policy(r2,a_hat,b_hat,eps):
    """Matched conventional rectangular interval controller (no disk after two)."""
    scores=[dot(c,(a_hat,b_hat)) for c in COMMANDS]
    eligible=[]
    for j in range(4):
        c=contrast(j,0)
        if dot(c,(a_hat,b_hat))>=eps*sum(map(abs,c)):
            eligible.append(j)
    return max(eligible,key=lambda j:(scores[j],-j))


def run(channels, eps):
    ns=(-eps,F(0),eps) if eps else (F(0),)
    n=0; stats={k:[F(0),0,0,0,F(0)] for k in ("joint","legacy","rectangular")}
    stops=[0,0,0]; better=0; ties=0
    # Only the two pilot coordinates are ever acquired; other two error
    # coordinates are irrelevant. Exact multiplicity restores frozen 4-vector count.
    mult=len(ns)**2
    for h in channels:
        x,y,a,b=h; d=(x+y)/2; r2=min(x*y,(1-x)*(1-y)); p=powers(h)
        for e0,e3 in product(ns,repeat=2):
            ah,bh=a+e0,b+e3
            j,optimal=select(r2,eps=eps); k=0
            require((j,optimal)==select(r2,eps=eps,compare=conventional_convex),"convex zero-pilot mismatch")
            if j is None:
                j,optimal=select(r2,ah,eps=eps); k=1
                require((j,optimal)==select(r2,ah,eps=eps,compare=conventional_convex),"convex one-pilot mismatch")
            if j is None:
                j,optimal=select(r2,ah,bh,eps); k=2
                require((j,optimal)==select(r2,ah,bh,eps,compare=conventional_convex),"convex two-pilot mismatch")
            stop=stop_real(x,y,d+ah-d,eps)
            old=stop if stop is not None else cut_repair(d,d+ah,d+bh,eps)
            ko=1 if stop is not None else 2
            rect=stop if stop is not None else interval_policy(r2,ah,bh,eps)
            kr=ko
            require(p[j]>=p[old] and p[j]>=p[0],"legacy or fixed regression")
            require(not optimal or p[j]==max(p),"false optimum")
            require(k<=ko,"extra pilot regression")
            require(p[rect]>=p[0],"rectangular false admission")
            n+=mult; stops[k]+=mult
            better+=mult*(p[j]>p[old]); ties+=mult*(p[j]==p[rect] and k==kr)
            for label,(action,pilots) in {"joint":(j,k),"legacy":(old,ko),"rectangular":(rect,kr)}.items():
                score=p[action]; s=stats[label]; s[0]+=mult*score; s[1]+=mult*pilots
                s[2]+=mult*(score==max(p)); s[3]+=mult*(score<p[0]); s[4]=max(s[4],max(p)-score)
    return {"cases":n,"matched_conventional_convex_cases":n,"pilot_counts":stops,"joint_strictly_better_than_legacy":better,
            "joint_exact_ties_rectangular":ties, "methods":{label:{
                "mean_received_fraction":ratio(s[0]/n),"mean_pilots":ratio(F(s[1],n)),
                "oracle_ties":s[2],"worse_than_fixed":s[3],"maximum_regret":ratio(s[4]),
                "budgeted_useful_fraction":ratio(DELIVERY*s[0]/(DELIVERY*n+s[1]*(1+AUX)))}
                for label,s in stats.items()}}


def packet():
    require(sys.version_info[:2]==(3,12),"Python 3.12 required")
    # Independent new edge/fine-margin fixture, not field/holdout data.
    fine=[]
    from wireless_power import valid
    for x,y in product((F(0),F(1,8),F(1,2),F(7,8),F(1)),repeat=2):
        for a,b in product((F(i,64) for i in range(-2,3)),repeat=2):
            h=(x,y,a,b)
            if valid(h):
                fine.append(h)
    require(select(F(0))==(0,True),"zero-defect control")
    require(robust(((F(1,4),F(1,4)),(-F(1),F(1))),F(1,16),(1,-1)),
            "passive tangent must remove blind direction")
    require(not robust(((-F(1),F(1)),(-F(1),F(1))),F(1,16),(1,-1)),
            "unobserved difference must remain blind")
    try:
        select(F(1,64),F(1),eps=EPS)
    except ValueError:
        pass
    else:
        raise ValueError("inconsistent source accepted")
    return {"schema":"WPT-joint-2026-12-30/1","evidence":"exact synthetic passive model",
            "frozen_certificate_sha256":hashlib.sha256((ROOT/"certificate.json").read_bytes()).hexdigest(),
            "frozen_adaptive_sha256":hashlib.sha256((ROOT/"adaptive_certificate.json").read_bytes()).hexdigest(),
            "frozen_noiseless":run(list(lattice()),F(0)),
            "frozen_bounded_noise":run(list(lattice()),EPS),
            "fine_margin_channels":len(fine),"fine_margin_bounded_noise":run(fine,EPS)}


if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    s=json.dumps(packet(),sort_keys=True,indent=2)+"\n"
    if args.check:
        require((ROOT/"adaptive_joint_certificate.json").read_text()==s,"joint replay mismatch")
        print("PASS: joint passive certificate")
    else:
        print(s,end="")
