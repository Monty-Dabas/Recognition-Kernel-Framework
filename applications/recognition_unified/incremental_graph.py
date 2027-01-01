"""NIGR: retained region recognition and exact order-preserving proof reuse.

RSR proof format and independent verifier are unchanged. Discovery only
proposes regions; RSR rechecks their actual boundaries at every transfer.
"""
from collections import deque, OrderedDict
from dataclasses import dataclass, field, fields
from fractions import Fraction
from .complexity import problem
from .nonlinear import Hold
from .weighted_memory import _ck,_quotient,_graph,_bucket_solve,_signed,Table,Bucket
from .dynamic_weighted import (Reduction,_apply,_choose,_bound,_ratio,_clique,
    _graph_tables,_lift_graph,MAX_ARITH_BITS)
from .recursive_separator import (Separator,GraphProof,RecursiveProof,Budget,
    MAX_BOUNDARY,MAX_NODES,_components,_interface,_transfer,_run_graph,verify_recursive)

MAX_HINTS=512
MAX_CACHE=256
MAX_CACHED_REGION=8

@dataclass(slots=True)
class Work:
    scans:int=0
    scan_proxy:int=0
    region_checks:int=0
    retained_regions:int=0
    batches:int=0
    cache_hits:int=0
    cache_misses:int=0
    fresh_nodes:int=0
    proof_nodes:int=0
    profile_hits:int=0
    fallback:int=0
    fallback_scan_proxy:int=0

@dataclass(slots=True)
class RecognitionMemory:
    # Immutable exact keys and immutable RSR proof entries; bounded storage.
    _messages:OrderedDict=field(default_factory=OrderedDict,repr=False)
    _hints:tuple=()
    _profile:tuple|None=None

    def clear(self):
        self._messages.clear();self._hints=();self._profile=None

class _Meter(Budget):
    def __init__(self,work):
        super().__init__();self.work=work
    def visit(self,adj):
        super().visit(adj)
        self.work.scans+=1;self.work.scan_proxy=self.scan
    def enter(self):
        super().enter();self.work.fresh_nodes+=1
    def reuse(self,n):
        self.nodes+=n
        if self.nodes>MAX_NODES:raise Hold("separator expanded proof node budget")

def _valid(adj,R,work):
    work.region_checks+=1
    if not R or len(R)>=len(adj) or any(i not in adj for i in R):return None
    B=_interface(adj,R)
    if len(B)<=MAX_BOUNDARY and _clique(adj,set(B)):return R,B
    return None

def _articulations(adj,exclude=None):
    """Undirected DFS lowlink: articulation vertices of G minus exclude."""
    seen={};low={};result=set();clock=0
    def visit(u,parent):
        nonlocal clock
        seen[u]=low[u]=clock;clock+=1;children=0
        for v in adj[u]:
            if v==exclude:continue
            if v not in seen:
                children+=1;visit(v,u);low[u]=min(low[u],low[v])
                if parent is not None and low[v]>=seen[u]:result.add(u)
            elif v!=parent:low[u]=min(low[u],seen[v])
        if parent is None and children>1:result.add(u)
    for u in sorted(adj):
        if u!=exclude and u not in seen:visit(u,None)
    return tuple(sorted(result))

