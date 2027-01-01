"""Optional NGRE v0.3 -> NRLE v0.6 exact execution bridge.

Use local intercept Schur innovation, without off-diagonal moments, for
the existing NRLE tree policy. Separately compile sparse nonnegative
demand-return columns lazily. Neither changes the model mathematics.
"""
from collections import OrderedDict
from fractions import Fraction as Q
from math import lcm
import random
import numpy as np
from adaptive_recognition_learning import Node, MAX_ROWS


def schur_pair(parent,left):
    """For valid counts, (||n L - n_L H||², n_L*n_R).
    The actual squared-loss gain is numerator/(n*denominator).
    No pairwise candidate moment is needed after the intercept.
    """
    if (len(parent)!=len(left) or not parent or
        any(type(h) is not int or type(l) is not int or not 0<=l<=h
            for h,l in zip(parent,left,strict=True))):
        raise ValueError("invalid class counts")
    n=sum(parent);nl=sum(left);nr=n-nl
    if not nl or not nr:return 0,1
    return sum((n*l-nl*h)**2 for h,l in zip(parent,left,strict=True)),nl*nr


def _mask_columns(a):
    # Columns encode sample OCCURRENCES, not distinct original row IDs.
    packed=np.packbits(a,axis=0,bitorder="little")
    return tuple(int.from_bytes(packed[:,j].tobytes(),"little") for j in range(a.shape[1]))


