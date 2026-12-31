"""Frozen exact adaptive nonlinear replay; no assert, no external dependencies."""
import argparse
import hashlib
import json
from fractions import Fraction as Q
from itertools import product, combinations
from pathlib import Path
from .adaptive_nonlinear import (compile_adaptive, compile_memory, word_return, return_energy,
                                 adaptive_defect, coefficient_bracket_defect)
from .nonlinear import Hold, compile_exact

HERE=Path(__file__).resolve().parent


def check(ok,msg):
    if not ok:
        raise AssertionError(msg)


def raises(error,fn):
    try:
        fn()
    except error:
        return True
    return False


def e(n,i,p=1):
    return tuple(p if j==i else 0 for j in range(n))


def var(n,i,p=1):
    return {e(n,i,p):Q(1)}


def plus(*ps):
    r={}
    for p in ps:
        for i,c in p.items():
            r[i]=r.get(i,Q(0))+c
    return {i:c for i,c in r.items() if c}


def scale(p,c):
    return {i:c*v for i,v in p.items() if c*v}


def evaluate(p,x):
    total=Q(0)
    for exp,c in p.items():
        t=Q(c)
        for i,v in enumerate(exp):
            for _ in range(v):
                t*=x[i]
        total+=t
    return total


def apply(action,x):
    return tuple(evaluate(p,x) for p in action)


def matvec(rows,z):
    return tuple(sum((v*z[i] for i,v in row),Q(0)) for row in rows)


def mm(a,b):
    return tuple(tuple(sum((x*b[k][j] for k,x in enumerate(row)),Q(0))
                       for j in range(len(b[0]))) for row in a)


def rank(ps):
    # Independent dense row-reduction, not Span or engine Gram-Schmidt.
    keys=sorted({k for p in ps for k in p})
    a=[[Q(p.get(k,0)) for k in keys] for p in ps]; r=0
    for j in range(len(keys)):
        k=next((i for i in range(r,len(a)) if a[i][j]),None)
        if k is None:
            continue
        a[r],a[k]=a[k],a[r]
        v=a[r][j]; a[r]=[x/v for x in a[r]]
        for i in range(r+1,len(a)):
            f=a[i][j]
            a[i]=[x-f*y for x,y in zip(a[i],a[r],strict=True)]
        r+=1
    return r


def system(m,switched=True):
    """Conjugate signed coordinate permutation by p_i=y_i+x_i².
    Actual polynomial maps, exact lifted positive pairing, 2m physical vars.
    """
    n=2*m
    features=[plus(var(n,m+i),var(n,i,2)) for i in range(m)]
    actions={}
    for label,delta,sgn in [("forward",1,1),("back",-1,-1)] if switched else [("forward",1,1)]:
        a=[var(n,i) for i in range(m)]
        for i in range(m):
            a.append(plus(scale(features[(i+delta)%m],sgn),scale(var(n,i,2),-1)))
        actions[label]=tuple(a)
    return features,actions


