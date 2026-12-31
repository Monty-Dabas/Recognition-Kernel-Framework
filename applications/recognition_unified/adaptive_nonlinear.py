"""URE nonlinear v0.2: adaptive exact polynomial cut, return and memory.
Prediction/diagnostic only; v0.1 and URE action admission are unchanged.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations

from .nonlinear import (Hold, MAX_DEGREE, MAX_CATALOGUE, Span, add_scaled,
                        apply_rows, evaluate, freeze, poly, q, substitute)

MAX_ADAPTIVE_RANK = 64
MAX_ACTIONS = 8


def dot(p, r):
    return sum((c*r.get(i, 0) for i,c in p.items()), Q(0))


def _residual(p, bank, norms):
    out = dict(p)
    for b,norm in zip(bank, norms, strict=True):
        c = dot(out,b)/norm
        if c:
            add_scaled(out,b,-c)
    return out


def _orth_add(p, bank, norms):
    r = _residual(p,bank,norms)
    if not r:
        return False
    if len(bank) >= MAX_ADAPTIVE_RANK:
        raise Hold("adaptive rank budget")
    bank.append(r)
    norms.append(dot(r,r))
    return True


def _decode(p,bank,norms):
    if _residual(p,bank,norms):
        raise Hold("incomplete exact closure")
    return tuple((i,c) for i,(b,g) in enumerate(zip(bank,norms,strict=True))
                 if (c:=dot(p,b)/g))


@dataclass(frozen=True)
class Bank:
    plan: object
    depth: int
    values: tuple
    epoch: int = 0


@dataclass(frozen=True)
class RepairRecipe:
    plan: object
    before_depth: int
    depth: int
    chosen: tuple
    cost: Q
    extra_rank: int
    independent: tuple
    consistency: tuple
    decoder: tuple


@dataclass(frozen=True)
class Repair:
    before: Bank
    recipe: RepairRecipe

    @property
    def chosen(self):
        return self.recipe.chosen

    @property
    def cost(self):
        return self.recipe.cost

    @property
    def extra_rank(self):
        return self.recipe.extra_rank


@dataclass(frozen=True)
class AdaptivePlan:
    n: int
    cap: int
    basis: tuple
    norms: tuple
    layers: tuple
    outputs: tuple
    updates: tuple
    # For each label and old layer, largest fully recoverable new layer.
    successors: tuple

    @property
    def rank(self):
        return len(self.basis)

    @property
    def defect_ranks(self):
        return tuple(b-a for a,b in zip(self.layers,self.layers[1:]))+(0,)

    def width(self,depth):
        if type(depth) is not int or not 0<=depth<len(self.layers):
            raise ValueError("invalid layer")
        return self.layers[depth]

    def _check(self,bank):
        if (not isinstance(bank,Bank) or bank.plan is not self
                or len(bank.values)!=self.width(bank.depth)
                or type(bank.epoch) is not int or bank.epoch<0):
            raise ValueError("bank not bound to this plan")
        return tuple(map(q,bank.values))

    def encode(self,state,depth=0):
        x=tuple(map(q,state))
        if len(x)!=self.n:
            raise ValueError("state width")
        return Bank(self,depth,tuple(evaluate(dict(p),x)
                                     for p in self.basis[:self.width(depth)]))

    def read(self,bank):
        return apply_rows(self.outputs,self._check(bank))

    def drop(self,bank,depth):
        """Explicit horizon reduction; never an all-future equivalence claim."""
        v=self._check(bank)
        if self.width(depth)>len(v):
            raise Hold("missing observations; repair required")
        return Bank(self,depth,v[:self.width(depth)],bank.epoch)

    def advance(self,bank,label):
        """Exact prediction; HOLD instead of fabricating a missing feature."""
        values=self._check(bank)
        successors=dict(self.successors)
        if label not in successors:
            raise ValueError("undeclared action")
        depth=successors[label][bank.depth]
        if depth<0:
            raise Hold("next visible bank is not determined")
        rows=dict(self.updates)[label][:self.width(depth)]
        return Bank(self,depth,apply_rows(rows,values),bank.epoch+1)

    def compile_repair(self,before_depth,depth,catalogue):
        """Reusable exact catalogue recipe, independent of measured values."""
        before_width=self.width(before_depth)
        target=tuple(self.basis[:self.width(depth)])
        base=tuple(self.basis[:before_width])
        if self.width(depth)<before_width:
            raise ValueError("use explicit drop for a smaller horizon")
        offers=tuple((freeze(poly(p,self.n,self.cap)),q(c)) for p,c in catalogue)
        if len(offers)>MAX_CATALOGUE or any(c<=0 for _,c in offers):
            raise ValueError("catalogue budget/positive costs")
        best=None
        for k in range(len(offers)+1):
            for ids in combinations(range(len(offers)),k):
                key=(sum((offers[i][1] for i in ids),Q(0)),k,ids)
                if best is not None and key>=best:
                    continue
                s=Span(dict(p) for p in base+tuple(offers[i][0] for i in ids))
                if all(not s.reduce(dict(p))[0] for p in target):
                    best=key
        if best is None:
            raise Hold("catalogue cannot repair target cut")
        observations=base+tuple(offers[i][0] for i in best[2])
        span=Span();independent=[]
        for i,p in enumerate(observations):
            if span.insert(dict(p)):
                independent.append(i)
        consistency=tuple(span.decoder(dict(p)) for p in observations)
        decoder=tuple(span.decoder(dict(p)) for p in target)
        return RepairRecipe(self,before_depth,depth,best[2],best[0],
                            len(target)-len(base),tuple(independent),consistency,decoder)

    def bind_repair(self,bank,recipe):
        """Bind cached recipe to this particular current observation snapshot."""
        self._check(bank)
        if (not isinstance(recipe,RepairRecipe) or recipe.plan is not self
                or recipe.before_depth!=bank.depth):
            raise ValueError("recipe not bound to current plan/layer")
        return Repair(bank,recipe)

    def plan_repair(self,bank,depth,catalogue):
        self._check(bank)
        return self.bind_repair(bank,self.compile_repair(bank.depth,depth,catalogue))

    def complete_repair(self,bank,ticket,readings):
        """Check all declared linear observation identities before decoding.
        Caller supplies calibrated values at the same current state.
        """
        old=self._check(bank)
        if not isinstance(ticket,Repair) or ticket.before is not bank:
            raise ValueError("stale or foreign repair ticket")
        recipe=ticket.recipe
        if recipe.plan is not self or recipe.before_depth!=bank.depth:
            raise ValueError("foreign recipe")
        readings=tuple(map(q,readings))
        if len(readings)!=len(ticket.chosen):
            raise ValueError("selected measurement width")
        received=old+readings
        independent=tuple(received[i] for i in recipe.independent)
        if apply_rows(recipe.consistency,independent)!=received:
            raise ValueError("inconsistent exact observations")
        z=apply_rows(recipe.decoder,independent)
        return Bank(self,recipe.depth,z,bank.epoch)


def compile_adaptive(n,targets,actions,cap=MAX_DEGREE):
    """AEG-1 on the exact polynomial coefficient pullback carrier.
    No truncation, no adjoint-hull claim, no certification on overflow.
    """
    if not 1<=len(actions)<=MAX_ACTIONS:
        raise ValueError("action count")
    targets=tuple(poly(p,n,cap) for p in targets)
    norm={}
    for label,a in sorted(actions.items()):
        if not isinstance(label,str) or not label:
            raise ValueError("action label")
        a=tuple(poly(p,n,cap) for p in a)
        if len(a)!=n:
            raise ValueError("action width")
        norm[label]=a
    bank,norms=[],[]
    for p in targets:
        _orth_add(p,bank,norms)
    if not bank:
        raise ValueError("nonzero target span required")
    layers=[len(bank)]
    front=0
    # Each old front has already been closed into the following layer.
    while True:
        end=len(bank)
        for p in bank[front:end]:
            for a in norm.values():
                _orth_add(substitute(p,a,n,cap),bank,norms)
        if len(bank)==end:
            break
        layers.append(len(bank))
        front=end
    updates=tuple((label,tuple(_decode(substitute(p,a,n,cap),bank,norms)
                               for p in bank)) for label,a in norm.items())
    outputs=tuple(_decode(p,bank,norms) for p in targets)
    successors=[]
    for label,rows in updates:
        # A row is recoverable iff every nonzero source index is retained.
        deps=[]; maximum=-1
        for row in rows:
            maximum=max(maximum,max((i for i,_ in row),default=-1))
            deps.append(maximum)
        successors.append((label,tuple(max((i for i,r in enumerate(layers)
                                           if deps[r-1]<width),default=-1)
                                       for width in layers)))
    return AdaptivePlan(n,cap,tuple(map(freeze,bank)),tuple(norms),
                        tuple(layers),outputs,updates,tuple(successors))


def _dense(rows,width):
    return tuple(tuple(dict(row).get(i,Q(0)) for i in range(width))
                 for row in rows)


def _eye(n):
    return tuple(tuple(Q(i==j) for j in range(n)) for i in range(n))


def _zeros(m,n):
    return tuple((Q(0),)*n for _ in range(m))


def _mm(a,b,cols):
    # Explicit output width handles empty complementary blocks.
    return tuple(tuple(sum((x*b[k][j] for k,x in enumerate(row) if x),Q(0))
                       for j in range(cols)) for row in a)


def _plus(a,b):
    return tuple(tuple(x+y for x,y in zip(r,s,strict=True))
                 for r,s in zip(a,b,strict=True))


def _mv(a,x):
    return tuple(sum((c*v for c,v in zip(row,x,strict=True) if c),Q(0))
                 for row in a)


def _sparse(row):
    return {i:c for i,c in enumerate(row) if c}


def _blocks(plan,depth):
    p=plan.width(depth); r=plan.rank
    out={}
    for label,rows in plan.updates:
        m=_dense(rows,r)
        out[label]=(tuple(row[:p] for row in m[:p]),
                    tuple(row[p:] for row in m[:p]),
                    tuple(row[:p] for row in m[p:]),
                    tuple(row[p:] for row in m[p:]))
    return p,r-p,out


def word_return(plan,depth,word):
    """First-return and unrestricted matrices for one ordered action word.
    No unitary/energy inference for a generic polynomial action.
    """
    p,d,blocks=_blocks(plan,depth)
    word=tuple(word)
    if not word or len(word)>64 or any(a not in blocks for a in word):
        raise ValueError("nonempty declared word, length <=64")
    # A, L give the full first step from a marked source.
    a,b,l,t=blocks[word[0]]
    x,h=a,l
    hidden=l
    first=a
    for label in word[1:]:
        a,b,l,t=blocks[label]
        x,h=_plus(_mm(a,x,p),_mm(b,h,p)),_plus(_mm(l,x,p),_mm(t,h,p))
        first=_mm(b,hidden,p)
        hidden=_mm(t,hidden,p)
    return x,first


def _gram(m,weights,width):
    return tuple(tuple(sum((w*r[i]*r[j] for w,r in zip(weights,m,strict=True)),Q(0))
                       for j in range(width)) for i in range(width))


def return_energy(plan,depth,label,count):
    """CRF-2 weighted energy identity only for a certified isometric lift."""
    if type(count) is not int or not 1<=count<=64:
        raise ValueError("return horizon")
    p,d,blocks=_blocks(plan,depth)
    if label not in blocks:
        raise ValueError("undeclared action")
    rows=dict(plan.updates)[label]
    g=tuple(1/v for v in plan.norms)  # dual feature coordinate metric
    diag=lambda v:tuple(tuple(x if i==j else Q(0) for j in range(len(v)))
                        for i,x in enumerate(v))
    if _gram(_dense(rows,plan.rank),g,plan.rank)!=diag(g):
        raise Hold("lift is not isometric in the declared coefficient-dual metric")
    a,b,l,t=blocks[label]
    h=l
    total=_gram(a,g[:p],p)
    out=[]
    for k in range(1,count+1):
        if k>1:
            f=_mm(b,h,p)
            total=_plus(total,_gram(f,g[:p],p))
            h=_mm(t,h,p)
        remainder=_gram(h,g[p:],p)
        if _plus(total,remainder)!=diag(g[:p]):
            raise ArithmeticError("return energy identity")
        out.append((total,remainder))
    return tuple(out)


def _closure(seed,transforms,side):
    """Reachable columns or observable rows, with exact span closure."""
    s=Span(_sparse(v) for v in seed)
    i=0
    while i<len(s.originals):
        v=s.originals[i]
        for t in transforms:
            if side=="column":
                w=tuple(sum((row[j]*c for j,c in v.items()),Q(0)) for row in t)
            else:
                w=tuple(sum((c*t[j][k] for j,c in v.items()),Q(0))
                        for k in range(len(t)))
            s.insert(_sparse(w))
        i+=1
    return s


@dataclass(frozen=True)
class MemoryPlan:
    cut_width: int
    hidden_width: int
    reachable_rank: int
    observable_rank: int
    memory_rank: int
    coherent_only: bool
    hidden_rows: tuple
    updates: tuple

    def encode(self,full):
        if self.coherent_only:
            raise ValueError("coherent plan must use seed(), not arbitrary hidden input")
        full=tuple(map(q,full))
        if len(full)!=self.cut_width+self.hidden_width:
            raise ValueError("full feature width")
        return full[:self.cut_width]+apply_rows(self.hidden_rows,full[self.cut_width:])

    def seed(self,visible):
        visible=tuple(map(q,visible))
        if len(visible)!=self.cut_width:
            raise ValueError("visible width")
        return visible+(Q(0),)*self.memory_rank

    def advance(self,state,label):
        state=tuple(map(q,state))
        if len(state)!=self.cut_width+self.memory_rank:
            raise ValueError("memory state width")
        if label not in dict(self.updates):
            raise ValueError("undeclared action")
        return apply_rows(dict(self.updates)[label],state)


def compile_memory(plan,depth=0,*,coherent_only=False,labels=None):
    """IMC-3 switched generalization by reachable-observable quotient.
    Coherent-only mark starts with hidden zero in the linear lifted carrier;
    arbitrary actual encodings use the independent full-hidden contract.
    """
    p,d,blocks=_blocks(plan,depth)
    if labels is not None:
        labels=tuple(labels)
        if not labels or len(set(labels))!=len(labels) or any(k not in blocks for k in labels):
            raise ValueError("declared action subset")
        blocks={k:blocks[k] for k in labels}
    ts=tuple(t for a,b,l,t in blocks.values())
    reach=_closure((tuple(row[j] for row in l) for a,b,l,t in blocks.values()
                    for j in range(p)),ts,"column")
    obs=_closure((row for a,b,l,t in blocks.values() for row in b),ts,"row")
    rc=reach.originals if coherent_only else [_sparse(row) for row in _eye(d)]
    # Restriction to reachable columns. Select original observable rows as memory.
    def restrict(row):
        return {i:v for i,col in enumerate(rc) if (v:=dot(row,col))}
    quotient=Span(); chosen=[]
    for row in obs.originals:
        if quotient.insert(restrict(row)):
            chosen.append(row)
    def decode_hidden(row):
        return quotient.decoder(restrict(row))
    updates=[]
    for label,(a,b,l,t) in blocks.items():
        rows=[]
        for ar,br in zip(a,b,strict=True):
            rows.append(tuple(_sparse(ar).items())+
                        tuple((p+j,c) for j,c in decode_hidden(_sparse(br))))
        for u in chosen:
            left=tuple(sum((c*l[i][j] for i,c in u.items()),Q(0)) for j in range(p))
            right=_sparse(tuple(sum((c*t[i][j] for i,c in u.items()),Q(0))
                                for j in range(d)))
            rows.append(tuple(_sparse(left).items())+
                        tuple((p+j,c) for j,c in decode_hidden(right)))
        updates.append((label,tuple(rows)))
    return MemoryPlan(p,d,len(reach.originals),len(obs.originals),len(chosen),
                      coherent_only,tuple(tuple(sorted(row.items())) for row in chosen),
                      tuple(updates))


def adaptive_defect(plan,depth):
    """AEG-1 joint residual Gram in the unnormalized coefficient basis.
    Orthogonal polynomial directions, not a physical EMK metric.
    """
    p=plan.width(depth)
    if p*len(plan.updates)>128:
        raise Hold("joint Gram diagnostic budget")
    residuals=[{i:c for i,c in row if i>=p}
               for _,rows in plan.updates for row in rows[:p]]
    gram=tuple(tuple(sum((c*s.get(i,0)*plan.norms[i] for i,c in r.items()),Q(0))
                     for s in residuals) for r in residuals)
    rank=len(Span(_sparse(row) for row in gram).originals)
    if rank!=plan.defect_ranks[depth]:
        raise ArithmeticError("AEG residual rank")
    return {"gram":gram,"rank":rank}


def coefficient_bracket_defect(plan,depth,left,right):
    """AEG-3 frame-free pullback bracket [T_left,T_right].
    Matrix rows encode pullback, so the order is M_right M_left.
    No spacetime/constitutive curvature is inferred.
    """
    p=plan.width(depth); r=plan.rank
    actions=dict(plan.updates)
    if left not in actions or right not in actions:
        raise ValueError("undeclared bracket action")
    a,b=(_dense(actions[k],r) for k in (left,right))
    def sub(x,y):
        return tuple(tuple(u-v for u,v in zip(row,s,strict=True))
                     for row,s in zip(x,y,strict=True))
    def compressed(m,n,width):
        return tuple(row[:width] for row in m[:width]),tuple(row[:width] for row in n[:width])
    ap,bp=compressed(a,b,p)
    old=sub(_mm(bp,ap,p),_mm(ap,bp,p))
    full=sub(_mm(b[:p],a,r),_mm(a[:p],b,r))
    exact=tuple(row[:p] for row in full)
    qrank=plan.layers[min(depth+1,len(plan.layers)-1)]
    an,bn=compressed(a,b,qrank)
    nxt=sub(_mm(bn[:p],an,qrank),_mm(an[:p],bn,qrank))
    if tuple(row[:p] for row in nxt)!=exact:
        raise ArithmeticError("AEG one-layer bracket repair")
    return {"old":old,"full":exact,"defect":sub(exact,old)}
