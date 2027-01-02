"""NRLE v0.4: T48 signed curvature cut learner and finite exponential change adapter."""
from fractions import Fraction as Q
from math import factorial
import random
import numpy as np
if __package__:
    from .adaptive_recognition_learning import Node, MAX_ROWS
else:
    from adaptive_recognition_learning import Node, MAX_ROWS

R = ((0,-1),(1,0))
K = ((0,1),(1,0))
RK = ((-1,0),(0,1))
I = ((1,0),(0,1))


def mm(a,b):
    return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(2)) for j in range(2)) for i in range(2))


def scale(a,c):
    return tuple(tuple(v*c for v in r) for r in a)


def add(a,b):
    return tuple(tuple(x+y for x,y in zip(r,s)) for r,s in zip(a,b))


def comm(a,b):
    return add(mm(a,b),scale(mm(b,a),-1))


def generator(a,b):
    """T48's exact R,K representation; generator X=aR+bK, not the cut J."""
    a,b=Q(a),Q(b)
    return add(scale(R,a),scale(K,b))


def cut_curvature(a,b):
    """[bK,aR]=-2ab RK, signed native T48 coefficient."""
    return scale(RK,-2*Q(a)*Q(b))


def curvature_gain(left,right):
    """Signed source curvature coefficients of each one-vs-all class contrast.

    [K,s_j R]=-2s_j RK; s_j=L_j/nL-R_j/nR. Return exact rational
    numerator/denominator without constructing powers or dividing.
    """
    if len(left)!=len(right) or not left or any(x<0 for x in left+right):
        raise ValueError("invalid typed class counts")
    nl,nr=sum(left),sum(right)
    if not nl or not nr:return (0,1)
    # Clear common denominator in the actual T48 coefficient.
    coeff=tuple(-2*(nr*l-nl*r) for l,r in zip(left,right))
    return sum(z*z for z in coeff),4*(nl+nr)*nl*nr


def conventional_gain(left,right):
    """Independent standard squared-loss numerator after clearing denominators."""
    nl,nr=sum(left),sum(right)
    if not nl or not nr:return (0,1)
    n=nl+nr
    return (nr*n*sum(v*v for v in left)+nl*n*sum(v*v for v in right)
            -nl*nr*sum((a+b)**2 for a,b in zip(left,right)),n*nl*nr)


def fit_curvature_tree(b,y,classes,indices,*,seed=1,depth=12,min_leaf=2,mtry=None,conventional=False):
    """Same cut policy as NRLE v0.2, exact integer curvature gain comparator.

    conventional=True is independently cleared ordinary Gini numerator on
    exactly the same candidate counts. No label-derived score approximations.
    """
    if not 0<len(indices)<=MAX_ROWS or classes<2 or depth<0 or min_leaf<1 or (mtry is not None and mtry<1):
        raise ValueError("bad finite contract")
    if b.ndim!=2 or len(y)!=len(b) or any(not 0<=int(t)<classes for t in y) or not np.all((b==0)|(b==1)):
        raise ValueError("bad typed feature or label")
    gscore=conventional_gain if conventional else curvature_gain
    rng=random.Random(seed);onehot=np.eye(classes,dtype=np.int64)[np.asarray(y,dtype=np.int64)]
    candidates=0;nodes=0;total=Q(0)
    def build(idx,level):
        nonlocal candidates,nodes,total
        nodes+=1;parent=tuple(int(v) for v in onehot[idx].sum(axis=0))
        if level>=depth or len(idx)<2*min_leaf or max(parent)==len(idx) or b.shape[1]==0:
            return Node(counts=list(parent))
        cols=list(range(b.shape[1]))
        if mtry is not None and mtry<len(cols):cols=sorted(rng.sample(cols,mtry))
        counts=b[np.ix_(idx,cols)].T@onehot[idx]
        best=None
        for j,k in enumerate(cols):
            candidates+=1
            l=tuple(int(x) for x in counts[j]);r=tuple(a-z for a,z in zip(parent,l))
            if min(sum(l),sum(r))<min_leaf:continue
            n,d=gscore(l,r)
            # Exact cross multiplication; lower candidate index wins ties.
            if n>0 and (best is None or n*best[1]>best[0]*d or
                        (n*best[1]==best[0]*d and k<best[2])):
                best=(n,d,k)
        if best is None:return Node(counts=list(parent))
        n,d,k=best;total+=Q(n,d);mask=b[idx,k]==1
        return Node(k,build(idx[mask],level+1),build(idx[~mask],level+1))
    tree=build(np.array(indices,dtype=np.int64),0)
    return tree,{"nodes":nodes,"candidate_checks":candidates,"gain":str(total)}


