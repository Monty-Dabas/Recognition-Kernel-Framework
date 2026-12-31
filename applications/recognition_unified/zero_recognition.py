"""NZR — affine seam closure and minimal local-truth linear quotient over GF(2).
Exact SAT/count on bounded local tables, bounded nonlinear recognition rank.
No assertion of general polynomial-time SAT, real EMK Gram identity, or RH.
"""
from dataclasses import dataclass
from functools import lru_cache
from .nonlinear import Hold
from .complexity import problem

MAX_ARITY=8
MAX_FACTORS=512
MAX_DEFECT=18

def parity(x):return x.bit_count()&1

class GF2:
    """Incremental low-pivot row echelon with affine right side."""
    def __init__(self,n):self.n=n;self.rows={};self.inconsistent=False
    def insert(self,mask,b=0):
        if not 0<=mask<1<<self.n or b not in (0,1):raise ValueError("binary row")
        while mask:
            i=(mask&-mask).bit_length()-1
            if i not in self.rows:self.rows[i]=(mask,b);return True
            r,s=self.rows[i];mask^=r;b^=s
        if b:self.inconsistent=True
        return False
    @property
    def rank(self):return len(self.rows)
    def particular(self,free=0,homogeneous=False):
        if self.inconsistent:raise ValueError("inconsistent")
        x=free
        for i,(r,b) in sorted(self.rows.items(),reverse=True):
            if parity(r&x)!=(0 if homogeneous else b):x^=1<<i
        return x
    def affine(self):
        x=self.particular()
        v=tuple(self.particular(1<<i,True) for i in range(self.n) if i not in self.rows)
        return x,v

def projected(mask,scope):
    return sum(((mask>>j)&1)<<i for i,j in enumerate(scope))

def lift(mask,scope):
    return sum(((mask>>i)&1)<<j for i,j in enumerate(scope))

def xor_combination(bits,columns):
    z=0
    while bits:
        p=bits&-bits;z^=columns[p.bit_length()-1];bits^=p
    return z

def subspace(columns):
    s={0}
    for c in columns:s|={x^c for x in s}
    return frozenset(s)

@dataclass(frozen=True,slots=True)
class Factor:
    scope:tuple
    allowed:frozenset
    clauses:tuple

def factors_for(v,f):
    byvar={x:i for i,x in enumerate(v)};groups={}
    for c in f:
        scope=tuple(sorted({byvar[abs(l)] for l in c}))
        if len(scope)>MAX_ARITY:raise Hold("local factor arity budget")
        groups.setdefault(scope,[]).append(c)
    if len(groups)>MAX_FACTORS:raise Hold("local factor count budget")
    factors=[]
    for s,clauses in sorted(groups.items()):
        local={v[j]:i for i,j in enumerate(s)}
        allowed=frozenset(z for z in range(1<<len(s)) if all(any(bool(z>>local[abs(l)]&1)==(l>0) for l in c)
                   for c in clauses))
        factors.append(Factor(s,allowed,tuple(clauses)))
    return tuple(factors)

def local_project(f,x,columns):
    z=projected(x,f.scope);cs=tuple(projected(c,f.scope) for c in columns)
    u=subspace(cs)
    return z,cs,u

def affine_consequences(values,k):
    """All local affine equalities; deterministic order, exact truth table."""
    base=min(values);diff=tuple(z^base for z in values)
    for a in range(1,1<<k):
        if all(not parity(a&t) for t in diff):yield a,parity(a&base)

def truth_periods(f,z,u):
    return frozenset(t for t in u if all(((z^w) in f.allowed)==((z^w^t) in f.allowed) for w in u))

def defect_rows(f,x,columns):
    z,cs,u=local_project(f,x,columns)
    h=truth_periods(f,z,u)
    for a in range(1,1<<len(f.scope)):
        if all(not parity(a&t) for t in h):
            row=sum(parity(a&c)<<i for i,c in enumerate(cs))
            if row:yield row

def truth(fs,x):return all(projected(x,f.scope) in f.allowed for f in fs)

@dataclass(frozen=True,slots=True)
class Step:
    factor:int
    row:int
    rhs:int

@dataclass(frozen=True,slots=True)
class Result:
    variables:tuple
    clauses:tuple
    steps:tuple
    contradiction_factor:int|None
    rank:int
    free_dimension:int
    defect_rows:tuple
    accepted_signatures:int
    signature_count:int
    count:int
    witness:tuple|None
    @property
    def defect_rank(self):return len(self.defect_rows)
    @property
    def curvature_positive(self):return self.count>0

def _signed(v,x):return tuple(a if x>>i&1 else -a for i,a in enumerate(v))

def _signature_system(d,rows,signature):
    s=GF2(d)
    for i,row in enumerate(rows):s.insert(row,signature>>i&1)
    if s.inconsistent or s.rank!=len(rows):raise ValueError("dependent signature")
    return s

