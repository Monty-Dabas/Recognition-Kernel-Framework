"""ANR: nonlinear binary-orbit return, exact guard and multiplicity restoration.
General one-step GF(2) translation; bounded adaptive decision pipeline.
"""
from dataclasses import dataclass
from collections import defaultdict
from .nonlinear import Hold
from .complexity import problem,canonical,MAX_CLAUSES
from .decision_seam import solve_seam,verify_seam,Result

MAX_ARITY=8
MAX_FACTORS=512
MAX_PAIR_CHECKS=2_000_000
MAX_STEPS=64
MAX_MENU=8

@dataclass(frozen=True,slots=True)
class Projection:
    variables:tuple
    support:tuple
    both:tuple|None
    # Number of compatible opposite-demand pattern pairs, before deduplication.
    conflicts:int
    pair_checks:int

@dataclass(frozen=True,slots=True)
class Step:
    shift:tuple
    pivot:int
    clauses_in:int
    clauses_out:int
    conflicts:int
    pair_checks:int

@dataclass(frozen=True,slots=True)
class AdaptiveResult:
    variables:tuple
    clauses:tuple
    steps:tuple
    residual:Result
    satisfiable:bool
    witness:tuple|None

@dataclass(frozen=True,slots=True)
class CountResult:
    variables:tuple
    clauses:tuple
    shift:tuple
    pivot:int
    support:Result
    both:Result
    count:int

def _group(c):
    groups=defaultdict(list)
    for a in c:
        q=tuple(sorted(map(abs,a)))
        if len(q)>MAX_ARITY:raise Hold("orbit arity")
        groups[q].append(a)
    if len(groups)>MAX_FACTORS:raise Hold("orbit factors")
    return tuple((s,tuple(gs)) for s,gs in sorted(groups.items()))

def _inputs(v,f,shift,pivot):
    v,c=problem(v,f);h=tuple(shift)
    if not h or len(set(h))!=len(h) or any(type(i) is not int or i not in v for i in h):
        raise ValueError("shift")
    if type(pivot) is not int or pivot not in h:raise ValueError("pivot")
    return v,c,frozenset(h),tuple(x for x in v if x!=pivot)

def _forbid(scope,x):
    return tuple(-a if x>>i&1 else a for i,a in enumerate(scope))

def _add(out,q):
    if len(q)>MAX_ARITY:raise Hold("orbit output arity")
    out.add(tuple(sorted(q)))
    if len(out)>MAX_CLAUSES:raise Hold("orbit output clause budget")

def _compile(variables,clauses,shift,pivot,*,count=False,replay=False):
    v,c,h,qv=_inputs(variables,clauses,shift,pivot)
    if type(count) is not bool:raise ValueError("count mode")
    loc={x:i for i,x in enumerate(qv)}
    out=set();both=set() if count else None
    demands=[[],[]]
    for scope,fs in _group(c):
        if not h.intersection(scope):
            for f in fs:
                _add(out,f)
                if count:_add(both,f)
            continue
        # Builder derives forbidden full-scope assignments directly from signs.
        # Verifier uses direct literal evaluation of both lifted assignments.
        k=len(scope);r=tuple(x for x in scope if x!=pivot)
        rpos={x:i for i,x in enumerate(r)}
        mask=sum(1<<loc[x] for x in r)
        if not replay:
            spos={x:i for i,x in enumerate(scope)}
            denied={sum(1<<spos[abs(a)] for a in f if a<0) for f in fs}
            sm=sum(1<<i for i,x in enumerate(scope) if x in h)
        for z in range(1<<len(r)):
            if replay:
                def truth(t):
                    a={x:(bool((z>>rpos[x])&1) if x!=pivot else False) ^ bool(t and x in h) for x in scope}
                    return all(any(a[abs(l)]==(l>0) for l in clause) for clause in fs)
                a,b=truth(0),truth(1)
            else:
                value=sum(((z>>rpos[x])&1)<<i for i,x in enumerate(scope) if x!=pivot)
                a,b=value not in denied,(value^sm) not in denied
            if not (a or b):_add(out,_forbid(r,z))
            if count and not (a and b):_add(both,_forbid(r,z))
            if a!=b:
                glob=sum(((z>>i)&1)<<loc[x] for i,x in enumerate(r))
                demands[int(b)].append((mask,glob))
    # Identical local demand cylinders can be deduplicated without changing OR.
    left,right=(tuple(sorted(set(q))) for q in demands)
    pairs=len(left)*len(right)
    if pairs>MAX_PAIR_CHECKS:raise Hold("orbit pair budget")
    conflicts=0
    for m,z in left:
        for n,w in right:
            if replay:
                shared=m&n
                compatible=all((z>>j&1)==(w>>j&1) for j in range(len(qv)) if shared>>j&1)
            else:compatible=not ((z^w)&m&n)
            if compatible:
                conflicts+=1
                union=m|n;value=z|w
                _add(out,tuple(-x if value>>j&1 else x for j,x in enumerate(qv) if union>>j&1))
    result=canonical(out);bc=canonical(both) if count else None
    # Downstream DSC has an explicit factor scope cap.
    _group(result)
    if count:_group(bc)
    return Projection(qv,result,bc,conflicts,pairs)

def compile_return(v,f,shift,pivot,*,count=False):
    return _compile(v,f,shift,pivot,count=count)

def replay_return(v,f,shift,pivot,*,count=False):
    return _compile(v,f,shift,pivot,count=count,replay=True)

