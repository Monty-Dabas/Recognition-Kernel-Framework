"""NRLE v0.6: exact ordered-memory floor and certified joint tail recognition."""
from fractions import Fraction as Q
from math import gcd
from native_exponential_learning import Block,make_block

def _alphabet(c):
    if type(c) is not int or c<2:raise ValueError("invalid alphabet")

def _word(word,c):
    _alphabet(c);word=tuple(word)
    if any(type(k) is not int or not 0<=k<c for k in word):raise ValueError("invalid class")
    return word

def payload_bits(c,m):
    _alphabet(c)
    if type(m) is not int or m<0:raise ValueError("invalid length")
    return (c**m-1).bit_length()

def pack_word(word,c):
    """Fixed-length base-c rank, attaining the exact worst-case label bit floor."""
    word=_word(word,c);rank=0
    for x in word:rank=c*rank+x
    return rank.to_bytes((payload_bits(c,len(word))+7)//8,"big")

def unpack_word(data,c,m):
    n=(payload_bits(c,m)+7)//8
    if len(data)!=n:raise ValueError("noncanonical payload length")
    x=int.from_bytes(data,"big")
    if x>=c**m:raise ValueError("unused codeword")
    out=[0]*m
    for i in range(m-1,-1,-1):x,out[i]=divmod(x,c)
    return tuple(out)

def recover_word(block,m,a=3,b=4):
    """Recover actual word from an exact fixed-rate block. Reject forged blocks.
    a,b must be reduced; the supplied block uses that reduced rate.
    """
    if (type(m) is not int or m<0 or type(a) is not int or type(b) is not int
        or not 0<a<b or gcd(a,b)!=1 or block.A!=a**m or block.B!=b**m):
        raise ValueError("require reduced rate and matching block depth")
    w=list(block.w);out=[]
    for i in range(m):
        coeff=(b-a)*a**(m-1-i)
        marker=coeff%b
        hits=[j for j,v in enumerate(w) if v%b==marker]
        if len(hits)!=1 or any(v%b!=0 for j,v in enumerate(w) if j!=hits[0]):
            raise ValueError("not an admitted ordered block")
        j=hits[0];out.append(j);w[j]-=coeff
        if any(v<0 or v%b for v in w):raise ValueError("invalid residual")
        w=[v//b for v in w]
    if any(w):raise ValueError("nonzero terminal residue")
    return tuple(out)

def route_words(schedule,labels,leaves,c):
    labels=_word(labels,c);schedule=tuple(tuple(s) for s in schedule)
    if len(schedule)!=len(labels) or type(leaves) is not int or leaves<1:raise ValueError("shape")
    groups=[[] for _ in range(leaves)]
    for route,k in zip(schedule,labels):
        if not route or len(set(route))!=len(route) or any(type(i) is not int or not 0<=i<leaves for i in route):
            raise ValueError("invalid route")
        for i in route:groups[i].append(k)
    return tuple(tuple(g) for g in groups)

def positions(schedule,leaves):
    out=[[] for _ in range(leaves)]
    for j,s in enumerate(schedule):
        if not s or len(set(s))!=len(s) or any(type(i) is not int or not 0<=i<leaves for i in s):
            raise ValueError("invalid route")
        for i in s:out[i].append(j)
    return tuple(tuple(g) for g in out)

def joint_indices(pos,h):
    if type(h) is not int or h<0:raise ValueError("invalid horizon")
    return tuple(sorted({j for g in pos for j in (g[-h:] if h else ())}))

def encode_joint(labels,pos,c,h):
    labels=_word(labels,c)
    keep=joint_indices(pos,h)
    if any(j<0 or j>=len(labels) for j in keep):raise ValueError("schedule mismatch")
    return pack_word((labels[j] for j in keep),c)

def decode_joint(payload,pos,c,h):
    keep=joint_indices(pos,h)
    return dict(zip(keep,unpack_word(payload,c,len(keep))))

def incomplete_bank(initial,pos,known,a=3,b=4,local_h=None):
    """Exact lower vector plus unresolved simplex mass per leaf.
    Full known route schedule. Even forgotten labels' initial-state term
    is retained. local_h optionally restricts to each leaf's own suffix.
    """
    if type(a) is not int or type(b) is not int or not 0<a<b:raise ValueError("invalid rate")
    if not initial or len(initial)!=len(pos):raise ValueError("shape")
    if local_h is not None and (type(local_h) is not int or local_h<0):raise ValueError("horizon")
    c=len(initial[0]);_alphabet(c)
    if any(type(v) is not int or not 0<=v<c for v in known.values()):raise ValueError("class")
    rows=[]
    for prior,g in zip(initial,pos):
        if len(prior)!=c or sum(prior)!=1 or any(v<0 for v in prior):raise ValueError("simplex")
        m=len(g);B=b**m;A=a**m;w=[0]*c;unknown=0
        if m:
            weight=(b-a)*b**(m-1)
            for i in range(m-1,-1,-1):
                j=g[i]
                if j in known and (local_h is None or i>=m-local_h):w[known[j]]+=weight
                else:unknown+=weight
                if i:weight=weight//b*a
        rows.append((tuple((A*x+v)/B for x,v in zip(map(Q,prior),w)),Q(unknown,B)))
    return tuple(rows)

def query_bound(route,bank):
    if not route or len(set(route))!=len(route) or any(type(i) is not int or not 0<=i<len(bank) for i in route):
        raise ValueError("invalid query route")
    c=len(bank[0][0]);n=len(route)
    low=tuple(sum((bank[i][0][k] for i in route),Q(0))/n for k in range(c))
    rho=sum((bank[i][1] for i in route),Q(0))/n
    return low,rho

def certified_decision(low,rho):
    """Exact all-completions gate; smallest class index breaks exact ties."""
    low=tuple(map(Q,low));rho=Q(rho)
    if len(low)<2 or rho<0 or any(x<0 for x in low) or sum(low)+rho!=1:
        raise ValueError("invalid unresolved mass")
    candidate=max(range(len(low)),key=lambda j:(low[j],-j))
    # For any j!=candidate, worst-case pair difference is low[c]-low[j]-rho.
    # A tie is safe only if candidate has the lower index.
    for j,x in enumerate(low):
        if j==candidate:continue
        gap=low[candidate]-x-rho
        if gap<0 or (gap==0 and j<candidate):return None
    return candidate

class OnlineTail:
    """Self-contained bounded local suffix state; no archived route plan.
    Stores capped count h+1 (overflow flag), and base-c rank per leaf.
    Cross-leaf sharing requires a route plan and is deliberately separate.
    """
    def __init__(self,leaves,c,h):
        _alphabet(c)
        if type(leaves) is not int or leaves<1 or type(h) is not int or h<0:raise ValueError("shape")
        self.c=c;self.h=h;self.limit=c**h
        self.count=[0]*leaves;self.rank=[0]*leaves
    def learn(self,route,k):
        if type(k) is not int or not 0<=k<self.c or not route or len(set(route))!=len(route) or any(type(i) is not int or not 0<=i<len(self.count) for i in route):
            raise ValueError("invalid observation")
        for i in route:
            self.count[i]=min(self.h+1,self.count[i]+1)
            self.rank[i]=(self.rank[i]*self.c+k)%self.limit
    def bank(self,initial,a=3,b=4):
        if len(initial)!=len(self.count):raise ValueError("shape")
        if type(a) is not int or type(b) is not int or not 0<a<b:raise ValueError("rate")
        out=[]
        for p,n,x in zip(initial,self.count,self.rank):
            m=min(n,self.h);word=unpack_word(x.to_bytes((payload_bits(self.c,m)+7)//8,"big"),self.c,m)
            blk=make_block(word,self.c,a,b)
            if n<=self.h:out.append((blk.apply(p),Q(0)))
            else:out.append((tuple(Q(v,blk.B) for v in blk.w),Q(blk.A,blk.B)))
        return tuple(out)
    def serialize(self):
        """Fixed-width worst-case state code; shape/rate/static model shared."""
        c,h=self.c,self.h
        # all exact short words of length 0..h, then all overflow suffixes.
        offsets=[(c**n-1)//(c-1) for n in range(h+2)]
        base=offsets[h+1]+c**h;v=0
        for n,x in zip(self.count,self.rank):v=v*base+offsets[n]+x
        return v.to_bytes((payload_bits(base,len(self.count))+7)//8,"big")
    @classmethod
    def deserialize(cls,data,leaves,c,h):
        obj=cls(leaves,c,h);offsets=[(c**n-1)//(c-1) for n in range(h+2)]
        base=offsets[h+1]+c**h
        if len(data)!=(payload_bits(base,leaves)+7)//8:raise ValueError("bad length")
        v=int.from_bytes(data,"big")
        if v>=base**leaves:raise ValueError("unused codeword")
        for i in range(leaves-1,-1,-1):
            v,k=divmod(v,base)
            n=max(j for j,o in enumerate(offsets) if o<=k)
            obj.count[i]=n;obj.rank[i]=k-offsets[n]
        return obj


def varint(n):
    if type(n) is not int or n<0:raise ValueError("nonnegative integer")
    out=bytearray()
    while n>=128:out.append((n&127)|128);n>>=7
    out.append(n);return bytes(out)

def read_varint(data,offset):
    n=0;shift=0;start=offset
    while offset<len(data):
        b=data[offset];offset+=1;n|=(b&127)<<shift
        if b<128:
            if data[start:offset]!=varint(n):raise ValueError("noncanonical varint")
            return n,offset
        shift+=7
    raise ValueError("unterminated varint")

def encode_leaf_words(words,c):
    """Standalone lossless packed leaf words; leaf geometry and c shared."""
    words=tuple(_word(w,c) for w in words)
    return b"".join(varint(len(w)) for w in words)+pack_word((k for w in words for k in w),c)

def decode_leaf_words(data,leaves,c):
    sizes=[];off=0
    for _ in range(leaves):
        n,off=read_varint(data,off);sizes.append(n)
    flat=unpack_word(data[off:],c,sum(sizes));out=[];i=0
    for n in sizes:out.append(flat[i:i+n]);i+=n
    return tuple(out)

def encode_schedule(schedule,ends):
    """Static tree partition routes, using one mixed-radix symbol per event.
    Model leaf ranges and event count are side information in both modes.
    """
    ends=tuple(ends);starts=(0,)+ends[:-1]
    radices=tuple(b-a for a,b in zip(starts,ends))
    if not radices or any(x<=0 for x in radices):raise ValueError("bad ranges")
    from math import prod
    radix=prod(radices);rank=0;m=0
    for s in schedule:
        if len(s)!=len(ends):raise ValueError("bad routes")
        z=0
        for i,start,r in zip(s,starts,radices):
            if type(i) is not int or not start<=i<start+r:raise ValueError("bad route")
            z=z*r+i-start
        rank=rank*radix+z;m+=1
    n=(radix**m-1).bit_length()
    return rank.to_bytes((n+7)//8,"big")

def decode_schedule(data,ends,m):
    ends=tuple(ends);starts=(0,)+ends[:-1]
    radices=tuple(b-a for a,b in zip(starts,ends))
    if not radices or any(x<=0 for x in radices) or type(m) is not int or m<0:raise ValueError("shape")
    from math import prod
    radix=prod(radices);n=(radix**m-1).bit_length()
    if len(data)!=(n+7)//8:raise ValueError("bad length")
    rank=int.from_bytes(data,"big")
    if rank>=radix**m:raise ValueError("unused route code")
    out=[]
    for _ in range(m):
        rank,z=divmod(rank,radix);row=[]
        for start,r in reversed(tuple(zip(starts,radices))):
            z,k=divmod(z,r);row.append(start+k)
        out.append(tuple(reversed(row)))
    return tuple(reversed(out))

def encode_probability_bank(bank):
    """Strong ordinary exact comparator: common denominator per simplex,
    omit the last numerator (known from unit mass). Varint all integers.
    """
    from math import lcm
    out=bytearray()
    for row in bank:
        row=tuple(map(Q,row))
        if len(row)<2 or sum(row)!=1 or any(x<0 for x in row):raise ValueError("simplex")
        d=lcm(*(x.denominator for x in row));out.extend(varint(d))
        for x in row[:-1]:out.extend(varint(int(x*d)))
    return bytes(out)

def decode_probability_bank(data,leaves,c):
    _alphabet(c);off=0;out=[]
    for _ in range(leaves):
        d,off=read_varint(data,off)
        if not d:raise ValueError("denominator")
        ns=[]
        for _ in range(c-1):
            v,off=read_varint(data,off);ns.append(v)
        if sum(ns)>d:raise ValueError("simplex")
        out.append(tuple(Q(v,d) for v in ns+[d-sum(ns)]))
    if off!=len(data):raise ValueError("trailing data")
    return tuple(out)

def compile_integer_bank(bank):
    """Derived integer cache. Its scale/storage is extra, not free memory."""
    from math import lcm
    D=1
    for row,rho in bank:
        D=lcm(D,rho.denominator,*(x.denominator for x in row))
    rows=tuple((tuple(int(D*x) for x in row),int(D*rho)) for row,rho in bank)
    return D,rows

def integer_gate(route,compiled):
    """Exact same robust margin as the Fraction gate; common n*D cancels."""
    D,rows=compiled
    if not route or len(set(route))!=len(route) or any(type(i) is not int or not 0<=i<len(rows) for i in route):
        raise ValueError("invalid query")
    c=len(rows[0][0]);tot=[0]*c;R=0
    for i in route:
        row,rho=rows[i];R+=rho
        for k,v in enumerate(row):tot[k]+=v
    p=max(range(c),key=lambda j:(tot[j],-j))
    if any(tot[p]-v<R or (tot[p]-v==R and j<p) for j,v in enumerate(tot) if j!=p):
        return None
    return p

def exact_integer_argmax(route,compiled):
    """Independent ordinary exact integer reduction, no uncertainty gate."""
    _,rows=compiled;c=len(rows[0][0]);tot=[0]*c
    for i in route:
        row,rho=rows[i]
        if rho:raise ValueError("not an exact bank")
        for j,v in enumerate(row):tot[j]+=v
    return max(range(c),key=lambda j:(tot[j],-j))

def compiled_bytes(compiled):
    """Varint D, and each row's C-1 counts plus uncertain mass."""
    D,rows=compiled
    return len(varint(D))+sum(len(varint(rho))+sum(len(varint(v)) for v in row[:-1]) for row,rho in rows)

def compile_row_bank(bank):
    """Memory-first cache: one denominator PER leaf, not for the whole forest."""
    from math import lcm
    out=[]
    for row,rho in bank:
        D=lcm(rho.denominator,*(x.denominator for x in row))
        out.append((D,tuple(int(D*x) for x in row),int(D*rho)))
    return tuple(out)

def row_integer_gate(route,rows,exact=False):
    """Least common denominator only across queried rows.
    exact=True is the ordinary exact argmax comparison on zero uncertainty.
    """
    from math import lcm
    if not route or len(set(route))!=len(route) or any(type(i) is not int or not 0<=i<len(rows) for i in route):
        raise ValueError("invalid query")
    D=lcm(*(rows[i][0] for i in route));tot=[0]*len(rows[0][1]);R=0
    for i in route:
        d,row,rho=rows[i];factor=D//d;R+=factor*rho
        for j,v in enumerate(row):tot[j]+=factor*v
    p=max(range(len(tot)),key=lambda j:(tot[j],-j))
    if exact:
        if R:raise ValueError("not exact")
        return p
    if any(tot[p]-v<R or (tot[p]-v==R and j<p) for j,v in enumerate(tot) if j!=p):
        return None
    return p

def row_cache_bytes(rows):
    return sum(len(varint(d))+len(varint(rho))+sum(len(varint(v)) for v in row[:-1])
               for d,row,rho in rows)

def demand_plan(route,initial,pos,a=3,b=4):
    """Query-specific weighted return. Only queried leaves enter the LCM.
    Integer prior, sparse event weights, denominator. All label-independent.
    """
    from math import lcm
    if type(a) is not int or type(b) is not int or not 0<a<b:raise ValueError("invalid rate")
    if not route or len(set(route))!=len(route) or len(initial)!=len(pos) or any(type(i) is not int or not 0<=i<len(pos) for i in route):
        raise ValueError("invalid query")
    c=len(initial[0]);D=1
    for i in route:
        p=tuple(map(Q,initial[i]))
        if len(p)!=c or any(v<0 for v in p) or sum(p)!=1:raise ValueError("simplex")
        D=lcm(D,b**len(pos[i])*lcm(*(v.denominator for v in p)))
    low=[0]*c;weights={}
    for i in route:
        p=initial[i];g=pos[i];m=len(g);f=D//b**m;A=a**m
        for j,v in enumerate(p):low[j]+=int(Q(v)*A*f)
        if m:
            v=(b-a)*b**(m-1)*f
            for k in range(m-1,-1,-1):
                event=g[k];weights[event]=weights.get(event,0)+v
                if k:v=v//b*a
    denom=D*len(route)
    if sum(low)+sum(weights.values())!=denom:raise ValueError("invalid plan mass")
    return tuple(low),tuple(sorted(weights.items(),key=lambda pair:(-pair[1],pair[0]))),denom

def demand_recognize(plan,read,budget=None,recent=False):
    """Acquire labels only as needed. read(event_id) must supply authentic
    known-source class. Returns HOLD if the budget cannot certify a decision.
    Recent ordering is a matched chronological acquisition comparator.
    """
    base,weights,D=plan
    if budget is not None and (type(budget) is not int or budget<0):raise ValueError("budget")
    ordered=tuple(sorted(weights,reverse=True)) if recent else weights
    lo=list(base);R=sum(v for _,v in weights);asked=[]
    def decide():
        k=max(range(len(lo)),key=lambda j:(lo[j],-j))
        if any(lo[k]-v<R or (lo[k]-v==R and j<k) for j,v in enumerate(lo) if j!=k):return None
        return k
    winner=decide()
    for event,mass in ordered:
        if winner is not None or (budget is not None and len(asked)>=budget):break
        k=read(event)
        if type(k) is not int or not 0<=k<len(lo):raise ValueError("invalid acquired label")
        lo[k]+=mass;R-=mass;asked.append(event);winner=decide()
    return winner,tuple(asked),Q(R,D)