def solve_zero(variables,clauses,*,max_defect=MAX_DEFECT):
    """Derive affine closure first, then enumerate only exact joint truth quotient.
    All inputs are CNF; same-variable-scope clauses are grouped, verified locally.
    """
    if type(max_defect) is not int or not 0<=max_defect<=MAX_DEFECT:raise ValueError("defect budget")
    v,c=problem(variables,clauses);fs=factors_for(v,c);n=len(v);s=GF2(n);steps=[]
    # Closure over immutable grouped source factors. Each added row strictly
    # increases rank unless it proves contradiction.
    while True:
        before=s.rank;x,columns=s.affine()
        for i,f in enumerate(fs):
            z,cs,u=local_project(f,x,columns)
            feasible=f.allowed & {z^w for w in u}
            if not feasible:
                return Result(v,c,tuple(steps),i,s.rank,n-s.rank,(),0,0,0,None)
            old=s.rank
            for a,b in affine_consequences(feasible,len(f.scope)):
                row=lift(a,f.scope)
                if s.insert(row,b):steps.append(Step(i,row,b))
                if s.inconsistent:raise ValueError("implied row contradicts feasible projection")
            if s.rank!=old:x,columns=s.affine()
        if s.rank==before:break
    x,columns=s.affine();d=len(columns)
    quotient=GF2(d)
    for f in fs:
        for row in defect_rows(f,x,columns):quotient.insert(row)
    rows=tuple(r for _,(r,_) in sorted(quotient.rows.items()))
    r=len(rows)
    if r>max_defect:raise Hold("nonlinear recognition defect budget")
    count=0;witness=None
    for y in range(1<<r):
        t=_signature_system(d,rows,y).particular()
        a=x^xor_combination(t,columns)
        if truth(fs,a):
            count+=1
            if witness is None:witness=_signed(v,a)
    return Result(v,c,tuple(steps),None,s.rank,d,rows,count,1<<r,count<<(d-r),witness)

def verify_zero(variables,clauses,p):
    """Replay every added row as a local exact implication, then independently
    certify quotient invariance on its kernel and minimum rank. Recompute count.
    """
    v,c=problem(variables,clauses);fs=factors_for(v,c);n=len(v)
    def need(ok):
        if not ok:raise ValueError("bad zero-recognition certificate")
    need(isinstance(p,Result) and (p.variables,p.clauses)==(v,c))
    s=GF2(n)
    for step in p.steps:
        need(isinstance(step,Step) and type(step.factor) is int and 0<=step.factor<len(fs) and step.row>0 and step.rhs in (0,1))
        f=fs[step.factor];x,cols=s.affine()
        # Independently enumerate the small projected support by repeated union.
        offset=projected(x,f.scope);support={offset}
        for a in cols:
            shift=projected(a,f.scope);support|={z^shift for z in support}
        selected=support&f.allowed
        need(bool(selected) and lift(projected(step.row,f.scope),f.scope)==step.row)
        need(all(parity(projected(step.row,f.scope)&z)==step.rhs for z in selected))
        need(s.insert(step.row,step.rhs) and not s.inconsistent)
    d=n-s.rank
    need(p.rank==s.rank and p.free_dimension==d)
    x,cols=s.affine()
    if p.contradiction_factor is not None:
        i=p.contradiction_factor;need(type(i) is int and 0<=i<len(fs))
        f=fs[i];z,_,u=local_project(f,x,cols)
        need(not (f.allowed & {z^w for w in u}))
        need(p.defect_rows==() and p.accepted_signatures==p.signature_count==p.count==0 and p.witness is None)
        return 0
    b=GF2(d)
    for row in p.defect_rows:need(type(row) is int and 0<row<1<<d and b.insert(row))
    r=b.rank;need(r<=MAX_DEFECT and p.signature_count==1<<r)
    zero,kcols=b.affine();need(zero==0)
    min_rows=GF2(d)
    for f in fs:
        z,cs,u=local_project(f,x,cols)
        selected=f.allowed & {z^w for w in u};need(bool(selected))
        # Check closure independently: any local annihilator of feasible
        # differences must already be obeyed by every projected assignment.
        a0=min(selected)
        for a in range(1,1<<len(f.scope)):
            if all(parity(a&w)==parity(a&a0) for w in selected):
                need(all(parity(a&(z^w))==parity(a&a0) for w in u))
        # Kernel of the proposed quotient must preserve each truth function.
        for t in kcols:
            shift=projected(xor_combination(t,cols),f.scope)
            need(all(((z^w) in f.allowed)==((z^w^shift) in f.allowed) for w in u))
        # Independent minimum: enumerate actual local periods via bit pattern
        # equality; pull back every annihilator to free coordinates and rank.
        ordered=tuple(sorted(u));table=tuple((z^w) in f.allowed for w in ordered)
        periods=tuple(t for t in ordered if table==tuple((z^w^t) in f.allowed for w in ordered))
        for a in range(1,1<<len(f.scope)):
            if all(parity(a&t)==0 for t in periods):
                min_rows.insert(sum(parity(a&col)<<i for i,col in enumerate(cs)))
    need(min_rows.rank==r)
    accepted=0
    for y in range(1<<r):
        a=x^xor_combination(_signature_system(d,p.defect_rows,y).particular(),cols)
        # Check original clauses directly, independently of factor truth masks.
        signs=set(_signed(v,a))
        accepted+=all(any(l in signs for l in clause) for clause in c)
    need(p.accepted_signatures==accepted and p.count==accepted<<(d-r))
    if p.count:
        need(isinstance(p.witness,tuple) and tuple(map(abs,p.witness))==v and all(any(l in p.witness for l in clause) for clause in c))
    else:need(p.witness is None)
    return p.count

def zero_report(variables,clauses,*,max_defect=MAX_DEFECT):
    from .prime_curvature import prime_label,MAX_PRIME_VARIABLES
    p=solve_zero(variables,clauses,max_defect=max_defect)
    verify_zero(variables,clauses,p)
    return {'status':'SAT' if p.curvature_positive else 'UNSAT',
            'curvature_positive':p.curvature_positive,'model_count':p.count,
            'witness':p.witness,'prime_label':prime_label(p.variables,p.witness) if p.witness is not None and len(p.variables)<=MAX_PRIME_VARIABLES else None,
            'proof':p}
