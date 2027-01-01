"""NGRE v0.3: adaptive cut geometry from integer moment witnesses.

Rank decisions and objective gains are exact, with lazy fraction-free
Schur updates. This is an algorithm on a declared observation bank, not
a claim that TVSP/VTSP alone generates physical learning dynamics.
"""
from fractions import Fraction as F
from itertools import combinations
from .ngre_learning import CompiledScores
from .ngre_coupled import NormalPlan, dot

def divexact(a,b):
    q,r=divmod(a,b)
    if r: raise ArithmeticError("nonintegral bordered minor")
    return q

def masks(d,degree):
    return tuple(sorted((sum(1<<i for i in c) for k in range(min(d,degree)+1)
                         for c in combinations(range(d),k)),key=lambda s:(s.bit_count(),s)))

class MomentLedger:
    """Integer target-vector extension of binary union-moment storage."""
    def __init__(self,d,outputs):
        if type(outputs) is not int or not 1<=outputs<=32: raise ValueError("outputs")
        if type(d) is not int or not 1<=d<=24: raise ValueError("binary feature budget 24")
        self.d=d
        self.classes=outputs
        self.supports=masks(d,2)
        self.unions=tuple(sorted(masks(d,4)))
        self.total=dict.fromkeys(self.unions,0)
        self.cross={s:[0]*outputs for s in self.supports}
        self.yy=0
        self.cache={}
    def mask(self,bits):
        bits=tuple(bits)
        if len(bits)!=self.d or any(type(b) is not int or b not in (0,1) for b in bits):
            raise ValueError("binary observation")
        return sum(b<<i for i,b in enumerate(bits))
    def learn(self,bits,target):
        y=tuple(target)
        if len(y)!=self.classes or any(type(v) is not int for v in y):
            raise ValueError("integer targets")
        a=self.mask(bits)
        entry=self.cache.get(a)
        if entry is None:
            active=tuple(1<<i for i in range(self.d) if a&(1<<i))
            groups=[tuple(sum(t) for t in combinations(active,k)) for k in range(min(len(active),4)+1)]
            entry=(tuple(u for g in groups for u in g),tuple(u for g in groups[:3] for u in g))
            if len(self.cache)<512:self.cache[a]=entry
        us,ss=entry
        for u in us: self.total[u]+=1
        for s in ss:
            for j,v in enumerate(y): self.cross[s][j]+=v
        self.yy+=sum(v*v for v in y)
        return self
    def extend(self,records):
        for x,y in records: self.learn(x,y)
        return self
    def merge(self,other):
        if not isinstance(other,MomentLedger) or (self.d,self.classes)!=(other.d,other.classes):
            raise ValueError("moment schema mismatch")
        m=MomentLedger(self.d,self.classes)
        m.total={u:self.total[u]+other.total[u] for u in self.unions}
        m.cross={s:[a+b for a,b in zip(self.cross[s],other.cross[s],strict=True)]
                 for s in self.supports}
        m.yy=self.yy+other.yy
        return m
    def gram(self,i,j):
        return self.total[self.supports[i]|self.supports[j]]
    def rhs(self,i):
        return tuple(self.cross[self.supports[i]])
    @property
    def slots(self):
        return len(self.unions)+len(self.supports)*self.classes+1
    def normal(self,ids):
        ids=tuple(ids)
        return (tuple(tuple(self.gram(i,j) for j in ids) for i in ids),
                tuple(self.rhs(i) for i in ids))
    def weights(self,ids):
        G,H=self.normal(ids)
        plan=NormalPlan.compile(G)
        if len(plan.pivots)!=len(ids): raise ValueError("dependent selected support")
        return plan.limit_many(H)
    def compile(self,ids,weights=None):
        weights=self.weights(ids) if weights is None else weights
        return CompiledScores(SelectedView(self,ids),weights)

class SelectedView:
    def __init__(self,ledger,ids):
        self.ledger=ledger
        self.supports=tuple(ledger.supports[i] for i in ids)
        self.classes=ledger.classes
    def mask(self,bits): return self.ledger.mask(bits)

