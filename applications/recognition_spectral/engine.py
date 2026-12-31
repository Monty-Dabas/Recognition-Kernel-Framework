"""Recognition Spectral Engine: exact finite rational spectral contracts."""
from dataclasses import dataclass
from fractions import Fraction as F
from collections import defaultdict

ZERO = (F(0), F(0))
ONE = (F(1), F(0))
QUARTER = (ONE, (F(0), F(-1)), (F(-1), F(0)), (F(0), F(1)))


def rational(x):
    if isinstance(x, bool) or not isinstance(x, (int, str, F)):
        raise ValueError("use exact integer, decimal string or Fraction, not float")
    return F(x)


def integer(x):
    if type(x) is not int:
        raise ValueError("integer lattice index required")
    return x


def mul(a, b):
    return (a[0]*b[0]-a[1]*b[1], a[0]*b[1]+a[1]*b[0])


def phase_power(u, n):
    n = integer(n)
    a, b = map(rational, u)
    if a*a+b*b != 1:
        raise ValueError("phase must lie on rational unit circle")
    v = (a, b if n >= 0 else -b)
    n = abs(n)
    out = ONE
    while n:
        if n & 1:
            out = mul(out, v)
        n >>= 1
        if n:
            v = mul(v, v)
    return out


def window(q, center, i):
    q = rational(q)
    if not 0 < q <= 1:
        raise ValueError("window base must satisfy 0 < q <= 1")
    return q ** (integer(i)-integer(center))**2


@dataclass(frozen=True)
class Sample:
    index: int
    measured: F
    background: F = F(0)
    radius: F = F(0)  # bound for error of the signed difference


@dataclass(frozen=True)
class Sparse:
    retained: tuple
    omitted_mass: F
    input_radius: F
    source_terms: int
    grouped_terms: int

    @property
    def error(self):
        return self.omitted_mass+self.input_radius

    def at(self, u):
        phase_power(u, 0)
        real = imag = F(0)
        for i, a in self.retained:
            c, s = phase_power(u, i)
            real += a*c
            imag += a*s
        return real, imag


def prepare(samples, *, q=1, center=0, budget=0):
    """Budget bounds discarded nominal mass only; input noise is additional."""
    q, center, budget = rational(q), integer(center), rational(budget)
    window(q, center, center)
    if budget < 0:
        raise ValueError("nonnegative discard budget required")
    grouped = defaultdict(lambda: [F(0), F(0)])
    count = 0
    for s in samples:
        i = integer(s.index)
        r = rational(s.radius)
        if r < 0:
            raise ValueError("radius must be nonnegative")
        grouped[i][0] += rational(s.measured)-rational(s.background)
        grouped[i][1] += r
        count += 1
    weighted = []
    noise = F(0)
    for i, (a, r) in grouped.items():
        w = window(q, center, i)
        weighted.append((i, w*a))
        noise += w*r
    weighted.sort(key=lambda t: (abs(t[1]), t[0]))
    skipped = F(0)
    retained = []
    for i, a in weighted:
        if skipped+abs(a) <= budget:
            skipped += abs(a)
        else:
            retained.append((i, a))
    return Sparse(tuple(sorted(retained)), skipped, noise, count, len(grouped))


@dataclass(frozen=True)
class Bank:
    indices: tuple
    phases: tuple
    rows: tuple       # only independent original rows
    reconstruction: tuple

    @property
    def rank(self):
        return len(self.rows)

    def recognize(self, weighted_values):
        v = tuple(map(rational, weighted_values))
        if len(v) != len(self.indices):
            raise ValueError("fixed support must match compiled bank")
        return tuple(sum((a*b for a,b in zip(row,v)), F(0)) for row in self.rows)

    def reconstruct(self, channels):
        c = tuple(map(rational, channels))
        if len(c) != self.rank:
            raise ValueError("wrong channel count")
        flat = [sum((a*b for a,b in zip(row,c)), F(0)) for row in self.reconstruction]
        return tuple(zip(flat[::2], flat[1::2]))


def compile_bank(indices, phases):
    """Minimum exact additive Q-channel bank for weighted samples on fixed support."""
    idx = tuple(integer(i) for i in indices)
    if len(set(idx)) != len(idx):
        raise ValueError("duplicate support index")
    phases = tuple(tuple(map(rational, u)) for u in phases)
    original = []
    for u in phases:
        phase_power(u, 0)
        values = [phase_power(u, i) for i in idx]
        original.extend(tuple(v[j] for v in values) for j in range(2))
    basis, echelon, recipes = [], [], []
    for row in original:
        x = list(row)
        coeff = [F(0)]*len(basis)
        for pivot, e, rep in echelon:
            a = x[pivot]
            x = [v-a*w for v,w in zip(x,e)]
            for j,b in enumerate(rep):
                coeff[j] += a*b
        if any(x):
            pivot = next(j for j,v in enumerate(x) if v)
            p = x[pivot]
            echelon.append((pivot, tuple(v/p for v in x),
                            tuple(-v/p for v in coeff)+(1/p,)))
            basis.append(row)
            recipes.append((F(0),)*(len(basis)-1)+(F(1),))
        else:
            recipes.append(tuple(coeff))
    recipes = tuple(r+(F(0),)*(len(basis)-len(r)) for r in recipes)
    return Bank(idx, phases, tuple(basis), recipes)
