"""DSC: existential seam compression over GF(2) after verified affine closure.
Exact support/count for a declared factor decomposition; bounded interface rank.
"""
from dataclasses import dataclass
from .nonlinear import Hold
from .complexity import problem
from .zero_recognition import (GF2,Step,parity,projected,lift,xor_combination,
    factors_for,local_project,affine_consequences,defect_rows)

MAX_WIDTH=12
MAX_PAIRS=2_000_000

def basis(rows,d):
    s=GF2(d)
    for r in rows:s.insert(r)
    return tuple(r for _,(r,_) in sorted(s.rows.items()))

class Decoder:
    """Decode a row as a linear combination of the original supplied rows."""
    def __init__(self,rows):
        self.piv={}
        for i,row in enumerate(rows):
            r=row;c=1<<i
            while r:
                j=(r&-r).bit_length()-1
                if j not in self.piv:self.piv[j]=(r,c);break
                q,z=self.piv[j];r^=q;c^=z
    def decode(self,row):
        c=0
        while row:
            p=(row&-row).bit_length()-1
            if p not in self.piv:raise ValueError("row outside seam span")
            q,z=self.piv[p];row^=q;c^=z
        return c

def intersection(a,b,d):
    """Return basis of A intersect B by tracking dependencies modulo B."""
    b=basis(b,d);out=[];piv={}
    for x in basis(a,d):
        r=x
        for q in b:
            if r&(q&-q):r^=q
        source=x
        while r:
            p=(r&-r).bit_length()-1
            if p not in piv:piv[p]=(r,source);break
            q,s=piv[p];r^=q;source^=s
        else:out.append(source)
    return basis(out,d)

def checked_intersection(a,b,d):
    z=intersection(a,b,d)
    da,db=Decoder(a),Decoder(b)
    for row in z:da.decode(row);db.decode(row)
    if len(z)!=len(basis(a,d))+len(basis(b,d))-len(basis(a+b,d)):
        raise ValueError("intersection rank")
    return z

def sig_from(t,rows):
    return sum(parity(t&r)<<i for i,r in enumerate(rows))

def transform(sig,masks):
    return sum(parity(sig&m)<<i for i,m in enumerate(masks))

def representative(d,rows,sig):
    p=GF2(d)
    for i,r in enumerate(rows):p.insert(r,sig>>i&1)
    if p.inconsistent or p.rank!=len(rows):raise ValueError("invalid signature basis")
    return p.particular()

@dataclass(frozen=True,slots=True)
class Prep:
    steps:tuple
    contradiction:int|None
    x:int
    columns:tuple

def prepare(v,fs):
    """NZR affine closure only, without constructing the global truth quotient."""
    s=GF2(len(v));steps=[]
    while True:
        before=s.rank;x,cols=s.affine()
        for i,f in enumerate(fs):
            z,_,u=local_project(f,x,cols)
            good=f.allowed&{z^w for w in u}
            if not good:return Prep(tuple(steps),i,x,cols)
            old=s.rank
            for a,b in affine_consequences(good,len(f.scope)):
                row=lift(a,f.scope)
                if s.insert(row,b):steps.append(Step(i,row,b))
                if s.inconsistent:raise ValueError("affine implication inconsistency")
            if s.rank!=old:x,cols=s.affine()
        if s.rank==before:return Prep(tuple(steps),None,x,cols)