class LazySelector:
    """Snapshots a valid ledger at construction; not a concurrent writer API.

    d = det(G_selected), diag = d*diag(residual Gram),
    b = d*residual cross-target moments, lossnum = d*residual loss.
    History keeps one scaled residual column for each accepted pivot.
    No dense residual matrix is allocated.
    """
    def __init__(self,ledger):
        if ledger.total[0]<=0: raise ValueError("empty observations")
        self.supports=ledger.supports
        self.total=ledger.total.copy()
        self.p=len(ledger.supports)
        self.active=list(range(self.p))
        self.selected=[]
        self.hist=[]
        self.d=1
        self.diag=[ledger.gram(i,i) for i in self.active]
        self.b=[ledger.rhs(i) for i in self.active]
        self.lossnum=ledger.yy
    @property
    def loss(self): return F(self.lossnum,self.d)
    def gain(self,i):
        if i not in self.active: raise ValueError("inactive candidate")
        a=self.diag[i]
        b=sum(x*x for x in self.b[i])
        if a<0 or (a==0 and b): raise ArithmeticError("inconsistent residual moments")
        return F(b,self.d*a) if a else F(0)
    def best(self):
        # Common d cancels. Compare integers without Fraction/GCD or floats.
        chosen=None; num=0; den=1
        for i in self.active:
            a=self.diag[i]; b=sum(v*v for v in self.b[i])
            if a<0 or (a==0 and b): raise ArithmeticError("invalid residual")
            if a and b*den>num*a:
                chosen=i;num=b;den=a
        return chosen
    def column(self,q):
        col=[0]*self.p
        for i in self.active:
            x=self.total[self.supports[i]|self.supports[q]]
            for prev,pivot,old in self.hist:
                x=divexact(pivot*x-old[i]*old[q],prev)
            col[i]=x
        if col[q]!=self.diag[q]: raise ArithmeticError("diagonal witness")
        return col
    def accept(self,q):
        if q not in self.active or self.diag[q]<=0: raise ValueError("dependent cut")
        d=self.d;pivot=self.diag[q];qb=self.b[q];col=self.column(q)
        gain=self.gain(q)
        self.active.remove(q)
        for i in self.active:
            x=col[i]
            self.diag[i]=divexact(pivot*self.diag[i]-x*x,d)
            self.b[i]=tuple(divexact(pivot*a-x*b,d) for a,b in zip(self.b[i],qb,strict=True))
            if self.diag[i]<0 or (self.diag[i]==0 and any(self.b[i])):
                raise ArithmeticError("PSD or range invariant")
        self.lossnum=divexact(pivot*self.lossnum-sum(v*v for v in qb),d)
        if self.lossnum<0: raise ArithmeticError("negative squared loss")
        self.d=pivot
        self.hist.append((d,pivot,col))
        self.selected.append(q)
        return gain
    def path(self,budget):
        if type(budget) is not int or not 1<=budget<=self.p: raise ValueError("budget")
        if self.selected: raise ValueError("fresh selector required")
        # Bias is an explicit required geometry component, even at zero gain.
        self.accept(0)
        out=[(tuple(self.selected),self.loss)]
        while len(self.selected)<budget:
            q=self.best()
            if q is None: break
            self.accept(q)
            out.append((tuple(self.selected),self.loss))
        return tuple(out)

def dense_reference(ledger,budget):
    """Matched strong conventional exact baseline: dense Bareiss Schur updates.
    Same Gram/RHS, admissibility, objective, tie order, and intercept.
    """
    p=len(ledger.supports);active=list(range(p));chosen=[];out=[]
    a=[[ledger.gram(i,j) for j in active] for i in active]
    b=[ledger.rhs(i) for i in active];d=1;loss=ledger.yy
    while len(chosen)<budget:
        q=0 if not chosen else None
        if chosen:
            bestn=0;bestd=1
            for i in active:
                n=sum(v*v for v in b[i]);v=a[i][i]
                if v and n*bestd>bestn*v:q=i;bestn=n;bestd=v
        if q is None: break
        pivot=a[q][q];qb=b[q];active.remove(q)
        for ii,i in enumerate(active):
            x=a[i][q]
            for j in active[ii:]:
                a[i][j]=a[j][i]=divexact(pivot*a[i][j]-x*a[q][j],d)
            b[i]=tuple(divexact(pivot*r-x*s,d) for r,s in zip(b[i],qb,strict=True))
        loss=divexact(pivot*loss-sum(x*x for x in qb),d)
        d=pivot;chosen.append(q);out.append((tuple(chosen),F(loss,d)))
    return tuple(out)
