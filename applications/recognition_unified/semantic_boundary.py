"""SRB: certified decision-preserving affine retractions before DSC.
Only SAT/support and an original witness are exposed; not original model count.
"""
from collections import Counter
from dataclasses import dataclass
from .complexity import problem
from .nonlinear import Hold
from .zero_recognition import (GF2,parity,projected,lift,subspace,factors_for,
    local_project,truth_periods,xor_combination)
from .decision_seam import Prep,Result,prepare,verify_prepare,solve_seam,verify_seam

MAX_ATTEMPTS=16_384
MAX_DIRECTIONS=16
MAX_CUTS=256

@dataclass(frozen=True,slots=True)
class Return:
    row:int           # original-coordinate anchor covector
    target:int
    shift:int         # original-coordinate homogeneous translation

@dataclass(frozen=True,slots=True)
class SemanticResult:
    variables:tuple
    clauses:tuple
    initial:Prep
    returns:tuple
    residual:Result
    attempts:int
    stopped:str
    satisfiable:bool
    witness:tuple|None

def system(n,p):
    s=GF2(n)
    for st in p.steps:
        if not s.insert(st.row,st.rhs) or s.inconsistent:
            raise ValueError("initial affine row")
    return s

def row_menu(fs,n):
    """Exact local period annihilator rows, ordered by scope recurrence.
    Include ordinary coordinate anchors as fallback. No assignment oracle."""
    hits=Counter()
    for f in fs:
        k=len(f.scope)
        u=range(1<<k);h=truth_periods(f,0,u)
        for a in range(1,1<<k):
            if all(not parity(a&t) for t in h):
                hits[lift(a,f.scope)]+=1
    for j in range(n):hits.setdefault(1<<j,0)
    return tuple(sorted(hits,key=lambda a:(-hits[a],a.bit_count(),a)))

def wrong_slice(x,cols,row,target):
    # Remove one free coordinate and translate to row value 1-target.
    c=next((c for c in cols if parity(c&row)),None)
    if c is None:return None
    anchor=x^(c if parity(x&row)==target else 0)
    return anchor,tuple(q^(c if parity(q&row) else 0) for q in cols if q!=c)

def directions(cols,row):
    # Single affine basis directions first, then pair combinations.
    odd=[c for c in cols if parity(c&row)]
    even=[c for c in cols if not parity(c&row)]
    singles=sorted(odd,key=lambda h:(h.bit_count(),h))
    if len(singles)>=MAX_DIRECTIONS:return tuple(singles[:MAX_DIRECTIONS])
    more=sorted({a^b for a in odd for b in even},key=lambda h:(h.bit_count(),h))
    return tuple((singles+more)[:MAX_DIRECTIONS])

def _guard(fs,active,anchor,cols,h,cache):
    """Builder: on the affine wrong-side slice check every affected truth.
    Strict gain is optional for soundness, required to omit worthless steps."""
    gain=False
    for i in active:
        f=fs[i];shift=projected(h,f.scope)
        if not shift:continue
        if i not in cache:
            z,_,u=local_project(f,anchor,cols)
            cache[i]=tuple(z^w for w in u)
        for q in cache[i]:
            old=q in f.allowed;new=(q^shift) in f.allowed
            if old and not new:return False
            gain|=not old and new
    return gain

@dataclass(frozen=True,slots=True)
class Synthesis:
    status:str             # invariant, obstructed, or return
    leakage_rank:int
    choice:Return|None

