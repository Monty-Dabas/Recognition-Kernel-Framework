"""Exact finite collision-rescaled harmonic information and Poisson bounds."""
from collections import defaultdict
from fractions import Fraction as F
from .engine import rational, integer, phase_power


def _mass(samples):
    labels=set()
    groups=defaultdict(F)
    diagonal=F(0)
    for label,u,w in samples:
        if not isinstance(label,str) or not label or label in labels:
            raise ValueError("unique declared nonempty label required")
        labels.add(label)
        u=tuple(map(rational,u))
        phase_power(u,0)
        w=rational(w)
        if w<0:
            raise ValueError("nonnegative mass required")
        diagonal+=w*w
        if w:
            groups[u]+=w
    mass=sum(groups.values(),F(0))
    if not mass:
        raise ValueError("positive total mass required")
    return dict(groups),mass,diagonal,len(labels)


def harmonic(groups,m):
    x=y=F(0)
    for u,w in groups.items():
        a,b=phase_power(u,m)
        x+=w*a
        y+=w*b
    return x*x+y*y


def report(samples,r,*,order=8,threshold=1):
    """Exact all-harmonic rational variance, two-sided Shannon and scale bounds.

    Threshold concerns collision-rescaled smoothed Shannon deficit only.
    No floating logarithm is needed, and HOLD is a genuine outcome.
    """
    r,threshold,order=rational(r),rational(threshold),integer(order)
    if not 0<r<1 or threshold<0 or order<0:
        raise ValueError("0<r<1, nonnegative threshold and order required")
    groups,M,D,n=_mass(samples)
    wrapped=sum((w*w for w in groups.values()),F(0))
    s=r*r
    q=F(0)
    for (a,b),w in groups.items():
        for (c,d),z in groups.items():
            cos=a*c+b*d
            q+=w*z*(s*cos-s*s)/(1-2*s*cos+s*s)
    if q<0:
        raise ArithmeticError("negative exact harmonic variance")
    truncated=sum((s**m*harmonic(groups,m) for m in range(1,order+1)),F(0))
    tail=M*M*s**(order+1)/(1-s)
    if not truncated<=q<=truncated+tail:
        raise ArithmeticError("harmonic tail disagreement")
    lo=(1-r)/(1+r)
    hi=1/lo
    normalized=(q/(hi*M*M),q/(lo*M*M))
    scaled=(q/(hi*D),q/(lo*D))
    verdict="PASS" if scaled[1]<=threshold else "FAIL" if scaled[0]>threshold else "HOLD"
    first=harmonic(groups,1)
    return {"labels":n,"phase_classes":len(groups),"mass":M,"label_collision":D/(M*M),
            "wrapped_collision":wrapped/(M*M),"first_normalized_sq":first/(M*M),
            "first_collision_ratio":first/D,"all_harmonic_weighted_energy":q,
            "truncated":truncated,"tail_upper":tail,
            "shannon_deficit_interval":normalized,"collision_scaled_interval":scaled,
            "threshold":threshold,"status":verdict}
