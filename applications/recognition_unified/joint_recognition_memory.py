"""NRLE v0.3: joint leaf-query rank memory, signed curvature witness, exact decoding."""
from fractions import Fraction as Q
from math import lcm
from adaptive_recognition_learning import leaves, route


def exact_div(x,y):
    if isinstance(x,int) and isinstance(y,int) and x%y==0:
        return x//y
    z=Q(x)/y
    return z.numerator if z.denominator==1 else z


def layout(trees):
    maps=[];ends=[];offset=0
    for t in trees:
        ns=leaves(t);maps.append({id(n):offset+i for i,n in enumerate(ns)})
        offset+=len(ns);ends.append(offset)
    return tuple(ends),maps


def signature_for(trees,maps,bits):
    return tuple(m[id(route(t,bits))] for t,m in zip(trees,maps))


class JointSchema:
    """Exact rational row span of incidence on a declared finite routing support.

    State coordinates are selected ORIGINAL leaf count queries. Echelon rows
    and triangular decoder are metadata, never extra learned coordinates.
    """
    def __init__(self,ends,support,tag="explicit-routing-v1"):
        if not isinstance(tag,str) or not tag:raise ValueError("missing routing contract tag")
        self.tag=tag
        self.ends=tuple(ends)
        if not self.ends or any(not isinstance(x,int) or x<=p for x,p in zip(self.ends,(0,)+self.ends[:-1])):
            raise ValueError("invalid leaf ranges")
        self.support=tuple(sorted(set(tuple(s) for s in support)))
        if not self.support or any(not self.valid(s) for s in self.support):raise ValueError("invalid support")
        self.members=set(self.support)
        rows=[{} for _ in range(self.ends[-1])]
        for j,s in enumerate(self.support):
            for i in s:rows[i][j]=1
        pivots={};bank=[];recipe=[];terms=[None]*len(rows)
        for i,original in sorted(enumerate(rows),key=lambda z:(len(z[1]),z[0])):
            row=original.copy();used=[]
            while row:
                q=min(row)
                if q not in pivots:
                    p=row[q];k=len(bank)
                    normalized={j:exact_div(v,p) for j,v in row.items()}
                    pivots[q]=(k,normalized)
                    bank.append(i);recipe.append((p,tuple(used)))
                    used.append((k,p));break
                k,e=pivots[q];a=row.pop(q);used.append((k,a))
                for j,v in e.items():
                    if j==q:continue
                    w=row.get(j,0)-a*v
                    if w:row[j]=w
                    else:row.pop(j,None)
            terms[i]=tuple(used)
        self.bank=tuple(bank);self.recipe=tuple(recipe);self.terms=tuple(terms)
        self.pivot_columns=tuple(pivots);self.echelon=tuple(e for _,e in pivots.values())
        self.bank_index={v:i for i,v in enumerate(self.bank)}

    def valid(self,s):
        return len(s)==len(self.ends) and all(isinstance(j,int) and lo<=j<hi for j,lo,hi in zip(s,(0,)+self.ends[:-1],self.ends))

    @property
    def rank(self):return len(self.bank)

    def certify(self):
        """Independent sparse symbolic checks of lower/upper rank witnesses."""
        rows=[{} for _ in range(self.ends[-1])]
        for j,s in enumerate(self.support):
            for i in s:rows[i][j]=1
        # Distinct leading column indices imply independent normalized rows
        # (sort by leading index); each is an exact combo of selected queries.
        seen=set();checks=0
        def linear(terms):
            out={}
            for k,a in terms:
                for j,b in self.echelon[k].items():
                    v=out.get(j,0)+a*b
                    if v:out[j]=v
                    else:out.pop(j,None)
            return out
        for k,(q,row) in enumerate(zip(self.pivot_columns,self.echelon)):
            if q in seen or row.get(q)!=1 or min(row)!=q:
                raise ValueError("invalid echelon")
            seen.add(q)
            p,used=self.recipe[k]
            if any(j>=k for j,_ in used) or linear(used+((k,p),))!=rows[self.bank[k]]:
                raise ValueError("invalid signed pivot recipe")
            checks+=1
        for i,terms in enumerate(self.terms):
            if linear(terms)!=rows[i]:raise ValueError("decoder not pointwise exact")
            checks+=1
        return checks

    def decode(self,state,validate=True):
        if len(state)!=self.rank or not state or not state[0] or any(len(x)!=len(state[0]) for x in state):
            raise ValueError("bad state shape")
        c=len(state[0]);z=[]
        for row,(p,used) in zip(state,self.recipe):
            v=list(row)
            for k,a in used:
                for j in range(c):v[j]-=a*z[k][j]
            z.append(tuple(exact_div(w,p) for w in v))
        out=[]
        for i,used in enumerate(self.terms):
            if i in self.bank_index:
                v=tuple(state[self.bank_index[i]])
            else:
                v=tuple(sum(a*z[k][j] for k,a in used) for j in range(c))
            if validate and any(w<0 or Q(w).denominator!=1 for w in v):raise ValueError("invalid recovered count")
            out.append(tuple(int(w) for w in v) if validate else v)
        return tuple(out)


