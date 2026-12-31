"""DWC: interleaved exact weighted graph reductions and residual bucket proof.
Positive rational global scale, primitive integer unary masses, exact lift.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import gcd,lcm,prod
from .complexity import problem
from .nonlinear import Hold
from .weighted_memory import (Block,Table,Bucket,_ck,_quotient,_graph,_twin_menu,
    _contract,_bucket_solve,_signed)

MAX_WEIGHT_BITS=16_384
MAX_SCALE_BITS=65_536
MAX_ARITH_BITS=1_000_000

@dataclass(frozen=True,slots=True)
class Reduction:
    kind:str
    group:tuple
    boundary:tuple
    updates:tuple
    scale:tuple

@dataclass(frozen=True,slots=True)
class DynamicProof:
    variables:tuple
    clauses:tuple
    blocks:tuple
    quotient:tuple
    graph:bool
    reductions:tuple
    buckets:tuple
    scale:tuple
    count:int
    witness:tuple|None

def _ratio(s):return s.numerator,s.denominator

def _bound(weights,s):
    if any(type(a) is not int or a<0 for w in weights.values() for a in w):raise ValueError("weight domain")
    if any(a.bit_length()>MAX_WEIGHT_BITS for w in weights.values() for a in w):raise Hold("dynamic weight bit budget")
    if max(s.numerator.bit_length(),s.denominator.bit_length())>MAX_SCALE_BITS:raise Hold("dynamic scale bit budget")
    _ck(s>=0,"scale sign")

def _remove(adj,w,group):
    for i in group:
        for j in tuple(adj[i]):adj[j].discard(i)
        del adj[i];del w[i]

def _primitive(a,b):
    g=gcd(a,b)
    return ((a//g,b//g),g) if g else ((0,0),1)

def _rational_primitive(a,b):
    """Independent exact rational normalization for verifier."""
    a,b=Fraction(a),Fraction(b)
    d=lcm(a.denominator,b.denominator)
    x,y=int(a*d),int(b*d)
    if not (x or y):return (0,0),Fraction(1)
    g=gcd(x,y)
    return (x//g,y//g),Fraction(g,d)

def _clique(adj,N):
    return all((N-{i})<=adj[i] for i in N)

def _apply(adj,w,s,kind,group,*,replay=False):
    """Exact one-step graph reduction; verifier uses rational transfer."""
    _ck(isinstance(group,tuple) and group and tuple(sorted(set(group)))==group
        and all(type(i) is int and i in adj for i in group),"reduction group")
    root=group[0];old=tuple(w[i] for i in group);boundary=tuple(sorted(set().union(*(adj[i] for i in group))-set(group)))
    changed=[]
    if kind in ("clique_twin","independent_twin"):
        _ck(len(group)>1,"twin length")
        if sum(max(a.bit_length(),b.bit_length())+1 for a,b in old)>MAX_ARITH_BITS:raise Hold("module arithmetic budget")
        _,history=_contract(adj,w,group,kind=="clique_twin",replay=replay)
        _ck(history==old)
        w[root],factor=_primitive(*w[root]);s*=factor
        changed=[root]
    elif kind=="force_good":
        _ck(len(group)==1 and w[root][1]==0,"force good gate")
        s*=w[root][0];_remove(adj,w,group)
    elif kind=="force_bad":
        _ck(len(group)==1 and w[root][0]==0 and w[root][1]>0,"force bad gate")
        if sum(w[j][0].bit_length() for j in boundary)>MAX_ARITH_BITS:raise Hold("forced arithmetic budget")
        s*=w[root][1]*prod(w[j][0] for j in boundary)
        _remove(adj,w,(root,)+boundary)
    elif kind=="simplicial":
        _ck(len(group)==1 and _clique(adj,set(boundary)),"simplicial gate")
        a,b=w[root];total=a+b
        _ck(total>0,"zero simplicial mass")
        # All feasible outside patterns have at most one bad neighbor.
        # Scale by a+b and attenuate each neighbor's bad mass by a/(a+b).
        s*=total
        if replay:
            for j in boundary:
                x,y=w[j]
                w[j],factor=_rational_primitive(Fraction(x),Fraction(y*a,total))
                s*=factor
                _bound(w,s)
        else:
            if total.bit_length()*len(boundary)>MAX_ARITH_BITS:raise Hold("transfer arithmetic budget")
            for j in boundary:
                x,y=w[j]
                if (x.bit_length()+total.bit_length()>MAX_ARITH_BITS or y.bit_length()+a.bit_length()>MAX_ARITH_BITS):
                    raise Hold("transfer arithmetic budget")
                if not (x*total or y*a):w[j],factor=(0,0),total
                else:w[j],factor=_primitive(x*total,y*a)
                s*=Fraction(factor,total)
                _bound(w,s)
        changed=list(boundary);_remove(adj,w,group)
    else:raise ValueError("unknown reduction")
    _bound(w,s)
    st=Reduction(kind,group,boundary,tuple((i,*w[i]) for i in changed),_ratio(s))
    return st,old,s

def _choose(adj,w):
    for i in sorted(adj):
        if w[i][1]==0:return "force_good",(i,)
        if w[i][0]==0:return "force_bad",(i,)
    menu=_twin_menu(adj)
    if menu:
        g,clique=min(menu,key=lambda t:(-len(t[0]),not t[1],t[0]))
        return ("clique_twin" if clique else "independent_twin"),g
    for i in sorted(adj,key=lambda j:(len(adj[j]),j)):
        if _clique(adj,adj[i]):return "simplicial",(i,)
    return None

def _graph_tables(adj,w):
    return ({i:2 for i in adj},
        tuple(Table((i,),w[i]) for i in sorted(adj))+
        tuple(Table((i,j),(1,1,1,0)) for i in sorted(adj) for j in sorted(adj[i]) if i<j))

def _lift_graph(assignment,history,bad,mass):
    for st,old in reversed(history):
        group=st.group;root=group[0]
        if st.kind=="force_good":
            assignment[root]=0
        elif st.kind=="force_bad":
            assignment[root]=1
            for i in st.boundary:assignment[i]=0
        elif st.kind=="simplicial":
            assignment[root]=0 if old[0][0] else 1
            _ck(not assignment[root] or not any(assignment[i] for i in st.boundary),"simplicial lift")
        else:
            bit=assignment.pop(root)
            if not bit:chosen=[0]*len(group)
            elif st.kind=="clique_twin":
                i=next((i for i,(_,b) in enumerate(old) if b and all(old[j][0] for j in range(len(old)) if j!=i)),None)
                _ck(i is not None,"twin lift");chosen=[int(k==i) for k in range(len(group))]
            else:
                chosen=[int(a==0) for a,b in old]
                if not any(chosen):chosen[next(i for i,(_,b) in enumerate(old) if b)]=1
            _ck(all(old[i][z]>0 for i,z in enumerate(chosen)),"module lift")
            assignment.update(zip(group,chosen,strict=True))
    return {i:bad[i] if z else next(j for j,w in enumerate(mass[i]) if j!=bad[i] and w>0) for i,z in assignment.items()}

def _dynamic(bs,qs,steps=None,buckets=None):
    g=_graph(bs,qs)
    if g is None:return None
    adj,w,bad,mass=g;s=Fraction(1);trace=[];history=[]
    if steps is not None:
        _ck(len(steps)<=len(bs),"reduction length")
        for q in steps:
            _ck(s>0 and isinstance(q,Reduction),"reduction after zero")
            st,old,s=_apply(adj,w,s,q.kind,q.group,replay=True)
            _ck(st==q,"reduction replay")
            trace.append(st);history.append((st,old))
    else:
        while adj and s:
            choice=_choose(adj,w)
            if choice is None:break
            st,old,s=_apply(adj,w,s,*choice)
            trace.append(st);history.append((st,old))
    if s==0:
        _ck(buckets is None or not buckets,"zero has no residual proof")
        return tuple(trace),(),_ratio(s),0,None
    dims,fs=_graph_tables(adj,w)
    # Before generic residual elimination, cap a conservative total bit proxy
    # for the integer product of remaining normalized masses.
    if sum(max(a.bit_length(),b.bit_length())+1 for a,b in w.values())>MAX_ARITH_BITS:
        raise Hold("residual arithmetic budget")
    btrace,raw,assignment=_bucket_solve(dims,fs,buckets)
    count=s*raw
    _ck(count.denominator==1,"nonintegral original count")
    count=int(count)
    if count:
        _ck(assignment is not None,"missing residual witness")
        assignment=_lift_graph(assignment,history,bad,mass)
    else:assignment=None
    return tuple(trace),btrace,_ratio(s),count,assignment

def solve_dynamic(variables,clauses,*,blocks=None,use_graph=True):
    _ck(type(use_graph) is bool,"graph flag")
    v,c=problem(variables,clauses);bs,qs=_quotient(v,c,blocks)
    out=_dynamic(bs,qs) if use_graph else None
    if out is None:
        dims={i:len(b.weights) for i,b in enumerate(bs)}
        fs=qs+tuple(Table((i,),b.weights) for i,b in enumerate(bs))
        bt,count,assignment=_bucket_solve(dims,fs);r=();scale=(1,1);graph=False
    else:r,bt,scale,count,assignment=out;graph=True
    _ck(0<=count<=1<<len(v),"count bound")
    return DynamicProof(v,c,bs,qs,graph,r,bt,scale,count,_signed(v,bs,assignment,c,count))

def verify_dynamic(variables,clauses,p):
    v,c=problem(variables,clauses)
    _ck(isinstance(p,DynamicProof) and (p.variables,p.clauses)==(v,c),"dynamic input")
    bs,qs=_quotient(v,c,tuple(b.variables for b in p.blocks),replay=True)
    _ck((bs,qs)==(p.blocks,p.quotient) and type(p.graph) is bool,"profile quotient")
    if p.graph:
        out=_dynamic(bs,qs,p.reductions,p.buckets);_ck(out is not None,"graph gate")
        _,_,scale,count,assignment=out
    else:
        _ck(not p.reductions,"unexpected reductions")
        dims={i:len(b.weights) for i,b in enumerate(bs)}
        fs=qs+tuple(Table((i,),b.weights) for i,b in enumerate(bs))
        _,count,assignment=_bucket_solve(dims,fs,p.buckets);scale=(1,1)
    _ck(type(p.count) is int and p.count==count and 0<=count<=1<<len(v)
        and p.scale==scale and p.witness==_signed(v,bs,assignment,c,count),"dynamic result")
    return count

def dynamic_report(variables,clauses,**kw):
    from .prime_curvature import prime_label,MAX_PRIME_VARIABLES
    p=solve_dynamic(variables,clauses,**kw);verify_dynamic(variables,clauses,p)
    return dict(status="SAT" if p.count else "UNSAT",model_count=p.count,curvature_positive=bool(p.count),
        witness=p.witness,prime_label=prime_label(p.variables,p.witness)
        if p.witness is not None and len(p.variables)<=MAX_PRIME_VARIABLES else None,proof=p)
