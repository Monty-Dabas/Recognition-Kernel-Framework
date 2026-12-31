"""PRCL-1: finite prime-labelled recognition on the critical line.
Exact formal moment jets, not numerical zeta values or an RH/P=NP proof.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from math import isqrt, prod
from .nonlinear import Hold, q
from .compositional import Circuit
from .complexity import problem, solve, verify

MAX_PRIME_VARIABLES=31

def first_primes(n):
    if type(n) is not int or not 1<=n<=MAX_PRIME_VARIABLES+1:raise ValueError("prime count")
    r=[];p=2
    while len(r)<n:
        if all(p%d for d in r if d<=isqrt(p)):r.append(p)
        p+=1
    return tuple(r)

@dataclass(frozen=True,slots=True)
class PrimeCurvature:
    variables:tuple
    primes:tuple
    circuit:Circuit
    roots:tuple
    proof:object
    @property
    def nodes(self):return self.circuit.size
    def formal_moments(self,weights,labels):
        """Weights and log-label surrogates rational; actual real logs described
        in theorem, not evaluated by this exact rational interface."""
        x=tuple(map(q,weights));l=tuple(map(q,labels))
        if len(x)!=len(self.primes) or len(l)!=len(self.primes):raise ValueError("moment width")
        return self.circuit.evaluate(self.roots,x+l)
    def positive(self):
        """Exact sign on all-strictly-positive inputs of the monotone circuit;
        does not approximate square roots or logarithms."""
        # For a monotone rational expression, evaluating support using OR/AND
        # is valid for any strictly positive inputs; no reliance on numeric size.
        val={}
        for i in self.circuit._cone(self.roots):
            node=self.circuit._node(i)
            op=node[0]
            if op=='v':z=True
            elif op=='c':
                if node[1]<0:raise ValueError("non-monotone constant")
                z=node[1]>0
            elif op=='a':z=val[node[1]] or val[node[2]]
            elif op=='m':z=val[node[1]] and val[node[2]]
            else:raise ValueError("non-monotone operator")
            val[i]=z
        return tuple(val[r] for r in self.roots)

def compile_prime_curvature(variables,clauses,*,mode='adaptive',memo=True,proof=None,max_nodes=50_000):
    """Construct exact moments from a checked RCE proof, preserving weights.
    Anchor prime q_0 applies even to the all-false assignment."""
    v,f=problem(variables,clauses)
    if len(v)>MAX_PRIME_VARIABLES:raise Hold("prime moment input budget")
    p=solve(v,f,mode=mode,memo=memo) if proof is None else proof
    count=verify(v,f,p)
    primes=first_primes(len(v)+1);k=len(primes)
    c=Circuit(2*k,max_nodes=max_nodes)
    weights,labels=c.variables[:k],c.variables[k:]
    z=(c.zero,)*3;one=(c.one,c.zero,c.zero)
    def add(a,b):return tuple(c.add(u,w) for u,w in zip(a,b,strict=True))
    def mul(a,b):
        a0,a1,a2=a;b0,b1,b2=b
        return (c.mul(a0,b0),
                c.add(c.mul(a1,b0),c.mul(a0,b1)),
                c.add(c.add(c.mul(a2,b0),c.mul(c.const(2),c.mul(a1,b1))),c.mul(a0,b2)))
    jets=tuple((r,c.mul(r,l),c.mul(r,c.mul(l,l))) for r,l in zip(weights,labels,strict=True))
    byvar={x:jets[i] for i,x in enumerate(v,1)}
    factors={x:add(one,byvar[x]) for x in v}
    # Cached factors for equal free-variable subscopes.
    free_cache={():one}
    def free(s):
        s=tuple(s)
        if s not in free_cache:
            r=one
            for x in s:r=mul(r,factors[x])
            free_cache[s]=r
        return free_cache[s]
    values=[]
    for n in p.nodes:
        ch=tuple(values[i] for i in n.children)
        if n.rule=='false':r=z
        elif n.rule=='true':r=free(n.scope)
        elif n.rule=='free':
            remaining=set(p.nodes[n.children[0]].scope);r=mul(free(x for x in n.scope if x not in remaining),ch[0])
        elif n.rule=='unit':r=mul(byvar[n.choice],ch[0]) if n.choice>0 else ch[0]
        elif n.rule=='branch':r=add(ch[0],mul(byvar[n.choice],ch[1]))
        elif n.rule=='split':
            r=one
            for child in ch:r=mul(r,child)
        else:raise ValueError("unknown verified rule")
        values.append(r)
    roots=mul(jets[0],values[p.root]);out=PrimeCurvature(v,primes,c,roots,p)
    # Weighted polynomial at all weights one, all labels zero is the exact count.
    if out.formal_moments((1,)*k,(0,)*k)!=(Q(count),Q(0),Q(0)):
        raise ValueError("moment compiler count mismatch")
    if out.positive()!=(bool(count),)*3:raise ValueError("anchor support mismatch")
    return out

def prime_label(variables,assignment):
    """Injective squarefree prime product for a complete signed assignment."""
    v=tuple(variables);a=tuple(assignment)
    if len(a)!=len(v) or tuple(map(abs,a))!=v or any(type(x) is not int for x in a):
        raise ValueError("assignment must follow declared variable order")
    if len(set(v))!=len(v) or any(type(x) is not int or x<=0 for x in v):
        raise ValueError("variables")
    p=first_primes(len(v)+1)
    return p[0]*prod(p[i] for i,l in enumerate(a,1) if l>0)

def prime_observe(variables,clauses,*,mode='adaptive'):
    """RIA advisory exact support decision plus original proof and compact jets."""
    p=compile_prime_curvature(variables,clauses,mode=mode)
    return {"status":"SAT" if p.positive()[2] else "UNSAT",
            "model_count":p.proof.count,"witness":p.proof.witness(),
            "prime_label":None if not p.proof.sat else prime_label(p.variables,p.proof.witness()),
            "curvature":p}

def _log_bounds_rational(x,terms):
    """x in [1,2]; 2*atanh series with positive geometric tail."""
    x=q(x)
    if not 1<=x<=2:raise ValueError("log range")
    u=(x-1)/(x+1);s=Q(0);power=u
    for i in range(terms):
        s+=2*power/(2*i+1);power*=u*u
    return s,s+2*power/((2*terms+1)*(1-u*u))

def prime_intervals(p,*,precision=24,terms=12):
    """Exact rational enclosures of (p^-1/2, log p). No float conversion."""
    if type(p) is not int or p<2:raise ValueError("label")
    if type(precision) is not int or not 1<=precision<=128 or type(terms) is not int or not 1<=terms<=64:
        raise ValueError("interval budget")
    scale=1<<precision;a=isqrt(p*scale*scale)
    weight=(Q(scale,a+1),Q(scale,a))
    k=p.bit_length()-1
    l,u=_log_bounds_rational(Q(2),terms);a,b=_log_bounds_rational(Q(p,1<<k),terms)
    return weight,(k*l+a,k*u+b)

def critical_line_bounds(p,*,precision=24,terms=12):
    """Monotone exact enclosures of D(1/2), first log moment, -Re D''(t)|0."""
    if not isinstance(p,PrimeCurvature):raise ValueError("prime curvature plan")
    ranges=tuple(prime_intervals(x,precision=precision,terms=terms) for x in p.primes)
    lo=p.formal_moments((w[0] for w,l in ranges),(l[0] for w,l in ranges))
    hi=p.formal_moments((w[1] for w,l in ranges),(l[1] for w,l in ranges))
    if any(a>b for a,b in zip(lo,hi,strict=True)):raise ValueError("interval order")
    return tuple(zip(lo,hi,strict=True))

@dataclass(frozen=True,slots=True)
class PrimeProjector:
    """Succinct pre-cut diagonal projector description, no SAT call.
    The full diagonal has 2^n entries; never construct it eagerly."""
    variables:tuple
    clauses:tuple
    primes:tuple
    def diagonal_entry(self,assignment):
        a=tuple(assignment)
        if len(a)!=len(self.variables) or any(type(x) is not int for x in a) or tuple(map(abs,a))!=self.variables:
            raise ValueError("complete signed assignment in declared order")
        selected=set(a);p=1
        for clause in self.clauses:
            # The product over falsity projectors is 1 iff clause is violated.
            violation=prod(int(l not in selected) for l in clause)
            p*=1-violation
        return p
    def label(self,assignment):
        return prime_label(self.variables,assignment)

def describe_projector(variables,clauses):
    """Polynomial-size local description, not a polynomial-time global trace."""
    v,f=problem(variables,clauses)
    if len(v)>MAX_PRIME_VARIABLES:raise Hold("prime projector input budget")
    return PrimeProjector(v,f,first_primes(len(v)+1))
