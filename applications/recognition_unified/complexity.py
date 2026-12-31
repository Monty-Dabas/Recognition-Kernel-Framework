"""RCE-1 exact residual-CNF counting with replayable proof DAGs.
No conjecture on P=NP; bounded in-process solver, fails closed on work limits.
"""
from dataclasses import dataclass, replace
from .nonlinear import Hold

MAX_VARIABLES=256
MAX_CLAUSES=8192
MAX_NODES=100_000

def canonical(clauses):
    out=set()
    for clause in clauses:
        c=tuple(sorted(set(clause)))
        if not c:return ((),)
        if any(-l in c for l in c):continue
        out.add(c)
    return tuple(sorted(out))

def problem(variables,clauses):
    v=tuple(variables)
    if len(v)>MAX_VARIABLES:raise Hold("variable budget")
    if any(type(x) is not int or x<=0 for x in v) or len(set(v))!=len(v):raise ValueError("variables")
    clauses=tuple(tuple(c) for c in clauses)
    if len(clauses)>MAX_CLAUSES:raise Hold("clause budget")
    allowed=set(v)
    if any(type(l) is not int or abs(l) not in allowed for c in clauses for l in c):raise ValueError("literal")
    return v,canonical(clauses)

def restrict(cnf,lit):
    return canonical(tuple(l for l in c if l!=-lit) for c in cnf if lit not in c)

def components(scope,cnf):
    """Disjoint incidence components after unused variables have been removed."""
    byvar={v:[] for v in scope}
    for i,c in enumerate(cnf):
        for l in c:byvar[abs(l)].append(i)
    seen=set();parts=[]
    for v in scope:
        if v in seen:continue
        stack=[v];vs=set();cs=set()
        while stack:
            w=stack.pop()
            if w in vs:continue
            vs.add(w);seen.add(w)
            for i in byvar[w]:
                if i not in cs:
                    cs.add(i);stack.extend(abs(l) for l in cnf[i])
        parts.append((tuple(x for x in scope if x in vs),tuple(cnf[i] for i in sorted(cs))))
    return tuple(parts)

@dataclass(frozen=True,slots=True)
class Node:
    scope:tuple
    cnf:tuple
    rule:str
    choice:int
    children:tuple
    count:int

@dataclass(frozen=True,slots=True)
class Result:
    nodes:tuple
    root:int
    hits:int
    mode:str
    @property
    def count(self):return self.nodes[self.root].count
    @property
    def sat(self):return self.count>0
    def witness(self):
        """One complete signed assignment if satisfiable; no assignment on UNSAT."""
        if not self.sat:return None
        out={};stack=[self.root]
        while stack:
            node=self.nodes[stack.pop()]
            if node.rule=='true':out.update((v,False) for v in node.scope)
            elif node.rule=='free':
                child=self.nodes[node.children[0]]
                out.update((v,False) for v in node.scope if v not in child.scope)
                stack.extend(node.children)
            elif node.rule=='unit':
                out[abs(node.choice)]=node.choice>0;stack.extend(node.children)
            elif node.rule=='split':stack.extend(node.children)
            elif node.rule=='branch':
                idx=0 if self.nodes[node.children[0]].count else 1
                out[node.choice]=bool(idx);stack.append(node.children[idx])
            else:raise ValueError("invalid satisfiable proof")
        return tuple(v if out[v] else -v for v in self.nodes[self.root].scope)

def solve(variables,clauses,*,mode="adaptive",memo=True,max_nodes=MAX_NODES):
    """Exact model count including all declared, even unused, variables.
    ordered: fixed input order, literal residual DAG; adaptive: unit/free/component rules.
    """
    v,f=problem(variables,clauses)
    if mode not in ("adaptive","ordered") or type(memo) is not bool:raise ValueError("mode")
    if type(max_nodes) is not int or not 1<=max_nodes<=MAX_NODES:raise ValueError("node budget")
    nodes=[];cache={};hits=0;started=0
    def visit(s,c):
        nonlocal hits,started
        key=(s,c)
        if memo and key in cache:hits+=1;return cache[key]
        if started>=max_nodes:raise Hold("recognition proof-node budget")
        started+=1
        if c==((),):r='false';choice=0;children=();count=0
        elif not c:r='true';choice=0;children=();count=1<<len(s)
        else:
            used={abs(l) for a in c for l in a}
            active=tuple(x for x in s if x in used)
            units=tuple(a[0] for a in c if len(a)==1)
            if mode=='adaptive' and active!=s:
                r='free';choice=0;children=(visit(active,c),)
                count=(1<<(len(s)-len(active)))*nodes[children[0]].count
            elif mode=='adaptive' and units:
                choice=units[0];r='unit';children=(visit(tuple(x for x in s if x!=abs(choice)),restrict(c,choice)),)
                count=nodes[children[0]].count
            elif mode=='adaptive' and len(parts:=components(s,c))>1:
                r='split';choice=0;children=tuple(visit(a,b) for a,b in parts)
                count=1
                for j in children:count*=nodes[j].count
            else:
                r='branch'
                if mode=='ordered':choice=s[0]
                else:
                    freq={x:0 for x in s}
                    for a in c:
                        for l in a:freq[abs(l)]+=1
                    choice=max(s,key=lambda x:(freq[x],-x))
                rest=tuple(x for x in s if x!=choice)
                children=(visit(rest,restrict(c,-choice)),visit(rest,restrict(c,choice)))
                count=sum(nodes[j].count for j in children)
        i=len(nodes);nodes.append(Node(s,c,r,choice,children,count))
        if memo:cache[key]=i
        return i
    root=visit(v,f)
    return Result(tuple(nodes),root,hits,mode)

