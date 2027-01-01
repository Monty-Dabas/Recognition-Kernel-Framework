"""PDRC v0.4: finite typed, proof-carrying operator-network selection.
A static record, declared read/compute catalogue, positive additive costs.
No inferred physical source, arbitrary code execution or autonomous goals.
"""
from dataclasses import dataclass
from collections import OrderedDict
from fractions import Fraction as Q
from heapq import heappush, heappop
from math import gcd, lcm
from types import MappingProxyType
from .representation import View, Encoded
from .engine import decoder, dot, rows
from .fast import Kernel, Vector
from .typed import compile_graph

MAX_STATES=200_000
MAX_FACTS=64
MAX_RECIPES=128
MAX_IMAGE_GATES=128
MAX_SEMANTIC_BASES=256
MAX_SEMANTIC_ANSWERS=1024

@dataclass(frozen=True)
class Recipe:
    name: str
    needs: tuple
    gives: tuple
    cost: int
    kind: str  # read (external actual source) or compute (checked factorization)

@dataclass(frozen=True)
class Plan:
    status: str  # PASS / FAIL / HOLD
    cost: int|None
    order: tuple
    explored: int
    cone_size: int
    missing: tuple=()

@dataclass(frozen=True)
class Purpose:
    """Minimum all-future linear demand on the declared unrestricted carrier.
    World actions are mandatory possible contexts, NOT planner choices.
    """
    target: View
    required: tuple
    read: Kernel
    world: MappingProxyType

    @property
    def rank(self):return len(self.required)


def _coordinate_purpose(target,actions):
    """Exact specialized MR-05 closure on coordinate targets and signed permutations."""
    n=len(target.source.axes);support=set()
    for r in target.matrix:
        nz=tuple((i,v) for i,v in enumerate(r) if v)
        if len(nz)>1:return None
        if nz:support.add(nz[0][0])
    maps={}
    for name,v in actions.items():
        pairs=[]
        for r in v.matrix:
            nz=tuple((i,c) for i,c in enumerate(r) if c)
            if len(nz)!=1 or nz[0][1] not in (-1,1):return None
            pairs.append(nz[0])
        if len({i for i,_ in pairs})!=n:return None
        maps[name]=tuple(pairs)
    # Each discovered coordinate is processed once per admitted world action.
    todo=list(support)
    for i in todo:
        for m in maps.values():
            j=m[i][0]
            if j not in support:support.add(j);todo.append(j)
    active=tuple(sorted(support))
    required=tuple(tuple(Q(i==j) for j in range(n)) for i in active)
    read=Kernel.compile(tuple(tuple(r[i] for i in active) for r in target.matrix),len(active))
    # Direct restricted signed rows, not a new action or numerical approximation.
    world={name:Kernel.compile(tuple(tuple(c if j==k else 0 for k in active)
                         for i in active for j,c in (m[i],)),len(active))
           for name,m in maps.items()}
    return Purpose(target,required,read,MappingProxyType(world))


def compile_purpose(target,world_actions=None):
    if type(target) is not View:raise ValueError("typed purpose target")
    actions={} if world_actions is None else dict(world_actions)
    if len(actions)>32 or any(type(k) is not str or not k or type(v) is not View or
            v.source!=target.source or v.target!=target.source for k,v in actions.items()):
        raise ValueError("typed mandatory world actions")
    special=_coordinate_purpose(target,actions)
    if special is not None:return special
    n=len(target.source.axes)
    g=compile_graph({"world":n},{"world":target.matrix},
                    {k:("world","world",v.matrix) for k,v in actions.items()})
    return Purpose(target,g["basis"]["world"],g["read"]["world"],
                   MappingProxyType({k:v[2] for k,v in g["edges"].items()}))


class Unavailable(Exception):
    """Explicit external source/operator unavailability, not a value."""


def _stack(facts,labels):
    return tuple(row for label in labels for row in facts[label].matrix)

def _vec(records,labels):
    return Vector.from_values(x for label in labels for x in records[label].value.fractions())

@dataclass(frozen=True)
class _ImageGate:
    """Source-row structure only; no observations or record identifiers."""
    pivots: tuple
    dependent: tuple
    kernel: Kernel|None

    def check(self,records):
        if self.kernel is None:return
        def coord(k,i):
            v=records[k].value
            return Q(v.numerators[i],v.denominator)
        z=self.kernel.apply(Vector.from_values(coord(k,i) for k,i in self.pivots))
        for v,(k,i) in zip(z.numerators,self.dependent,strict=True):
            actual=records[k].value
            if v*actual.denominator!=actual.numerators[i]*z.denominator:
                raise ValueError("inconsistent source record")


