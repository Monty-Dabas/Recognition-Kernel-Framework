"""NRLE v0.7: sparse compiled return rows, lazy exact priority, shared frontier."""
from dataclasses import dataclass
from fractions import Fraction as Q
from math import lcm
from heapq import heapify,heappop,heappush
from intrinsic_exponential_memory import varint

def gate(lo,R):
    k=max(range(len(lo)),key=lambda j:(lo[j],-j))
    if any(lo[k]-v<R or (lo[k]-v==R and j<k) for j,v in enumerate(lo) if j!=k):
        return None
    return k

@dataclass(frozen=True)
class Row:
    d:int
    prior:tuple
    descending:tuple
    # Derived lookup is not part of the compact row payload.
    mass:dict

def compile_rows(initial,pos,a=3,b=4):
    if type(a) is not int or type(b) is not int or not 0<a<b or not initial or len(initial)!=len(pos):
        raise ValueError("contract")
    c=len(initial[0])
    if c<2:raise ValueError("alphabet")
    out=[];kernels={}
    for prior,g in zip(initial,pos):
        p=tuple(v if isinstance(v,Q) else Q(v) for v in prior);g=tuple(g);m=len(g)
        if len(p)!=c or any(v<0 for v in p) or sum(p)!=1:raise ValueError("simplex")
        if any(type(j) is not int or j<0 for j in g) or any(x>=y for x,y in zip(g,g[1:])):
            raise ValueError("ordered unique event IDs required")
        scale=lcm(*(v.denominator for v in p))
        if m not in kernels:
            B=b**m;A=a**m;weights=[]
            if m:
                v=(b-a)*b**(m-1)
                for k in range(m-1,-1,-1):
                    weights.append(v)
                    if k:v=v//b*a
            kernels[m]=(A,B,tuple(weights))
        A,B,weights=kernels[m];d=scale*B
        base=tuple(v.numerator*(scale//v.denominator)*A for v in p)
        descending=tuple((e,v*scale) for e,v in zip(reversed(g),weights))
        if sum(base)+sum(v for _,v in descending)!=d:raise ValueError("mass")
        out.append(Row(d,base,descending,dict(descending)))
    return tuple(out)

def row_bytes(rows):
    """Canonical row payload count (varints); lookup dictionary is derived."""
    return sum(len(varint(r.d))+len(varint(len(r.descending)))+
               sum(len(varint(v)) for v in r.prior)+
               sum(len(varint(j))+len(varint(v)) for j,v in r.descending) for r in rows)

def _prepare(route,rows):
    route=tuple(route)
    if not route or len(set(route))!=len(route) or any(type(i) is not int or not 0<=i<len(rows) for i in route):
        raise ValueError("invalid route")
    rs=tuple(rows[i] for i in route);D=lcm(*(r.d for r in rs));f=tuple(D//r.d for r in rs)
    lo=[0]*len(rs[0].prior)
    for r,k in zip(rs,f):
        for j,v in enumerate(r.prior):lo[j]+=v*k
    return rs,f,tuple(lo),D*len(rs)

def compiled_plan(route,rows):
    rs,f,lo,D=_prepare(route,rows);weights={}
    for r,k in zip(rs,f):
        for e,w in r.descending:weights[e]=weights.get(e,0)+k*w
    if sum(lo)+sum(weights.values())!=D:raise ValueError("mass")
    return lo,tuple(sorted(weights.items(),key=lambda x:(-x[1],x[0]))),D

def compile_query_bank(routes,rows):
    cache={};plans=[]
    for s in routes:
        s=tuple(s)
        if s not in cache:cache[s]=compiled_plan(s,rows)
        plans.append(cache[s])
    return tuple(plans),len(cache)

def plan_bytes(plans):
    """Serialized integer query plans; duplicates charged once by identity."""
    seen=set();n=0
    for p in plans:
        if id(p) in seen:continue
        seen.add(id(p));lo,w,D=p
        n+=len(varint(D))+len(varint(len(w)))+sum(len(varint(x)) for x in lo)
        n+=sum(len(varint(e))+len(varint(v)) for e,v in w)
    return n

def lazy_recognize(route,rows,read,budget=None):
    """Exact mass order via multi-list threshold. Returns the same ordered
    acquisition trace as a materialized plan, unless stopped at same budget.
    No label is read while discovering an event coefficient.
    """
    if budget is not None and (type(budget) is not int or budget<0):raise ValueError("budget")
    rs,f,lo,D=_prepare(route,rows);lo=list(lo);R=D-sum(lo)
    ptr=[0]*len(rs);seen=set();heap=[];asked=[];scans=0
    # Indexed head ledger. Bound is the sum of current heads, updated
    # incrementally only for rows whose head event has been discovered.
    heads=[0]*len(rs);head_ids=[None]*len(rs);head_index={};frontier=[];bound=0
    def advance(i):
        nonlocal scans,bound
        bound-=heads[i];heads[i]=0;head_ids[i]=None
        g=rs[i].descending
        while ptr[i]<len(g) and g[ptr[i]][0] in seen:
            ptr[i]+=1;scans+=1
        if ptr[i]<len(g):
            e,w=g[ptr[i]];mass=f[i]*w
            heads[i]=mass;head_ids[i]=e;bound+=mass
            head_index.setdefault(e,set()).add(i)
            heappush(frontier,(-mass,i,e))
    for i in range(len(rs)):advance(i)
    p=gate(lo,R)
    while p is None and (budget is None or len(asked)<budget):
        if heap and (-heap[0][0]>bound or bound==0):
            neg,e=heappop(heap);w=-neg
            k=read(e)
            if type(k) is not int or not 0<=k<len(lo):raise ValueError("invalid acquired class")
            lo[k]+=w;R-=w;asked.append(e);p=gate(lo,R)
        elif bound:
            while frontier:
                neg,i,e=heappop(frontier)
                if head_ids[i]==e and heads[i]==-neg:break
            else:raise ValueError("invalid frontier")
            if e in seen:raise ValueError("stale head")
            w=sum(k*r.mass.get(e,0) for r,k in zip(rs,f))
            seen.add(e);heappush(heap,(-w,e))
            for j in sorted(head_index.pop(e)):advance(j)
        else:raise ValueError("unresolved mass without source")
    return p,tuple(asked),Q(R,D),{"discovered_events":len(seen),"row_entries_scanned":scans}

def _checked_plans(plans):
    plans=tuple(plans)
    if not plans:raise ValueError("empty query bank")
    c=len(plans[0][0])
    if c<2:raise ValueError("alphabet")
    for lo,w,D in plans:
        if (len(lo)!=c or type(D) is not int or D<=0 or any(type(x) is not int or x<0 for x in lo)
            or any(type(e) is not int or e<0 or type(v) is not int or v<=0 for e,v in w)
            or len({e for e,_ in w})!=len(w) or sum(lo)+sum(v for _,v in w)!=D):
            raise ValueError("invalid plan")
    return plans,c

def joint_acquire(plans,read,budget=None,policy="adaptive"):
    """One source read updates every affected active query.
    Adaptive key = exact normalized unread mass across active queries.
    Recent and static use the same sparse incidence/gate and budgets.
    """
    plans,c=_checked_plans(plans)
    if budget is not None and (type(budget) is not int or budget<0):raise ValueError("budget")
    if policy not in ("adaptive","recent","static"):raise ValueError("policy")
    D=lcm(*(p[2] for p in plans));f=[D//p[2] for p in plans]
    lo=[list(p[0]) for p in plans];R=[sum(w for _,w in p[1]) for p in plans]
    winners=[gate(x,r) for x,r in zip(lo,R)];active={i for i,p in enumerate(winners) if p is None}
    inc={};score={}
    for q in sorted(active):
        for e,w in plans[q][1]:
            inc.setdefault(e,[]).append((q,w))
            score[e]=score.get(e,0)+f[q]*w
    start_scores=dict(score)
    def key(e):
        return ((-score[e],e) if policy=="adaptive" else (-e,e) if policy=="recent" else (-start_scores[e],e))
    heap=[key(e) for e in score];heapify(heap)
    asked=[];known={};curve=[len(winners)-len(active)];gate_checks=len(winners);priority_updates=0
    while active and (budget is None or len(asked)<budget):
        while heap:
            k,e=heappop(heap)
            if e not in known and score[e]>0 and (k,e)==key(e):break
        else:raise ValueError("unresolved query without event")
        label=read(e)
        if type(label) is not int or not 0<=label<c:raise ValueError("invalid acquired class")
        known[e]=label;asked.append(e);score[e]=0
        retired=[]
        for q,w in inc[e]:
            if q not in active:continue
            lo[q][label]+=w;R[q]-=w;gate_checks+=1
            p=gate(lo[q],R[q])
            if p is not None:
                winners[q]=p;active.remove(q);retired.append(q)
        changed=set()
        for q in retired:
            for v,w in plans[q][1]:
                if v not in known:
                    score[v]-=f[q]*w
                    if score[v]<0:raise ValueError("score underflow")
                    changed.add(v)
        if policy=="adaptive":
            for v in sorted(changed):
                if score[v]>0:heappush(heap,key(v))
        priority_updates+=len(changed)
        curve.append(len(winners)-len(active))
    return tuple(winners),tuple(asked),tuple(curve),{"gate_checks":gate_checks,"priority_updates":priority_updates}

def sequential_shared(plans,read,policy="mass",budget=None):
    """Strong conventional comparison: cached observations are applied in
    full to each pending query before acquiring more; no duplicate reads.
    All decisions are re-evaluated from the final cache at a budget stop.
    """
    plans,c=_checked_plans(plans)
    if policy not in ("mass","recent"):raise ValueError("policy")
    if budget is not None and (type(budget) is not int or budget<0):raise ValueError("budget")
    known={};asked=[]
    for base,weights,D in plans:
        lo=list(base);R=sum(w for _,w in weights)
        for e,w in weights:
            if e in known:lo[known[e]]+=w;R-=w
        p=gate(lo,R)
        order=weights if policy=="mass" else sorted(weights,reverse=True)
        for e,w in order:
            if p is not None or (budget is not None and len(asked)>=budget):break
            if e in known:continue
            k=read(e)
            if type(k) is not int or not 0<=k<c:raise ValueError("class")
            known[e]=k;asked.append(e);lo[k]+=w;R-=w;p=gate(lo,R)
    return decisions_from_cache(plans,known),tuple(asked)

def decisions_from_cache(plans,known):
    result=[]
    for base,weights,D in plans:
        lo=list(base);R=0
        for e,w in weights:
            if e in known:lo[known[e]]+=w
            else:R+=w
        result.append(gate(lo,R))
    return tuple(result)

def evaluate_prefix(plans,asked,labels,budget):
    return decisions_from_cache(plans,{e:labels[e] for e in asked[:budget]})

def full_integer_rows(rows,labels):
    """Strong ordinary exact full-source accumulation from same compiled
    temporal coefficients. No query plan or uncertainty scheduling."""
    labels=tuple(labels);out=[]
    for r in rows:
        lo=list(r.prior)
        for e,w in r.descending:
            if not 0<=e<len(labels) or type(labels[e]) is not int or not 0<=labels[e]<len(lo):
                raise ValueError("invalid source label")
            lo[labels[e]]+=w
        if sum(lo)!=r.d:raise ValueError("mass")
        out.append((r.d,tuple(lo),0))
    return tuple(out)

def full_global_cache(integer_rows):
    """Conventional common-denominator integer readout from row numerators."""
    D=lcm(*(d for d,_,_ in integer_rows))
    return D,tuple((tuple((D//d)*v for v in row),0) for d,row,_ in integer_rows)
