"""NGRE v0.2: exact coupled graph-cut restoration and affine target solving.

The RC-1 pool and the complementary reset are declared runtime policies.
No physical convergence or general complexity advantage is inferred.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from .ngre import exact, count


def mat(A):
    A=tuple(tuple(map(exact,r)) for r in A)
    if not A or not A[0] or any(len(r)!=len(A[0]) for r in A):
        raise ValueError("nonempty rectangular matrix")
    return A


def eye(n):
    return tuple(tuple(F(i==j) for j in range(n)) for i in range(n))


def tr(A):
    return tuple(zip(*A,strict=True))


def dot(a,b):
    return sum((x*y for x,y in zip(a,b,strict=True)),F(0))


def mm(A,B):
    cols=tr(B)
    return tuple(tuple(dot(r,c) for c in cols) for r in A)


def mv(A,x):
    return tuple(dot(r,x) for r in A)


def add(A,B):
    return tuple(tuple(x+y for x,y in zip(a,b,strict=True)) for a,b in zip(A,B,strict=True))


def sub(A,B):
    return tuple(tuple(x-y for x,y in zip(a,b,strict=True)) for a,b in zip(A,B,strict=True))


def vsub(a,b):
    return tuple(x-y for x,y in zip(a,b,strict=True))


def vadd(a,b):
    return tuple(x+y for x,y in zip(a,b,strict=True))


def solve(A,B):
    """Exact multi-right-hand-side square solve, pivoted Gauss-Jordan."""
    n=len(A)
    if any(len(a)!=n for a in A):raise ValueError("square solve required")
    if all(x.denominator==1 for row in A+B for x in row):
        return solve_integer(A,B)
    return solve_pivoted(A,B)


def solve_integer(A,B):
    """Fraction-free Bareiss elimination; normalize only at back-substitution.

    The SPD systems used by NormalPlan have nonzero leading pivots. The
    general rational callers keep the pivoted fallback for a zero pivot.
    """
    n=len(A); c=len(B[0])
    q=[list(map(int,a+b)) for a,b in zip(A,B,strict=True)]
    previous=1
    for j in range(n-1):
        p=q[j][j]
        if not p:
            # Uncommon non-SPD integer caller: exact pivoted rational solve.
            return solve_pivoted(A,B)
        for i in range(j+1,n):
            a=q[i][j]
            for k in range(j+1,n+c):
                value=p*q[i][k]-a*q[j][k]
                quotient,remainder=divmod(value,previous)
                if remainder:raise RuntimeError("Bareiss exact division")
                q[i][k]=quotient
            q[i][j]=0
        previous=p
    Z=[[F(0)]*c for _ in range(n)]
    for i in range(n-1,-1,-1):
        if not q[i][i]:raise ValueError("singular")
        for j in range(c):
            Z[i][j]=(F(q[i][n+j])-sum(q[i][k]*Z[k][j] for k in range(i+1,n)))/q[i][i]
    return tuple(map(tuple,Z))


def solve_pivoted(A,B):
    n=len(A);q=[list(map(F,a+b)) for a,b in zip(A,B,strict=True)]
    for j in range(n):
        i=next((i for i in range(j,n) if q[i][j]),None)
        if i is None:raise ValueError("singular")
        q[j],q[i]=q[i],q[j]
        d=q[j][j];q[j]=[x/d for x in q[j]]
        for i in range(n):
            if i==j or not q[i][j]:continue
            d=q[i][j];q[i]=[x-d*y for x,y in zip(q[i],q[j],strict=True)]
    return tuple(tuple(r[n:]) for r in q)


def pivot_psd(G):
    """Unpivoted symmetric Schur elimination; exact PSD and principal basis.

    For a PSD Schur complement, zero diagonal implies its entire row is
    zero. Any violation proves non-PSD. Positive pivots identify a maximal
    independent principal submatrix.
    """
    n=len(G)
    if any(len(r)!=n for r in G) or G!=tr(G):raise ValueError("symmetric square Gram required")
    if all(x.denominator==1 for row in G for x in row):
        return pivot_psd_integer(G)
    return pivot_psd_rational(G)


def pivot_psd_rational(G):
    n=len(G)
    a=[list(r) for r in G]
    piv=[]
    det=F(1)
    for j in range(n):
        d=a[j][j]
        if d<0:raise ValueError("Gram not PSD")
        if not d:
            if any(a[j][k] for k in range(j+1,n)):
                raise ValueError("Gram not PSD")
            continue
        piv.append(j);det*=d
        for i in range(j+1,n):
            if a[i][j]:
                c=a[i][j]/d
                for k in range(j+1,n):
                    a[i][k]-=c*a[j][k]
    return tuple(piv),det


def pivot_psd_integer(G):
    """Scaled integer Schur complements; invariant a=det(G_II)*Schur."""
    n=len(G); a=[list(map(int,r)) for r in G];piv=[];prev=1
    for j in range(n):
        d=a[j][j]
        if d<0:raise ValueError("Gram not PSD")
        if d==0:
            if any(a[j][k] for k in range(j+1,n)):
                raise ValueError("Gram not PSD")
            continue
        piv.append(j)
        for i in range(j+1,n):
            for k in range(i,n):
                value=d*a[i][k]-a[i][j]*a[j][k]
                q,rem=divmod(value,prev)
                if rem:raise RuntimeError("scaled Schur exact division")
                a[i][k]=a[k][i]=q
        prev=d
    return tuple(piv),F(prev)


def normal_check(G,X,H):
    """Exact integer cross multiplication for integral Gram and RHS."""
    if all(q.denominator==1 for row in G+H for q in row):
        from math import lcm
        gi=tuple(tuple(map(int,r)) for r in G)
        for col,target in zip(tr(X),tr(H),strict=True):
            den=lcm(*(x.denominator for x in col))
            nums=tuple(int(x*den) for x in col)
            if any(sum(a*b for a,b in zip(row,nums,strict=True))!=int(y)*den
                   for row,y in zip(gi,target,strict=True)):
                return False
        return True
    return mm(G,X)==H


def matpow(A,k):
    k=count(k); n=len(A)
    B=eye(n)
    while k:
        if k&1:B=mm(B,A)
        k>>=1
        if k:A=mm(A,A)
    return B


@dataclass(frozen=True)
class NormalPlan:
    G:tuple
    pivots:tuple
    rows:tuple
    delta:F

    @classmethod
    def compile(cls,G):
        G=mat(G);n=len(G)
        if n>128:raise ValueError("dense plan budget 128")
        ids,det=pivot_psd(G)
        # Product of all positive eigenvalues >= this principal minor
        # (coefficient of characteristic polynomial); each other eigenvalue
        # is <= trace. The bound may be weak but is rigorous.
        trace=sum(G[i][i] for i in range(n))
        delta=det/trace**(len(ids)-1) if ids else F(0)
        return cls(G,ids,tuple(G[i] for i in ids),delta)

    def limit_many(self,H):
        """Minimum-norm equilibrium for G X = H (one or more targets)."""
        H=mat(H);n=len(self.G);c=len(H[0])
        if len(H)!=n:raise ValueError("target width")
        r=len(self.pivots)
        if r==n:
            X=solve(self.G,H)
        elif r:
            A=self.rows
            # X in row(G) as A^T Z, A X=H[pivots].
            if all(q.denominator==1 for row in A for q in row):
                ai=tuple(tuple(map(int,r)) for r in A)
                gram=tuple(tuple(F(sum(x*y for x,y in zip(a,b,strict=True))) for b in ai) for a in ai)
            else:
                gram=mm(A,tr(A))
            Z=solve(gram,tuple(H[i] for i in self.pivots))
            X=mm(tr(A),Z)
        else:
            X=tuple((F(0),)*c for _ in range(n))
        if not normal_check(self.G,X,H):raise ValueError("target outside Gram range")
        return X

    def limit(self,h,initial=None):
        h=tuple(map(exact,h));n=len(self.G)
        if len(h)!=n:raise ValueError("target width")
        x=(F(0),)*n if initial is None else tuple(map(exact,initial))
        if len(x)!=n:raise ValueError("state width")
        correction=self.limit_many(tuple((a,) for a in vsub(h,mv(self.G,x))))
        return vadd(x,tuple(r[0] for r in correction))

    def update(self):
        return solve(add(eye(len(self.G)),self.G),eye(len(self.G)))

    def jump(self,h,x,n):
        """Full finite primal state; do not confuse with limit."""
        n=count(n);x=tuple(map(exact,x));star=self.limit(h,x)
        return vadd(star,mv(matpow(self.update(),n),vsub(x,star)))

    def squared_rate_bound(self):
        return 1/(1+self.delta)**2


def skew(E):
    E=mat(E);m,n=len(E),len(E[0]);Et=tr(E)
    return tuple((F(0),)*n+tuple(-x for x in Et[i]) for i in range(n))+tuple(E[j]+(F(0),)*m for j in range(m))


def full_pool(E):
    """M=(I-S)^-1, exact original RC-1 pool before complementary reset."""
    S=skew(E);I=eye(len(S))
    return solve(sub(I,S),I)


def exact_fit(E,b,initial=None):
    E=mat(E);b=tuple(map(exact,b))
    if len(b)!=len(E):raise ValueError("target width")
    G=mm(tr(E),E);h=mv(tr(E),b);plan=NormalPlan.compile(G)
    x=plan.limit(h,initial); residual=vsub(mv(E,x),b)
    # A nonzero residual is a left-null witness of inconsistency, since
    # E^T residual=0 and residual^T b=-||residual||².
    if any(mv(tr(E),residual)):raise RuntimeError("normal certificate mismatch")
    return {"status":"PASS_EXACT" if not any(residual) else "HOLD_EXACT",
            "equilibrium":x,"residual":residual,"loss":dot(residual,residual),
            "rank":len(plan.pivots)}