class _Index:
    def __init__(self,hints=()):
        self.pending=deque(sorted(set(hints),key=lambda p:(len(p),p)))
        self.kept=set()
    def _seed(self,regions,adj,work):
        candidates=[]
        for R in regions:
            ans=_valid(adj,R,work)
            if ans is not None:candidates.append(R)
        for R in sorted(set(candidates),key=lambda p:(len(p),p)):
            self.pending.append(R)
            if len(self.kept)<MAX_HINTS:self.kept.add(R)
        if candidates:work.batches+=1
    def _take(self,adj,work):
        while self.pending:
            R=self.pending.popleft()
            ans=_valid(adj,R,work)
            if ans is not None:
                if len(self.kept)<MAX_HINTS:self.kept.add(R)
                work.retained_regions+=1
                return ans
        return None
    def find(self,adj,meter,work):
        ans=self._take(adj,work)
        if ans is not None:return ans
        # First recognize multiple candidate regions from a single partition
        # into degree bands. It is a proposal only, not a topology assumption.
        meter.visit(adj);parts=_components(adj,())
        if len(parts)>1:
            self._seed(parts,adj,work)
            return self._take(adj,work)
        deg=sorted(set(map(len,adj.values())))
        if len(deg)>1:
            lo,hi=max(zip(deg,deg[1:]),key=lambda p:(p[1]-p[0],-p[0]))
            if hi-lo>=2:
                core=tuple(i for i in adj if len(adj[i])>lo)
                meter.visit(adj)
                self._seed(_components(adj,core),adj,work)
                ans=self._take(adj,work)
                if ans is not None:return ans
        # Complete fallback for proper disconnected remainders with clique
        # boundaries of size <=2: one DFS for articulations, then G-u DFS.
        meter.visit(adj);cuts=_articulations(adj)
        if cuts:
            meter.visit(adj);self._seed(_components(adj,(cuts[0],))[:1],adj,work)
            ans=self._take(adj,work)
            if ans is not None:return ans
        # If no vertex cut, G-u stays connected, so pair cuts correspond
        # exactly to articulations in G-u. Only adjacent pairs are admissible.
        for u in sorted(adj,key=lambda i:(-len(adj[i]),i)):
            meter.visit(adj)
            for v in _articulations(adj,u):
                if v in adj[u]:
                    meter.visit(adj);parts=_components(adj,(u,v))
                    if len(parts)>1:
                        self._seed(parts[:1],adj,work)
                        ans=self._take(adj,work)
                        if ans is not None:return ans
        return None

def _key(adj,w):
    """Exact order-preserving normal form; not a general isomorphism oracle."""
    ids=tuple(sorted(adj));ix={a:i for i,a in enumerate(ids)}
    return ids,(tuple(tuple(sorted(ix[j] for j in adj[i])) for i in ids),
                tuple(w[i] for i in ids))

def _rename(p,ids):
    """Transport a proof from canonical integer labels to ordered source IDs."""
    if ids==tuple(range(len(ids))):return p
    return _translate(p,ids)

def _translate(p,ids):
    def row(scope):return tuple(ids[i] for i in scope)
    def node(q):
        steps=[]
        for s in q.steps:
            updates=tuple((ids[i],a,b) for i,a,b in s.updates)
            if isinstance(s,Reduction):
                steps.append(Reduction(s.kind,row(s.group),row(s.boundary),updates,s.scale))
            else:
                steps.append(Separator(row(s.region),row(s.boundary),tuple(node(c) for c in s.children),updates,s.scale))
        bt=tuple(Bucket(ids[b.variable],Table(row(b.marginal.scope),b.marginal.values)) for b in q.buckets)
        witness=None if q.witness is None else tuple((ids[i],z) for i,z in q.witness)
        return GraphProof(tuple(steps),bt,q.scale,q.count,witness)
    return node(p)

def _child(adj,w,memory,meter,work):
    if len(adj)>MAX_CACHED_REGION:
        return _run(adj,w,memory,meter,work,_Index())
    ids,key=_key(adj,w)
    if key in memory._messages:
        p,n=memory._messages[key];memory._messages.move_to_end(key)
        meter.reuse(n);work.cache_hits+=1
        return _rename(p,ids)
    work.cache_misses+=1
    aa={i:set(ns) for i,ns in enumerate(key[0])};ww=dict(enumerate(key[1]))
    before=meter.nodes
    p=_run(aa,ww,memory,meter,work,_Index())
    memory._messages[key]=(p,meter.nodes-before)
    if len(memory._messages)>MAX_CACHE:memory._messages.popitem(last=False)
    return _rename(p,ids)

def _run(adj,w,memory,meter,work,index):
    meter.enter();original={i:set(ns) for i,ns in adj.items()};oldw=dict(w)
    s=Fraction(1);_bound(w,s);trace=[];hist=[]
    while adj and s:
        # A retained small region remains removable without a global DWC
        # search; zero weights are permitted by RSR conditional monotonicity.
        split=index._take(adj,work) if index.pending and len(index.pending[0])<=MAX_CACHED_REGION else None
        choice=_choose(adj,w) if split is None else None
        if choice is not None:
            st,old,s=_apply(adj,w,s,*choice)
            hist.append((st,old))
        else:
            if split is None:split=index.find(adj,meter,work)
            if split is None:break
            R,B=split;region=set(R)
            children=[]
            for j in (None,)+B:
                a={i:adj[i]&region for i in R}
                b={i:(w[i][0],0) if j in adj[i] else w[i] for i in R}
                children.append(_child(a,b,memory,meter,work))
            # Inherited exact RSR gate, independent of discovery/cache.
            st,s=_transfer(adj,w,s,R,B,tuple(children));hist.append((st,None))
        trace.append(st)
    if not s:
        bt=();count=0;assignment=None
    else:
        if sum(max(a.bit_length(),b.bit_length())+1 for a,b in w.values())>MAX_ARITH_BITS:
            raise Hold("residual arithmetic budget")
        dims,fs=_graph_tables(adj,w)
        bt,raw,assignment=_bucket_solve(dims,fs)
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
    return GraphProof(tuple(trace),bt,_ratio(s),count,tuple(sorted(assignment.items())) if assignment is not None else None)

