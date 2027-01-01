"""Exact pointwise curvature for the *declared* static spherical ansatz.

Standard differential geometry, not a native metric/action selector.
All values are rational; the point is on the equator, not a coordinate pole.
"""
from fractions import Fraction as Q


def spherical_geometry(mass, charge, cosmological, radius):
    """Return g, Einstein tensor, a nontrivial Riemann component at theta=pi/2.

    (-,+,+,+), geometrized units. f=1-2M/r+q²/r²-Lambda*r²/3.
    Evaluate the coordinate metric and its exact first/second partials,
    then compute connection and curvature by the general tensor formulas.
    """
    m, q, lam, r = map(Q, (mass, charge, cosmological, radius))
    if r <= 0:
        raise ValueError("positive radius required")
    f = 1-2*m/r+q*q/r**2-lam*r**2/3
    fp = 2*m/r**2-2*q*q/r**3-2*lam*r/3
    fpp = -4*m/r**3+6*q*q/r**4-2*lam/3
    if f <= 0:
        raise ValueError("fixture requires a nonsingular static chart (f>0)")
    n = range(4)
    g = (-f, 1/f, r*r, r*r)
    inv = tuple(1/v for v in g)
    # d[a][i] = partial_a g_ii, dd[a][b][i] = partial_a partial_b g_ii.
    d = [[Q(0) for i in n] for a in n]
    dd = [[[Q(0) for i in n] for b in n] for a in n]
    d[1] = [-fp, -fp/f**2, 2*r, 2*r]
    dd[1][1] = [-fpp, 2*fp**2/f**3-fpp/f**2, Q(2), Q(2)]
    dd[2][2][3] = -2*r*r  # second theta derivative of r² sin²(theta)

    def dg(a, i, j):
        return d[a][i] if i == j else Q(0)

    def ddg(a, b, i, j):
        return dd[a][b][i] if i == j else Q(0)

    # Gamma^k_ij and its coordinate derivatives, not supplied Ricci values.
    def numerator(k, i, j):
        return dg(i, j, k)+dg(j, i, k)-dg(k, i, j)

    G = [[[inv[k]*numerator(k,i,j)/2 for j in n] for i in n] for k in n]

    def derivative(a, k, i, j):
        dn = ddg(a,i,j,k)+ddg(a,j,i,k)-ddg(a,k,i,j)
        return (-inv[k]**2*d[a][k]*numerator(k,i,j)+inv[k]*dn)/2

    def riemann(k,l,i,j):
        return (derivative(i,k,j,l)-derivative(j,k,i,l)
                +sum(G[k][i][a]*G[a][j][l]-G[k][j][a]*G[a][i][l] for a in n))

    ricci = tuple(tuple(sum(riemann(k,i,k,j) for k in n) for j in n) for i in n)
    scalar = sum(inv[i]*ricci[i][i] for i in n)
    einstein = tuple(tuple(ricci[i][j]-(g[i]*scalar/2 if i == j else 0)
                          for j in n) for i in n)
    return g, einstein, riemann(0,1,0,1)


def electromagnetic_source(g, charge, radius):
    """Independent radial F calculation: kappa*T = 2(F F - g F²/4).

    The convention absorbs the usual 4*pi normalization into q; the
    source-free equation is checked away from r=0, not at the charge.
    """
    q, r = Q(charge), Q(radius)
    n = range(4)
    F = [[Q(0) for j in n] for i in n]
    F[0][1] = q/r**2
    F[1][0] = -F[0][1]
    f_squared = sum(F[i][j]**2/(g[i]*g[j]) for i in n for j in n)
    return tuple(tuple(2*(sum(F[i][a]*F[j][a]/g[a] for a in n)
                          -(g[i]*f_squared/4 if i == j else 0))
                       for j in n) for i in n)
