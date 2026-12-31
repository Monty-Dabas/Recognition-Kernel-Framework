"""URE 1.0: exact finite declared linear observation/action contracts.
No inference of the input carrier, action models, costs or safety thresholds.
"""
from fractions import Fraction as F
from itertools import combinations
from applications.recognition_spectral.edge import edge
from applications.recognition_spectral.engine import rational

def rows(A,n):
    A=tuple(tuple(map(rational,r)) for r in A)
    if any(len(r)!=n for r in A): raise ValueError("row width")
    return A

def dot(a,b):
    return sum((x*y for x,y in zip(a,b,strict=True)),F(0))

def mv(A,x): return tuple(dot(r,x) for r in A)
def mul(r,A): return mv(tuple(zip(*A)),r)
def basis(A,n):
    bank={}
    for x in rows(A,n):
        r=list(x)
        for p,b in sorted(bank.items()):
            r=[v-r[p]*w for v,w in zip(r,b,strict=True)]
        p=next((i for i,v in enumerate(r) if v),None)
        if p is not None: bank[p]=tuple(v/r[p] for v in r)
    return tuple(b for p,b in sorted(bank.items()))

def decoder(S,T,n):
    S,T=rows(S,n),rows(T,n); bank={}
    for i,x in enumerate(S):
        r=list(x); c=[F(j==i) for j in range(len(S))]
        for p,(b,h) in sorted(bank.items()):
            z=r[p];r=[v-z*w for v,w in zip(r,b,strict=True)]
            c=[v-z*w for v,w in zip(c,h,strict=True)]
        p=next((j for j,v in enumerate(r) if v),None)
        if p is not None:
            z=r[p];bank[p]=(tuple(v/z for v in r),tuple(v/z for v in c))
    out=[]
    for x in T:
        r=list(x);c=[F(0)]*len(S)
        for p,(b,h) in sorted(bank.items()):
            z=r[p];r=[v-z*w for v,w in zip(r,b,strict=True)]
            c=[v+z*w for v,w in zip(c,h,strict=True)]
        if any(r): raise ValueError("target blind")
        out.append(tuple(c))
    return tuple(out)

def compile_contract(n,S,E,actions,catalogue,limits):
    """Compile target closure, minimum-cost acquisition, and full action norm guards.
    limits maps every action to an explicit bound on squared Euclidean norm.
    Retain exact scalar coordinates; do not interpret them as physical energy.
    """
    if type(n) is not int or not 1<=n<=32: raise ValueError("dimension budget")
    S,E=rows(S,n),rows(E,n)
    if set(actions)!=set(limits) or any(not isinstance(k,str) or not k for k in actions):
        raise ValueError("one declared limit per labeled action")
    A={k:rows(v,n) for k,v in sorted(actions.items())}
    if any(len(v)!=n for v in A.values()): raise ValueError("square action required")
    C=tuple((rows([r],n)[0],rational(c)) for r,c in catalogue)
    if len(C)>16 or any(c<=0 for r,c in C): raise ValueError("catalogue budget/positive costs")
    B=basis(E,n); history=[len(B)]
    while True:
        Q=basis(B+tuple(mul(r,a) for a in A.values() for r in B),n)
        history.append(len(Q))
        if len(Q)==len(B): break
        B=Q
    initial=len(basis(S,n)); deficit=len(basis(S+B,n))-initial
    # Use rank test; optimize declared cost on fixed catalogue, then cardinality.
    best=None; tested=0
    for k in range(len(C)+1):
        for ids in combinations(range(len(C)),k):
            tested+=1
            cost=sum((C[i][1] for i in ids),F(0))
            key=(cost,k,ids)
            if best is not None and key>=best: continue
            R=S+tuple(C[i][0] for i in ids)
            if len(basis(R+B,n))==len(basis(R,n)): best=key
    guards={}
    for k,a in A.items():
        t=rational(limits[k])
        if t<0: raise ValueError("negative squared norm limit")
        columns=tuple(zip(*a))
        gram=tuple(tuple(dot(x,y) for y in columns) for x in columns)
        g=edge(gram,B,0,t)
        guards[k]={x:g[x] for x in ("status","a","d","b2","lower","threshold")}
    status="FAIL" if best is None or any(g["status"]=="FAIL" for g in guards.values()) else (
        "HOLD" if any(g["status"]=="HOLD" for g in guards.values()) else "PASS")
    R=None if best is None else S+tuple(C[i][0] for i in best[2])
    independent=[]
    if R is not None:
        for i,r in enumerate(R):
            if len(basis([R[j] for j in independent]+[r],n))>len(independent): independent.append(i)
    consistency=None if R is None else decoder([R[i] for i in independent],R,n)
    return {"dimension":n,"basis":B,"rank_history":history,"memory_rank":len(B),
            "unrestricted_extra":deficit,"chosen":None if best is None else best[2],
            "cost":None if best is None else best[0],"catalogue_subsets":tested,
            "acquisition":R,"independent":tuple(independent),"consistency":consistency,"decode":None if R is None else decoder(R,B,n),
            "read":decoder(B,E,n),
            "update":{k:decoder(B,tuple(mul(r,a) for r in B),n) for k,a in A.items()},
            "guards":guards,"status":status}

def _require(m):
    if m["status"]!="PASS": raise ValueError("contract not certified PASS")
def acquire(m,observations):
    _require(m)
    y=tuple(map(rational,observations))
    if len(y)!=len(m["acquisition"]): raise ValueError("observation width")
    if mv(m["consistency"],tuple(y[i] for i in m["independent"]))!=y:
        raise ValueError("inconsistent exact observations")
    return mv(m["decode"],y)
def advance(m,state,action):
    _require(m)
    if action not in m["update"]: raise ValueError("undeclared action")
    z=tuple(map(rational,state))
    if len(z)!=m["memory_rank"]: raise ValueError("state width")
    return mv(m["update"][action],z)
def read(m,state):
    _require(m)
    z=tuple(map(rational,state))
    if len(z)!=m["memory_rank"]: raise ValueError("state width")
    return mv(m["read"],z)