def _lift(v,c,h,pivot,w):
    # Recover actual x from the quotient y and select t=0 if possible,
    # else t=1. This is the nonlinear selector on viable orbits.
    h=set(h);ys={abs(a):a>0 for a in w}
    if tuple(map(abs,w))!=tuple(x for x in v if x!=pivot):raise ValueError("quotient witness")
    for t in (False,True):
        x=tuple(a if (ys.get(a,False)^bool(t and a in h)) else -a for a in v)
        labels=set(x)
        if all(any(l in labels for l in q) for q in c):return x
    raise ValueError("nonviable quotient witness")

def solve_adaptive(variables,clauses,*,max_steps=MAX_STEPS,max_width=12):
    if type(max_steps) is not int or not 0<=max_steps<=MAX_STEPS:raise ValueError("step budget")
    v,c=problem(variables,clauses);qv,qc=v,c;steps=[];history=[]
    for _ in range(max_steps):
        if not qc or qc==((),):break
        active={abs(l) for q in qc for l in q}
        p=None
        for pivot in tuple(x for x in qv if x in active)[:MAX_MENU]:
            try:p=compile_return(qv,qc,(pivot,),pivot);break
            except Hold:continue
        if p is None:break
        history.append((qv,qc,(pivot,),pivot))
        steps.append(Step((pivot,),pivot,len(qc),len(p.support),p.conflicts,p.pair_checks))
        qv,qc=p.variables,p.support
    r=solve_seam(qv,qc,decision_only=True,max_width=max_width)
    w=r.witness
    if w is not None:
        for a,b,h,j in reversed(history):w=_lift(a,b,h,j,w)
    return AdaptiveResult(v,c,tuple(steps),r,r.satisfiable,w)

def verify_adaptive(variables,clauses,p):
    v,c=problem(variables,clauses)
    if not isinstance(p,AdaptiveResult) or (p.variables,p.clauses)!=(v,c) or len(p.steps)>MAX_STEPS:
        raise ValueError("adaptive input")
    qv,qc=v,c;history=[]
    for s in p.steps:
        if not isinstance(s,Step):raise ValueError("adaptive step")
        a=replay_return(qv,qc,s.shift,s.pivot)
        if (s.clauses_in,s.clauses_out,s.conflicts,s.pair_checks)!=(len(qc),len(a.support),a.conflicts,a.pair_checks):
            raise ValueError("adaptive summary")
        history.append((qv,qc,s.shift,s.pivot));qv,qc=a.variables,a.support
    if not p.residual.decision_only or p.residual.count is not None:raise ValueError("decision mode")
    answer=verify_seam(qv,qc,p.residual);w=p.residual.witness
    if w is not None:
        for a,b,h,j in reversed(history):w=_lift(a,b,h,j,w)
    if type(p.satisfiable) is not bool or p.satisfiable!=answer or p.witness!=w:raise ValueError("result")
    return answer

def solve_count_step(variables,clauses,shift,pivot,*,max_width=12):
    v,c=problem(variables,clauses);h=tuple(shift)
    q=compile_return(v,c,h,pivot,count=True)
    a=solve_seam(q.variables,q.support,max_width=max_width)
    b=solve_seam(q.variables,q.both,max_width=max_width)
    return CountResult(v,c,h,pivot,a,b,a.count+b.count)

def verify_count_step(variables,clauses,p):
    v,c=problem(variables,clauses)
    if not isinstance(p,CountResult) or (p.variables,p.clauses)!=(v,c):raise ValueError("count input")
    a=replay_return(v,c,p.shift,p.pivot,count=True)
    if p.support.decision_only or p.both.decision_only:raise ValueError("count mode")
    val=verify_seam(a.variables,a.support,p.support)+verify_seam(a.variables,a.both,p.both)
    if type(p.count) is not int or p.count!=val:raise ValueError("count")
    return val

def adaptive_report(v,f,**kw):
    from .prime_curvature import prime_label,MAX_PRIME_VARIABLES
    p=solve_adaptive(v,f,**kw);verify_adaptive(v,f,p)
    return dict(status="SAT" if p.satisfiable else "UNSAT",curvature_positive=p.satisfiable,
        cuts=len(p.steps),witness=p.witness,prime_label=prime_label(p.variables,p.witness)
        if p.witness is not None and len(p.variables)<=MAX_PRIME_VARIABLES else None,proof=p)

def minimal_selector(variables,clauses,shift,pivot):
    """Small diagnostic: exact minimum ANF degree for a selector on viable
    orbits. This is exponential in quotient bits (hard cap 8), not used
    in the scalable projection engine."""
    from .zero_recognition import GF2,parity
    v,c,h,qv=_inputs(variables,clauses,shift,pivot)
    d=len(qv)
    if d>8:raise Hold("selector interpolation budget")
    demand=[]
    for y in range(1<<d):
        q={a for j,a in enumerate(qv) if y>>j&1}
        def truth(t):
            signs={a if ((a in q)^bool(t and a in h)) else -a for a in v}
            return all(any(l in signs for l in f) for f in c)
        a,b=truth(0),truth(1)
        if a!=b:demand.append((y,int(b)))
    for deg in range(d+1):
        mons=tuple(a for a in range(1<<d) if a.bit_count()<=deg)
        s=GF2(len(mons))
        for y,b in demand:
            r=sum(1<<j for j,a in enumerate(mons) if (a&y)==a)
            s.insert(r,b)
            if s.inconsistent:break
        if not s.inconsistent:
            coeff=s.particular()
            poly=tuple(a for j,a in enumerate(mons) if coeff>>j&1)
            if not all(parity(sum(1<<j for j,a in enumerate(poly) if (a&y)==a))==b for y,b in demand):
                raise ValueError("selector interpolation")
            return deg,poly
    raise ValueError("interpolation impossible")