class CompiledCutBank:
    """Immutable fit-only column/label bitsets, shared by every tree.
    Standard popcount implementation of exact intersection moments.
    """
    def __init__(self,b,y,classes,indices):
        idx=tuple(indices)
        if (type(classes) is not int or classes<2 or not 0<len(idx)<=MAX_ROWS
            or b.ndim!=2 or len(y)!=len(b) or not np.all((b==0)|(b==1))
            or any(type(i) not in (int,np.int64,np.int32) or not 0<=i<len(b) for i in idx)
            or any(type(t) not in (int,np.int64,np.int32) or not 0<=t<classes for t in y)):
            raise ValueError("invalid declared integer binary observations")
        # Indexing repeats sample occurrences if the caller supplies repeats.
        arr=np.asarray(b[np.asarray(idx,dtype=np.int64)],dtype=np.uint8)
        lab=np.asarray(y,dtype=np.int64)[list(idx)]
        self.columns=_mask_columns(arr)
        self.classes=classes
        self.class_masks=_mask_columns(lab[:,None]==np.arange(classes)[None,:])
        self.root=(1<<len(idx))-1
        self.n=len(idx)

    def fit(self,*,seed=1,depth=12,min_leaf=2,mtry=None,conventional=False):
        """Same NRLE depth-first RNG, sorted candidate order and positive-gain
        admission. conventional=True uses source T48 score on same popcounts.
        """
        if depth<0 or min_leaf<1 or (mtry is not None and mtry<1):
            raise ValueError("invalid tree policy")
        if conventional:
            from native_curvature_learning import curvature_gain
        rng=random.Random(seed);nodes=candidates=0;total=Q(0)
        columns=self.columns;class_masks=self.class_masks
        def build(mask,level):
            nonlocal nodes,candidates,total
            nodes+=1
            n=mask.bit_count()
            active=tuple(mask&z for z in class_masks)
            parent=tuple(z.bit_count() for z in active)
            if level>=depth or n<2*min_leaf or max(parent)==n or not columns:
                return Node(counts=list(parent))
            cols=list(range(len(columns)))
            if mtry is not None and mtry<len(cols):cols=sorted(rng.sample(cols,mtry))
            best=None
            for k in cols:
                candidates+=1
                cut=mask&columns[k];nl=cut.bit_count();nr=n-nl
                if min(nl,nr)<min_leaf:continue
                L=tuple((cut&z).bit_count() for z in active)
                if conventional:
                    R=tuple(h-l for h,l in zip(parent,L,strict=True))
                    num,den=curvature_gain(L,R)
                else:
                    # Scaled Schur complement after selecting constant first:
                    # K_ii=n_L*n_R; B_i=n*L-n_L*H.
                    # Common n cancels when comparing candidate gains.
                    num=sum((n*l-nl*h)**2 for h,l in zip(parent,L,strict=True))
                    den=nl*nr
                if num and (best is None or num*best[1]>best[0]*den):
                    best=(num,den,k,cut)
            if best is None:return Node(counts=list(parent))
            num,den,k,cut=best
            total+=Q(num,den if conventional else n*den)
            return Node(k,build(cut,level+1),build(mask^cut,level+1))
        tree=build(self.root,0)
        return tree,{"nodes":nodes,"candidate_checks":candidates,"gain":str(total)}

    def forest(self,*,trees=25,seed=20270101,depth=13,min_leaf=2,mtry=48,conventional=False):
        return tuple(self.fit(seed=seed+j,depth=depth,min_leaf=min_leaf,
                              mtry=None if j==0 else mtry,conventional=conventional)
                     for j in range(trees))

    @property
    def mask_payload_bytes(self):
        """Raw bit-packed width upper bound, not live Python heap usage."""
        return (len(self.columns)+len(self.class_masks))*((self.n+7)//8)


def fit_curvature_tree_lazy(b,y,classes,indices,**kwargs):
    """Single-tree drop-in alternative; compile once for forest via bank."""
    return CompiledCutBank(b,y,classes,indices).fit(**kwargs)


class LazyDemandCompiler:
    """Frozen route-plan snapshot; exact v0.6 demand plan service, with LRU.
    cap=None is explicitly unbounded in number of leaf columns; cap=0
    performs no reuse. Each column is sparse in actual event identities.
    All input priors/positions are the admitted exact route source.
    """
    def __init__(self,initial,pos,a=3,b=4,cap=512):
        if (type(a) is not int or type(b) is not int or not 0<a<b
            or (cap is not None and (type(cap) is not int or cap<0))
            or not initial or len(initial)!=len(pos)):
            raise ValueError("invalid compiler contract")
        self.initial=tuple(tuple(p) for p in initial)
        self.pos=tuple(tuple(g) for g in pos)
        self.c=len(self.initial[0])
        if self.c<2 or any(len(p)!=self.c for p in self.initial):
            raise ValueError("invalid simplex shape")
        for g in self.pos:
            if any(type(j) is not int or j<0 for j in g) or any(x>=y for x,y in zip(g,g[1:])):
                raise ValueError("positions must be increasing event identifiers")
        self.a=a;self.b=b;self.cap=cap
        self.cache=OrderedDict()
        self.hits=0;self.misses=0;self.evictions=0

    def _build(self,i):
        p=tuple(map(Q,self.initial[i]))
        if any(x<0 for x in p) or sum(p)!=1:raise ValueError("invalid simplex")
        g=self.pos[i];m=len(g);a,b=self.a,self.b
        f=lcm(*(x.denominator for x in p))
        d=b**m*f;A=a**m
        low=tuple(int(x*A*f) for x in p)
        weights=[]
        if m:
            v=(b-a)*b**(m-1)*f
            for k in range(m-1,-1,-1):
                weights.append((g[k],v))
                if k:v=v//b*a
        if sum(low)+sum(w for _,w in weights)!=d:
            raise ArithmeticError("leaf mass invariant")
        return d,low,tuple(weights)

    def column(self,i):
        if type(i) is not int or not 0<=i<len(self.pos):
            raise ValueError("invalid leaf index")
        if i in self.cache:
            self.hits+=1
            self.cache.move_to_end(i)
            return self.cache[i]
        self.misses+=1
        col=self._build(i)
        if self.cap!=0:
            self.cache[i]=col
            if self.cap is not None and len(self.cache)>self.cap:
                self.cache.popitem(last=False);self.evictions+=1
        return col

    def eager(self):
        """Strong same-kernel conventional precompilation comparator."""
        if self.cap is not None and self.cap<len(self.pos):
            raise ValueError("eager compilation requires enough capacity")
        for i in range(len(self.pos)):self.column(i)
        return self

    def plan(self,route):
        route=tuple(route)
        if (not route or len(set(route))!=len(route) or
            any(type(i) is not int or not 0<=i<len(self.pos) for i in route)):
            raise ValueError("invalid query route")
        cols=tuple(self.column(i) for i in route)
        D=lcm(*(d for d,_,_ in cols));low=[0]*self.c;weights={}
        for d,p,w in cols:
            f=D//d
            for j,v in enumerate(p):low[j]+=v*f
            for event,v in w:weights[event]=weights.get(event,0)+v*f
        denom=D*len(route)
        if sum(low)+sum(weights.values())!=denom:raise ArithmeticError("route mass invariant")
        # Preserve literal v0.6 ordering; real read trace and budget semantics.
        return tuple(low),tuple(sorted(weights.items(),key=lambda pair:(-pair[1],pair[0]))),denom

    def stats(self):
        return {"hits":self.hits,"misses":self.misses,"evictions":self.evictions,
                "cached_columns":len(self.cache),
                "cached_event_weights":sum(len(z[2]) for z in self.cache.values())}
