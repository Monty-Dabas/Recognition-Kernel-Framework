"""NGRE v0.1: exact RC-1 pooled IDS graph return on a rational rank-two block.

The input slope, comparison policy, target and number of returns are declared.
Transport alone is an isometry; the pool is a separate lossy observation.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from .ngre_sources import entropy_gates_v5 as eg
from .ngre_sources import ugd1_numerals as ugd


def exact(x):
    if type(x) not in (int, str, F):
        raise ValueError("exact rational required")
    return F(x)


def count(n):
    if type(n) is not int or not 0 <= n <= 100_000:
        raise ValueError("declared step budget")
    return n


def mul(a, b):
    """Gaussian integer product: representation of I,R with R^2=-I."""
    x, y = a
    u, v = b
    return x*u-y*v, x*v+y*u


def power(a, n):
    result = (1, 0)
    while n:
        if n & 1:
            result = mul(result, a)
        n >>= 1
        if n:
            a = mul(a, a)
    return result


@dataclass(frozen=True)
class Return:
    slope: F

    def __post_init__(self):
        object.__setattr__(self, "slope", exact(self.slope))

    @property
    def ratio(self):
        """Squared contraction, not an assumed exponential constant."""
        t = self.slope
        return 1/(1+t*t)

    @property
    def curvature(self):
        """RC-1 D=(I-W)^*(I-W)=d I, not spacetime curvature."""
        return 4*(1-self.ratio)

    @property
    def rotation(self):
        t, k = self.slope, self.ratio
        return ((k*(1-t*t), -2*k*t), (2*k*t, k*(1-t*t)))

    @property
    def matrix(self):
        t, k = self.slope, self.ratio
        return ((k, -k*t), (k*t, k))

    def jump(self, vector, n):
        """Exact full final residue; intermediate trajectory is not returned."""
        n = count(n)
        x, y = tuple(map(exact, vector))
        p, q = self.slope.numerator, self.slope.denominator
        if n == 0 or p == 0:
            return x, y
        a, b = power((q, p), n)
        f = F(q**n, (q*q+p*p)**n)
        return (f*(a*x-b*y), f*(b*x+a*y))

    def residual_sq(self, vector, n):
        n = count(n)
        x, y = tuple(map(exact, vector))
        return (x*x+y*y)*self.ratio**n

    def first_certified(self, vector, error, max_steps):
        """Minimum n with ||M^n r|| <= error; HOLD if budget insufficient.

        This certifies the norm rule, not the earliest actual signed score crossing.
        """
        limit = count(max_steps)
        e = exact(error)
        if e < 0:
            raise ValueError("negative error")
        x, y = tuple(map(exact, vector))
        initial = x*x+y*y
        if initial <= e*e:
            return 0
        if e == 0 or self.ratio == 1:
            return None
        def enough(n):
            return initial*self.ratio**n <= e*e
        lo, hi = 0, min(1, limit)
        while hi < limit and not enough(hi):
            lo, hi = hi, min(2*hi, limit)
        if not enough(hi):
            return None
        while hi-lo > 1:
            mid = (lo+hi)//2
            if enough(mid):
                hi = mid
            else:
                lo = mid
        return hi


def ugd_mark(n):
    """Full strict stored state of n sequential +1 event marks, one scale.

    This is a count of pooling events, not an encoding of the rational vector.
    No reassociation of arbitrary UGD carry addition is performed.
    """
    n = count(n)
    return ugd.Numeral({0: (0, int(n > 0))}, max(0, n-1), K=4)


def gate_packet(before=None, after=None):
    p = eg.example()
    if before is not None:
        p["before"] = before
    if after is not None:
        p["after"] = after
    return p


def gate_decision(model, a, b, spec, residue, max_steps):
    """EG-v5 fixed-sector, robust AND decision with bounded residue noise.

    The caller supplies actual drives within declared rails; the first residual
    coordinate perturbs the score. No additional error is allowed in this pilot.
    Gate evaluates all original five checks on the original packet.
    """
    cert = eg.evaluate(model)
    if cert["status"] != "PASS_MODEL":
        return {"status": "HOLD", "reason": "gate model refused"}
    a, b = exact(a), exact(b)
    L, B, C, rails, threshold, margin, error, branch = eg.read_model(model)
    if not all(any(lo <= z <= hi for lo, hi in rails) for z in (a, b)):
        return {"status": "HOLD", "reason": "drive outside rails"}
    n = spec.first_certified(residue, error, max_steps)
    if n is None:
        return {"status": "HOLD", "reason": "uncertified residual"}
    r = spec.jump(residue, n)
    score = eg.event(L, B, C, a, b)["score"] + r[0]
    if score >= threshold+margin:
        bit = 1
    elif score <= threshold-margin:
        bit = 0
    else:
        return {"status": "HOLD", "reason": "insufficient observed margin"}
    m = ugd_mark(n)
    return {"status": "PASS_MODEL", "bit": bit, "steps": n,
            "score": score, "residue": r, "squared_bound": spec.residual_sq(residue, n),
            "ugd_digit": m.digits[0], "ugd_ledger": m.ledger,
            "ugd_total": m.total_seam(), "gate_digest": cert["model_sha256"]}


def tvsp_source(mu=1, reverse=False):
    """TET-T4/T5 actual source at (s,v)=(0,0), using its H0 pairing.

    F_sv=-[H0^-1 H_s,H0^-1 H_v]/4.  The marked response is chosen
    to be F_sv, not inferred from the letters TVSP or a physical clock.
    In H0-orthogonal equal-length basis e=(1,0), f=(-1/3,2/3),
    F_sv e = (-5 mu^2/108) f.  Reverse comparison order flips sign.
    """
    mu=exact(mu)
    if abs(mu)>5 or type(reverse) is not bool:
        raise ValueError("TET patch or order")
    Hinv=((F(5,9),F(-1,9)),(F(-1,9),F(2,9)))
    Hs=((F(0),mu),(mu,F(0)))
    Hv=((mu,F(0)),(F(0),F(0)))
    def compose(A,B):
        return tuple(tuple(sum(A[i][k]*B[k][j] for k in range(2)) for j in range(2)) for i in range(2))
    C,D=compose(Hinv,Hs),compose(Hinv,Hv)
    CD,DC=compose(C,D),compose(D,C)
    sign=-1 if not reverse else 1
    curvature=tuple(tuple(sign*(CD[i][j]-DC[i][j])/4 for j in range(2)) for i in range(2))
    x,y=curvature[0][0],curvature[1][0]
    # (x,y) = (x+y/2)e + (3y/2)f
    return Return(3*y/2),curvature,(x+y/2,3*y/2)