def _compile_image_gate(facts,n,old,new):
    """Old rows first. Check only new dependent rows, conditional on old consistency."""
    labelled=tuple((k,i,r) for k in old+new for i,r in enumerate(facts[k].matrix))
    old_width=sum(len(facts[k].matrix) for k in old)
    echelon={};indices=[];dependent=[]
    for i,(_,_,r0) in enumerate(labelled):
        r=list(r0)
        for j,b in sorted(echelon.items()):
            c=r[j]
            if c:r=[v-c*w for v,w in zip(r,b,strict=True)]
        j=next((j for j,v in enumerate(r) if v),None)
        if j is None:
            if i>=old_width:dependent.append(i)
        else:
            c=r[j];echelon[j]=tuple(v/c for v in r);indices.append(i)
    pivots=tuple(labelled[i][:2] for i in indices)
    deps=tuple(labelled[i][:2] for i in dependent)
    if not deps:return _ImageGate(pivots,(),None)
    S=tuple(labelled[i][2] for i in indices);T=tuple(labelled[i][2] for i in dependent)
    d=decoder(S,T,n)
    if tuple(tuple(sum((c*r[j] for c,r in zip(a,S,strict=True)),Q(0))
                   for j in range(n)) for a in d)!=T:
        raise RuntimeError("image gate factorization")
    return _ImageGate(pivots,deps,Kernel.compile(d,len(S)))


