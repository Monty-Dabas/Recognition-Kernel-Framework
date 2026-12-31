"""Finite-horizon exact typed polynomial recognition; never truncate or renew."""
from dataclasses import dataclass
from fractions import Fraction as Q
from types import MappingProxyType
from .nonlinear import Hold, Span, freeze, q, MAX_TERMS, MAX_PRODUCTS
from .nonlinear_integer import IntVector, IntegerKernel

MAX_HORIZON=32
MAX_DEGREE=1<<40
MAX_BITS=200_000
MAX_LAYERS=512
MAX_PULLBACKS=50_000

def bounded(c):
    if max(c.numerator.bit_length(),c.denominator.bit_length())>MAX_BITS:
        raise Hold("explicit coefficient/value bit budget")
    return c

def polynomial(p,n,cap):
    out={}
    for e,c in p.items():
        if not isinstance(e,tuple) or len(e)!=n or any(type(k) is not int or k<0 for k in e):
            raise ValueError("monomial")
        c=bounded(q(c))
        if c:
            if sum(e)>cap: raise Hold("degree budget")
            out[e]=c
    if len(out)>MAX_TERMS: raise Hold("term budget")
    return out

def add(out,p):
    for e,c in p.items():
        v=bounded(out.get(e,Q(0))+c)
        if v: out[e]=v
        else: out.pop(e,None)
        if len(out)>MAX_TERMS: raise Hold("term budget")

def multiply(a,b,cap):
    if len(a)*len(b)>MAX_PRODUCTS: raise Hold("product budget")
    out={}
    for e,c in a.items():
        for f,d in b.items():
            g=tuple(x+y for x,y in zip(e,f,strict=True))
            if sum(g)>cap: raise Hold("degree budget; no truncation")
            add(out,{g:bounded(c*d)})
    return out

def power(a,k,n,cap):
    result={(0,)*n:Q(1)}
    while k:
        if k&1: result=multiply(result,a,cap)
        k//=2
        if k: a=multiply(a,a,cap)
    return result

def pullback(p,action,n,cap):
    out={}
    for e,c in p:
        term={(0,)*n:c}
        for a,k in zip(action,e,strict=True):
            if k: term=multiply(term,power(a,k,n,cap),cap)
        add(out,term)
    return out

def exact_eval(p,x):
    total=Q(0)
    for e,c in p:
        v=c
        for a,k in zip(x,e,strict=True):
            if k and a not in (0,1,-1):
                if max(a.numerator.bit_length(),a.denominator.bit_length())*k>MAX_BITS:
                    raise Hold("explicit value power bit budget")
            if k: v=bounded(v*a**k)
        total=bounded(total+v)
    return total

@dataclass(frozen=True,slots=True)
class Transition:
    label:str
    target:str
    rows:tuple
    kernel:IntegerKernel

@dataclass(frozen=True,slots=True)
class Layer:
    node:str
    horizon:int
    n:int
    basis:tuple
    outputs:tuple
    reader:IntegerKernel
    transitions:tuple
    @property
    def rank(self): return len(self.basis)

@dataclass(frozen=True,slots=True)
class DemandBank:
    owner:object
    node:str
    remaining:int
    values:IntVector

@dataclass(frozen=True,slots=True)
class DemandPlan:
    layers:tuple
    starts:tuple
    horizon:int
    pullbacks:int
    index:object
    def layer(self,node,remaining):
        if type(remaining) is not int: raise ValueError("remaining horizon")
        l=self.index.get((node,remaining))
        if l is None: raise Hold("layer not compiled")
        return l
    def encode(self,node,state,remaining=None):
        if remaining is None: remaining=self.horizon
        l=self.layer(node,remaining)
        x=tuple(bounded(q(v)) for v in state)
        if len(x)!=l.n: raise ValueError("physical state width")
        z=IntVector.from_exact(exact_eval(p,x) for p in l.basis)
        return DemandBank(self,node,remaining,z)
    def _check(self,b):
        if not isinstance(b,DemandBank) or b.owner is not self: raise ValueError("foreign bank")
        l=self.layer(b.node,b.remaining)
        if len(b.values.numerator)!=l.rank: raise ValueError("bank width")
        return l
    def read_integer(self,b):
        return self._check(b).reader.apply(b.values)
    def read(self,b):
        return self.read_integer(b).exact()
    def advance(self,b,label):
        l=self._check(b)
        if l.horizon==0: raise Hold("horizon exhausted; acquire a new exact bank")
        for t in l.transitions:
            if t.label==label:
                return DemandBank(self,t.target,l.horizon-1,t.kernel.apply(b.values))
        raise ValueError("undeclared edge from this node")

