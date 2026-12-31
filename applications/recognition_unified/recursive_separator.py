"""RSR: exact recursive clique-interface weighted recognition.

No heuristic count: each removal has checked interface, child certificates,
exact normalization and positive-mass witness. Non-graph inputs retain IWM.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from .complexity import problem
from .nonlinear import Hold
from .weighted_memory import _ck,_quotient,_graph,_bucket_solve,_signed,Table
from .dynamic_weighted import (Reduction,_apply,_choose,_bound,_ratio,_primitive,
    _rational_primitive,_clique,_remove,_graph_tables,_lift_graph,MAX_ARITH_BITS)

MAX_BOUNDARY=2
MAX_NODES=1024
MAX_SCAN=12_000_000

@dataclass(frozen=True,slots=True)
class Separator:
    region:tuple
    boundary:tuple
    children:tuple
    updates:tuple
    scale:tuple

@dataclass(frozen=True,slots=True)
class GraphProof:
    steps:tuple
    buckets:tuple
    scale:tuple
    count:int
    witness:tuple|None

@dataclass(frozen=True,slots=True)
class RecursiveProof:
    variables:tuple
    clauses:tuple
    blocks:tuple
    quotient:tuple
    graph:GraphProof|None
    buckets:tuple
    count:int
    witness:tuple|None

@dataclass(slots=True)
class Budget:
    nodes:int=0
    scan:int=0
    def enter(self):
        self.nodes+=1
        if self.nodes>MAX_NODES:raise Hold("separator proof node budget")
    def visit(self,adj):
        self.scan+=len(adj)+sum(map(len,adj.values()))
        if self.scan>MAX_SCAN:raise Hold("separator discovery scan budget")

def _components(adj,exclude):
    left=set(adj)-set(exclude);out=[]
    for root in sorted(left):
        if root not in left:continue
        todo=[root];left.remove(root);found=[]
        while todo:
            i=todo.pop();found.append(i)
            unseen=adj[i]&left;left-=unseen;todo.extend(unseen)
        out.append(tuple(sorted(found)))
    return sorted(out,key=lambda p:(len(p),p))

def _interface(adj,region):
    return tuple(sorted(set().union(*(adj[i] for i in region))-set(region)))

def _find(adj,budget):
    # A clique-boundary region must occupy components after removing its
    # boundary. For k<=2 enumerate the empty set, vertices, then edges.
    # Only split proper regions; no NP-hard separator search is implied.
    ids=sorted(adj)
    for k in range(MAX_BOUNDARY+1):
        if k==0:candidates=((),)
        elif k==1:candidates=((i,) for i in ids)
        else:candidates=((i,j) for i in ids for j in sorted(adj[i]) if i<j)
        for B in candidates:
            budget.visit(adj)
            parts=_components(adj,B)
            if len(parts)<2:continue
            R=parts[0];actual=_interface(adj,R)
            if len(R)<len(adj) and len(actual)<=MAX_BOUNDARY and _clique(adj,set(actual)):
                return R,actual
    return None

def _transfer(adj,w,s,R,B,children,*,replay=False):
    """Apply only checked child counts to unary masses, using independent
    rational normalization on verifier path."""
    _ck(isinstance(R,tuple) and R and tuple(sorted(set(R)))==R and set(R)<set(adj),"region")
    _ck(B==_interface(adj,R) and len(B)<=MAX_BOUNDARY and _clique(adj,set(B)),"clique interface")
    _ck(len(children)==len(B)+1,"interface state count")
    masses=tuple(p.count for p in children);m0=masses[0]
    _ck(all(type(m) is int and 0<=m<=m0 for m in masses),"conditional monotonicity")
    if not m0:
        s=Fraction(0)
        _remove(adj,w,R)
        return Separator(R,B,children,(),_ratio(s)),s
    if m0.bit_length()*max(1,len(B))>MAX_ARITH_BITS:raise Hold("message arithmetic budget")
    s*=m0
    for j,m in zip(B,masses[1:],strict=True):
        a,b=w[j]
        if replay:
            w[j],factor=_rational_primitive(Fraction(a),Fraction(b*m,m0))
        else:
            w[j],g=_primitive(a*m0,b*m)
            # Both zero: preserve canonical (0,0) with unit factor.
            factor=Fraction(g,m0) if any(w[j]) else Fraction(1)
        s*=factor;_bound(w,s)
    changes=tuple((j,*w[j]) for j in B)
    _remove(adj,w,R);_bound(w,s)
    return Separator(R,B,children,changes,_ratio(s)),s

def _run_graph(adj,w,budget,p=None):
    budget.enter();original={i:set(ns) for i,ns in adj.items()};oldw=dict(w)
    s=Fraction(1);_bound(w,s);trace=[];hist=[]
    if p is not None:
        _ck(isinstance(p,GraphProof) and isinstance(p.steps,tuple) and len(p.steps)<=len(adj),"graph proof")
        qiter=iter(p.steps)
    while adj and s:
        if p is not None:
            q=next(qiter,None)
            if q is None:break
            _ck(isinstance(q,(Reduction,Separator)),"step type")
            choice=(q.kind,q.group) if isinstance(q,Reduction) else None
            split=(q.region,q.boundary) if isinstance(q,Separator) else None
        else:
            choice=_choose(adj,w)
            split=_find(adj,budget) if choice is None else None
        if choice is not None:
            st,old,s=_apply(adj,w,s,*choice,replay=p is not None)
            hist.append((st,old))
        elif split is not None:
            R,B=split
            _ck(isinstance(R,tuple) and R and tuple(sorted(set(R)))==R and set(R)<set(adj),"region")
            _ck(B==_interface(adj,R) and len(B)<=MAX_BOUNDARY and _clique(adj,set(B)),"clique interface")
            if p is not None:_ck(isinstance(q.children,tuple) and len(q.children)==len(B)+1,"child count")
            child=[]
            for k,j in enumerate((None,)+B):
                a={i:adj[i]&set(R) for i in R}
                b={i:(w[i][0],0) if j in adj[i] else w[i] for i in R}
                if p is not None:_ck(isinstance(q.children[k],GraphProof),"child proof")
                child.append(_run_graph(a,b,budget,q.children[k] if p is not None else None))
            st,s=_transfer(adj,w,s,R,B,tuple(child),replay=p is not None)
            hist.append((st,None))
        else:break
        if p is not None:_ck(st==q,"step replay")
        trace.append(st)
    if p is not None:_ck(next(qiter,None) is None and len(trace)==len(p.steps),"extra steps")
    if not s:
        bt=();count=0;assignment=None
        if p is not None:_ck(not p.buckets,"zero residual proof")
    else:
        if sum(max(a.bit_length(),b.bit_length())+1 for a,b in w.values())>MAX_ARITH_BITS:raise Hold("residual arithmetic budget")
        dims,fs=_graph_tables(adj,w)
        bt,raw,assignment=_bucket_solve(dims,fs,p.buckets if p is not None else None)
        z=s*raw;_ck(z.denominator==1,"count integrality");count=int(z)
        if count:
            _ck(assignment is not None,"positive return")
            for st,old in reversed(hist):
                if isinstance(st,Separator):
                    active=[k+1 for k,j in enumerate(st.boundary) if assignment[j]]
                    _ck(len(active)<=1,"clique witness")
                    child=st.children[active[0] if active else 0]
                    _ck(child.count>0 and child.witness is not None,"empty selected return")
                    assignment.update(child.witness)
                else:
                    ids=set(assignment)|set(st.group)|set(st.boundary)
                    assignment=_lift_graph(assignment,[(st,old)],{i:1 for i in ids},{i:(1,1) for i in ids})
        else:assignment=None
    if count:
        _ck(set(assignment)==set(original) and all(oldw[i][z]>0 for i,z in assignment.items())
            and all(not (assignment[i] and assignment[j]) for i in original for j in original[i]),"weighted witness")
    fresh=GraphProof(tuple(trace),bt,_ratio(s),count,tuple(sorted(assignment.items())) if assignment is not None else None)
    if p is not None:_ck(type(p.count) is int and fresh==p,"graph result")
    return fresh

def _finish(v,c,bs,qs,p=None):
    g=_graph(bs,qs)
    if g is None:
        if p is not None:_ck(p.graph is None,"graph gate")
        dims={i:len(b.weights) for i,b in enumerate(bs)}
        bt,count,a=_bucket_solve(dims,qs+tuple(Table((i,),b.weights) for i,b in enumerate(bs)),p.buckets if p is not None else None)
        node=None
    else:
        if p is not None:_ck(isinstance(p.graph,GraphProof) and not p.buckets,"graph proof gate")
        adj,w,bad,mass=g;node=_run_graph(adj,w,Budget(),p.graph if p is not None else None)
        bt=();count=node.count
        a={i:bad[i] if z else next(j for j,m in enumerate(mass[i]) if j!=bad[i] and m>0)
            for i,z in node.witness} if node.witness is not None else None
    _ck(0<=count<=1<<len(v),"count bound")
    return RecursiveProof(v,c,bs,qs,node,bt,count,_signed(v,bs,a,c,count))

def solve_recursive(variables,clauses,*,blocks=None):
    v,c=problem(variables,clauses);bs,qs=_quotient(v,c,blocks)
    return _finish(v,c,bs,qs)

def verify_recursive(variables,clauses,p):
    v,c=problem(variables,clauses)
    _ck(isinstance(p,RecursiveProof) and (p.variables,p.clauses)==(v,c),"input binding")
    bs,qs=_quotient(v,c,tuple(b.variables for b in p.blocks),replay=True)
    _ck((bs,qs)==(p.blocks,p.quotient),"profile quotient")
    q=_finish(v,c,bs,qs,p)
    _ck(type(p.count) is int and q==p,"recursive proof")
    return q.count

def recursive_report(variables,clauses,**kw):
    from .prime_curvature import prime_label,MAX_PRIME_VARIABLES
    p=solve_recursive(variables,clauses,**kw);verify_recursive(variables,clauses,p)
    return dict(status="SAT" if p.count else "UNSAT",model_count=p.count,
        curvature_positive=bool(p.count),witness=p.witness,
        prime_label=prime_label(p.variables,p.witness) if p.witness is not None and len(p.variables)<=MAX_PRIME_VARIABLES else None,proof=p)