def synthesize_return(s,fs,h):
    """Exact arbitrary-linear-anchor existence for one homogeneous shift.
    Local losing cylinders are represented by one base and kernel generators.
    No global assignment enumeration. A dense anchor may exceed execution caps.
    """
    n=s.n
    if type(h) is not int or not 0<h<1<<n or any(parity(r&h) for r,_ in s.rows.values()):
        raise ValueError("nonhomogeneous direction")
    x,cols=s.affine();d=len(cols);D=GF2(n);base=None
    for f in fs:
        shift=projected(h,f.scope)
        if not shift:continue
        z,cs,u=local_project(f,x,cols)
        bad=tuple(sorted(w for w in u if z^w in f.allowed and z^w^shift not in f.allowed))
        if not bad:continue
        rows=tuple(sum(((c>>i)&1)<<j for j,c in enumerate(cs)) for i in range(len(f.scope)))
        for k,w in enumerate(bad):
            t=GF2(d)
            for i,r in enumerate(rows):t.insert(r,w>>i&1)
            if t.inconsistent:raise ValueError("unreachable leakage")
            q=x^xor_combination(t.particular(),cols)
            if base is None:base=q
            D.insert(q^base)
            if k==0:
                _,ker=t.affine()
                for g in ker:D.insert(xor_combination(g,cols))
    if base is None:return Synthesis("invariant",0,None)
    rank=D.rank;old_rows=tuple(D.rows.values())
    if not D.insert(h):
        return Synthesis("obstructed",rank,None)
    # D now contains h too; construct orientation by adding original
    # difference rows with RHS 0 and h with RHS 1 in a fresh equation system.
    # Reconstruct pre-insertion rows: insertion never mutates existing rows;
    # solve with RHS from the echelon pivot introduced by h.
    a=GF2(n)
    # Original h may reduce by difference rows; its new pivot is the unique
    # row with RHS 1 when inserted into a fresh copy. Store rows before insert.
    for r,_ in old_rows:a.insert(r)
    a.insert(h,1)
    if a.inconsistent:raise ValueError("synthesis rank")
    row=a.particular()
    return Synthesis("return",rank,Return(row,parity(row&base),h))

def xor_clauses(v,row,target):
    scope=tuple(v[i] for i in range(len(v)) if row>>i&1)
    if not 1<=len(scope)<=8:raise ValueError("anchor arity")
    return tuple(tuple(-a if z>>i&1 else a for i,a in enumerate(scope))
                 for z in range(1<<len(scope)) if parity(z)!=target)

def residual_formula(v,c,returns):
    return c+tuple(q for st in returns for q in xor_clauses(v,st.row,st.target))

def solve_semantic(variables,clauses,*,max_attempts=MAX_ATTEMPTS,max_cuts=MAX_CUTS,max_width=12):
    if type(max_attempts) is not int or not 0<=max_attempts<=MAX_ATTEMPTS:raise ValueError("return attempt budget")
    if type(max_cuts) is not int or not 0<=max_cuts<=MAX_CUTS:raise ValueError("return cut budget")
    v,c=problem(variables,clauses);fs=factors_for(v,c);p=prepare(v,fs)
    s=system(len(v),p);returns=[];attempts=0;stopped="contradiction" if p.contradiction is not None else "fixed_point"
    if p.contradiction is None:
        menu=row_menu(fs,len(v))
        while True:
            x,cols=s.affine()
            active=[]
            impossible=False
            for i,f in enumerate(fs):
                z,_,u=local_project(f,x,cols)
                good=sum((z^q) in f.allowed for q in u)
                if not good:impossible=True;break
                if good<len(u):active.append(i)
            if impossible:stopped="local_conflict";break
            if not active:stopped="constant_true";break
            if len(returns)>=max_cuts:stopped="cut_budget";break
            st=None
            for row in menu:
                hs=directions(cols,row)
                if not hs:continue
                for b in (1,0):
                    a,cs=wrong_slice(x,cols,row,b);cache={}
                    for h in hs:
                        if attempts>=max_attempts:break
                        attempts+=1
                        if _guard(fs,active,a,cs,h,cache):st=Return(row,b,h);break
                    if st is not None or attempts>=max_attempts:break
                if st is not None or attempts>=max_attempts:break
            if st is None and attempts<max_attempts:
                # Exact fixed-direction synthesis can supply a row omitted
                # from the local menu. Skip dense rows, not false decisions.
                for h in sorted(cols,key=lambda c:(c.bit_count(),c)):
                    if attempts>=max_attempts:break
                    attempts+=1
                    syn=synthesize_return(s,fs,h)
                    if syn.choice is not None and syn.choice.row.bit_count()<=8:
                        st=syn.choice;break
            if st is None:
                stopped="attempt_budget" if attempts>=max_attempts else "fixed_point";break
            if not s.insert(st.row,st.target) or s.inconsistent:raise ValueError("semantic rank")
            returns.append(st)
    # Replay the exact restricted CNF using the existing independent DSC certificate.
    # The added equalities are semantic choices, not claimed logical implications.
    r=solve_seam(v,residual_formula(v,c,returns),decision_only=True,max_width=max_width)
    return SemanticResult(v,c,p,tuple(returns),r,attempts,stopped,r.satisfiable,r.witness)