def _primitive(row):
    """Canonical representative of a rational row line (zero stays zero)."""
    d=lcm(*(v.denominator for v in row))
    return _normalize_row(tuple(v.numerator*(d//v.denominator) for v in row))


def _normalize_row(r):
    g=gcd(*r)
    if not g:return r
    if next(v for v in r if v)<0:g=-g
    return tuple(v//g for v in r) if g!=1 else r


def _reduce_row(r,bank):
    """Exact integer forward residual; no decoder coefficients are needed."""
    for j,b in bank:
        v=r[j]
        if v:
            a=b[j]
            # Both multiples are nonzero at the pivot; the new row has
            # the same class up to nonzero scale modulo the prior span.
            g=gcd(a,v)
            r=_normalize_row(tuple((a//g)*x-(v//g)*y for x,y in zip(r,b,strict=True)))
    return r


def _extend_basis(bank,r):
    r=_reduce_row(r,bank)
    j=next((i for i,v in enumerate(r) if v),None)
    if j is None:return bank
    return tuple(sorted(bank+((j,r),)))


def _remember(cache,key,value,cap):
    cache[key]=value
    cache.move_to_end(key)
    if len(cache)>cap:cache.popitem(last=False)


class _SemanticGate:
    """Per-plan structural sufficiency gate; no values or search-state merging.

    A signature identifies a set of primitive nonzero row lines. Equal
    signatures imply equal spans, but may have different recipe permissions.
    The Dijkstra frontier continues to use the original named-fact mask.
    """
    def __init__(self,facts,n,required):
        ids={};masks=[]
        for f in facts.values():
            mask=0
            for row in f.matrix:
                r=_primitive(row)
                if any(r):mask|=1<<ids.setdefault(r,len(ids))
            masks.append(mask)
        self.lines=tuple(ids)
        self.masks=tuple(masks)
        self.wanted=tuple(filter(any,(_primitive(x) for x in rows(required,n))))
        self._bases=OrderedDict()
        self._answers=OrderedDict()

    def signature(self,state):
        sig=0
        while state:
            bit=state&-state
            sig|=self.masks[bit.bit_length()-1]
            state^=bit
        return sig

    def _basis(self,sig):
        # Follow deterministic row-prefix ancestry, stopping at a cached
        # prefix. Iterative even for the full 64 x 64 declared row budget.
        path=[];cur=sig
        while cur and cur not in self._bases:
            bit=1<<(cur.bit_length()-1)
            path.append((cur,bit.bit_length()-1));cur^=bit
        bank=self._bases.get(cur,())
        if cur in self._bases:self._bases.move_to_end(cur)
        for key,i in reversed(path):
            bank=_extend_basis(bank,self.lines[i])
            _remember(self._bases,key,bank,MAX_SEMANTIC_BASES)
        return bank

    def __call__(self,state):
        if not self.wanted:return True
        sig=self.signature(state)
        if sig in self._answers:
            self._answers.move_to_end(sig)
            return self._answers[sig]
        bank=self._basis(sig)
        result=all(not any(_reduce_row(r,bank)) for r in self.wanted)
        _remember(self._answers,sig,result,MAX_SEMANTIC_ANSWERS)
        return result


class Network:
    """Compile declarations once. Facts are named, materialized typed views.

    Exact rank-equivalent facts are NOT merged: availability, cost and
    allowed recipe ports may distinguish them. This is not a security boundary.
    """
    def __init__(self,facts,recipes):
        if not facts or len(facts)>MAX_FACTS or any(type(k) is not str or not k or type(v) is not View for k,v in facts.items()):
            raise ValueError("fact catalogue")
        if len(set(v.source for v in facts.values()))!=1:
            raise ValueError("one declared source schema")
        self.facts=MappingProxyType(dict(sorted(facts.items())))
        self.names=tuple(self.facts);self.bits=MappingProxyType({k:1<<i for i,k in enumerate(self.names)})
        self.n=len(next(iter(self.facts.values())).source.axes)
        recipes=tuple(recipes)
        if len(recipes)>MAX_RECIPES or any(type(r) is not Recipe for r in recipes):
            raise ValueError("recipe catalogue")
        if any(type(r.name) is not str or not r.name or type(r.cost) is not int or r.cost<=0 or
               r.kind not in ("read","compute") or type(r.needs) is not tuple or type(r.gives) is not tuple or
               not r.gives or any(type(k) is not str or k not in self.facts for k in r.needs+r.gives) or
               len(set(r.needs))!=len(r.needs) or len(set(r.gives))!=len(r.gives) for r in recipes):
            raise ValueError("recipe declaration")
        if len({r.name for r in recipes})!=len(recipes):raise ValueError("duplicate recipe id")
        self.recipes=MappingProxyType({r.name:r for r in sorted(recipes,key=lambda r:r.name)})
        masks={};kernels={}
        for r in self.recipes.values():
            masks[r.name]=(self.mask(r.needs),self.mask(r.gives))
            if r.kind=="compute":
                a,b=_stack(self.facts,r.needs),_stack(self.facts,r.gives)
                d=decoder(a,b,self.n)
                if tuple(tuple(dot(c,tuple(row[j] for row in a)) for j in range(self.n)) for c in d)!=b:
                    raise RuntimeError("operator factorization")
                kernels[r.name]=Kernel.compile(d,len(a))
        self.masks=MappingProxyType(masks);self.kernels=MappingProxyType(kernels)
        self._image_gates=OrderedDict();self._gate_facts=self.facts

    def mask(self,labels):
        b=0
        for k in labels:
            if k not in self.bits:raise ValueError("unknown fact")
            b|=self.bits[k]
        return b

    def labels(self,mask):
        return tuple(k for k in self.names if mask&self.bits[k])

    def cone(self,goals,initial=(),disabled=()):
        """Backward closure over all alternatives, stopping at retained facts."""
        target=self.mask(goals);seed=self.mask(initial);blocked=frozenset(disabled)
        if not blocked<=self.recipes.keys():raise ValueError("unknown disabled recipe")
        demand=target&~seed;chosen=set()
        while True:
            old=demand
            for name,(a,b) in self.masks.items():
                if name not in blocked and b&demand:
                    chosen.add(name);demand|=a&~seed
            if demand==old:break
        return tuple(k for k in self.recipes if k in chosen)

    def plan(self,goals,initial=(),disabled=(),*,prune=True,max_states=MAX_STATES):
        semantic=type(goals) is Purpose
        if not semantic:goals=tuple(goals)
        initial=tuple(initial);disabled=frozenset(disabled)
        if (not semantic and not goals) or not disabled<=self.recipes.keys() or type(max_states) is not int or not 1<=max_states<=MAX_STATES:
            raise ValueError("goal or budget")
        seed=self.mask(initial)
        if semantic:
            if goals.target.source!=next(iter(self.facts.values())).source:
                raise ValueError("purpose source mismatch")
            # Do not prune by matching names: complementary rows may jointly
            # realize the purpose without either being a target-named fact.
            try:
                complete=_SemanticGate(self.facts,self.n,goals.required)
            except ValueError:
                # Preserve the prior FAIL behavior for a malformed manually
                # constructed Purpose whose required row widths are invalid.
                def complete(s):return False
            ids=tuple(k for k in self.recipes if k not in disabled)
        else:
            target=self.mask(goals)
            def complete(s):return not target&~s
            ids=self.cone(goals,initial,disabled) if prune else tuple(k for k in self.recipes if k not in disabled)
        # Forward reachability is a sound impossibility witness, not an optimal plan.
        cover=seed
        while True:
            nxt=cover
            for k in ids:
                a,b=self.masks[k]
                if not a&~cover:nxt|=b
            if nxt==cover:break
            cover=nxt
        if not complete(cover):return Plan("FAIL",None,(),0,len(ids),("semantic_demand",) if semantic else self.labels(target&~cover))
        heap=[(0,(),seed)];best={seed:(0,())};seen=0
        while heap:
            cost,path,s=heappop(heap)
            if best.get(s)!=(cost,path):continue
            if seen>=max_states:return Plan("HOLD",None,(),seen,len(ids))
            seen+=1
            if complete(s):return Plan("PASS",cost,path,seen,len(ids))
            for k in ids:
                a,b=self.masks[k]
                if a&~s or not b&~s:continue
                t=s|b;key=(cost+self.recipes[k].cost,path+(k,))
                if t not in best or key<best[t]:
                    best[t]=key;heappush(heap,(key[0],key[1],t))
        raise RuntimeError("reachability/search disagreement")

    def recognize_purpose(self,purpose,records,record):
        """Recover the minimum future state from actual materialized values."""
        if type(purpose) is not Purpose or purpose.target.source!=next(iter(self.facts.values())).source:
            raise ValueError("purpose source mismatch")
        self.validate(records,record)
        labels=tuple(sorted(records));a=_stack(self.facts,labels)
        d=decoder(a,purpose.required,self.n)
        if tuple(tuple(dot(c,tuple(row[j] for row in a)) for j in range(self.n)) for c in d)!=purpose.required:
            raise RuntimeError("purpose factorization")
        return Kernel.compile(d,len(a)).apply(_vec(records,labels))

    def _gate(self,old,new):
        if self.facts is not self._gate_facts:
            raise ValueError("network declarations changed; recompile")
        key=(tuple(sorted(old)),tuple(sorted(new)))
        g=self._image_gates.get(key)
        if g is None:
            g=_compile_image_gate(self.facts,self.n,*key)
            self._image_gates[key]=g
            if len(self._image_gates)>MAX_IMAGE_GATES:self._image_gates.popitem(last=False)
        else:self._image_gates.move_to_end(key)
        return g

    def _typed_records(self,records,record):
        if type(record) is not str or not record:raise ValueError("record id required")
        for k,x in records.items():
            if k not in self.facts or type(x) is not Encoded or x.view!=self.facts[k] or x.record!=record:
                raise ValueError("typed record mismatch")

    def validate(self,records,record):
        """Joint exact image consistency (not authentication); cached equations only."""
        self._typed_records(records,record)
        self._gate((),records).check(records)

    def _apply_checked(self,name,records,record,read):
        """Private continuation of a checked, owned record snapshot."""
        r=self.recipes[name]
        if any(k not in records for k in r.needs):raise ValueError("missing materialized prerequisites")
        if r.kind=="compute":
            flat=self.kernels[name].apply(_vec(records,r.needs)).fractions()
            supplied={};i=0
            for k in r.gives:
                j=i+len(self.facts[k].matrix)
                supplied[k]=Encoded(self.facts[k],record,Vector.from_values(flat[i:j]));i=j
        else:
            supplied=read(name,r.gives,record)
            if supplied is None:raise Unavailable(name)
            if not isinstance(supplied,dict) or set(supplied)!=set(r.gives):raise ValueError("incomplete actual read")
            supplied=dict(supplied)
            self._typed_records(supplied,record)
        for k,x in supplied.items():
            if k in records and (type(x) is not Encoded or x.view!=records[k].view or x.record!=record or
                                 x.value.fractions()!=records[k].value.fractions()):
                raise ValueError("changed retained fact")
        result=dict(records);result.update(supplied)
        if r.kind=="read":
            self._gate(records,set(supplied)-records.keys()).check(result)
        # Compute recipes were exactly factored at construction. A common
        # source of the old record is also a source of every computed output.
        return result

    def apply(self,name,records,record,read):
        """Atomic public one-recipe call; validate any supplied initial snapshot."""
        records=dict(records);self.validate(records,record)
        return self._apply_checked(name,records,record,read)

    def execute_order(self,order,records,record,read):
        """Execute a declared plan once, validating initial and new actual data.
        No cost-optimality assertion: order is supplied by caller (normally plan()).
        On exception, no partial result is returned; resolve() supports fallback.
        """
        records=dict(records);self.validate(records,record)
        for name in order:records=self._apply_checked(name,records,record,read)
        return records

    def resolve(self,goals,records,record,read,*,disabled=(),max_states=MAX_STATES):
        """Optimal conditional suffix after explicit unavailable recipe; no invented data.
        Cost is successful recipe cost; failed-attempt cost not modeled.
        Invalid/inconsistent data propagates as a refusal, not a retry.
        """
        records=dict(records);self.validate(records,record);goals=goals if type(goals) is Purpose else tuple(goals)
        block=set(disabled);executed=[];failed=[];cost=0;explored=0
        while True:
            p=self.plan(goals,records,block,max_states=max_states)
            explored+=p.explored
            if p.status!="PASS":return p.status,records,tuple(executed),tuple(failed),cost,explored
            for k in p.order:
                try:records=self._apply_checked(k,records,record,read)
                except Unavailable:
                    block.add(k);failed.append(k);break
                executed.append(k);cost+=self.recipes[k].cost
            else:return "PASS",records,tuple(executed),tuple(failed),cost,explored