def solve_incremental(variables,clauses,*,blocks=None,memory=None,work=None):
    """Generate the ordinary independently replayable RSR proof.

    A caller may retain memory between calls; only exact input profile hits
    and checked region hints/weighted proof keys are reused. No root answer
    is cached. The separate verifier accepts proofs without this memory.
    """
    if memory is None:memory=RecognitionMemory()
    if work is None:work=Work()
    _ck(isinstance(memory,RecognitionMemory) and isinstance(work,Work),"memory/work type")
    v,c=problem(variables,clauses)
    part=None if blocks is None else tuple(tuple(b) for b in blocks)
    _ck(part is None or all(type(a) is int for b in part for a in b),"block member type")
    key=(v,c,part)
    if memory._profile is not None and memory._profile[0]==key:
        bs,qs=memory._profile[1:];work.profile_hits+=1
    else:
        bs,qs=_quotient(v,c,part);memory._profile=(key,bs,qs)
    g=_graph(bs,qs)
    if g is None:
        dims={i:len(b.weights) for i,b in enumerate(bs)}
        bt,count,a=_bucket_solve(dims,qs+tuple(Table((i,),b.weights) for i,b in enumerate(bs)));node=None
    else:
        adj,w,bad,mass=g;meter=_Meter(work);index=_Index(memory._hints)
        try:
            node=_run(adj,w,memory,meter,work,index)
            memory._hints=tuple(sorted(index.kept,key=lambda p:(len(p),p)))
            work.proof_nodes=meter.nodes
        except Hold:
            # Different elimination orders can hit different budgets.
            # Preserve the prior solver coverage with a fresh frozen RSR run.
            work.fallback+=1;adj,w,bad,mass=_graph(bs,qs);old=Budget()
            node=_run_graph(adj,w,old);work.proof_nodes=old.nodes;work.fallback_scan_proxy=old.scan
        bt=();count=node.count
        a={i:bad[i] if z else next(j for j,m in enumerate(mass[i]) if j!=bad[i] and m>0)
            for i,z in node.witness} if node.witness is not None else None
    _ck(0<=count<=1<<len(v),"count bound")
    return RecursiveProof(v,c,bs,qs,node,bt,count,_signed(v,bs,a,c,count))

def verify_incremental(variables,clauses,proof):
    """Memory-free independent verification, using frozen RSR replay."""
    return verify_recursive(variables,clauses,proof)

def _strict_equal(a,b):
    """Type-exact finite proof equality; no bool/int alias or foreign object."""
    if type(a) is not type(b):return False
    if type(a) in (int,str,type(None)):return a==b
    if type(a) is tuple:
        return len(a)==len(b) and all(_strict_equal(x,y) for x,y in zip(a,b))
    if type(a) in (GraphProof,Reduction,Separator,Bucket,Table):
        return all(_strict_equal(getattr(a,f.name),getattr(b,f.name)) for f in fields(a))
    return False

def _verify_child(adj,w,p,cache,meter,work):
    if len(adj)>MAX_CACHED_REGION:
        return _replay(adj,w,p,cache,meter,work)
    ids,key=_key(adj,w)
    if key in cache:
        canonical,n=cache[key]
        expected=_rename(canonical,ids)
        if _strict_equal(p,expected):
            meter.reuse(n);work.cache_hits+=1;cache.move_to_end(key)
            return expected
    # Replay every distinct proof once with the frozen independent RSR code.
    work.cache_misses+=1;before=meter.nodes
    fresh=_run_graph(adj,w,meter,p)
    canonical=_translate(fresh,{a:i for i,a in enumerate(ids)})
    cache[key]=(canonical,meter.nodes-before)
    if len(cache)>MAX_CACHE:cache.popitem(last=False)
    return fresh

