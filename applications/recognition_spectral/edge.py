"""RSE finite spectral edge certificate: exact rational, same projection."""
from fractions import Fraction as F
from .engine import rational

def dot(x,y):
    return sum((a*b for a,b in zip(x,y,strict=True)),F(0))

def mv(A,x):
    return tuple(dot(row,x) for row in A)

def matrix(rows,n):
    rows=tuple(tuple(map(rational,row)) for row in rows)
    if any(len(row)!=n for row in rows):
        raise ValueError("wrong matrix width")
    return rows

def extend(basis, vectors):
    """Orthogonal rational basis, deliberately not normalized."""
    for x in vectors:
        for v in basis:
            c=dot(x,v)/dot(v,v)
            x=tuple(a-c*b for a,b in zip(x,v,strict=True))
        if any(x):
            basis.append(x)

def edge(A,seeds,depth,threshold,*,tail=0):
    """Finite symmetric matrix with optional externally proved operator norm tail.
    PASS: lambda_max(actual)<=threshold; FAIL: lambda_max(actual)>threshold.
    HOLD otherwise. No source-tail validation is implied.
    """
    n=len(A)
    if n==0 or type(depth) is not int or depth<0 or depth>n:
        raise ValueError("nonempty matrix and bounded integer depth required")
    A=matrix(A,n)
    if any(A[i][j]!=A[j][i] for i in range(n) for j in range(n)):
        raise ValueError("symmetric matrix required")
    t,tail=rational(threshold),rational(tail)
    if tail<0: raise ValueError("nonnegative tail required")
    seeds=matrix(seeds,n)
    basis=[]
    extend(basis,seeds)
    for _ in range(depth):
        k=len(basis)
        extend(basis,[mv(A,v) for v in basis])
        if len(basis)==k: break
    k=len(basis)
    extend(basis,[tuple(F(i==j) for i in range(n)) for j in range(n)])
    norm=[dot(v,v) for v in basis]
    images=[mv(A,w) for w in basis]
    C=[[dot(v,y)/norm[i] for y in images] for i,v in enumerate(basis)]
    def upper(ids):
        return max(C[i][i]+sum(abs(C[i][j]) for j in ids if j!=i) for i in ids)
    a=upper(range(k)) if k else None
    d=upper(range(k,n)) if k<n else None
    b2=sum((C[i][j]**2*norm[i]/norm[j] for i in range(k,n) for j in range(k)),F(0))
    u=t-tail
    ok=(d<=u if a is None else a<=u if d is None else a<=u and d<=u and (u-a)*(u-d)>=b2)
    # Rayleigh quotients in the full retained and complement basis are valid witnesses.
    lower=max(C[i][i] for i in range(n))
    status="PASS" if ok else "FAIL" if lower-tail>t else "HOLD"
    return {"status":status,"rank":k,"a":a,"d":d,"b2":b2,"lower":lower,"threshold":t,"tail":tail,
            "basis":tuple(basis[:k])}

def exact_psd(A):
    """Independent whole-matrix threshold oracle using Schur elimination."""
    A=[list(r) for r in A]
    while A:
        if any(A[i][i]<0 for i in range(len(A))): return False
        j=next((i for i in range(len(A)) if A[i][i]>0),None)
        if j is None: return not any(any(r) for r in A)
        ids=[i for i in range(len(A)) if i!=j]
        A=[[A[i][k]-A[i][j]*A[j][k]/A[j][j] for k in ids] for i in ids]
    return True

def full_threshold(A,t):
    n=len(A); A=matrix(A,n); t=rational(t)
    return exact_psd([[t*(i==j)-A[i][j] for j in range(n)] for i in range(n)])
