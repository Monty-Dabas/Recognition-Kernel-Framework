"""NSB1 nonlinear recognition: exact rational polynomial observables.

Additive, prediction-only adapter. Not a physical stability/authorization gate.
No truncation in the exact trajectory compiler.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations
from math import comb

MAX_DEGREE = 12
MAX_VARIABLES = 64
MAX_TERMS = 4096
MAX_CATALOGUE = 12
MAX_RANK = 512
MAX_PRODUCTS = 200_000


class Hold(ValueError):
    """Exact certification exceeded its declared finite resource/model boundary."""


def q(value):
    if type(value) not in (int, str, Q):
        raise ValueError("exact rational input required")
    return Q(value)


def poly(data, n, cap=MAX_DEGREE):
    if type(n) is not int or not 1 <= n <= MAX_VARIABLES:
        raise ValueError("variable count")
    if type(cap) is not int or not 0 <= cap <= MAX_DEGREE:
        raise ValueError("degree cap")
    out = {}
    for exp, coeff in data.items():
        if (not isinstance(exp, tuple) or len(exp) != n
                or any(type(e) is not int or e < 0 for e in exp)):
            raise ValueError("invalid monomial")
        c = q(coeff)
        if c:
            if sum(exp) > cap:
                raise Hold("degree exceeds declared exact carrier")
            out[exp] = c
    if len(out) > MAX_TERMS:
        raise Hold("term budget")
    return out


def add_scaled(p, v, c):
    for e, a in v.items():
        z = p.get(e, Q(0)) + c*a
        if z:
            p[e] = z
        else:
            p.pop(e, None)
    if len(p) > MAX_TERMS:
        raise Hold("term budget")


def product(p, v, cap, truncate=False):
    if len(p)*len(v) > MAX_PRODUCTS:
        raise Hold("product budget")
    out = {}
    for a, c in p.items():
        for b, d in v.items():
            e = tuple(i+j for i, j in zip(a, b, strict=True))
            if sum(e) > cap:
                if truncate:
                    continue
                # Conservative refusal even if other terms could cancel.
                raise Hold("degree overflow; no exact trajectory claim")
            z = out.get(e, Q(0)) + c*d
            if z:
                out[e] = z
            else:
                out.pop(e, None)
            if len(out) > MAX_TERMS:
                raise Hold("term budget")
    return out


def substitute(p, action, n, cap, *, truncate=False):
    """Exact substitution, or explicit formal fixed-point truncation only."""
    if truncate and any(a.get((0,)*n, 0) for a in action):
        raise ValueError("formal jet requires common fixed point zero")
    out = {}
    for exp, c in p.items():
        term = {(0,)*n: c}
        for i, power in enumerate(exp):
            for _ in range(power):
                term = product(term, action[i], cap, truncate)
        add_scaled(out, term, Q(1))
    return out


def evaluate(p, state):
    result = Q(0)
    for exp, c in p.items():
        v = c
        for x, e in zip(state, exp, strict=True):
            if e:
                v *= x**e
        result += v
    return result


def marker_bank(action, n, order):
    """NSB1 T2: marked nonlinear coefficients in a declared finite jet.

    Input is a supplied polynomial model, not observed/evaluated black-box data.
    Absent terms are zero only because the model is declared complete.
    The zero-fixed-point assumption is checked.
    """
    if type(order) is not int or not 1 <= order <= MAX_DEGREE:
        raise ValueError("jet order")
    action = tuple(poly(p, n) for p in action)
    if len(action) != n or any(p.get((0,)*n, 0) for p in action):
        raise ValueError("common fixed point required")
    count = n*(comb(n+order, order)-n-1)
    if count > MAX_TERMS:
        raise Hold("marker bank budget")
    # Sparse storage of all nonzero coordinate markers with degree 2..order.
    return {"count": count,
            "linear": tuple(tuple(p.get(tuple(int(j == k) for k in range(n)), Q(0))
                                  for j in range(n)) for p in action),
            "nonlinear": tuple(tuple(sorted((e,c) for e,c in p.items()
                                             if 2 <= sum(e) <= order))
                               for p in action)}


class Span:
    """Sparse exact row-echelon bank, with original-row decoder witnesses."""
    def __init__(self, originals=()):
        self.bank = {}
        self.originals = []
        for p in originals:
            self.insert(p)

    def reduce(self, p):
        r = dict(p)
        weights = {}
        for pivot, (b, representation) in sorted(self.bank.items()):
            a = r.get(pivot, Q(0))
            if a:
                add_scaled(r, b, -a)
                add_scaled(weights, representation, a)
        return r, weights

    def insert(self, p):
        r, used = self.reduce(p)
        if not r:
            return False
        if len(self.originals) >= MAX_RANK:
            raise Hold("rank budget")
        pivot = min(r)
        v = r[pivot]
        rep = {i: -c/v for i,c in used.items()}
        rep[len(self.originals)] = 1/v
        self.bank[pivot] = ({e:c/v for e,c in r.items()}, rep)
        self.originals.append(dict(p))
        return True

    def decoder(self, p):
        r, c = self.reduce(p)
        if r:
            raise ValueError("target blind")
        return tuple(sorted(c.items()))


def freeze(p):
    return tuple(sorted(p.items()))


def apply_rows(rows, z):
    return tuple(sum((c*z[i] for i,c in row), Q(0)) for row in rows)


@dataclass(frozen=True)
class ExactPlan:
    n: int
    cap: int
    basis: tuple
    outputs: tuple
    updates: tuple

    @property
    def rank(self):
        return len(self.basis)

    def encode(self, state):
        state = tuple(map(q, state))
        if len(state) != self.n:
            raise ValueError("state width")
        return tuple(evaluate(dict(p), state) for p in self.basis)

    def _state(self, z):
        z = tuple(map(q, z))
        if len(z) != self.rank:
            raise ValueError("retained width")
        return z

    def advance(self, z, label):
        z = self._state(z)
        for name, rows in self.updates:
            if label == name:
                return apply_rows(rows, z)
        raise ValueError("undeclared action")

    def read(self, z):
        return apply_rows(self.outputs, self._state(z))


def compile_exact(n, targets, actions, cap=MAX_DEGREE):
    """All-word exact polynomial output closure; raises Hold on overflow.

    Minimal rank among polynomial-feature encodings with linear
    updates and linear reads. No claim for arbitrary nonlinear decoders.
    No truncated approximation may reach ExactPlan.
    """
    targets = tuple(poly(p, n, cap) for p in targets)
    if not targets or not actions:
        raise ValueError("nonempty targets/actions required")
    norm = {}
    for label, action in actions.items():
        if not isinstance(label, str) or not label:
            raise ValueError("action label")
        a = tuple(poly(p,n,cap) for p in action)
        if len(a) != n:
            raise ValueError("action width")
        norm[label] = a
    span = Span(targets)
    i = 0
    while i < len(span.originals):
        p = span.originals[i]
        for a in norm.values():
            span.insert(substitute(p, a, n, cap))
        i += 1
    updates = tuple((label, tuple(span.decoder(substitute(p, a, n, cap))
                                  for p in span.originals))
                    for label,a in sorted(norm.items()))
    return ExactPlan(n, cap, tuple(map(freeze, span.originals)),
                     tuple(span.decoder(p) for p in targets), updates)


def sensor_repair(plan, installed, catalogue):
    """Minimum positive-cost subset in a small polynomial-measurement catalogue.

    Tests polynomial identity, not nonlinear inversion or noisy realizability.
    Return chosen indices and unrestricted independent additional-feature count.
    The caller must authenticate and calibrate actual features independently.
    """
    targets = tuple(dict(p) for p in plan.basis)
    base = tuple(poly(p, plan.n, plan.cap) for p in installed)
    offers = tuple((poly(p, plan.n, plan.cap), q(cost))
                   for p,cost in catalogue)
    if len(offers) > MAX_CATALOGUE or any(c <= 0 for _,c in offers):
        raise ValueError("catalogue budget/positive cost")
    deficit = len(Span(base+targets).originals)-len(Span(base).originals)
    best = None
    for size in range(len(offers)+1):
        for ids in combinations(range(len(offers)), size):
            key = (sum((offers[i][1] for i in ids), Q(0)), size, ids)
            if best is not None and key >= best:
                continue
            s = Span(base+tuple(offers[i][0] for i in ids))
            if all(not s.reduce(t)[0] for t in targets):
                best = key
    return {"unrestricted_extra": deficit,
            "chosen": None if best is None else best[2],
            "cost": None if best is None else best[0]}


def quartic_energy(z, z2, k):
    """NSB1 T3: E=(z''+3 k z²)/4, for calibrated z=q²."""
    z, z2, k = map(q, (z,z2,k))
    if z < 0 or k < 0 or z2+2*k*z*z < 0:
        raise ValueError("inconsistent calibrated quartic data")
    return (z2+3*k*z*z)/4


def quartic_parameter(z, z1, z2, *, crossing_sixth=None):
    """Exact parameter reconstruction; reject singular observations.

    Crossing input requires z=z'=0, z''>0 and a supplied sixth derivative.
    This is a conditional identity, not a general noisy estimator.
    """
    z,z1,z2 = map(q, (z,z1,z2))
    if z > 0 and crossing_sixth is None:
        k = (z1*z1-2*z*z2)/(4*z**3)
    elif z == 0 and z1 == 0 and z2 > 0 and crossing_sixth is not None:
        k = -q(crossing_sixth)/(18*z2*z2)
    else:
        raise ValueError("singular or inconsistent observation")
    if k < 0:
        raise ValueError("outside declared k>=0 model")
    return k


def response_curvature_2d(eigenvalues, gradients, probe, response):
    """NSB2 T4: recover calibrated H, cubic tensor, curvature at one point.

    Eigenvalues and lab-coordinate gradients are supplied, not inferred.
    The single vector probe provides two scalar components. Simple positive
    spectrum, Hessian model and exact calibrated data are required.
    """
    h1,h2 = map(q,eigenvalues)
    g = tuple(tuple(map(q,r)) for r in gradients)
    vx,vy = map(q,probe)
    ux,uy = map(q,response)
    if h1<=0 or h2<=0 or h1==h2 or len(g)!=2 or any(len(r)!=2 for r in g):
        raise ValueError("positive simple spectrum and two gradients required")
    length = vx*vx+vy*vy
    if not length:
        raise ValueError("nonzero calibrated probe required")
    a=(vx*ux+vy*uy)/length
    b=(-vy*ux+vx*uy)/length
    c=h1+h2-a
    # Orthogonal basis v, w=(-vy,vx), both of norm sqrt(length).
    H00=(a*vx*vx-2*b*vx*vy+c*vy*vy)/length
    H01=((a-c)*vx*vy+b*(vx*vx-vy*vy))/length
    H11=(a*vy*vy+2*b*vx*vy+c*vx*vx)/length
    delta=H00*H11-H01*H01
    if delta!=h1*h2:
        raise ValueError("probe contradicts declared spectrum")
    rows=[]
    rhs=[]
    for h,other,grad in ((h1,h2,g[0]),(h2,h1,g[1])):
        p0,p1,p2=(H00-other)/(h-other),H01/(h-other),(H11-other)/(h-other)
        rows.extend(({0:p0,1:2*p1,2:p2},{1:p0,2:2*p1,3:p2}))
        rhs.extend(grad)
    span=Span()
    for row in rows:
        if not span.insert({i:v for i,v in row.items() if v}):
            raise ValueError("cubic reconstruction singular")
    p,r,s,t=apply_rows(tuple(span.decoder({i:Q(1)}) for i in range(4)),rhs)
    det=H00*(r*t-s*s)-H01*(p*t-r*s)+H11*(p*s-r*r)
    return {"H":(H00,H01,H11),"cubic":(p,r,s,t),
            "curvature":-det/(4*delta*delta)}
