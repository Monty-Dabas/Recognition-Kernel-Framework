"""RSE finite multi-grid alias certificates and exact minimum-channel recovery.

The two grids see signed real rational coefficients on a declared finite lattice.
No floating roots of unity, prime distribution or asymptotic assumptions.
"""
from collections import defaultdict, deque
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import gcd
from .engine import integer, rational


def modulus(m):
    m = integer(m)
    if m < 1:
        raise ValueError("positive integer modulus required")
    return m


def interval_rank(length, m, n):
    """Exact two-grid rank on any consecutive interval of declared length."""
    length = integer(length)
    if length < 0:
        raise ValueError("nonnegative support length required")
    m,n = modulus(m),modulus(n)
    return min(length,m+n-gcd(m,n))


def fold(values, m):
    """Signed aggregate at occupied residue classes; omitted zero bins are exact."""
    m = modulus(m)
    sums = defaultdict(F)
    for i,a in values:
        sums[integer(i)%m] += rational(a)
    return dict(sorted(sums.items()))


def energy(bins):
    return sum((rational(a)**2 for a in bins.values()),F(0))


@dataclass(frozen=True)
class GridPlan:
    indices: tuple
    moduli: tuple
    edges: tuple
    vertices: tuple
    components: tuple
    omitted_roots: tuple
    peel: tuple
    inverse_energy_factor: object

    @property
    def rank(self):
        return len(self.vertices)-len(self.components)

    @property
    def injective(self):
        return self.rank==len(self.indices)

    @property
    def channels(self):
        roots=set(self.omitted_roots)
        return tuple(v for v in self.vertices if v not in roots)

    def observe(self, values):
        values=tuple(map(rational,values))
        if len(values)!=len(self.indices):
            raise ValueError("declared support length mismatch")
        out={v:F(0) for v in self.vertices}
        for (a,b),x in zip(self.edges,values):
            out[a]+=x
            out[b]+=x
        return out

    def _validated(self,bins):
        if set(bins)!=set(self.vertices):
            raise ValueError("exact declared occupied-bin keys required")
        out={v:rational(x) for v,x in bins.items()}
        for component in self.components:
            if sum((out[v] if v[0]==0 else -out[v] for v in component),F(0)):
                raise ValueError("inconsistent component totals")
        return out

    def encode(self,bins):
        """Rank-minimal additive channels for the TWO GRID OBSERVATIONS."""
        out=self._validated(bins)
        return tuple(out[v] for v in self.channels)

    def decode(self,channels):
        channels=tuple(map(rational,channels))
        if len(channels)!=self.rank:
            raise ValueError("wrong channel count")
        out=dict(zip(self.channels,channels))
        for component,root in zip(self.components,self.omitted_roots):
            signed=sum((out[v] if v[0]==0 else -out[v] for v in component if v!=root),F(0))
            out[root]=-signed if root[0]==0 else signed
        return self._validated(out)

    def recover(self,bins):
        """Exact original coefficient recovery only on a forest support."""
        if not self.injective:
            raise ValueError("non-injective grid observation: do not infer pointwise zero")
        bins=self._validated(bins)
        out=[F(0)]*len(self.indices)
        for edge,leaf,other in self.peel:
            a=bins[leaf]
            out[edge]=a
            bins[leaf]=F(0)
            bins[other]-=a
        if any(bins.values()):
            raise ValueError("inconsistent residue sums")
        return tuple(out)

    def certify(self,bins):
        """Exact absolute scale and zero gate for a complete observed bin vector."""
        out=self._validated(bins)
        e=energy(out)
        verdict=("CERTIFIED_ZERO" if self.injective else "BLIND_ZERO_POSSIBLE") if not e else "NONZERO"
        sqbound=None if self.inverse_energy_factor is None else self.inverse_energy_factor*e
        # Every coefficient vector producing these observations has the same DC.
        dc=sum((a for v,a in out.items() if v[0]==0),F(0))
        return {"status":verdict,"observed_energy":e,"coefficient_energy_upper":sqbound,
                "dc":dc,"rank":self.rank,"nullity":len(self.indices)-self.rank}


def compile_pair(indices,m,n):
    """Bipartite multigraph on occupied residue classes; edge labels are indices."""
    m,n=modulus(m),modulus(n)
    idx=tuple(integer(i) for i in indices)
    if len(idx)!=len(set(idx)):
        raise ValueError("duplicate declared support index; group first")
    edges=tuple(((0,i%m),(1,i%n)) for i in idx)
    incident=defaultdict(list)
    for j,(a,b) in enumerate(edges):
        incident[a].append(j)
        incident[b].append(j)
    vertices=tuple(sorted(incident))
    # Connected components; each row dependency is one signed component total.
    component_of={}
    components=[]
    for v in vertices:
        if v in component_of:
            continue
        stack=[v]
        component_of[v]=len(components)
        component=[]
        while stack:
            a=stack.pop()
            component.append(a)
            for j in incident[a]:
                x,y=edges[j]
                b=y if a==x else x
                if b not in component_of:
                    component_of[b]=component_of[a]
                    stack.append(b)
        components.append(tuple(sorted(component)))
    # Linear leaf peeling after deterministic vertex ordering. Parallel edges
    # are distinct and correctly survive as a two-edge cycle.
    active=[True]*len(edges)
    degree={v:len(incident[v]) for v in vertices}
    size={v:1 for v in vertices}
    queue=deque(v for v in vertices if degree[v]==1)
    peel=[]
    factor=0
    while queue:
        leaf=queue.popleft()
        if degree[leaf]!=1:
            continue
        j=next(j for j in incident[leaf] if active[j])
        x,y=edges[j]
        other=y if x==leaf else x
        csize=len(components[component_of[leaf]])
        factor+=min(size[leaf],csize-size[leaf])
        size[other]+=size[leaf]
        active[j]=False
        peel.append((j,leaf,other))
        degree[leaf]-=1
        degree[other]-=1
        if degree[other]==1:
            queue.append(other)
    return GridPlan(idx,(m,n),edges,vertices,tuple(components),
                    tuple(c[0] for c in components),tuple(peel),
                    factor if len(peel)==len(edges) else None)


def select_pair(indices,candidates):
    """Exhaustive finite candidate menu: max rank then min occupied bins."""
    idx=tuple(indices)
    menu=sorted(set(map(modulus,candidates)))
    if len(menu)<2:
        raise ValueError("at least two distinct candidate moduli required")
    return min((compile_pair(idx,m,n) for m,n in combinations(menu,2)),
               key=lambda p:(-p.rank,len(p.vertices),sum(p.moduli),p.moduli))


def scale_gate(dc,mass,tolerance):
    """Diagnostic relative residual and independently absolute acceptance gate."""
    dc,mass,tolerance=map(rational,(dc,mass,tolerance))
    if mass<0 or abs(dc)>mass or tolerance<0:
        raise ValueError("invalid absolute mass or tolerance")
    return {"absolute":abs(dc),"relative":abs(dc)/mass if mass else F(0),
            "pass_absolute":abs(dc)<=tolerance}
