"""IWM: exact intrinsic block-profile quotient and integer marginal memory.
Sum-product and weighted graph module contraction; no generic polynomial bound.
"""
from dataclasses import dataclass
from collections import defaultdict
from itertools import product
from math import prod
from .complexity import problem
from .nonlinear import Hold
from .adaptive_return import _group

MAX_BLOCK=8
MAX_CELLS=65_536
MAX_WORK=2_000_000

@dataclass(frozen=True,slots=True)
class Block:
    variables:tuple
    labels:tuple
    reps:tuple
    weights:tuple

@dataclass(frozen=True,slots=True)
class Table:
    scope:tuple
    values:tuple

@dataclass(frozen=True,slots=True)
class Bucket:
    variable:int
    marginal:Table

@dataclass(frozen=True,slots=True)
class Twin:
    group:tuple
    clique:bool
    weights:tuple

@dataclass(frozen=True,slots=True)
class CountProof:
    variables:tuple
    clauses:tuple
    blocks:tuple
    quotient:tuple
    graph:bool
    twins:tuple
    buckets:tuple
    count:int
    witness:tuple|None

def _ck(ok,msg="invalid weighted memory proof"):
    if not ok:raise ValueError(msg)

def _partition(v,groups,blocks):
    if blocks is None:
        d=defaultdict(list);inc={x:[] for x in v}
        for i,(s,_) in enumerate(groups):
            for a in s:inc[a].append(i)
        for a in v:d[tuple(inc[a])].append(a)
        blocks=tuple(tuple(g[i:i+MAX_BLOCK]) for g in d.values() for i in range(0,len(g),MAX_BLOCK))
    else:blocks=tuple(tuple(b) for b in blocks)
    _ck(all(b and len(b)<=MAX_BLOCK for b in blocks),"block arity")
    flat=tuple(a for b in blocks for a in b)
    _ck(len(flat)==len(v) and set(flat)==set(v) and all(type(a) is int for a in flat),"block partition")
    return blocks

def _truth(scope,clauses,replay):
    if replay:
        pos={a:1<<i for i,a in enumerate(scope)}
        tests=tuple(tuple((pos[abs(l)],l>0) for l in q) for q in clauses)
        return tuple(int(all(any(bool(z&m)==sign for m,sign in q) for q in tests))
                     for z in range(1<<len(scope)))
    positions={a:i for i,a in enumerate(scope)}
    forbidden={sum(1<<positions[-l] for l in c if l<0) for c in clauses}
    return tuple(int(z not in forbidden) for z in range(1<<len(scope)))

def _quotient(v,c,partition=None,replay=False):
    groups=_group(c);parts=_partition(v,groups,partition)
    truth=tuple(_truth(s,q,replay) for s,q in groups)
    owner={a:i for i,b in enumerate(parts) for a in b}
    incident=[[] for _ in parts]
    for i,(s,_) in enumerate(groups):
        for b in sorted({owner[a] for a in s}):incident[b].append(i)
    bs=[];work=0
    for j,b in enumerate(parts):
        pos={a:i for i,a in enumerate(b)};profiles=[]
        for i in incident[j]:
            s=groups[i][0];table=truth[i]
            inner=tuple((k,pos[a]) for k,a in enumerate(s) if a in pos)
            outer=tuple(k for k,a in enumerate(s) if a not in pos)
            outside=tuple(sum(((z>>i)&1)<<k for i,k in enumerate(outer)) for z in range(1<<len(outer)))
            # Local cofactor profiles: one distinct truth word per block state.
            # Cache equivalent partial block assignments; no full product of blocks.
            cache={};column=[]
            for x in range(1<<len(b)):
                y=sum(((x>>i)&1)<<k for k,i in inner)
                if y not in cache:
                    work+=len(outside)
                    if work>MAX_WORK:raise Hold("profile work budget")
                    cache[y]=sum(table[y|z]<<i for i,z in enumerate(outside))
                column.append(cache[y])
            profiles.append(tuple(column))
        labels=[];reps=[];weights=[];seen={}
        for x in range(1<<len(b)):
            key=tuple(a[x] for a in profiles)
            if key not in seen:seen[key]=len(reps);reps.append(x);weights.append(0)
            z=seen[key];labels.append(z);weights[z]+=1
        bs.append(Block(b,tuple(labels),tuple(reps),tuple(weights)))
    factors=[]
    for i,(s,_) in enumerate(groups):
        scope=tuple(sorted({owner[a] for a in s}));lens=tuple(len(bs[j].reps) for j in scope)
        size=prod(lens);work+=size
        if size>MAX_CELLS or work>MAX_WORK:raise Hold("quotient table budget")
        pos={a:k for k,a in enumerate(s)}
        local=[]
        for j in scope:
            masks=tuple(sum(((x>>k)&1)<<pos[a] for k,a in enumerate(bs[j].variables) if a in pos) for x in bs[j].reps)
            local.append(masks)
        vals=tuple(truth[i][sum(local[k][x] for k,x in enumerate(z))] for z in product(*(range(d) for d in lens)))
        factors.append(Table(scope,vals))
    return tuple(bs),tuple(factors)

