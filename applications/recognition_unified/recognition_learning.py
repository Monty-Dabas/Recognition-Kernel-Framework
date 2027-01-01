"""NRLE v0.1: exact binary-cut recognition learning (finite typed schema)."""
from fractions import Fraction as Q
from itertools import combinations


def subsets(items):
    items = tuple(items)
    for k in range(len(items)+1):
        yield from combinations(items, k)


def active(bits, cut):
    return tuple(j for j in cut if bits[j])


class RecognitionLedger:
    """Store independent anchored moments, not joint examples or redundant marginals."""
    def __init__(self, dimension, classes, cuts):
        if dimension < 1 or classes < 2:
            raise ValueError("need positive dimension and at least two classes")
        self.dimension, self.classes = dimension, classes
        self.cuts = tuple(sorted(set(tuple(sorted(s)) for s in cuts) | {()}, key=lambda x: (len(x), x)))
        if any(len(set(s)) != len(s) or any(j < 0 or j >= dimension for j in s) for s in self.cuts):
            raise ValueError("invalid cut")
        self.supports = tuple(sorted({t for s in self.cuts for t in subsets(s)}, key=lambda x: (len(x), x)))
        self.moments = {t: [0]*classes for t in self.supports}

    @property
    def scalar_slots(self):
        return len(self.supports)*self.classes

    def _check(self, bits):
        if len(bits) != self.dimension or any(b not in (0, 1) for b in bits):
            raise ValueError("expected binary record")

    def learn(self, bits, label):
        self._check(bits)
        if not isinstance(label, int) or not 0 <= label < self.classes:
            raise ValueError("invalid class")
        changed = 0
        for t, counts in self.moments.items():
            if all(bits[j] for j in t):
                counts[label] += 1
                changed += 1
        return changed

    def extend(self, records):
        for bits, label in records:
            self.learn(bits, label)
        return self

    def merge(self, other):
        if (self.dimension, self.classes, self.cuts) != (other.dimension, other.classes, other.cuts):
            raise ValueError("typed schema mismatch")
        out = RecognitionLedger(self.dimension, self.classes, self.cuts)
        for t in self.supports:
            out.moments[t] = [a+b for a,b in zip(self.moments[t],other.moments[t])]
        return out

    def counts(self, bits, cut):
        self._check(bits)
        cut = tuple(cut)
        if cut not in self.cuts:
            raise ValueError("cut outside frozen schema")
        p = active(bits, cut)
        z = tuple(j for j in cut if not bits[j])
        result = [0]*self.classes
        for u in subsets(z):
            sign = (-1)**len(u)
            for c, value in enumerate(self.moments[tuple(sorted(p+u))]):
                result[c] += sign*value
        return tuple(result)

    def probabilities(self, bits, cut):
        return probabilities(self.counts(bits, cut))


class MarginalLedger:
    """Matched conventional histogram: materialize every declared cell."""
    def __init__(self, dimension, classes, cuts):
        from itertools import product
        self.classes = classes
        self.cuts = tuple(sorted(set(cuts) | {()},key=lambda x:(len(x),x)))
        self.cells = {(s,b): [0]*classes for s in self.cuts for b in product((0,1), repeat=len(s))}
    @property
    def scalar_slots(self):
        return self.classes*len(self.cells)
    def learn(self, bits, label):
        for s in self.cuts:
            self.cells[s,tuple(bits[j] for j in s)][label] += 1
    def extend(self, records):
        for bits,label in records:
            self.learn(bits,label)
        return self
    def counts(self,bits,cut):
        return tuple(self.cells[tuple(cut),tuple(bits[j] for j in cut)])
    def probabilities(self,bits,cut):
        return probabilities(self.counts(bits,cut))


def probabilities(counts):
    """One virtual record per class, declared estimator, not a distribution assumption."""
    total = sum(counts)+len(counts)
    return tuple(Q(n+1,total) for n in counts)


def decision(p):
    return max(range(len(p)), key=lambda i: (p[i],-i))


def brier(p,y):
    return sum((v-int(i == y))**2 for i,v in enumerate(p))


def choose_role(successes, n, prior=None, strength=0):
    """Prior is a rate per common role; exact tie order; all rewards in [0,1]."""
    if n < 0 or strength < 0 or any(not 0 <= s <= n for s in successes):
        raise ValueError("invalid evidence")
    if prior is None:
        prior = [Q(0)]*len(successes)
    if len(prior) != len(successes) or any(not 0 <= p <= 1 for p in prior):
        raise ValueError("invalid prior")
    return max(range(len(successes)),key=lambda i:(Q(successes[i])+strength*prior[i],-i))


def reliability(successes,n,prior,strength):
    if n+strength <= 0:
        raise ValueError("no evidence")
    return (Q(successes)+strength*prior)/(n+strength)