def sector(delta):
    return "hyperbolic" if delta>0 else "circular" if delta<0 else "parabolic"


def exp_coefficients(a,b,t=1,order=3):
    """Certified rational intervals for C_delta(t), S_delta(t).

    Exact finite polynomial in the nilpotent case. Otherwise bound absolute
    factorial tails by geometric ratio <=1/2; refuse an inadequate budget.
    t is a declared comparison parameter, not physical time.
    """
    if not isinstance(order,int) or not 0<=order<=64:raise ValueError("order cap 0..64")
    a,b,t=Q(a),Q(b),Q(t)
    delta=b*b-a*a;q=abs(delta)*t*t
    if delta==0 or t==0:
        return {"status":"PASS","sector":sector(delta),"delta":delta,
                "C":(Q(1),Q(1)),"S":(t,t),"order":0}
    # first omitted term after k=order; subsequent ratios have larger divisors.
    if 2*q>(2*order+3)*(2*order+4):
        return {"status":"HOLD","sector":sector(delta),"delta":delta,"order":order}
    C=Q(0);S=Q(0);z=delta*t*t
    for k in range(order+1):
        C+=z**k/factorial(2*k);S+=t*z**k/factorial(2*k+1)
    c_tail=2*q**(order+1)/factorial(2*order+2)
    s_tail=2*abs(t)*q**(order+1)/factorial(2*order+3)
    return {"status":"PASS","sector":sector(delta),"delta":delta,
            "C":(C-c_tail,C+c_tail),"S":(S-s_tail,S+s_tail),"order":order}


def interval_scale(v,a):
    x,y=v[0]*a,v[1]*a
    return min(x,y),max(x,y)


def interval_mul(x,y):
    terms=[a*b for a in x for b in y]
    return min(terms),max(terms)


def interval_add(x,y):
    return x[0]+y[0],x[1]+y[1]


def exponential_matrix(a,b,t=1,order=3):
    """Actual two-coefficient exponential operator, full certified matrix."""
    result=exp_coefficients(a,b,t,order)
    if result["status"]!="PASS":return result
    X=generator(a,b)
    result["matrix"]=tuple(tuple(interval_add(result["C"] if i==j else (Q(0),Q(0)),
                                                interval_scale(result["S"],X[i][j]))
                                 for j in range(2)) for i in range(2))
    return result


def pair_operator(u,v,t=1,order=1):
    """X=[[0,u],[v,0]] = ((v-u)/2)R+((u+v)/2)K.

    Read signed exponential contrast U_01-U_10 = S_delta(t)(u-v).
    The two component scores and their sign are retained deliberately:
    the even curvature or delta alone cannot recover this comparison.
    """
    u,v,t=Q(u),Q(v),Q(t)
    a,b=(v-u)/2,(u+v)/2
    result=exponential_matrix(a,b,t,order)
    if result["status"]!="PASS":return result
    contrast=interval_scale(result["S"],u-v)
    if contrast[0]>0:decision=1
    elif contrast[1]<0:decision=-1
    elif u==v or t==0:decision=0
    else:decision=None
    return {**result,"contrast":contrast,"decision":decision,
            "status":"PASS" if decision is not None else "HOLD",
            "signed_cut_loop":-2*a*b}


def exponential_recognize(probabilities,order=1):
    """Tournament over signed centered class probabilities, t=1 fixed.

    Positive S for |u|,|v|<=1 guarantees order preservation on this scope.
    Returns HOLD (with no invented label) if any contrast is uncertified.
    """
    p=tuple(map(Q,probabilities));c=len(p)
    if c<2 or any(v<0 or v>1 for v in p) or sum(p)!=1:raise ValueError("declared probability simplex")
    centered=tuple(v-Q(1,c) for v in p)
    winner=0;counts={"circular":0,"hyperbolic":0,"parabolic":0};ties=0
    for j in range(1,c):
        o=pair_operator(centered[winner],centered[j],order=order)
        counts[o["sector"]]+=1
        if o["status"]!="PASS":return {"status":"HOLD","sectors":counts,"ties":ties}
        if o["decision"]==-1:winner=j
        elif o["decision"]==0:ties+=1
    return {"status":"PASS","winner":winner,"sectors":counts,"ties":ties}