def _value(f,assign,dims):
    idx=0
    for j in f.scope:idx=idx*dims[j]+assign[j]
    return f.values[idx]

def _marginal(var,fs,dims,remaining,replay=False):
    bucket=tuple(f for f in fs if var in f.scope)
    scope=tuple(sorted({j for f in bucket for j in f.scope if j!=var}))
    cells=prod(dims[j] for j in scope)*dims[var]
    work=cells*max(1,len(bucket))
    if cells>MAX_CELLS or work>remaining:raise Hold("weighted bucket budget")
    values=[]
    for z in product(*(range(dims[j]) for j in scope)):
        assignment=dict(zip(scope,z,strict=True));total=0
        for t in range(dims[var]):
            assignment[var]=t
            if replay:
                value=1
                for f in bucket:value*=_value(f,assignment,dims)
            else:value=prod(_value(f,assignment,dims) for f in bucket)
            total+=value
        values.append(total)
    return bucket,Table(scope,tuple(values)),work

def _bucket_solve(dims,fs,steps=None):
    fs=list(fs);active=set(dims);proof=[];history=[];remaining=MAX_WORK
    if steps is not None:
        _ck(len(steps)==len(active),"bucket length");given=iter(steps)
    while active:
        if steps is None:
            v=min(active,key=lambda i:(prod(dims[j] for j in {i}|{j for f in fs if i in f.scope for j in f.scope}),i))
        else:
            st=next(given);_ck(isinstance(st,Bucket) and st.variable in active,"bucket variable");v=st.variable
        bucket,out,work=_marginal(v,fs,dims,remaining,replay=steps is not None);remaining-=work
        fresh=Bucket(v,out)
        if steps is not None:_ck(st==fresh,"bucket marginal")
        proof.append(fresh);history.append((v,bucket))
        fs=[f for f in fs if v not in f.scope]+[out];active.remove(v)
    _ck(all(not f.scope for f in fs))
    count=prod(f.values[0] for f in fs);assignment=None
    if count:
        assignment={}
        for v,bucket in reversed(history):
            for t in range(dims[v]):
                assignment[v]=t
                if all(_value(f,assignment,dims)>0 for f in bucket):break
            else:raise ValueError("no positive return")
    return tuple(proof),count,assignment

def _graph(bs,qs):
    """Recognize arbitrary binary exclusion graph with one consistent bad class.
    Unary tables filter masses; isolated vertices have arbitrary bad class zero."""
    dims={i:len(b.weights) for i,b in enumerate(bs)}
    mass={i:list(b.weights) for i,b in enumerate(bs)};edges=set();bad={}
    for f in qs:
        if all(f.values):continue
        if len(f.scope)==1:
            i=f.scope[0];mass[i]=[a*b for a,b in zip(mass[i],f.values,strict=True)]
        elif len(f.scope)==2:
            i,j=f.scope;z=[k for k,x in enumerate(f.values) if not x]
            if len(z)!=1:return None
            a,b=divmod(z[0],dims[j])
            if (i in bad and bad[i]!=a) or (j in bad and bad[j]!=b):return None
            bad[i]=a;bad[j]=b;edges.add((i,j))
        else:return None
    adj={i:set() for i in dims}
    for i,j in edges:adj[i].add(j);adj[j].add(i)
    for i in dims:bad.setdefault(i,0)
    weights={i:(sum(mass[i])-mass[i][bad[i]],mass[i][bad[i]]) for i in dims}
    return adj,weights,bad,mass

def _twin_menu(adj):
    closed=defaultdict(list);opened=defaultdict(list)
    for i in sorted(adj):
        closed[frozenset(adj[i]|{i})].append(i)
        opened[frozenset(adj[i])].append(i)
    return tuple((tuple(g),clique) for d,clique in ((closed,True),(opened,False)) for g in d.values() if len(g)>1)

def _contract(adj,weights,group,clique,*,replay=False):
    active=set(adj);g=set(group)
    _ck(type(clique) is bool and len(group)>=2 and len(g)==len(group) and g<=active and tuple(sorted(g))==group,"twin group")
    ext=adj[group[0]]-g
    for i in group:
        _ck(adj[i]-g==ext and adj[i]&g==(g-{i} if clique else set()),"non-module")
    old=tuple(weights[i] for i in group)
    a=prod(x for x,_ in old)
    if clique:
        if replay:b=sum(w*prod(old[j][0] for j in range(len(old)) if j!=i) for i,(_,w) in enumerate(old))
        else:
            a,b=1,0
            for x,y in old:a,b=a*x,b*x+a*y
    else:
        if replay:b=prod(x+y for x,y in old)-a
        else:
            a,b=1,0
            for x,y in old:a,b=a*x,b*(x+y)+a*y
    root=group[0]
    for i in group:del adj[i];del weights[i]
    for j in ext:adj[j]-=g;adj[j].add(root)
    adj[root]=set(ext);weights[root]=(a,b)
    return Twin(group,clique,(a,b)),old

