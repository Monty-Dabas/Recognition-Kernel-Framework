"""NRLE v0.5: NJC/F00-E typed operators and exact exponential residual learning."""
from dataclasses import dataclass
from fractions import Fraction as Q
from native_curvature_learning import exp_coefficients,interval_add,interval_scale,interval_mul

def j_reflect(z):
    """J(z)=iota conjugate(z), in the original real two-coordinate plane."""
    x,y=map(Q,z)
    return y,x

def j_exp(z,t=1,order=6):
    """Certified enclosure of exp(tJ)z = C z + S iota conjugate(z)."""
    z=tuple(map(Q,z)); j=j_reflect(z)
    r=exp_coefficients(0,1,t,order)
    if r["status"]!="PASS":return r
    return {**r,"value":tuple(interval_add(interval_scale(r["C"],x),
                                            interval_scale(r["S"],y)) for x,y in zip(z,j))}

def sheet_phase(a,xi,t=1,order=6):
    """F00-E commuting central scalar phase times sheet involution.
    Return real/imaginary 2x2 interval matrices in the complexified carrier.
    The central imaginary unit here does NOT act as the original plane R.
    """
    h=exp_coefficients(0,a,t,order);p=exp_coefficients(xi,0,t,order)
    if h["status"]!="PASS" or p["status"]!="PASS":return {"status":"HOLD"}
    phase=(p["C"],interval_scale(p["S"],-Q(xi)))
    mat=((h["C"],interval_scale(h["S"],Q(a))),
         (interval_scale(h["S"],Q(a)),h["C"]))
    return {"status":"PASS","real":tuple(tuple(interval_mul(phase[0],v) for v in row) for row in mat),
            "imag":tuple(tuple(interval_mul(phase[1],v) for v in row) for row in mat)}

def marked_cut_change(omega,t=1,order=6):
    """SGC stationary relative return J(t)=exp(t*omega*R)J(0).
    In this 2D real carrier J(0) is the swap and G=omega R anticommutes
    with it. This signed rotation is NOT the dissipative learning update.
    """
    omega=Q(omega)
    e=exp_coefficients(omega,0,t,order)
    if e["status"]!="PASS":return e
    s=interval_scale(e["S"],omega)
    return {**e,"cut":((interval_scale(s,-1),e["C"]),(e["C"],s)),
            "generator":((Q(0),-omega),(omega,Q(0)))}

def _rate(a,b):
    if type(a) is not int or type(b) is not int or not 0<a<b:
        raise ValueError("require integer 0<a<b")
    return Q(a,b)

def _simplex(p):
    p=tuple(map(Q,p))
    if len(p)<2 or any(v<0 for v in p) or sum(p)!=1:
        raise ValueError("invalid probability simplex")
    return p

def restore_pair(z,r):
    """P_+ + r P_-: exact bounded exponential at exp(-lambda*t)=r."""
    x,y=map(Q,z); r=Q(r)
    if not 0<r<=1:raise ValueError("invalid retention factor")
    jx,jy=j_reflect((x,y))
    return ((x+jx+r*(x-jx))/2,(y+jy+r*(y-jy))/2)

def restore_label(p,label,a=3,b=4):
    """Anchor each class at its one-hot target, with J pair (p,2q-p).
    The second leg is a signed comparison coordinate, not a probability.
    """
    p=_simplex(p);r=_rate(a,b)
    if type(label) is not int or not 0<=label<len(p):raise ValueError("invalid label")
    return tuple(restore_pair((v,2*int(j==label)-v),r)[0] for j,v in enumerate(p))

@dataclass(frozen=True)
class Block:
    """Exact affine memory (A p + w)/B. Bound to the same class alphabet."""
    A:int
    B:int
    w:tuple
    def __post_init__(self):
        if (type(self.A) is not int or type(self.B) is not int or not 0<self.A<=self.B
            or len(self.w)<2 or any(type(v) is not int or v<0 for v in self.w)
            or sum(self.w)!=self.B-self.A):
            raise ValueError("invalid affine block")
    def then(self,later):
        """First self, THEN later. Noncommutative chronological composition."""
        if len(self.w)!=len(later.w):raise ValueError("class alphabet mismatch")
        return Block(later.A*self.A,later.B*self.B,
                     tuple(later.A*x+self.B*y for x,y in zip(self.w,later.w)))
    def apply(self,p):
        p=_simplex(p)
        if len(p)!=len(self.w):raise ValueError("class alphabet mismatch")
        return tuple((self.A*x+w)/self.B for x,w in zip(p,self.w))

def make_block(labels,classes,a=3,b=4):
    """One reverse sparse visit per label, not C Fraction updates per event.
    Weights (b-a)*a^(m-1-i)*b^i; exact integer arithmetic.
    """
    _rate(a,b)
    if type(classes) is not int or classes<2:raise ValueError("invalid alphabet")
    labels=tuple(labels);m=len(labels);w=[0]*classes
    if m:
        weight=(b-a)*b**(m-1)
        for i in range(m-1,-1,-1):
            j=labels[i]
            if type(j) is not int or not 0<=j<classes:raise ValueError("invalid label")
            w[j]+=weight
            if i:weight=weight//b*a
    return Block(a**m,b**m,tuple(w))

def update_leaves(initial,events,a=3,b=4):
    """Frozen routing: update only the leaves touched by each observed label.
    events are (tuple of unique leaf indices, label), in chronological order.
    No test labels or raw-feature history retained in block summaries.
    """
    if not initial:raise ValueError("empty leaf bank")
    c=len(initial[0]);groups=[[] for _ in initial]
    for sig,label in events:
        if not sig or len(set(sig))!=len(sig) or any(type(i) is not int or not 0<=i<len(initial) for i in sig):
            raise ValueError("invalid frozen route")
        for i in sig:groups[i].append(label)
    return tuple(make_block(g,c,a,b).apply(p) for p,g in zip(initial,groups))

def predict(s,bank):
    return tuple(sum((bank[i][j] for i in s),Q(0))/len(s) for j in range(len(bank[0])))
