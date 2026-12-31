"""URE 1.2: exact sparse coordinate/row-monomial specialization.

All action rows have at most one nonzero, as do installed/target/catalogue
rows. Arbitrary fan-out and connected dependency graphs are permitted.
General coupled rows are refused, never silently projected.
"""
from collections import deque
from dataclasses import dataclass
from fractions import Fraction as F
from math import lcm
from types import MappingProxyType
from .fast import Vector,normalize
from applications.recognition_spectral.engine import rational

def parse(row,n):
    """Sparse row: () or ((column, exact scalar),)."""
    if not isinstance(row,(list,tuple)) or len(row)>1:raise ValueError("row-monomial specialization required")
    if not row:return None
    j,v=row[0]
    if type(j) is not int or not 0<=j<n:raise ValueError("column index")
    q=rational(v)
    return (j,q) if q else None

@dataclass(frozen=True)
class MonoKernel:
    """Direct sparse gather, exact common denominator, no zero products."""
    width:int
    scale:int
    rows:tuple
    def apply(self,x):
        if not isinstance(x,Vector) or len(x.numerators)!=self.width:raise ValueError("vector width")
        v=x.numerators
        values=tuple(0 if j<0 else c*v[j] for j,c in self.rows)
        d=self.scale*x.denominator
        return Vector(values,1) if d==1 else normalize(values,d)

def kernel(rows,width):
    """Construct sparse integer gather without dense zero materialization."""
    d=lcm(*(q.denominator for r in rows if r is not None for _,q in (r,)))
    return MonoKernel(width,d,tuple((-1,0) if r is None else (r[0],r[1].numerator*(d//r[1].denominator)) for r in rows))

@dataclass(frozen=True)
class Plan:
    dimension:int
    retained:tuple
    chosen:tuple|None
    cost:F|None
    deficit:int
    status:str
    norms:tuple
    acquisition:tuple
    decode:MonoKernel|None
    consistency:tuple
    independent:tuple
    read_kernel:MonoKernel
    updates:object

    def _require(self):
        if self.status!="PASS":raise ValueError("contract not certified PASS")
    def acquire(self,y):
        self._require()
        y=Vector.from_values(y)
        if len(y.numerators)!=len(self.acquisition):raise ValueError("observation width")
        z=self.decode.apply(y)
        # Decode alone cannot check redundant readings or coordinates outside W.
        if any(y.numerators[i]*d != (0 if j<0 else y.numerators[j]*c) for i,j,c,d in self.consistency):
            raise ValueError("inconsistent exact observations")
        return z
    def advance(self,z,action):
        self._require()
        if action not in self.updates:raise ValueError("undeclared action")
        return self.updates[action].apply(z)
    def read(self,z):
        self._require()
        return self.read_kernel.apply(z).fractions()

def compile_sparse(n,S,E,actions,catalogue,limits):
    """Exact minimum memory, positive-cost catalogue optimum and full norm gate.

    Unsupported structures raise ValueError; no threshold is inferred. Unlike
    the general small dense guard, the Gram spectrum is known exactly here.
    """
    if type(n) is not int or not 1<=n<=100_000:raise ValueError("dimension budget")
    if set(actions)!=set(limits) or any(type(k) is not str or not k for k in actions):raise ValueError("action limits")
    S=tuple(parse(r,n) for r in S);E=tuple(parse(r,n) for r in E)
    A={k:tuple(parse(r,n) for r in a) for k,a in sorted(actions.items())}
    if any(len(a)!=n for a in A.values()):raise ValueError("square action required")
    C=tuple((parse(r,n),rational(c)) for r,c in catalogue)
    if any(c<=0 for r,c in C):raise ValueError("positive costs")
    reached={r[0] for r in E if r is not None};q=deque(sorted(reached))
    while q:
        i=q.popleft()
        for a in A.values():
            r=a[i]
            if r is not None and r[0] not in reached:
                reached.add(r[0]);q.append(r[0])
    B=tuple(sorted(reached));idx={j:i for i,j in enumerate(B)}
    installed={r[0] for r in S if r is not None}
    missing=reached-installed
    cheapest={}
    for i,(r,c) in enumerate(C):
        if r is not None and r[0] in missing:
            k=r[0]
            if k not in cheapest or (c,i)<cheapest[k]:cheapest[k]=(c,i)
    feasible=set(cheapest)==missing
    chosen=tuple(sorted(i for c,i in cheapest.values())) if feasible else None
    cost=sum((C[i][1] for i in chosen),F(0)) if feasible else None
    norms=[]
    for label,a in A.items():
        t=rational(limits[label])
        if t<0:raise ValueError("negative squared norm limit")
        mag=[F(0)]*n
        for r in a:
            if r is not None:mag[r[0]]+=r[1]**2
        m=max(mag);norms.append((label,m,t))
    status="PASS" if feasible and all(m<=t for _,m,t in norms) else "FAIL"
    R=S+tuple(C[i][0] for i in chosen) if feasible else S
    representatives={}
    for i,r in enumerate(R):
        if r is not None:representatives.setdefault(r[0],(i,r[1]))
    cons=[]
    for i,r in enumerate(R):
        if r is None:cons.append((i,-1,0,1))
        else:
            j,v=representatives[r[0]]
            if i!=j:
                q=r[1]/v;cons.append((i,j,q.numerator,q.denominator))
    decode=tuple((representatives[j][0],1/representatives[j][1]) for j in B) if feasible else ()
    def reduced(r):return None if r is None else (idx[r[0]],r[1])
    return Plan(n,B,chosen,cost,len(missing),status,tuple(norms),R,
        kernel(decode,len(R)) if feasible else None,tuple(cons),
        tuple(i for i,v in representatives.values()),kernel(tuple(reduced(r) for r in E),len(B)),
        MappingProxyType({k:kernel(tuple(reduced(a[j]) for j in B),len(B)) for k,a in A.items()}))
