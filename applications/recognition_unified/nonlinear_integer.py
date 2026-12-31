"""URE nonlinear v0.3 sparse exact integer data plane.
Compile only from declared rational rows. No change to v0.1/v0.2 gates.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from math import gcd, lcm
from .nonlinear import q, Hold


@dataclass(frozen=True,slots=True)
class IntVector:
    numerator: tuple
    denominator: int

    @staticmethod
    def make(p,d=1):
        p=tuple(p)
        if type(d) is not int or d<=0 or any(type(x) is not int for x in p):
            raise ValueError("integer numerator and positive denominator required")
        return _normalized(p,d)

    @staticmethod
    def from_exact(values):
        values=tuple(map(q,values))
        d=lcm(*(x.denominator for x in values))
        return _normalized(tuple(x.numerator*(d//x.denominator) for x in values),d)

    def exact(self):
        d=self.denominator
        return tuple(Q(x) for x in self.numerator) if d==1 else tuple(Q(x,d) for x in self.numerator)

    def select(self,indices):
        return _normalized(tuple(self.numerator[i] for i in indices),self.denominator)

    def prefix(self,n):
        return _normalized(self.numerator[:n],self.denominator)

    def join(self,other):
        a,b=self.denominator,other.denominator
        if a==b:
            return _normalized(self.numerator+other.numerator,a)
        d=lcm(a,b)
        return _normalized(tuple(x*(d//a) for x in self.numerator)+
                           tuple(x*(d//b) for x in other.numerator),d)


def _normalized(p,d):
    if d!=1:
        g=gcd(d,*p)
        if g>1:
            p=tuple(x//g for x in p);d//=g
    return IntVector(p,d)


@dataclass(frozen=True,slots=True)
class IntegerKernel:
    width: int
    denominator: int
    rows: tuple
    gather: tuple | None

    @classmethod
    def compile(cls,rows,width):
        if type(width) is not int or width<0:
            raise ValueError("kernel input width")
        clean=[];d=1
        for row in rows:
            r={}
            for i,c in row:
                if type(i) is not int or not 0<=i<width:
                    raise ValueError("kernel column")
                c=q(c)
                r[i]=r.get(i,Q(0))+c
            r=tuple((i,c) for i,c in sorted(r.items()) if c)
            for _,c in r:
                d=lcm(d,c.denominator)
            clean.append(r)
        integer=tuple(tuple((i,c.numerator*(d//c.denominator)) for i,c in row)
                      for row in clean)
        gather=None
        if d==1 and all(not row or (len(row)==1 and abs(row[0][1])==1) for row in integer):
            gather=tuple((row[0][0],row[0][1]) if row else (-1,0) for row in integer)
        return cls(width,d,integer,gather)

    def apply(self,v):
        if not isinstance(v,IntVector) or len(v.numerator)!=self.width:
            raise ValueError("kernel width")
        x=v.numerator
        if self.gather is not None:
            p=tuple(x[i] if c==1 else -x[i] if c==-1 else 0 for i,c in self.gather)
        else:
            p=tuple(sum(c*x[i] for i,c in row) for row in self.rows)
        return _normalized(p,self.denominator*v.denominator)


@dataclass(frozen=True,slots=True)
class FastBank:
    owner: object
    depth: int
    values: IntVector
    epoch: int=0


@dataclass(frozen=True,slots=True)
class FastRecipe:
    owner: object
    source: object
    consistency: IntegerKernel
    decoder: IntegerKernel


@dataclass(frozen=True,slots=True)
class FastTicket:
    before: FastBank
    recipe: FastRecipe

    @property
    def chosen(self):
        return self.recipe.source.chosen

    @property
    def cost(self):
        return self.recipe.source.cost

    @property
    def extra_rank(self):
        return self.recipe.source.extra_rank


@dataclass(frozen=True,slots=True)
class FastAdaptive:
    source: object
    outputs: tuple
    updates: tuple

    @classmethod
    def compile(cls,plan):
        outputs=tuple(IntegerKernel.compile(plan.outputs,width) for width in plan.layers)
        updates=[]
        for label,rows in plan.updates:
            next_depth=dict(plan.successors)[label]
            updates.append((label,tuple(None if d<0 else
                (d,IntegerKernel.compile(rows[:plan.width(d)],width))
                for d,width in zip(next_depth,plan.layers,strict=True))))
        return cls(plan,outputs,tuple(updates))

    def _check(self,b):
        if not isinstance(b,FastBank) or b.owner is not self or len(b.values.numerator)!=self.source.width(b.depth) or type(b.epoch) is not int or b.epoch<0:
            raise ValueError("foreign or malformed fast bank")
        return b.values

    def encode(self,state,depth=0):
        old=self.source.encode(state,depth)
        return FastBank(self,depth,IntVector.from_exact(old.values))

    def read_integer(self,b):
        v=self._check(b)
        return self.outputs[b.depth].apply(v)

    def read(self,b):
        return self.read_integer(b).exact()

    def advance(self,b,label):
        v=self._check(b)
        actions=dict(self.updates)
        if label not in actions:
            raise ValueError("undeclared action")
        step=actions[label][b.depth]
        if step is None:
            raise Hold("next visible bank is not determined")
        depth,k=step
        return FastBank(self,depth,k.apply(v),b.epoch+1)

    def drop(self,b,depth):
        v=self._check(b)
        width=self.source.width(depth)
        if width>len(v.numerator):
            raise Hold("missing observations; repair required")
        return FastBank(self,depth,v.prefix(width),b.epoch)

    def compile_repair(self,before_depth,depth,catalogue):
        r=self.source.compile_repair(before_depth,depth,catalogue)
        w=len(r.independent)
        return FastRecipe(self,r,IntegerKernel.compile(r.consistency,w),
                          IntegerKernel.compile(r.decoder,w))

    def bind_repair(self,b,recipe):
        self._check(b)
        if not isinstance(recipe,FastRecipe) or recipe.owner is not self or recipe.source.before_depth!=b.depth:
            raise ValueError("recipe not bound to current plan/layer")
        return FastTicket(b,recipe)

    def plan_repair(self,b,depth,catalogue):
        return self.bind_repair(b,self.compile_repair(b.depth,depth,catalogue))

    def complete_repair(self,b,ticket,readings):
        old=self._check(b)
        if not isinstance(ticket,FastTicket) or ticket.before is not b or ticket.recipe.owner is not self:
            raise ValueError("stale or foreign repair ticket")
        r=ticket.recipe.source
        if r.before_depth!=b.depth:
            raise ValueError("foreign recipe")
        new=IntVector.from_exact(readings)
        if len(new.numerator)!=len(r.chosen):
            raise ValueError("selected measurement width")
        received=old.join(new)
        independent=received.select(r.independent)
        if ticket.recipe.consistency.apply(independent)!=received:
            raise ValueError("inconsistent exact observations")
        return FastBank(self,r.depth,ticket.recipe.decoder.apply(independent),b.epoch)


@dataclass(frozen=True,slots=True)
class FastMemory:
    source: object
    updates: tuple

    @classmethod
    def compile(cls,plan):
        w=plan.cut_width+plan.memory_rank
        return cls(plan,tuple((label,IntegerKernel.compile(rows,w)) for label,rows in plan.updates))

    def seed(self,visible):
        return IntVector.from_exact(self.source.seed(visible))

    def encode(self,full):
        return IntVector.from_exact(self.source.encode(full))

    def advance(self,z,label):
        k=dict(self.updates).get(label)
        if k is None:
            raise ValueError("undeclared action")
        return k.apply(z)

    def read(self,z):
        if len(z.numerator)!=self.source.cut_width+self.source.memory_rank:
            raise ValueError("memory state width")
        return z.prefix(self.source.cut_width).exact()
