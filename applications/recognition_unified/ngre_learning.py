"""Exact binary-feature sufficient statistics for NGRE coupled equilibrium."""
from fractions import Fraction as F
from itertools import combinations
from .ngre_coupled import NormalPlan, mm, tr, mat, mv, dot


def bank(d,cuts):
    if type(d) is not int or not 1<=d<=12:raise ValueError("binary feature budget")
    supports={0}
    for cut in cuts:
        cut=tuple(cut)
        if len(set(cut))!=len(cut) or any(type(i) is not int or not 0<=i<d for i in cut):
            raise ValueError("bad cut")
        for k in range(len(cut)+1):
            for s in combinations(cut,k):
                supports.add(sum(1<<j for j in s))
    return tuple(sorted(supports,key=lambda s:(s.bit_count(),s)))


class MomentFit:
    """Keep class-feature moments and unlabelled union moments, not examples."""
    def __init__(self,d,classes,cuts):
        if type(classes) is not int or not 2<=classes<=32:raise ValueError("classes")
        self.d=d;self.classes=classes;self.supports=bank(d,cuts)
        if len(self.supports)>128:raise ValueError("dense Gram budget")
        self.unions=tuple(sorted({i|j for i in self.supports for j in self.supports}))
        self.total={u:0 for u in self.unions}
        self.byclass={s:[0]*classes for s in self.supports}
        self.cache={}

    def mask(self,bits):
        bits=tuple(bits)
        if len(bits)!=self.d or any(type(b) is not int or b not in (0,1) for b in bits):
            raise ValueError("expected exact binary input")
        return sum(b<<j for j,b in enumerate(bits))

    def learn(self,bits,label):
        if type(label) is not int or not 0<=label<self.classes:raise ValueError("class")
        mask=self.mask(bits)
        if mask not in self.cache:
            self.cache[mask]=(tuple(u for u in self.unions if u&mask==u),
                              tuple(s for s in self.supports if s&mask==s))
        unions,features=self.cache[mask]
        for u in unions:self.total[u]+=1
        for s in features:self.byclass[s][label]+=1
        return self

    def extend(self,records):
        for x,y in records:self.learn(x,y)
        return self

    def merge(self,other):
        if not isinstance(other,MomentFit) or (self.d,self.classes,self.supports)!=(other.d,other.classes,other.supports):
            raise ValueError("schema mismatch")
        # A full-support family is itself downward closed; recover from masks.
        cuts=tuple(tuple(j for j in range(self.d) if mask&(1<<j)) for mask in self.supports)
        m=MomentFit(self.d,self.classes,cuts)
        m.total={u:self.total[u]+other.total[u] for u in self.unions}
        m.byclass={s:[a+b for a,b in zip(self.byclass[s],other.byclass[s],strict=True)] for s in self.supports}
        return m

    @property
    def scalar_slots(self):
        return len(self.unions)+self.classes*len(self.supports)

    def feature(self,bits):
        mask=self.mask(bits)
        return tuple(int(mask&s==s) for s in self.supports)

    def statistics(self):
        G=tuple(tuple(self.total[i|j] for j in self.supports) for i in self.supports)
        H=tuple(tuple(self.byclass[s]) for s in self.supports)
        return G,H

    def equilibrium(self):
        G,H=self.statistics()
        plan=NormalPlan.compile(G)
        W=plan.limit_many(H)
        # one-hot labels give ||Y||_F²=n; normal equation gives optimum loss.
        loss=F(self.total[0])-sum(dot(a,b) for a,b in zip(W,H,strict=True))
        if loss<0:raise RuntimeError("invalid loss")
        return W,plan,loss

    def scores(self,bits,W):
        return mv(tr(W),self.feature(bits))


def decision(scores):
    return max(range(len(scores)),key=lambda i:(scores[i],-i))


class CompiledScores:
    """Lossless integer readout of learned rational coefficients.

    A single positive denominator preserves cross-class ordering and exact
    scores. It is not a new UGD arithmetic backend.
    """
    def __init__(self,model,W):
        from math import lcm
        self.model=model
        self.den=lcm(*(q.denominator for row in W for q in row))
        self.rows=tuple(tuple(int(q*self.den) for q in row) for row in W)
        self.cache={}

    def numerators(self,bits):
        mask=self.model.mask(bits)
        if mask not in self.cache:
            self.cache[mask]=tuple(i for i,s in enumerate(self.model.supports) if s&mask==s)
        out=[0]*self.model.classes
        for i in self.cache[mask]:
            for j,a in enumerate(self.rows[i]):out[j]+=a
        return tuple(out)

    def exact_scores(self,bits):
        return tuple(F(x,self.den) for x in self.numerators(bits))

    def predict(self,bits):
        return decision(self.numerators(bits))


class MarginGate:
    """EG-v5-inspired multiclass readout guard; not the original binary device.

    Quantize each rational weight to a nearest integer / scale, including
    ties deterministically. For k active binary features the score error is
    at most k/(2*scale) per class. Strict top gap > k/scale certifies a
    unique exact argmax. Otherwise HOLD and use the exact backend if desired.
    """
    def __init__(self,model,W,scale):
        if type(scale) is not int or scale<1:raise ValueError("positive integer scale")
        self.model=model;self.scale=scale
        self.rows=tuple(tuple(round(w*scale) for w in row) for row in W)
        self.cache={}

    def read(self,bits):
        mask=self.model.mask(bits)
        if mask not in self.cache:
            self.cache[mask]=tuple(i for i,s in enumerate(self.model.supports) if s&mask==s)
        active=self.cache[mask]
        values=[0]*self.model.classes
        for i in active:
            for j,a in enumerate(self.rows[i]):values[j]+=a
        best=decision(values)
        gap=values[best]-max(v for j,v in enumerate(values) if j!=best)
        # Integer units: error at most k/2 for each score.
        return ("PASS",best) if gap>len(active) else ("HOLD",None)