def verify_prepare(v,fs,p):
    s=GF2(len(v))
    for st in p.steps:
        if not isinstance(st,Step) or type(st.factor) is not int or not 0<=st.factor<len(fs) or st.row<=0 or st.rhs not in (0,1):
            raise ValueError("invalid affine row")
        f=fs[st.factor];x,cols=s.affine();local=projected(x,f.scope)
        support={local}
        for c in cols:
            a=projected(c,f.scope);support|={z^a for z in support}
        good=support&f.allowed;mask=projected(st.row,f.scope)
        if not good or lift(mask,f.scope)!=st.row or not all(parity(mask&w)==st.rhs for w in good):
            raise ValueError("unsupported affine row")
        if not s.insert(st.row,st.rhs) or s.inconsistent:raise ValueError("invalid affine step")
    if (p.x,p.columns)!=s.affine():raise ValueError("bad affine basis")
    if p.contradiction is not None:
        if type(p.contradiction) is not int or not 0<=p.contradiction<len(fs):raise ValueError("contradiction factor")
        f=fs[p.contradiction];z,_,u=local_project(f,p.x,p.columns)
        if f.allowed&{z^w for w in u}:raise ValueError("false contradiction")
    else:
        for f in fs:
            z,_,u=local_project(f,p.x,p.columns);good=f.allowed&{z^w for w in u}
            if not good:raise ValueError("missed contradiction")
            a0=min(good)
            for a,b in affine_consequences(good,len(f.scope)):
                if not all(parity(a&w)==b for w in {z^t for t in u}):raise ValueError("closure incomplete")
    return True

@dataclass(frozen=True,slots=True)
class Cut:
    rows:tuple
    truth:tuple

def cuts(fs,p):
    d=len(p.columns);out=[]
    for f in fs:
        rows=basis(defect_rows(f,p.x,p.columns),d)
        truth=[]
        for y in range(1<<len(rows)):
            t=representative(d,rows,y);x=p.x^xor_combination(t,p.columns)
            if projected(x,f.scope) in f.allowed:truth.append(y)
        out.append(Cut(rows,tuple(truth)))
    return tuple(out)

def verify_cuts(fs,p,cs):
    d=len(p.columns)
    if len(fs)!=len(cs):raise ValueError("factor cut count")
    for f,c in zip(fs,cs,strict=True):
        if basis(c.rows,d)!=c.rows or len(c.rows)>len(f.scope):raise ValueError("factor row basis")
        s=GF2(d)
        for row in c.rows:s.insert(row)
        _,kernel=s.affine();z,_,u=local_project(f,p.x,p.columns)
        for t in kernel:
            shift=projected(xor_combination(t,p.columns),f.scope)
            if any(((z^w) in f.allowed)!=((z^w^shift) in f.allowed) for w in u):
                raise ValueError("factor cut loses truth")
        expected=tuple(y for y in range(1<<len(c.rows)) if projected(p.x^xor_combination(representative(d,c.rows,y),p.columns),f.scope) in f.allowed)
        if c.truth!=expected:raise ValueError("factor table")
    return True

@dataclass(frozen=True,slots=True)
class Node:
    leaf:int
    left:int
    right:int
    span:tuple
    boundary:tuple
    table:tuple # (signature, value, first left signature or leaf selection, first right signature)

@dataclass(frozen=True,slots=True)
class Result:
    variables:tuple
    clauses:tuple
    prep:Prep
    cuts:tuple
    nodes:tuple
    root:int
    width:int
    global_rank:int
    pairs:int
    decision_only:bool
    satisfiable:bool
    count:int|None
    witness:tuple|None

def _layout(cs,d,order):
    if sorted(order)!=list(range(len(cs))):raise ValueError("factor order must be permutation")
    nodes=[]
    def rec(ids):
        if len(ids)==1:
            i=len(nodes);nodes.append([ids[0],-1,-1,cs[ids[0]].rows,()]);return i
        k=len(ids)//2;l=rec(ids[:k]);r=rec(ids[k:])
        i=len(nodes);nodes.append([-1,l,r,basis(nodes[l][3]+nodes[r][3],d),()]);return i
    root=rec(tuple(order))
    def descend(i,other):
        leaf,l,r,w,_=nodes[i]
        nodes[i][4]=intersection(w,other,d)
        if leaf<0:
            descend(l,basis(other+nodes[r][3],d))
            descend(r,basis(other+nodes[l][3],d))
    descend(root,())
    return nodes,root

def _plans(left,right,parent,d):
    overlap=intersection(left.span,right.span,d)
    dl,dr=Decoder(left.boundary),Decoder(right.boundary)
    lm=tuple(dl.decode(a) for a in overlap);rm=tuple(dr.decode(a) for a in overlap)
    join=Decoder(left.boundary+right.boundary);mask=(1<<len(left.boundary))-1
    split=tuple(join.decode(a) for a in parent)
    return lm,rm,tuple(a&mask for a in split),tuple(a>>len(left.boundary) for a in split)