def verify(variables,clauses,result):
    """Independent proof checker: no solver, no cache key equality as sole proof.
    Recompute each branch by direct clause filtering, and split by partition checks.
    """
    v,f=problem(variables,clauses)
    if not isinstance(result,Result) or not result.nodes or result.root!=len(result.nodes)-1:
        raise ValueError("root")
    def require(ok):
        if not ok:raise ValueError("invalid counting proof")
    def cofactor(cnf,lit):
        # independent clause filtering and canonicalization, no restrict() call
        q=set()
        for c in cnf:
            if lit in c:continue
            d=tuple(t for t in c if t!=-lit)
            if not d:return ((),)
            q.add(d)
        return tuple(sorted(q))
    for i,n in enumerate(result.nodes):
        require(isinstance(n,Node) and type(n.count) is int and n.count>=0 and len(n.scope)==len(set(n.scope)))
        used={abs(l) for c in n.cnf for l in c}
        require(used<=set(n.scope) and canonical(n.cnf)==n.cnf)
        require(all(type(j) is int and 0<=j<i for j in n.children))
        ch=tuple(result.nodes[j] for j in n.children);s=n.scope;c=n.cnf
        if n.rule=='true':require(not c and not ch and n.count==1<<len(s))
        elif n.rule=='false':require(c==((),) and not ch and n.count==0)
        elif n.rule=='free':
            require(len(ch)==1 and ch[0].scope==tuple(x for x in s if x in used) and ch[0].cnf==c
                    and len(ch[0].scope)<len(s) and n.count==ch[0].count*(1<<(len(s)-len(ch[0].scope))))
        elif n.rule=='unit':
            a=n.choice
            require((a,) in c and len(ch)==1 and abs(a) in s and ch[0].scope==tuple(x for x in s if x!=abs(a))
                    and ch[0].cnf==cofactor(c,a) and n.count==ch[0].count)
        elif n.rule=='branch':
            a=n.choice
            require(type(a) is int and a in s and len(ch)==2)
            rest=tuple(x for x in s if x!=a)
            require(all(x.scope==rest for x in ch) and ch[0].cnf==cofactor(c,-a)
                    and ch[1].cnf==cofactor(c,a) and n.count==ch[0].count+ch[1].count)
        elif n.rule=='split':
            require(len(ch)>=2);vs=[];cs=[];val=1
            for x in ch:
                require(bool(x.scope) and len(x.scope)<len(s) and set(x.scope)<=set(s))
                vs.extend(x.scope);cs.extend(x.cnf);val*=x.count
            require(len(vs)==len(set(vs)) and set(vs)==set(s) and tuple(sorted(cs))==c and n.count==val)
        else:raise ValueError("unknown proof rule")
    require((result.nodes[result.root].scope,result.nodes[result.root].cnf)==(v,f))
    # Unreachable proof nodes do not affect mathematical correctness but are rejected.
    seen=set();todo=[result.root]
    while todo:
        j=todo.pop()
        if j in seen:continue
        seen.add(j);todo.extend(result.nodes[j].children)
    require(len(seen)==len(result.nodes))
    witness=result.witness()
    if result.count:
        require(witness is not None and tuple(map(abs,witness))==v and all(any(l in witness for l in c) for c in f))
    else:require(witness is None)
    return result.count

def frontier_width(variables,clauses):
    """Maximum assigned-side boundary for a fixed declared variable order."""
    v,c=problem(variables,clauses);past=set();future=set(v);width=0
    ss=tuple(set(map(abs,a)) for a in c)
    for x in v:
        past.add(x);future.remove(x)
        boundary=set().union(*(a&past for a in ss if a&future))
        width=max(width,len(boundary))
    return width

def grid_family(side):
    """Positive 2-CNF edges of an even square grid (an easy SAT family)."""
    if type(side) is not int or side<2 or side%2 or side*side>MAX_VARIABLES:
        raise ValueError("even grid side within executable budget")
    v=tuple(range(1,side*side+1));edges=[]
    for i in v:
        if (i-1)%side<side-1:edges.append((i,i+1))
        if i+side<=len(v):edges.append((i,i+side))
    return v,tuple(edges)

def grid_midpoint_witness(side,assigned):
    """Greedy crossing induced matching. Each missing edge conflict is removed."""
    v,edges=grid_family(side);a=set(assigned)
    if len(a)*2!=len(v) or not a<=set(v):raise ValueError("balanced cut")
    neighbors={x:set() for x in v}
    for i,j in edges:neighbors[i].add(j);neighbors[j].add(i)
    cross=tuple((i,j) if i in a else (j,i) for i,j in edges if (i in a)!=(j in a))
    todo=list(cross);matching=[]
    while todo:
        i,j=todo[0];matching.append((i,j))
        blocked={i,j}|neighbors[i]|neighbors[j]
        todo=[(u,w) for u,w in todo if u not in blocked and w not in blocked]
    return cross,tuple(matching)