class JointMemory:
    def __init__(self,schema,classes,state=None):
        if classes<2:raise ValueError("class alphabet")
        self.schema=schema;self.classes=classes
        self.state=[[0]*classes for _ in schema.bank] if state is None else [list(v) for v in state]
        if len(self.state)!=schema.rank or any(len(v)!=classes or any(not isinstance(x,int) or x<0 for x in v) for v in self.state):
            raise ValueError("noninteger original query state")

    def learn(self,signature,label):
        s=tuple(signature)
        if s not in self.schema.members:raise ValueError("HOLD: signature outside declared update support")
        if not isinstance(label,int) or not 0<=label<self.classes:raise ValueError("invalid label")
        for i in s:
            j=self.schema.bank_index.get(i)
            if j is not None:self.state[j][label]+=1

    def counts(self):return self.schema.decode(self.state)

    def merge(self,other):
        if (self.schema.tag,self.schema.ends,self.schema.support,self.schema.bank,self.classes)!=(other.schema.tag,other.schema.ends,other.schema.support,other.schema.bank,other.classes):
            raise ValueError("incompatible joint banks")
        return JointMemory(self.schema,self.classes,[[x+y for x,y in zip(a,b)] for a,b in zip(self.state,other.state)])

    def extend_support(self,new):
        schema=JointSchema(self.schema.ends,self.schema.support+tuple(tuple(s) for s in new),self.schema.tag)
        old=self.counts()
        # Every new selected query was already available in the old read interface.
        result=JointMemory(schema,self.classes,[old[i] for i in schema.bank])
        if result.counts()!=old:raise ValueError("source-preserving expansion failed")
        return result


def compiled_scores(counts):
    """Derived cache: exact common-denominator integer rows (not minimal bank)."""
    denominators=[sum(row)+len(row) for row in counts]
    D=lcm(*denominators)
    return D,tuple(tuple((v+1)*(D//d) for v in row) for row,d in zip(counts,denominators))


def predict_compiled(s,compiled):
    D,rows=compiled;c=len(rows[0]);tot=[0]*c
    for i in s:
        for j,v in enumerate(rows[i]):tot[j]+=v
    return tuple(Q(v,D*len(s)) for v in tot)


def predict_direct(s,counts):
    c=len(counts[0]);tot=[Q(0)]*c
    for i in s:
        n=sum(counts[i])+c
        for j,v in enumerate(counts[i]):tot[j]+=Q(v+1,n)
    return tuple(v/len(s) for v in tot)


def signed_defect(row,basis):
    """Exact rational orthogonal innovation on a small explicit bank.
    Gram-Schmidt provides an independent positive-pairing witness.
    """
    r=tuple(map(Q,row));orth=[]
    def remove(v,w):
        g=sum(a*b for a,b in zip(w,w))
        k=sum(a*b for a,b in zip(v,w))/g
        return tuple(a-k*b for a,b in zip(v,w))
    for b in basis:
        if len(b)!=len(r):raise ValueError("typed width")
        v=tuple(map(Q,b))
        for w in orth:v=remove(v,w)
        if any(v):orth.append(v)
    for w in orth:r=remove(r,w)
    return r,sum(v*v for v in r)


def restore(e,x,y):
    """RC-1/IDS pool (I-S)^(-1), S=[[0,-e^T],[e,0]]."""
    e=tuple(map(Q,e));y=tuple(map(Q,y));x=Q(x)
    if len(e)!=len(y):raise ValueError("typed width")
    k=sum(a*a for a in e)
    a=(x-sum(b*c for b,c in zip(e,y)))/(1+k)
    return a,tuple(b+c*a for b,c in zip(y,e))
