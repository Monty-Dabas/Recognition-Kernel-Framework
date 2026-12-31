"""ECC-1: exact arithmetic DAGs; structural equality is sufficient, not complete."""
from dataclasses import dataclass
from fractions import Fraction as Q
from .nonlinear import Hold, q
from .demand_nonlinear import MAX_BITS, MAX_DEGREE, MAX_HORIZON, bounded, polynomial, multiply, add

MAX_NODES=50_000

@dataclass(frozen=True,slots=True)
class Identity:
    status:str
    method:str
    witness:tuple|None=None

class Circuit:
    """One trusted arena; IDs are local and cannot be mixed across arenas."""
    def __init__(self,n,*,max_nodes=MAX_NODES):
        if type(n) is not int or not 1<=n<=64: raise ValueError("input width")
        if type(max_nodes) is not int or not 1<=max_nodes<=MAX_NODES: raise ValueError("node budget")
        self.n=n;self.max_nodes=max_nodes;self._nodes=[];self._index={}
        self.zero=self.const(0);self.one=self.const(1)
        self.variables=tuple(self._intern(('v',i)) for i in range(n))
    @property
    def size(self): return len(self._nodes)
    def _intern(self,key):
        if key in self._index:return self._index[key]
        if len(self._nodes)>=self.max_nodes:raise Hold("circuit node budget")
        i=len(self._nodes);self._nodes.append(key);self._index[key]=i;return i
    def _node(self,i):
        if type(i) is not int or not 0<=i<len(self._nodes):raise ValueError("local node")
        return self._nodes[i]
    def const(self,x):return self._intern(('c',bounded(q(x))))
    def _binary(self,op,a,b):
        x,y=self._node(a),self._node(b)
        if op=='a':
            if a==self.zero:return b
            if b==self.zero:return a
            if a==b:return self.mul(self.const(2),a)
        elif op=='m':
            if self.zero in (a,b):return self.zero
            if a==self.one:return b
            if b==self.one:return a
        else:raise ValueError("operation")
        if x[0]==y[0]=='c':
            return self.const(x[1]+y[1] if op=='a' else x[1]*y[1])
        return self._intern((op,min(a,b),max(a,b)))
    def add(self,a,b):return self._binary('a',a,b)
    def mul(self,a,b):return self._binary('m',a,b)
    def neg(self,a):return self.mul(self.const(-1),a)
    def pow(self,a,k):
        self._node(a)
        if type(k) is not int or not 0<=k<=MAX_DEGREE:raise Hold("exponent budget")
        r=self.one
        while k:
            if k&1:r=self.mul(r,a)
            k//=2
            if k:a=self.mul(a,a)
        return r
    def from_polynomial(self,p,roots=None):
        roots=self.variables if roots is None else tuple(roots)
        for r in roots:self._node(r)
        p=polynomial(p,len(roots),MAX_DEGREE)
        r=self.zero
        for e,c in sorted(p.items()):
            t=self.const(c)
            for a,k in zip(roots,e,strict=True):
                if k:t=self.mul(t,self.pow(a,k))
            r=self.add(r,t)
        return r
    def _cone(self,roots):
        pending=list(roots);need=set()
        while pending:
            i=pending.pop()
            if i in need:continue
            t=self._node(i);need.add(i)
            if t[0] in ('a','m'):pending.extend(t[1:])
        return sorted(need)
    def evaluate(self,roots,state):
        roots=tuple(roots);x=tuple(bounded(q(v)) for v in state)
        if len(x)!=self.n:raise ValueError("state width")
        values={}
        for i in self._cone(roots):
            a=self._nodes[i]
            if a[0]=='c':v=a[1]
            elif a[0]=='v':v=x[a[1]]
            elif a[0]=='a':v=values[a[1]]+values[a[2]]
            else:v=values[a[1]]*values[a[2]]
            values[i]=bounded(v)
        return tuple(values[i] for i in roots)
    def expand(self,roots,*,degree_cap=4096):
        if type(degree_cap) is not int or not 0<=degree_cap<=MAX_DEGREE:raise ValueError("degree cap")
        roots=tuple(roots);vals={}
        for i in self._cone(roots):
            a=self._nodes[i];op=a[0]
            if op=='c':p={(0,)*self.n:a[1]} if a[1] else {}
            elif op=='v':
                if degree_cap<1:raise Hold("degree budget")
                p={tuple(int(j==a[1]) for j in range(self.n)):Q(1)}
            elif op=='a':
                p=dict(vals[a[1]]);add(p,vals[a[2]])
            else:p=multiply(vals[a[1]],vals[a[2]],degree_cap)
            vals[i]=p
        return tuple(vals[i] for i in roots)
    def compare(self,a,b,*,degree_cap=4096,probes=()):
        self._node(a);self._node(b)
        if a==b:return Identity("EQUAL","structural")
        for x in probes:
            x=tuple(map(q,x))
            try:u,v=self.evaluate((a,b),x)
            except Hold:continue
            if u!=v:return Identity("DISTINCT","exact witness",x)
        try:p,r=self.expand((a,b),degree_cap=degree_cap)
        except Hold:return Identity("HOLD","expansion budget")
        return Identity("EQUAL" if p==r else "DISTINCT","exact coefficient comparison")
    def degree_bound(self,roots):
        roots=tuple(roots);d={}
        for i in self._cone(roots):
            a=self._nodes[i]
            d[i]=0 if a[0]=='c' else 1 if a[0]=='v' else max(d[a[1]],d[a[2]]) if a[0]=='a' else d[a[1]]+d[a[2]]
        return tuple(d[i] for i in roots)