def compile_demand(nodes,edges,horizon,*,starts=None,max_degree=MAX_DEGREE):
    """nodes: name -> (physical width, output polynomials);
    edges: name -> (source, target, coordinate polynomials in source variables).
    Finite graph, explicit total polynomial actions; labels chosen externally.
    """
    if type(horizon) is not int or not 0<=horizon<=MAX_HORIZON: raise Hold("horizon budget")
    if type(max_degree) is not int or not 0<=max_degree<=MAX_DEGREE: raise ValueError("degree cap")
    if not nodes or len(nodes)>64 or len(edges)>128: raise Hold("graph budget")
    if any(type(k) is not str or not k for k in (*nodes,*edges)): raise ValueError("labels")
    dims={}; targets={}
    for i,(n,ps) in nodes.items():
        if type(n) is not int or not 1<=n<=64: raise ValueError("state width")
        dims[i]=n;targets[i]=tuple(polynomial(p,n,max_degree) for p in ps)
        if len(targets[i])>512: raise Hold("output count")
    outgoing={i:[] for i in nodes}
    for label,(i,j,ps) in sorted(edges.items()):
        if i not in dims or j not in dims: raise ValueError("edge endpoint")
        action=tuple(polynomial(p,dims[i],max_degree) for p in ps)
        if len(action)!=dims[j]: raise ValueError("rectangular map width")
        outgoing[i].append((label,j,action))
    starts=tuple(sorted(nodes)) if starts is None else tuple(starts)
    if not starts or any(i not in nodes for i in starts) or len(set(starts))!=len(starts):
        raise ValueError("start nodes")
    memo={}; cache={}
    def pb(label,p,a,n):
        k=(label,p)
        if k not in cache:
            if len(cache)>=MAX_PULLBACKS: raise Hold("pullback budget")
            cache[k]=pullback(p,a,n,max_degree)
        return cache[k]
    def build(i,h):
        key=(i,h)
        if key in memo: return memo[key]
        if len(memo)>=MAX_LAYERS: raise Hold("layer budget")
        n=dims[i]
        previous=build(i,h-1) if h else None
        bank=Span(dict(p) for p in previous.basis) if previous else Span(targets[i])
        children=[]
        if h:
            for label,j,a in outgoing[i]:
                child=build(j,h-1)
                old=build(j,h-2).rank if h>=2 else 0
                for p in child.basis[old:]:
                    bank.insert(pb(label,p,a,n))
                children.append((label,j,a,child))
        basis=tuple(freeze(p) for p in bank.originals)
        rows=tuple(bank.decoder(p) for p in targets[i])
        ts=[]
        for label,j,a,child in children:
            r=tuple(bank.decoder(pb(label,p,a,n)) for p in child.basis)
            ts.append(Transition(label,j,r,IntegerKernel.compile(r,len(basis))))
        layer=Layer(i,h,n,basis,rows,IntegerKernel.compile(rows,len(basis)),tuple(ts))
        if len(memo)>=MAX_LAYERS: raise Hold("layer budget")
        memo[key]=layer
        return layer
    for i in starts: build(i,horizon)
    return DemandPlan(tuple(memo[k] for k in sorted(memo)),starts,horizon,len(cache),MappingProxyType(dict(memo)))