def _merge(left,right,boundary,d,decision,remaining):
    lm,rm,lp,rp=_plans(left,right,boundary,d)
    index={}
    for y,b,_,_ in right.table:index.setdefault(transform(y,rm),[]).append((y,b,transform(y,rp)))
    out={};pairs=0
    for x,a,_,_ in left.table:
        for y,b,ry in index.get(transform(x,lm),()):
            pairs+=1
            if pairs>remaining:raise Hold("seam pair budget")
            z=transform(x,lp)^ry
            if z not in out:out[z]=(0,x,y)
            old,u,v=out[z];out[z]=(1 if decision else old+a*b,u,v)
    return tuple((z,*val) for z,val in sorted(out.items())),pairs

def _witness(v,p,cs,nodes,root):
    s=GF2(len(p.columns))
    def visit(i,sig):
        n=nodes[i];_,_,a,b=next(e for e in n.table if e[0]==sig)
        if n.leaf>=0:
            c=cs[n.leaf]
            for j,row in enumerate(c.rows):s.insert(row,a>>j&1)
        else:visit(n.left,a);visit(n.right,b)
    visit(root,0)
    if s.inconsistent:raise ValueError("gluing witness inconsistent")
    x=p.x^xor_combination(s.particular(),p.columns)
    return tuple(a if x>>i&1 else -a for i,a in enumerate(v))

def solve_seam(variables,clauses,*,order=None,max_width=MAX_WIDTH,decision_only=False):
    if type(max_width) is not int or not 0<=max_width<=MAX_WIDTH:raise ValueError("width budget")
    if type(decision_only) is not bool:raise ValueError("decision flag")
    v,c=problem(variables,clauses);fs=factors_for(v,c);p=prepare(v,fs);d=len(p.columns)
    if p.contradiction is not None:
        return Result(v,c,p,(),(),-1,0,0,0,decision_only,False,None if decision_only else 0,None)
    cs=cuts(fs,p)
    if not cs:
        return Result(v,c,p,(),(),-1,0,0,0,decision_only,True,None if decision_only else 1<<d,
                      tuple(a if p.x>>i&1 else -a for i,a in enumerate(v)))
    layout,root=_layout(cs,d,tuple(range(len(cs))) if order is None else tuple(order))
    width=max(len(x[4]) for x in layout)
    if width>max_width:raise Hold("seam width budget")
    nodes=[];pairs=0
    for leaf,l,r,w,b in layout:
        if leaf>=0:
            c0=cs[leaf];dc=Decoder(c0.rows);m=tuple(dc.decode(a) for a in b);out={}
            for y in c0.truth:
                z=transform(y,m)
                if z not in out:out[z]=(0,y,-1)
                a,u,k=out[z];out[z]=(1 if decision_only else a+1,u,k)
            table=tuple((z,*a) for z,a in sorted(out.items()))
        else:
            table,k=_merge(nodes[l],nodes[r],b,d,decision_only,MAX_PAIRS-pairs);pairs+=k
        nodes.append(Node(leaf,l,r,w,b,table))
    n=nodes[root];sat=bool(n.table);r=len(n.span)
    count=None if decision_only else (n.table[0][1]<<(d-r) if sat else 0)
    result=Result(v,c,p,cs,tuple(nodes),root,width,r,pairs,decision_only,sat,count,_witness(v,p,cs,nodes,root) if sat else None)
    return result