@dataclass(frozen=True,slots=True)
class Trace:
    circuit:Circuit
    nodes:tuple
    output_roots:tuple
    state_roots:tuple
    def evaluate(self,state):
        lengths=tuple(map(len,self.output_roots))
        v=self.circuit.evaluate((r for row in self.output_roots for r in row),state)
        out=[];j=0
        for n in lengths:out.append(v[j:j+n]);j+=n
        return tuple(out)

def compile_trace(nodes,edges,start,word,*,max_nodes=MAX_NODES):
    """Requested legal word only; preserves all prefix outputs.
    Unlike DNRC-1, no claim to minimum linear feature rank or all-words closure.
    """
    word=tuple(word)
    if len(word)>MAX_HORIZON:raise Hold("horizon budget")
    if start not in nodes:raise ValueError("start")
    if not nodes or len(nodes)>64 or len(edges)>128:raise Hold("graph budget")
    dims={};outputs={}
    for node,(n,ps) in nodes.items():
        if type(n) is not int or not 1<=n<=64:raise ValueError("physical width")
        dims[node]=n;outputs[node]=tuple(polynomial(p,n,MAX_DEGREE) for p in ps)
    actions={}
    for label,(i,j,ps) in edges.items():
        if i not in dims or j not in dims:raise ValueError("edge endpoint")
        a=tuple(polynomial(p,dims[i],MAX_DEGREE) for p in ps)
        if len(a)!=dims[j]:raise ValueError("action width")
        actions[label]=(i,j,a)
    c=Circuit(dims[start],max_nodes=max_nodes);roots=c.variables
    node=start;vs=[start];ss=[roots];ys=[tuple(c.from_polynomial(p,roots) for p in outputs[node])]
    for label in word:
        if label not in actions or actions[label][0]!=node:raise ValueError("illegal edge")
        _,node,a=actions[label]
        roots=tuple(c.from_polynomial(p,roots) for p in a)
        vs.append(node);ss.append(roots);ys.append(tuple(c.from_polynomial(p,roots) for p in outputs[node]))
    return Trace(c,tuple(vs),tuple(ys),tuple(ss))