def _replay(adj,w,p,cache,meter,work):
    """Exact RSR replay with memoized independently checked small children."""
    meter.enter();original={i:set(ns) for i,ns in adj.items()};oldw=dict(w)
    s=Fraction(1);_bound(w,s);trace=[];hist=[]
    _ck(isinstance(p,GraphProof) and isinstance(p.steps,tuple) and len(p.steps)<=len(adj),"graph proof")
    for q in p.steps:
        _ck(adj and s and isinstance(q,(Reduction,Separator)),"step type or extra step")
        if isinstance(q,Reduction):
            st,old,s=_apply(adj,w,s,q.kind,q.group,replay=True);hist.append((st,old))
        else:
            R,B=q.region,q.boundary
            _ck(isinstance(R,tuple) and R and tuple(sorted(set(R)))==R and set(R)<set(adj),"region")
            _ck(B==_interface(adj,R) and len(B)<=MAX_BOUNDARY and _clique(adj,set(B)),"clique interface")
            _ck(isinstance(q.children,tuple) and len(q.children)==len(B)+1,"child count")
            child=[];rr=set(R)
            for j,cp in zip((None,)+B,q.children,strict=True):
                _ck(isinstance(cp,GraphProof),"child proof")
                a={i:adj[i]&rr for i in R};b={i:(w[i][0],0) if j in adj[i] else w[i] for i in R}
                child.append(_verify_child(a,b,cp,cache,meter,work))
            st,s=_transfer(adj,w,s,R,B,tuple(child),replay=True);hist.append((st,None))
        _ck(st==q,"step replay");trace.append(st)
    if not s:
        bt=();count=0;assignment=None;_ck(not p.buckets,"zero residual proof")
    else:
        if sum(max(a.bit_length(),b.bit_length())+1 for a,b in w.values())>MAX_ARITH_BITS:
            raise Hold("residual arithmetic budget")
        dims,fs=_graph_tables(adj,w);bt,raw,assignment=_bucket_solve(dims,fs,p.buckets)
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
    _ck(type(p.count) is int and fresh==p,"graph result")
    return fresh

def verify_indexed(variables,clauses,p,*,work=None):
    """Fresh verifier cache per call; no trust in solver memory or its hints.

    Check the original quotient by independent literal replay. A repeated
    child is accepted only if its entire typed proof is exactly a relabeling
    of a previously independently checked certificate on the same input.
    """
    if work is None:work=Work()
    v,c=problem(variables,clauses)
    _ck(isinstance(p,RecursiveProof) and (p.variables,p.clauses)==(v,c),"input binding")
    bs,qs=_quotient(v,c,tuple(b.variables for b in p.blocks),replay=True)
    _ck((bs,qs)==(p.blocks,p.quotient),"profile quotient")
    g=_graph(bs,qs)
    if g is None:
        _ck(p.graph is None,"graph gate")
        dims={i:len(b.weights) for i,b in enumerate(bs)}
        bt,count,a=_bucket_solve(dims,qs+tuple(Table((i,),b.weights) for i,b in enumerate(bs)),p.buckets);node=None
    else:
        _ck(isinstance(p.graph,GraphProof) and not p.buckets,"graph proof gate")
        adj,w,bad,mass=g;meter=_Meter(work)
        node=_replay(adj,w,p.graph,OrderedDict(),meter,work);work.proof_nodes=meter.nodes
        count=node.count;bt=()
        a={i:bad[i] if z else next(j for j,m in enumerate(mass[i]) if j!=bad[i] and m>0)
           for i,z in node.witness} if node.witness is not None else None
    _ck(0<=count<=1<<len(v),"count bound")
    q=RecursiveProof(v,c,bs,qs,node,bt,count,_signed(v,bs,a,c,count))
    _ck(type(p.count) is int and q==p,"recursive proof")
    return q.count

def incremental_report(variables,clauses,**kw):
    from .prime_curvature import prime_label,MAX_PRIME_VARIABLES
    p=solve_incremental(variables,clauses,**kw);verify_indexed(variables,clauses,p)
    return dict(status="SAT" if p.count else "UNSAT",model_count=p.count,curvature_positive=bool(p.count),
        witness=p.witness,prime_label=prime_label(p.variables,p.witness) if p.witness is not None and len(p.variables)<=MAX_PRIME_VARIABLES else None,proof=p)
