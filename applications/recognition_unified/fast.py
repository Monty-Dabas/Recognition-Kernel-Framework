"""URE 1.1 exact sparse integer execution; immutable snapshot of a trusted v1 contract."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import gcd,lcm
from types import MappingProxyType
from .engine import compile_contract
from applications.recognition_spectral.engine import rational

@dataclass(frozen=True)
class Vector:
    numerators: tuple[int,...]
    denominator: int
    def __post_init__(self):
        if type(self.numerators) is not tuple or any(type(v) is not int for v in self.numerators) or type(self.denominator) is not int or self.denominator<=0:
            raise ValueError("invalid integer vector")
    @staticmethod
    def from_values(values):
        q=tuple(x if type(x) is F else rational(x) for x in values)
        d=lcm(*(x.denominator for x in q))
        return normalize(tuple(x.numerator*(d//x.denominator) for x in q),d)
    def fractions(self):return tuple(F(v,self.denominator) for v in self.numerators)
def normalize(n,d):
    g=gcd(d,*n)
    return Vector(tuple(x//g for x in n),d//g)
@dataclass(frozen=True)
class Kernel:
    width:int
    scale:int
    coefficients:tuple
    @staticmethod
    def compile(A,width):
        A=tuple(tuple(rational(x) for x in row) for row in A)
        if any(len(r)!=width for r in A):raise ValueError("row width")
        d=lcm(*(v.denominator for r in A for v in r))
        return Kernel(width,d,tuple(tuple((i,v.numerator*(d//v.denominator)) for i,v in enumerate(r) if v) for r in A))
    def apply(self,x):
        if not isinstance(x,Vector) or len(x.numerators)!=self.width:raise ValueError("vector width")
        a=x.numerators
        n=tuple(sum(c*a[j] for j,c in row) for row in self.coefficients)
        return normalize(n,self.scale*x.denominator)

class Session:
    """Only compile from source declarations; no untrusted certificate deserialization."""
    __slots__=("_status","_rank","_width","_independent","_consistency","_decode","_read","_updates","_locked")
    def __setattr__(self,k,v):
        if getattr(self,"_locked",False):raise AttributeError("compiled session is immutable")
        object.__setattr__(self,k,v)
    def __init__(self,n,S,E,actions,catalogue,limits):
        m=compile_contract(n,S,E,actions,catalogue,limits)
        self._status=m["status"];self._rank=m["memory_rank"]
        self._width=0 if m["acquisition"] is None else len(m["acquisition"])
        self._independent=m["independent"]
        self._consistency=None if m["consistency"] is None else Kernel.compile(m["consistency"],len(self._independent))
        self._decode=None if m["decode"] is None else Kernel.compile(m["decode"],self._width)
        self._read=Kernel.compile(m["read"],self._rank)
        self._updates=MappingProxyType({k:Kernel.compile(a,self._rank) for k,a in m["update"].items()})
        self._locked=True
    @property
    def status(self):return self._status
    @property
    def rank(self):return self._rank
    def _require(self):
        if self._status!="PASS":raise ValueError("contract not certified PASS")
    def acquire(self,y):
        self._require()
        y=Vector.from_values(y)
        if len(y.numerators)!=self._width:raise ValueError("observation width")
        # Compare rational vectors by cross multiplication, not representation equality.
        z=normalize(tuple(y.numerators[i] for i in self._independent),y.denominator)
        r=self._consistency.apply(z)
        if any(a*r.denominator!=b*y.denominator for a,b in zip(y.numerators,r.numerators,strict=True)):
            raise ValueError("inconsistent exact observations")
        return self._decode.apply(y)
    def advance(self,z,action):
        self._require()
        if action not in self._updates:raise ValueError("undeclared action")
        return self._updates[action].apply(z)
    def read(self,z):
        self._require()
        return self._read.apply(z).fractions()