def verify_seam(variables,clauses,result):
    """Independent table replay by compatible child-pair merge; all scopes and
    intersections checked. Does not invoke solve_seam or its indexed merger."""
    v,c=problem(variables,clauses);fs=factors_for(v,c)
    def need(ok):
        if not ok:raise ValueError("invalid decision seam proof")
    need(isinstance(result,Result) and (result.variables,result.clauses)==(v,c))
    p=result.prep;verify_prepare(v,fs,p);d=len(p.columns);dec=result.decision_only
    need(type(dec) is bool and type(result.satisfiable) is bool)
    if p.contradiction is not None or not fs:
        sat=p.contradiction is None
        need(result.root==-1 and not result.nodes and not result.cuts and result.width==result.global_rank==result.pairs==0)
        need(result.satisfiable==sat and result.count==(None if dec else (1<<d if sat else 0)))
    else:
        cs=result.cuts;verify_cuts(fs,p,cs)
        ns=result.nodes;root=result.root;need(len(ns)==2*len(fs)-1 and root==len(ns)-1)
        seen=set();leaves=set()
        def visit(i,outside):
            need(type(i) is int and 0<=i<len(ns) and i not in seen);seen.add(i)
            n=ns[i];need(basis(n.span,d)==n.span)
            need(checked_intersection(n.span,outside,d)==n.boundary and len(n.boundary)<=MAX_WIDTH)
            if n.leaf>=0:
                need(n.left==n.right==-1 and n.leaf not in leaves and n.leaf<len(cs))
                leaves.add(n.leaf);need(n.span==cs[n.leaf].rows)
            else:
                need(0<=n.left<i and 0<=n.right<i and n.left!=n.right)
                l,r=ns[n.left],ns[n.right]
                need(n.span==basis(l.span+r.span,d))
                visit(n.left,basis(outside+r.span,d));visit(n.right,basis(outside+l.span,d))
        visit(root,());need(len(seen)==len(ns) and len(leaves)==len(fs))
        pairs=0
        for n in ns:
            expected={}
            if n.leaf>=0:
                co=cs[n.leaf];de=Decoder(co.rows)
                for y in co.truth:
                    z=sum(parity(y&de.decode(row))<<j for j,row in enumerate(n.boundary))
                    if z not in expected:expected[z]=[0,y,-1]
                    expected[z][0]=1 if dec else expected[z][0]+1
            else:
                l,r=ns[n.left],ns[n.right];I=checked_intersection(l.span,r.span,d)
                dl,dr,dj=Decoder(l.boundary),Decoder(r.boundary),Decoder(l.boundary+r.boundary)
                dlI=[dl.decode(x) for x in I];drI=[dr.decode(x) for x in I]
                mask=(1<<len(l.boundary))-1
                splits=[dj.decode(x) for x in n.boundary]
                # independent replay: group right by actual overlap bit vector
                groups={}
                for y,b,_,_ in r.table:
                    key=tuple(parity(y&m) for m in drI);groups.setdefault(key,[]).append((y,b))
                for x,a,_,_ in l.table:
                    for y,b in groups.get(tuple(parity(x&m) for m in dlI),()):
                        pairs+=1;need(pairs<=MAX_PAIRS)
                        z=sum((parity(x&(s&mask))^parity(y&(s>>len(l.boundary))))<<j for j,s in enumerate(splits))
                        if z not in expected:expected[z]=[0,x,y]
                        expected[z][0]=1 if dec else expected[z][0]+a*b
            need(n.table==tuple((z,*a) for z,a in sorted(expected.items())))
        sat=bool(ns[root].table)
        need(result.satisfiable==sat and result.width==max(len(n.boundary) for n in ns) and result.global_rank==len(ns[root].span) and result.pairs==pairs)
        need(result.count==(None if dec else (ns[root].table[0][1]<<(d-result.global_rank) if sat else 0)))
    if result.satisfiable:
        a=result.witness;need(isinstance(a,tuple) and tuple(map(abs,a))==v and all(any(l in a for l in f) for f in c))
    else:need(result.witness is None)
    return result.satisfiable if dec else result.count

def decision_report(variables,clauses,**kwargs):
    from .prime_curvature import prime_label,MAX_PRIME_VARIABLES
    p=solve_seam(variables,clauses,decision_only=True,**kwargs)
    verify_seam(variables,clauses,p)
    return {"status":"SAT" if p.satisfiable else "UNSAT","curvature_positive":p.satisfiable,
            "seam_width":p.width,"witness":p.witness,"prime_label":prime_label(p.variables,p.witness) if p.witness is not None and len(p.variables)<=MAX_PRIME_VARIABLES else None,"proof":p}
