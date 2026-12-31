"""Source-linked NSB1/NSB2 finite exact replay, no third-party packages."""
import hashlib
import json
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from .nonlinear import (Hold, compile_exact, marker_bank, sensor_repair,
                        substitute, quartic_energy, quartic_parameter, response_curvature_2d)

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def e(n, i, power=1):
    return tuple(power if j == i else 0 for j in range(n))


def variable(n, i, power=1):
    return {e(n,i,power): Q(1)}


def direct(p, x):
    # Independent evaluator, not the compiler's substitute/evaluate routine.
    out = Q(0)
    for exponent,c in p.items():
        term = Q(c)
        for j in range(len(x)):
            for _ in range(exponent[j]):
                term *= x[j]
        out += term
    return out


def raises(error, fn):
    try:
        fn()
    except error:
        return True
    return False


def replay():
    counts = dict(jet_diagonal=0, marked_loop=0, nonlinear_outputs=0,
                  repair=0, quartic=0, negative=0, mixed_rank=0, curvature=0)
    n = 2
    # NSB1 T1/T2: actual ordered loop has identity diagonal on *all*
    # tested degree quotients; its marked nonlinear response is nonzero.
    for power, scale, t in product(range(2,6), (Q(1,2),Q(1),Q(2)), range(-2,3)):
        c = t*(scale**power-1)
        loop = (variable(n,0), {e(n,1):Q(1),e(n,0,power):c})
        order = 5
        markers = marker_bank(loop,n,order)
        require(dict(markers["nonlinear"][1]).get(e(n,0,power),0)==c,"loop marker")
        require(markers["count"]==36,"marker count")
        xx,yy=Q(3,2),Q(-1,3)
        # Independently apply +F,+G,-F,-G to actual points.
        xx*=scale
        yy+=t*xx**power
        xx/=scale
        yy-=t*xx**power
        require((xx,yy)==tuple(direct(p,(Q(3,2),Q(-1,3))) for p in loop),"actual loop")
        counts["marked_loop"] += 2
        for i in range(order+1):
            for j in range(order+1-i):
                monomial = (i,j)
                result = substitute({monomial:Q(1)},loop,n,order,truncate=True)
                same_degree = {a:b for a,b in result.items() if sum(a)==i+j}
                require(same_degree=={monomial:Q(1)},"degree block identity")
                require(all(sum(a)>=i+j for a in result),"filtration")
                counts["jet_diagonal"] += 1
    # Stable all-word nonlinear polynomial observation closure, including
    # coupled sums that have rank below their coordinate support.
    for n in (2,8,32,64):
        x,y = variable(n,0),variable(n,1)
        x2 = variable(n,0,2)
        actions = {}
        for label,a,b in (("plus",1,1),("scale",-2,3),("half",Q(1,2),-1)):
            f = [variable(n,i) for i in range(n)]
            f[0] = {e(n,0):Q(a)}
            f[1] = {e(n,1):Q(1),e(n,0,2):Q(b)}
            actions[label] = tuple(f)
        plan = compile_exact(n,[y],actions,2)
        require(plan.rank==2,"minimum linear lift rank")
        r = sensor_repair(plan,[y],[(x,1),(x2,3),({e(n,0,2):2},2)])
        require(r=={"unrestricted_extra":1,"chosen":(2,),"cost":Q(2)},"repair")
        require(sensor_repair(plan,[y],[(x,1)])["chosen"] is None,"linear feature blind")
        counts["repair"] += 2
        for a,b in product(range(-2,3),repeat=2):
            initial = tuple([Q(a,2),Q(b,3)]+[Q(i%3) for i in range(n-2)])
            for word in product(actions,repeat=3):
                physical = initial
                retained = plan.encode(physical)
                for label in word:
                    physical = tuple(direct(p,physical) for p in actions[label])
                    retained = plan.advance(retained,label)
                    require(plan.read(retained)==(physical[1],),"actual nonlinear output")
                    counts["nonlinear_outputs"] += 1
    # Coupled cubic closure: z -> z+xy, y -> y+x², x unchanged.
    # Independent rank witness: z, xy, x³ occur in E, E∘F, E∘F².
    n=3
    xy=(1,1,0)
    f=(variable(n,0),{e(n,1):1,e(n,0,2):1},{e(n,2):1,xy:1})
    g=( {e(n,0):-2},variable(n,1),variable(n,2))
    plan=compile_exact(n,[variable(n,2)],{"f":f,"g":g},3)
    require(plan.rank==3,"coupled cubic rank")
    counts["mixed_rank"]+=1
    for x in product(range(-2,3),repeat=3):
        for word in product(("f","g"),repeat=3):
            state=tuple(map(Q,x))
            z=plan.encode(state)
            for label in word:
                state=tuple(direct(p,state) for p in (f if label=="f" else g))
                z=plan.advance(z,label)
                require(plan.read(z)==(state[2],),"coupled cubic trajectory")
                counts["nonlinear_outputs"]+=1
    # A target x+y is one coordinate even though support has two monomials.
    n=2
    target={e(n,0):1,e(n,1):1}
    plan=compile_exact(n,[target],{"swap":(variable(n,1),variable(n,0))},1)
    require(plan.rank==1,"span not support")
    require(plan.read(plan.advance(plan.encode((2,3)),"swap"))==(5,),"swap sum")
    counts["mixed_rank"] += 1
    # Multiple independent recovery checks for NSB1 T3 including crossing.
    for x,p,k in product(range(-3,4),range(-3,4),range(4)):
        x,p,k=map(Q,(x,p,k))
        z=x*x; z1=2*x*p; z2=2*p*p-2*k*x**4
        require(quartic_energy(z,z2,k)==p*p/2+k*x**4/4,"quartic energy")
        counts["quartic"]+=1
        if z:
            require(quartic_parameter(z,z1,z2)==k,"quartic k")
            counts["quartic"]+=1
        elif p:
            require(quartic_parameter(z,z1,z2,crossing_sixth=-72*k*p**4)==k,"crossing k")
            counts["quartic"]+=1
    # NSB1/NSB2 actual same-spectrum flat/curved response pair.
    # Source T4: c=1, (x,y)=(2,0), h=(1,1/2), lab gradients as stated.
    for probe in ((1,2),(2,-1),(3,5),(1,0),(0,1)):
        vx,vy=map(Q,probe)
        for curved in (False,True):
            a,c=(Q(1),Q(1,2)) if curved else (Q(1,2),Q(1))
            result=response_curvature_2d((1,Q(1,2)),((0,0),(Q(1,4),0)),
                                         probe,(a*vx,c*vy))
            require(result["H"]==(a,0,c),"Hessian reconstruction")
            require(result["curvature"]==(Q(1,16) if curved else 0),"curvature")
            counts["curvature"]+=2
    # Formal truncation cannot leak into the all-trajectory contract.
    n=1
    sq=variable(n,0,2)
    cases=[
        (Hold,lambda:compile_exact(n,[variable(n,0)],{"square":(sq,)},4)),
        (ValueError,lambda:marker_bank(({(0,):1,(1,):1},),1,2)),
        (ValueError,lambda:substitute({(1,):1},({(0,):1},),1,2,truncate=True)),
        (ValueError,lambda:compile_exact(1,[{(1,):1.0}],{"i":(variable(1,0),)})),
        (ValueError,lambda:quartic_parameter(0,0,0)),
        (ValueError,lambda:quartic_energy(-1,0,1)),
        (ValueError,lambda:response_curvature_2d((1,1),((0,0),(0,0)),(1,0),(1,0))),
        (ValueError,lambda:response_curvature_2d((1,2),((0,0),(0,0)),(1,0),(9,0))),
        (ValueError,lambda:plan.advance((1,),"unknown")),
        (ValueError,lambda:plan.read((1,2))),
    ]
    for error,fn in cases:
        require(raises(error,fn),"negative control")
        counts["negative"]+=1
    # Constant offsets allowed in actual polynomial dynamics, unlike fixed-point jets.
    plan=compile_exact(1,[{(1,):1}],{"shift":({(0,):1,(1,):1},)},1)
    require(plan.rank==2 and plan.read(plan.advance(plan.encode((3,)),"shift"))==(4,),"constant shift")
    counts["mixed_rank"]+=1
    return {"schema":"URE_NONLINEAR_0.1","counts":counts,"total":sum(counts.values()),
            "scope":"finite exact polynomial identities and conditional calibrated mechanics",
            "source_sha256":{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest()
                             for name in ("nonlinear.py","nonlinear_replay.py")}}


def main():
    import argparse
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write",action="store_true")
    mode.add_argument("--verify",action="store_true")
    args=parser.parse_args()
    result=replay()
    raw=json.dumps(result,sort_keys=True,indent=2)+"\n"
    path=HERE/"NONLINEAR_CERTIFICATE.json"
    if args.write:
        path.write_text(raw,encoding="utf-8")
    else:
        require(path.read_text(encoding="utf-8")==raw,"frozen certificate mismatch")
    print(raw,end="")


if __name__=="__main__":
    main()