def _graph_solve(bs,qs,twins=None,buckets=None):
    g=_graph(bs,qs)
    if g is None:return None
    adj,weights,bad,mass=g;proof=[];history=[]
    if twins is None:
        while True:
            menu=_twin_menu(adj)
            if not menu:break
            group,clique=min(menu,key=lambda t:(-len(t[0]),not t[1],t[0]))
            st,old=_contract(adj,weights,group,clique);proof.append(st);history.append((st,old))
    else:
        _ck(len(twins)<=len(bs),"twin length")
        for st in twins:
            _ck(isinstance(st,Twin),"twin type")
            actual,old=_contract(adj,weights,st.group,st.clique,replay=True)
            _ck(actual==st,"twin weights");proof.append(actual);history.append((actual,old))
    dims={i:2 for i in adj}
    fs=tuple(Table((i,),weights[i]) for i in sorted(adj))+tuple(Table((i,j),(1,1,1,0)) for i in sorted(adj) for j in sorted(adj[i]) if i<j)
    trace,count,assignment=_bucket_solve(dims,fs,buckets)
    if assignment is not None:
        for st,old in reversed(history):
            group=st.group;bit=assignment.pop(group[0])
            if bit==0:chosen=[0]*len(group)
            elif st.clique:
                selected=next((i for i,(_,b) in enumerate(old) if b and all(old[j][0] for j in range(len(old)) if j!=i)),None)
                _ck(selected is not None,"clique return");chosen=[int(i==selected) for i in range(len(group))]
            else:
                chosen=[int(a==0) for a,b in old]
                if not any(chosen):chosen[next(i for i,(a,b) in enumerate(old) if b)]=1
            _ck(all(old[i][z]>0 for i,z in enumerate(chosen)),"twin return")
            assignment.update(zip(group,chosen,strict=True))
        assignment={i:bad[i] if z else next(j for j,w in enumerate(mass[i]) if j!=bad[i] and w>0) for i,z in assignment.items()}
    return tuple(proof),trace,count,assignment

def _signed(v,bs,assignment,c,count):
    if not count:return None
    values={}
    for i,b in enumerate(bs):
        z=b.reps[assignment[i]]
        values.update((a,bool(z>>j&1)) for j,a in enumerate(b.variables))
    w=tuple(a if values[a] else -a for a in v);signs=set(w)
    _ck(all(any(l in signs for l in q) for q in c),"original witness")
    return w

def solve_weighted(variables,clauses,*,blocks=None,use_graph=True):
    _ck(type(use_graph) is bool,"graph mode")
    v,c=problem(variables,clauses);bs,qs=_quotient(v,c,blocks)
    g=_graph_solve(bs,qs) if use_graph else None
    if g is None:
        dims={i:len(b.weights) for i,b in enumerate(bs)}
        fs=qs+tuple(Table((i,),b.weights) for i,b in enumerate(bs))
        trace,count,assignment=_bucket_solve(dims,fs);twins=();graph=False
    else:twins,trace,count,assignment=g;graph=True
    return CountProof(v,c,bs,qs,graph,twins,trace,count,_signed(v,bs,assignment,c,count))

def verify_weighted(variables,clauses,p):
    v,c=problem(variables,clauses)
    _ck(isinstance(p,CountProof) and (p.variables,p.clauses)==(v,c),"weighted input")
    bs,qs=_quotient(v,c,tuple(b.variables for b in p.blocks),replay=True)
    _ck(bs==p.blocks and qs==p.quotient,"profile quotient")
    _ck(type(p.graph) is bool,"graph flag")
    if p.graph:
        g=_graph_solve(bs,qs,p.twins,p.buckets);_ck(g is not None,"graph gate")
        _,_,count,assignment=g
    else:
        _ck(not p.twins,"unexpected module")
        dims={i:len(b.weights) for i,b in enumerate(bs)}
        fs=qs+tuple(Table((i,),b.weights) for i,b in enumerate(bs))
        _,count,assignment=_bucket_solve(dims,fs,p.buckets)
    _ck(type(p.count) is int and p.count==count and p.witness==_signed(v,bs,assignment,c,count),"weighted result")
    return count

def weighted_report(variables,clauses,**kw):
    from .prime_curvature import prime_label,MAX_PRIME_VARIABLES
    p=solve_weighted(variables,clauses,**kw);verify_weighted(variables,clauses,p)
    return dict(status="SAT" if p.count else "UNSAT",model_count=p.count,curvature_positive=bool(p.count),
                witness=p.witness,prime_label=prime_label(p.variables,p.witness)
                if p.witness is not None and len(p.variables)<=MAX_PRIME_VARIABLES else None,proof=p)
