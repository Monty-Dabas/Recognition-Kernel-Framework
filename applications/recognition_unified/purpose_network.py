"""PDRC v0.1: finite typed, proof-carrying operator-network selection.
A static record, declared read/compute catalogue, positive additive costs.
No inferred physical source, arbitrary code execution or autonomous goals.
"""
from dataclasses import dataclass
from heapq import heappush, heappop
from types import MappingProxyType
from .representation import View, Encoded
from .engine import decoder, dot
from .fast import Kernel, Vector
from .typed import compile_graph

MAX_STATES=200_000
MAX_FACTS=64
MAX_RECIPES=128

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


def compile_purpose(target,world_actions=None):
    if type(target) is not View:raise ValueError("typed purpose target")
    actions={} if world_actions is None else dict(world_actions)
    if len(actions)>32 or any(type(k) is not str or not k or type(v) is not View or
            v.source!=target.source or v.target!=target.source for k,v in actions.items()):
        raise ValueError("typed mandatory world actions")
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
            def complete(s):
                try:decoder(_stack(self.facts,self.labels(s)),goals.required,self.n)
                except ValueError:return False
                return True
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

    def validate(self,records,record):
        """Joint exact image consistency (not authentication)."""
        if type(record) is not str or not record:raise ValueError("record id required")
        for k,x in records.items():
            if k not in self.facts or type(x) is not Encoded or x.view!=self.facts[k] or x.record!=record:
                raise ValueError("typed record mismatch")
        labels=tuple(sorted(records));a=_stack(self.facts,labels)
        y=_vec(records,labels)
        d=decoder(a,a,self.n)
        if Kernel.compile(d,len(a)).apply(y).fractions()!=y.fractions():
            raise ValueError("inconsistent source record")

    def apply(self,name,records,record,read):
        """Atomic one-recipe execution; external read returns actual Encoded data."""
        r=self.recipes[name]
        self.validate(records,record)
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
        for k,x in supplied.items():
            if k in records and (type(x) is not Encoded or x.view!=records[k].view or x.record!=record or
                                 x.value.fractions()!=records[k].value.fractions()):
                raise ValueError("changed retained fact")
        result=dict(records);result.update(supplied);self.validate(result,record)
        return result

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
                try:records=self.apply(k,records,record,read)
                except Unavailable:
                    block.add(k);failed.append(k);break
                executed.append(k);cost+=self.recipes[k].cost
            else:return "PASS",records,tuple(executed),tuple(failed),cost,explored