def check_return(s,fs,st):
    """Verifier, independent from the builder's wrong-side parametrization.
    Project the full current affine source with an extra anchor bit."""
    n=s.n
    if (not isinstance(st,Return) or type(st.row) is not int or not 0<st.row<1<<n
        or st.row.bit_count()>8 or type(st.target) is not int or st.target not in (0,1)
        or type(st.shift) is not int or not 0<st.shift<1<<n or not parity(st.row&st.shift)):
        raise ValueError("malformed semantic return")
    if any(parity(r&st.shift) for r,_ in s.rows.values()):
        raise ValueError("shift leaves affine source")
    x,cols=s.affine();strict=False
    for f in fs:
        h=projected(st.shift,f.scope)
        if not h:continue
        # High bit carries the actual anchor value, independent of local scope.
        k=len(f.scope);mask=(1<<k)-1
        start=projected(x,f.scope)|(parity(x&st.row)<<k)
        shifts=tuple(projected(c,f.scope)|(parity(c&st.row)<<k) for c in cols)
        for z in subspace(shifts):
            q=z^start
            if q>>k==st.target:continue
            w=q&mask;u=w^h
            old=w in f.allowed;new=u in f.allowed
            if old and not new:raise ValueError("return destroys factor truth")
            strict|=not old and new
    if not strict:raise ValueError("non-strict return")
    if not s.insert(st.row,st.target) or s.inconsistent:raise ValueError("dependent semantic row")
    return True

def verify_semantic(variables,clauses,p):
    v,c=problem(variables,clauses);fs=factors_for(v,c)
    if not isinstance(p,SemanticResult) or (p.variables,p.clauses)!=(v,c):raise ValueError("input mismatch")
    verify_prepare(v,fs,p.initial)
    if (type(p.attempts) is not int or not len(p.returns)<=p.attempts<=MAX_ATTEMPTS
        or len(p.returns)>MAX_CUTS or (p.initial.contradiction is not None and p.returns)
        or p.stopped not in ("contradiction","local_conflict","constant_true","cut_budget","attempt_budget","fixed_point")):
        raise ValueError("semantic metadata")
    # Attempts and stop reason are advisory accounting; not used to prove SAT.
    s=system(len(v),p.initial)
    for st in p.returns:check_return(s,fs,st)
    f=residual_formula(v,c,p.returns)
    if not p.residual.decision_only or p.residual.count is not None:raise ValueError("decision only")
    b=verify_seam(v,f,p.residual)
    if type(p.satisfiable) is not bool or p.satisfiable!=b or p.witness!=p.residual.witness:
        raise ValueError("semantic result")
    if b:
        signs=set(p.witness)
        if not all(any(l in signs for l in q) for q in c):raise ValueError("witness")
    return b

def semantic_report(variables,clauses,**kw):
    """RIA advisory sign, never original #SAT, authorization or RH claim."""
    from .prime_curvature import prime_label,MAX_PRIME_VARIABLES
    p=solve_semantic(variables,clauses,**kw)
    verify_semantic(variables,clauses,p)
    return dict(status="SAT" if p.satisfiable else "UNSAT",curvature_positive=p.satisfiable,
                semantic_returns=len(p.returns),seam_width=p.residual.width,witness=p.witness,
                prime_label=prime_label(p.variables,p.witness) if p.witness is not None and len(p.variables)<=MAX_PRIME_VARIABLES else None,
                proof=p)
