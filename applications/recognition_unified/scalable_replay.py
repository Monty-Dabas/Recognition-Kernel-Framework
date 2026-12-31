"""Exact cross-checks for the large sparse specialization; timing separately."""
from .scalable import compile_sparse
from .engine import compile_contract, mv
from .fast import Vector,Kernel
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
import json,hashlib,sys

def check(b):
    if not b:raise RuntimeError("scalable exact replay mismatch")
def refuses(f):
    try:f()
    except ValueError:return
    raise RuntimeError("expected refusal")
def sp(j,v=1):return ((j,v),)
def dense(r,n):
    return tuple(sum((F(v) for j,v in r if j==i),F(0)) for i in range(n))
def make(n,connected=False):
    # A connected cycle requires full memory; partial cycle closes at n/4.
    k=n if connected else n//4
    A={"walk":tuple(sp((i+1)%k if i<k else k+(i-k+1)%(n-k),-1 if i%7==0 else 1) for i in range(n)),
       "flip":tuple(sp(i,-1 if i%2 else 1) for i in range(n))}
    S=tuple(sp(i) for i in range(n))+(sp(0,2),())
    E=tuple(sp(i,F(1,3)) for i in range(0,k,64))
    return S,E,A,(),{"walk":1,"flip":1}
def observation(x):return tuple(x)+(2*x[0],F(0))
def run():
    small=0;matched=0
    options=[(),sp(0),sp(1,-2)]
    for a,b,e,s in product(options,repeat=4):
        S=[s,()];E=[e];C=[(sp(0),2),(sp(1),1),(sp(0,-2),1)];A={"x":[a,b]}
        for t in (0,1,5):
            m=compile_sparse(2,S,E,A,C,{"x":t})
            old=compile_contract(2,[dense(r,2) for r in S],[dense(r,2) for r in E],{"x":[dense(r,2) for r in A["x"]]},[(dense(r,2),c) for r,c in C],{"x":t})
            check(len(m.retained)==old["memory_rank"] and m.deficit==old["unrestricted_extra"])
            check(m.chosen==old["chosen"] and m.cost==old["cost"])
            check(old["status"]=="HOLD" or old["status"]==m.status)
            if m.status=="PASS":
                for x in ((F(1,3),F(-2,7)),(F(0),F(1))):
                    y=mv([dense(() if r is None else (r,),2) for r in m.acquisition],x)
                    z=m.acquire(y)
                    for _ in range(5):
                        check(m.read(z)==mv([dense(r,2) for r in E],x));matched+=1
                        z=m.advance(z,"x");x=mv([dense(r,2) for r in A["x"]],x)
            else:refuses(lambda:m.acquire([]))
            small+=1
    # Independent direct permutation/sign oracle on all coordinates; sample every read.
    large=[]
    for n,connected in ((1024,False),(4096,False),(8192,False),(1024,True)):
        S,E,A,C,L=make(n,connected)
        p=compile_sparse(n,S,E,A,C,L)
        k=n if connected else n//4
        check(p.status=="PASS" and len(p.retained)==k)
        x=tuple(F((i%19)-9,7) for i in range(n));z=p.acquire(observation(x));count=0
        for t in range(40):
            want=tuple(x[r[0][0]]*F(r[0][1]) for r in E);check(p.read(z)==want);count+=len(want)
            action="walk" if t%3 else "flip";x=tuple(x[r[0][0]]*r[0][1] for r in A[action]);z=p.advance(z,action)
        refuses(lambda:p.acquire(observation(x)[:-1]+(F(1),)))
        large.append({"dimension":n,"retained":len(p.retained),"connected_cycle":connected,"scalar_outputs":count})
    # Large weighted repair: 512 missing independent coordinates, three offers each.
    n=4096;S=[sp(j) for j in range(512)];E=[sp(j) for j in range(1024)]
    C=[item for j in range(512,1024) for item in ((sp(j),3),(sp(j,2),1),(sp(j,-3),1))]
    p=compile_sparse(n,S,E,{},C,{})
    expected=tuple(range(1,len(C),3))
    check(p.status=="PASS" and p.deficit==512 and p.chosen==expected and p.cost==512)
    x=tuple(F(j%17,3) for j in range(1024))
    y=x[:512]+tuple(2*v for v in x[512:])
    check(p.read(p.acquire(y))==x)
    bad=compile_sparse(n,S,E,{},C[:-3],{})
    check(bad.status=="FAIL");refuses(lambda:bad.acquire(y))
    repair={"dimension":n,"target_rank":1024,"catalogue_offers":len(C),"minimum_extra":512,"minimum_cost_units":512,"matched_outputs":1024}
    # Hidden unstable fan-out: all observed rows stable but a hidden input feeds two outputs.
    n=1024;A=[sp(i) for i in range(n)];A[-1]=sp(n-2)
    p=compile_sparse(n,[sp(0)],[sp(0)],{"a":A},[],{"a":1})
    check(p.status=="FAIL" and p.norms[0][1]==2);refuses(lambda:p.acquire([0]))
    # Target not currently observed, affordable scaled candidate and deterministic tie.
    g=compile_sparse(n,[sp(0)],[sp(1)],{},[(sp(1,2),1),(sp(1,-3),1)],{})
    check(g.chosen==(0,) and g.read(g.acquire([10,6]))==(F(3),))
    refuses(lambda:compile_sparse(n,[],[((0,1),(1,1))],{},[],{}))
    refuses(lambda:compile_sparse(n,[],[sp(0,1.0)],{},[],{}))
    refuses(lambda:compile_sparse(n,[],[sp(True)],{},[],{}))
    refuses(lambda:compile_sparse(n,[],[],{"x":[()]},[],{"x":1}))
    p=compile_sparse(n,[sp(0),sp(0,2),sp(5),sp(5,-3),()],[sp(0)],{},[],{})
    refuses(lambda:p.acquire([3,6,2,-5,0]));refuses(lambda:p.acquire([3,6,2,-6,1]))
    check(p.read(p.acquire([3,6,2,-6,0]))==(F(3),))
    refuses(lambda:p.advance(p.acquire([3,6,2,-6,0]),"unknown"))
    return {"schema":"ure-scalable/1","small_dense_crosschecks":small,"small_scalar_outputs":matched,"large":large,
         "weighted_repair":repair,"other_negative_controls":9,"large_inconsistency_controls":4,"implementation_sha256":hashlib.sha256(Path(__file__).with_name("scalable.py").read_bytes()).hexdigest(),"physical_joules_measured":False}
if __name__=="__main__":
    raw=json.dumps(run(),sort_keys=True,indent=2)+"\n"
    if "--verify" in sys.argv:check(raw==Path(__file__).with_name("SCALABLE_CERTIFICATE.json").read_text())
    print(raw,end="")
