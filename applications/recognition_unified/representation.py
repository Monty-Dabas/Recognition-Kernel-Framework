"""RIP 0.1: typed finite representation adapters over the existing URE.
No alternative solver, learned relation, inferred unit, or quantum hardware.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from .engine import rows, basis, decoder, mv, dot
from .fast import Kernel, Vector
from applications.recognition_spectral.engine import rational

@dataclass(frozen=True)
class Axis:
    name: str
    unit: str
    def __post_init__(self):
        if not isinstance(self.name,str) or not self.name or not isinstance(self.unit,str) or not self.unit:
            raise ValueError("named coordinate and explicit unit required")

@dataclass(frozen=True)
class Schema:
    tag: str
    axes: tuple
    def __post_init__(self):
        if not isinstance(self.tag,str) or not self.tag or type(self.axes) is not tuple or not 1<=len(self.axes)<=64:
            raise ValueError("schema tag and 1..64 coordinates")
        if any(type(a) is not Axis for a in self.axes) or len({a.name for a in self.axes})!=len(self.axes):
            raise ValueError("unique typed axes required")

@dataclass(frozen=True)
class View:
    source: Schema
    target: Schema
    matrix: tuple
    def __post_init__(self):
        if type(self.source) is not Schema or type(self.target) is not Schema or len(self.source.axes)>32:
            raise ValueError("source schema 1..32")
        m=rows(self.matrix,len(self.source.axes))
        if len(m)!=len(self.target.axes):
            raise ValueError("output schema mismatch")
        for a,r in zip(self.target.axes,m,strict=True):
            if any(v and b.unit!=a.unit for v,b in zip(r,self.source.axes,strict=True)):
                raise ValueError("unit mismatch; explicit conversion required outside this contract")
        object.__setattr__(self,"matrix",m)
    def kernel(self):
        return Kernel.compile(self.matrix,len(self.source.axes))

@dataclass(frozen=True)
class Encoded:
    view: View
    record: str
    value: Vector
    def __post_init__(self):
        if type(self.view) is not View or type(self.record) is not str or not self.record or type(self.value) is not Vector or len(self.value.numerators)!=len(self.view.target.axes):
            raise ValueError("typed record or width")

@dataclass(frozen=True)
class Adapter:
    source: View
    target: View
    kernel: Kernel
    consistency: Kernel|None
    coefficients: tuple
    def apply(self,y):
        if type(y) is not Encoded or y.view!=self.source:
            raise ValueError("incompatible representation")
        if self.consistency is not None:
            z=self.consistency.apply(y.value)
            if any(a*z.denominator!=b*y.value.denominator for a,b in zip(y.value.numerators,z.numerators,strict=True)):
                raise ValueError("inconsistent representation record")
        return Encoded(self.target,y.record,self.kernel.apply(y.value))

def make_view(source,name,labels,matrix):
    return View(source,Schema(source.tag+"/"+name,tuple(labels)),tuple(tuple(r) for r in matrix))

def encode(view,record,values):
    return compile_encoder(view)(record,values)

def compile_encoder(view):
    if type(view) is not View:raise ValueError("view")
    k=view.kernel()
    def apply(record,values):
        v=values if type(values) is Vector else Vector.from_values(values)
        return Encoded(view,record,k.apply(v))
    return apply

def transfer(source,target):
    """Exact factorization of target through source, or a blind-target error.
    Reuses the repository's decoder (not another elimination routine).
    """
    if source.source!=target.source:raise ValueError("source schema mismatch")
    n=len(source.source.axes);s=source.matrix;t=target.matrix
    d=decoder(s,t,n)
    k=decoder(s,s,n)
    # Independent multiplication certificate: these are checked identities,
    # regardless of how elimination selects a dependent row.
    def product(a,b):return tuple(tuple(dot(r,c) for c in zip(*b)) for r in a)
    if product(d,s)!=t or product(k,s)!=s or product(k,k)!=k or len(basis(k,len(s)))!=len(basis(s,n)):
        raise RuntimeError("factorization / image certificate")
    # If the consistency decoder is the identity, every coordinate vector
    # is in the image. Skip a redundant online check, never a dependent one.
    identity=tuple(tuple(Q(i==j) for j in range(len(s))) for i in range(len(s)))
    return Adapter(source,target,Kernel.compile(d,len(s)),None if k==identity else Kernel.compile(k,len(s)),d)

def compose(before,after):
    if before.target!=after.source:raise ValueError("composition schema mismatch")
    return View(before.source,after.target,tuple(tuple(dot(r,c) for c in zip(*before.matrix)) for r in after.matrix))

def join(*encoded):
    if not encoded or any(type(y) is not Encoded for y in encoded):raise ValueError("nonempty typed join")
    first=encoded[0]
    if any(y.view.source!=first.view.source or y.record!=first.record for y in encoded):
        raise ValueError("different source or record")
    a=[];m=[];v=[]
    for j,y in enumerate(encoded):
        a.extend(Axis(f"{j}:{x.name}",x.unit) for x in y.view.target.axes)
        m.extend(y.view.matrix);v.extend(y.value.fractions())
    view=make_view(first.view.source,"joint:"+":".join(x.view.target.tag for x in encoded),a,m)
    x=Encoded(view,first.record,Vector.from_values(v))
    return transfer(view,view).apply(x) # joint image check, not authentication

def _unit(source):
    units={a.unit for a in source.axes}
    if len(units)!=1:raise ValueError("homogeneous units required")
    return next(iter(units))

def _row(n,i):return tuple(int(j==i) for j in range(n))
def _diff(n,i,j):return tuple(int(k==j)-int(k==i) for k in range(n))

def relational(source):
    return View(source,source,tuple(_row(len(source.axes),i) for i in range(len(source.axes))))

def network(source,edges,anchors=(),name="network"):
    """Oriented pair differences on a declared labeled graph; optional anchors."""
    u=_unit(source);n=len(source.axes);edges=tuple(edges);anchors=tuple(anchors)
    if any(type(i) is not int or not 0<=i<n for i in anchors) or len(set(anchors))!=len(anchors):
        raise ValueError("invalid anchor")
    if any(type(i) is not int or type(j) is not int or not 0<=i<n or not 0<=j<n or i==j for i,j in edges):
        raise ValueError("invalid edge")
    a=[Axis(f"anchor:{i}",u) for i in anchors]+[Axis(f"edge:{k}:{i}->{j}",u) for k,(i,j) in enumerate(edges)]
    m=[_row(n,i) for i in anchors]+[_diff(n,i,j) for i,j in edges]
    return make_view(source,name,a,m)

def geometric(source,anchored=True):
    """Oriented relative coordinates, not distances or a physical EMK metric."""
    return network(source,((0,j) for j in range(1,len(source.axes))),(0,) if anchored else (),name="geometric")

def temporal(source,anchored=True):
    """Ordered adjacent increments on the supplied ordered record axes."""
    return network(source,((i,i+1) for i in range(len(source.axes)-1)),(0,) if anchored else (),name="temporal")

def flow(source,edges):
    """Directed edge values -> incoming-minus-outgoing vertex totals.
    Source axes are independent edge quantities in the same unit.
    Parallel edges retained, no assumed physical conservation beyond incidence.
    """
    u=_unit(source);edges=tuple(edges)
    if len(edges)!=len(source.axes) or any(not isinstance(a,str) or not a or not isinstance(b,str) or not b or a==b for a,b in edges):
        raise ValueError("one declared edge per source axis")
    vertices=sorted({v for edge in edges for v in edge})
    return make_view(source,"flow",[Axis(v,u) for v in vertices],
        [tuple(int(v==b)-int(v==a) for a,b in edges) for v in vertices])

def spectral(source,indices=None):
    """Unnormalized exact Walsh-Hadamard coefficients (not physical Fourier frequencies)."""
    u=_unit(source);n=len(source.axes)
    if n&(n-1):raise ValueError("power-of-two source width")
    ix=tuple(range(n)) if indices is None else tuple(indices)
    if not ix or len(set(ix))!=len(ix) or any(type(i) is not int or not 0<=i<n for i in ix):raise ValueError("spectral index")
    return make_view(source,"walsh:"+",".join(map(str,ix)),[Axis(f"W{i}",u) for i in ix],
       [tuple((-1)**((i&j).bit_count()) for j in range(n)) for i in ix])

def minimal_task_view(target):
    """Select independent declared task rows (same units and meanings)."""
    retained=[];ix=[];n=len(target.source.axes)
    for i,r in enumerate(target.matrix):
        if len(basis(retained+[r],n))>len(retained):retained.append(r);ix.append(i)
    if not ix: # nonempty schema; one constant zero coordinate for an all-zero task
        retained=[target.matrix[0]];ix=[0]
    return make_view(target.source,"task:"+target.target.tag,[target.target.axes[i] for i in ix],retained)

def box_read(view,bounds):
    """Sharp extrema for a rectangular independent source uncertainty set."""
    b=tuple((rational(a),rational(z)) for a,z in bounds)
    if len(b)!=len(view.source.axes) or any(a>z for a,z in b):raise ValueError("invalid source box")
    return tuple((sum((c*(a if c>=0 else z) for c,(a,z) in zip(r,b)),Q(0)),
                  sum((c*(z if c>=0 else a) for c,(a,z) in zip(r,b)),Q(0))) for r in view.matrix)

def bound_gate(interval,threshold):
    lo,hi=map(rational,interval);t=rational(threshold)
    if lo>hi:raise ValueError("invalid interval")
    return "PASS" if lo>=t else "FAIL" if hi<t else "HOLD"

# REP-1 prepared continuation: use the existing forward basis/decoder,
# MR-05 backward closure, and URE compiled integer kernels.
from math import lcm
from collections.abc import Mapping
from types import MappingProxyType
from .engine import mul
from .typed import compile_graph


def _columns(a,width):
    """Transpose a matrix even when it has zero rows."""
    return tuple(tuple(row[j] for row in a) for j in range(width))


def _product(a,b,width):
    return tuple(tuple(dot(r,c) for c in _columns(b,width)) for r in a)


def _vector(x):
    return x if type(x) is Vector else Vector.from_values(x)


@dataclass(frozen=True)
class Prepared:
    """Compiled declared reachable, all-future quotient; trusted in-process API.

    State coordinates are internal, not a physical view or authenticated record.
    The only admitted initialization is prepare(u), or the zero prepared state.
    """
    input_schema: Schema
    output_schema: Schema
    reachable_rank: int
    rank: int
    minimum_rank: int
    preparation: Kernel
    observation: Kernel
    updates: MappingProxyType
    closure_history: tuple

    def prepare(self, values):
        return self.preparation.apply(_vector(values))

    def read(self, state):
        if type(state) is not Vector:
            raise ValueError("prepared state vector required")
        return self.observation.apply(state)

    def step(self, state, label, values):
        if type(state) is not Vector or len(state.numerators)!=self.rank:
            raise ValueError("prepared state width")
        if type(label) is not str or label not in self.updates:
            raise ValueError("undeclared prepared action")
        u=_vector(values)
        if len(u.numerators)!=len(self.input_schema.axes):
            raise ValueError("prepared input width")
        d=lcm(state.denominator,u.denominator)
        # Fuse the old state and new declared input into one exact kernel call.
        v=Vector(tuple(a*(d//state.denominator) for a in state.numerators)+
                 tuple(a*(d//u.denominator) for a in u.numerators),d)
        return self.updates[label].apply(v)


def compile_prepared(preparation, observation, actions, *, retained_view=None):
    """REP1-T1/T2 on finite rational typed port declarations.

    x0=B u0, x+=A[label] x+B u, y=O x. No arbitrary hidden initial
    state, implicit port, physical dynamics, or unverified algebra relation.
    A new action/coupling requires recompilation. Zero rank is legitimate.
    Optional retained_view is tested for exact present sufficiency and closure
    on the reachable subspace; its independent coordinates are then retained.
    With no view, use the minimum all-future observable quotient.
    """
    if type(preparation) is not View or type(observation) is not View:
        raise ValueError("typed preparation and observation required")
    state=preparation.target
    if observation.source!=state or len(state.axes)>32:
        raise ValueError("prepared state schema mismatch or dimension budget")
    if not isinstance(actions,Mapping) or not actions or len(actions)>32 or any(type(k) is not str or not k or
        type(a) is not View or a.source!=state or a.target!=state for k,a in actions.items()):
        raise ValueError("typed square action catalogue required")
    n=len(state.axes); p=len(preparation.source.axes); o=len(observation.target.axes)
    A={k:a.matrix for k,a in sorted(actions.items())}; B=preparation.matrix; O=observation.matrix
    # R is a row-list of basis vectors of the reachable state subspace.
    # R^T maps reachable coordinates into the original state.
    R=basis(_columns(B,p),n)
    while True:
        nxt=basis(R+tuple(mv(a,r) for a in A.values() for r in R),n)
        if len(nxt)==len(R):break
        R=nxt
    d=len(R); E=_columns(R,n)
    Br=_columns(decoder(R,_columns(B,p),n),d)
    Ar={k:_columns(decoder(R,tuple(mv(a,r) for r in R),n),d) for k,a in A.items()}
    Or=_product(O,E,d)
    if _product(E,Br,p)!=B or any(_product(E,Ar[k],d)!=_product(a,E,d) for k,a in A.items()):
        raise RuntimeError("prepared reachability factorization")
    # Actual MR-05 one-node future closure; no second observation solver.
    g=compile_graph({"prepared":d},{"prepared":Or},
                    {k:("prepared","prepared",a) for k,a in Ar.items()})
    q=g["basis"]["prepared"]; minimum=len(q)
    if retained_view is not None:
        if type(retained_view) is not View or retained_view.source!=state:
            raise ValueError("retained prepared view schema mismatch")
        q=basis(_product(retained_view.matrix,E,d),d)
    m=len(q)
    bq=_product(q,Br,p)
    try:
        oq=decoder(q,Or,d)
        aq={k:decoder(q,_product(q,a,d),d) for k,a in Ar.items()}
    except ValueError as exc:
        if retained_view is None:raise RuntimeError("minimum prepared closure failure") from exc
        raise ValueError("retained prepared view is blind or not future-closed") from exc
    if _product(oq,q,d)!=Or or any(_product(aq[k],q,d)!=_product(q,a,d) for k,a in Ar.items()):
        raise RuntimeError("prepared future factorization")
    return Prepared(preparation.source,observation.target,d,m,minimum,
                    Kernel.compile(bq,p),Kernel.compile(oq,m),
                    MappingProxyType({k:Kernel.compile(tuple(a+b for a,b in zip(aq[k],bq,strict=True)),m+p)
                                      for k in aq}),
                    tuple(h["prepared"] for h in g["history"]))