def replay():
    c={k:0 for k in ["layers","ranks","trajectory","repair","memory","returns",
                     "energy","negative","late_return"]}
    for m in (2,3,4,5,8):
        features,actions=system(m)
        n=2*m
        plan=compile_adaptive(n,[features[0]],actions,2)
        old=compile_exact(n,[features[0]],actions,2)
        check(plan.rank==old.rank==m,"all-future rank")
        c["ranks"]+=1
        # Independent word index walk yields every distinct feature by depth.
        seen={0}
        for depth,width in enumerate(plan.layers):
            check(width==len(seen),"least AEG layer")
            check(adaptive_defect(plan,depth)["rank"]==plan.defect_ranks[depth],"joint Gram rank")
            c["layers"]+=1
            check(rank([dict(p) for p in plan.basis[:width]])==width,"independent basis")
            c["layers"]+=2
            if depth+1<len(plan.layers):
                seen=seen|{(i+d)%m for i in seen for d in (-1,1)}
        # Check Gram orthogonality and exact residual increment sizes.
        for i,p in enumerate(plan.basis):
            for j,b in enumerate(plan.basis):
                v=sum((x*dict(b).get(k,0) for k,x in p),Q(0))
                check(v==(plan.norms[i] if i==j else 0),"orthogonal cut")
                c["layers"]+=1
        for seed in range(-2,3):
            source=tuple(Q(i+seed,3) for i in range(n))
            for word in product(actions,repeat=4):
                x=source
                b=plan.encode(x,len(plan.layers)-1)
                zold=old.encode(x)
                memory=compile_memory(plan)
                zm=memory.encode(b.values)
                for label in word:
                    x=apply(actions[label],x)
                    b=plan.advance(b,label);zold=old.advance(zold,label)
                    zm=memory.advance(zm,label)
                    check(plan.read(b)==old.read(zold)==(evaluate(features[0],x),),
                          "exact nonlinear trajectory")
                    check(zm[:memory.cut_width]==b.values[:memory.cut_width],"arbitrary memory")
                    c["trajectory"]+=1;c["memory"]+=1
        # Coherent mark is a linear lifted state, not claimed a physical state.
        coherent=compile_memory(plan,coherent_only=True)
        check(coherent.memory_rank==m-1,"coherent minimum")
        c["ranks"]+=1
        for word in product(actions,repeat=5):
            full=(Q(2),)+(Q(0),)*(m-1)
            z=coherent.seed((2,))
            for label in word:
                full=matvec(dict(plan.updates)[label],full)
                z=coherent.advance(z,label)
                check(z[:1]==full[:1],"coherent quotient")
                c["memory"]+=1
        for length in range(1,6):
            for word in product(actions,repeat=length):
                r,f=word_return(plan,0,word)
                total=Q(0)
                for k in range(1,length+1):
                    fp=word_return(plan,0,word[:k])[1][0][0]
                    rs=word_return(plan,0,word[k:])[0][0][0] if k<length else Q(1)
                    total+=rs*fp
                full=(Q(1),)+(Q(0),)*(m-1)
                for label in word:
                    full=matvec(dict(plan.updates)[label],full)
                check(r[0][0]==total==full[0],"ordered renewal")
                c["returns"]+=1
        for label in actions:
            energy=return_energy(plan,0,label,m+2)
            check(len(energy)==m+2,"energy prefix")
            for s,h in energy:
                check(s[0][0]+h[0][0]==1/plan.norms[0],"energy")
                c["energy"]+=1
        # Repair all layers from current-state measurements (not original state).
        x=tuple(Q(i+1,4) for i in range(n))
        b=plan.encode(x,0)
        for _ in range(3):
            target=min(1,len(plan.layers)-1)
            offers=[(dict(p),2) for p in plan.basis[plan.width(0):plan.width(target)]]
            offers += [(scale(p,2),1) for p,_ in offers.copy()]
            ticket=plan.plan_repair(b,target,offers)
            recipe=plan.compile_repair(b.depth,target,offers)
            cached=plan.bind_repair(b,recipe)
            independent_rank=plan.width(target)-plan.width(0)
            check(ticket.extra_rank==independent_rank,"minimum extra")
            check(ticket.cost==independent_rank,"catalogue optimum")
            values=tuple(evaluate(offers[i][0],x) for i in ticket.chosen)
            repaired=plan.complete_repair(b,ticket,values)
            check(repaired.values==plan.encode(x,target).values,"repair exact")
            check(plan.complete_repair(b,cached,values)==repaired,"cached recipe equivalence")
            c["repair"]+=1
            c["repair"]+=3
            new=plan.advance(repaired,"forward")
            x=apply(actions["forward"],x)
            check(plan.read(new)==(evaluate(features[0],x),),"adaptive step")
            check(raises(ValueError,lambda:plan.complete_repair(new,ticket,values)),"stale ticket")
            c["repair"]+=1;c["negative"]+=1
            b=plan.drop(new,0)
        # Independent exhaustive weighted oracle using different mixed offers.
        b=plan.encode(x,0); depth=min(1,len(plan.layers)-1)
        missing=[dict(p) for p in plan.basis[plan.width(0):plan.width(depth)]]
        offers=[(p,i+2) for i,p in enumerate(missing)]
        offers += [(plus(*missing),1),(scale(missing[0],2),4)]
        expected=None
        base=[dict(p) for p in plan.basis[:plan.width(0)]]
        target=[dict(p) for p in plan.basis[:plan.width(depth)]]
        for k in range(len(offers)+1):
            for ids in combinations(range(len(offers)),k):
                s=base+[offers[i][0] for i in ids]
                if rank(s+target)==rank(s):
                    key=(sum(offers[i][1] for i in ids),k,ids)
                    expected=key if expected is None else min(key,expected)
        t=plan.plan_repair(b,depth,offers)
        check((t.cost,len(t.chosen),t.chosen)==expected,"independent exhaustive catalogue")
        c["repair"]+=1

    # Noncommuting multi-output words: genuinely coupled polynomial source.
    # p_i=y_i+x_i², with each supplied matrix producing a polynomial action.
    m=4;n=8
    features,_=system(m)
    matrices={"a":((0,1,1,0),(1,0,0,0),(0,0,1,1),(0,1,0,0)),
              "b":((1,0,0,1),(0,0,1,0),(0,1,0,0),(0,0,0,1))}
    actions={}
    for label,M in matrices.items():
        actions[label]=tuple([var(n,i) for i in range(m)]+[
            plus(*(scale(features[j],M[i][j]) for j in range(m)),
                 scale(var(n,i,2),-1)) for i in range(m)])
    plan=compile_adaptive(n,[plus(features[0],features[1]),features[1]],actions,2)
    check(plan.rank==compile_exact(n,[plus(features[0],features[1]),features[1]],actions,2).rank,
          "coupled all-word rank")
    c["ranks"]+=1
    p0=plan.width(0); co=compile_memory(plan,coherent_only=True)
    for depth in range(len(plan.layers)):
        rank0=plan.width(depth)
        d=coefficient_bracket_defect(plan,depth,"a","b")
        # Independent two-step basis-state comparison, using the row-oriented
        # lift as state updates: [T_a,T_b] represented by M_b M_a-M_a M_b.
        for j in range(rank0):
            initial=tuple(Q(i==j) for i in range(plan.rank))
            a,b=(dict(plan.updates)[k] for k in ("a","b"))
            v=matvec(b,matvec(a,initial));w=matvec(a,matvec(b,initial))
            check(tuple(row[j] for row in d["full"])==tuple(v[i]-w[i] for i in range(rank0)),
                  "bracket full restriction")
            c["layers"]+=1
    fullmem=compile_memory(plan)
    for length in range(1,5):
        for word in product(actions,repeat=length):
            r,f=word_return(plan,0,word)
            total=[[Q(0)]*p0 for _ in range(p0)]
            for k in range(1,length+1):
                fp=word_return(plan,0,word[:k])[1]
                rs=word_return(plan,0,word[k:])[0] if k<length else tuple(
                    tuple(Q(i==j) for j in range(p0)) for i in range(p0))
                for i,row in enumerate(mm(rs,fp)):
                    for j,v in enumerate(row):
                        total[i][j]+=v
            check(r==tuple(map(tuple,total)),"noncommuting matrix renewal")
            c["returns"]+=1
            for j in range(p0):
                x=tuple(Q(i==j) for i in range(plan.rank));z=co.seed(x[:p0])
                for label in word:
                    x=matvec(dict(plan.updates)[label],x);z=co.advance(z,label)
                check(tuple(row[j] for row in r)==x[:p0]==z[:p0],"matrix return column")
                c["memory"]+=1
            physical=tuple(Q(i+1,3) for i in range(n))
            bank=plan.encode(physical,len(plan.layers)-1);z=fullmem.encode(bank.values)
            for label in word:
                physical=apply(actions[label],physical)
                bank=plan.advance(bank,label);z=fullmem.advance(z,label)
                check(plan.read(bank)==(evaluate(plus(features[0],features[1]),physical),
                                        evaluate(features[1],physical)),"coupled direct output")
                check(z[:p0]==bank.values[:p0],"coupled arbitrary memory")
                c["trajectory"]+=1;c["memory"]+=1
    # Restricted label may need fewer states than the entire switched family.
    n=3;x,y,z=var(n,0),var(n,1),var(n,2);x2=var(n,0,2)
    actions={"local":(x,plus(y,x2),z),"probe":(x,plus(y,z),z)}
    plan=compile_adaptive(n,[y],actions,2)
    check(plan.rank==3,"different action dependencies")
    local=compile_memory(plan,labels=["local"])
    check(local.memory_rank==1 and compile_memory(plan).memory_rank==2,"restricted memory")
    a=local.encode(plan.encode((3,2,5),len(plan.layers)-1).values)
    check(local.advance(a,"local")[0]==11,"restricted output")
    check(raises(ValueError,lambda:local.advance(a,"probe")),"uncompiled label")
    c["memory"]+=2;c["ranks"]+=1;c["negative"]+=1
    # Genuine nonlinear delayed cycles, including first return invisible for 7 turns.
    for m in range(2,10):
        features,actions=system(m,False)
        plan=compile_adaptive(2*m,[features[0]],actions,2)
        check(plan.layers==tuple(range(1,m+1)),"one new axis per turn")
        for length in range(1,m+1):
            r,f=word_return(plan,0,["forward"]*length)
            expected=Q(length==m)
            check(f==r==((expected,),),"late return")
            c["late_return"]+=1
        # IMC Hankel rank independent, bounded by hidden dimension.
        h=[{j:word_return(plan,0,["forward"]*(i+j+2))[1][0][0]
            for j in range(m-1)} for i in range(m-1)]
        mem=compile_memory(plan,coherent_only=True)
        check(rank(h)==mem.memory_rank==m-1,"Hankel minimum")
        c["ranks"]+=1
    # Shear: no coherent departure, but arbitrary hidden initial condition matters.
    n=2;x,y=var(n,0),var(n,1);x2=var(n,0,2)
    plan=compile_adaptive(n,[y],{"shear":(x,plus(y,x2))},2)
    coh=compile_memory(plan,coherent_only=True);arb=compile_memory(plan)
    check(coh.memory_rank==0 and arb.memory_rank==1,"source preparation distinction")
    z=arb.encode(plan.encode((3,2),1).values)
    check(arb.advance(z,"shear")[0]==11,"initial hidden contribution")
    check(word_return(plan,0,["shear"]*3)[1]==((0,),),"no delayed coherent return")
    c["memory"]+=3
    neg=[
      (Hold,lambda:plan.advance(plan.encode((3,2),0),"shear")),
      (Hold,lambda:plan.plan_repair(plan.encode((3,2),0),1,[(x,1)])),
      (Hold,lambda:return_energy(plan,0,"shear",2)),
      (ValueError,lambda:coh.encode((2,9))),
      (ValueError,lambda:plan.advance(plan.encode((3,2),1),"unknown")),
      (Hold,lambda:compile_adaptive(1,[var(1,0)],{"square":(var(1,0,2),)},4)),
      (ValueError,lambda:compile_adaptive(1,[{(1,):1.5}],{"id":(var(1,0),)})),
      (ValueError,lambda:plan.plan_repair(plan.encode((3,2),0),1,[(x2,0)])),
      (ValueError,lambda:plan.complete_repair(plan.encode((3,2),0),None,())),
    ]
    for err,fn in neg:
        check(raises(err,fn),"negative boundary");c["negative"]+=1
    # Fully visible complementary zero and nonorthogonal coupled polynomial bank.
    plan=compile_adaptive(2,[plus(x,y),x],{"swap":(y,x)},1)
    mem=compile_memory(plan)
    check(mem.memory_rank==0 and mem.advance(mem.encode(plan.encode((1,2)).values),
                                             "swap")==plan.advance(plan.encode((1,2)),"swap").values,
          "zero complement")
    c["memory"]+=1
    return {"schema":"URE_ADAPTIVE_NONLINEAR_0.2","counts":c,"total":sum(c.values()),
            "scope":"exact finite polynomial coefficient cut, switched memory, conditional isometry",
            "source_sha256":{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest()
                             for f in ("nonlinear.py","adaptive_nonlinear.py","adaptive_nonlinear_replay.py")}}


def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--write",action="store_true");g.add_argument("--verify",action="store_true")
    a=p.parse_args();text=json.dumps(replay(),indent=2,sort_keys=True)+"\n"
    path=HERE/"ADAPTIVE_NONLINEAR_CERTIFICATE.json"
    if a.write:
        path.write_text(text,encoding="utf-8")
    else:
        check(path.read_text(encoding="utf-8")==text,"frozen replay mismatch")
    print(text,end="")


if __name__=="__main__":
    main()
