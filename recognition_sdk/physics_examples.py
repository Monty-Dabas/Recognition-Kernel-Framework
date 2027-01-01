"""Offline, exact, explicitly scoped physics demonstrations for the public SDK.

Run python -m recognition_sdk.physics_examples [--example NAME] [--json].
No external services, numerical dependencies, or physical measurements.
"""
import argparse
from fractions import Fraction as Q
import json

from recognition_sdk import (
    Axis, Schema, View, compile_readout, compile_word_readout, identity_view,
    make_view, verify_engine_sources,
)
from recognition_sdk._physics_geometry import spherical_geometry, electromagnetic_source

UNIT = "normalized"


def linear(name, values, rows):
    """Use the existing SDK on supplied, dimensionless observed coordinates."""
    schema = Schema(name, tuple(Axis(f"x{i}", UNIT) for i in range(len(values))))
    view = make_view(schema, "read", tuple(Axis(f"y{i}", UNIT) for i in range(len(rows))), rows)
    record = compile_readout(identity_view(schema), view).read(name, values, units=(UNIT,)*len(values))
    return record.value.fractions()


def compare(name, actual, expected):
    """SDK exact residual of separately evaluated observations (batches <=16)."""
    actual, expected = tuple(actual), tuple(expected)
    if len(actual) != len(expected) or not actual:
        raise ValueError("same nonempty comparison width required")
    out = []
    for i in range(0, len(actual), 16):
        a, b = actual[i:i+16], expected[i:i+16]
        n = len(a)
        rows = tuple(tuple(int(k == j)-int(k == n+j) for k in range(2*n)) for j in range(n))
        out.extend(linear(name+str(i), a+b, rows))
    return tuple(out)


def checked(name, actual, expected, adverse, diagnostic=None):
    """Check exact matches and require a genuinely detected negative control."""
    residual = compare(name, actual, expected)
    negative = compare(name+"-adverse", adverse, expected)
    if any(residual) or not any(negative):
        raise ValueError(f"{name}: valid residual {residual}, adverse residual {negative}")
    return {"residual": residual, "adverse_residual": negative, "diagnostic": diagnostic or {}}


def flat(a):
    return tuple(x for row in a for x in row)


def mm(a,b):
    return tuple(tuple(sum(x*y for x,y in zip(row,col,strict=True)) for col in zip(*b))
                 for row in a)


def add(a,b):
    return tuple(tuple(x+y for x,y in zip(ar,br,strict=True)) for ar,br in zip(a,b,strict=True))


def scale(a,s):
    return tuple(tuple(x*s for x in row) for row in a)


def sub(a,b):
    return add(a,scale(b,-1))


def comm(a,b):
    return sub(mm(a,b),mm(b,a))


def identity(n):
    return tuple(tuple(Q(i==j) for j in range(n)) for i in range(n))


def sr_lorentz():
    """IN1/PR2: determinant and Lorentz-type norm; boost in c=1 units."""
    x = (Q(13), Q(5), Q(3), Q(2))
    g, gb = Q(5,4), Q(3,4)  # beta=3/5
    boost = ((g,-gb,0,0),(-gb,g,0,0),(0,0,1,0),(0,0,0,1))
    schema = Schema("four-vector",tuple(Axis(a,UNIT) for a in ("n","r1","r2","r3")))
    src = identity_view(schema)
    transformed = compile_word_readout(src,src,{"boost":View(schema,schema,boost)},("boost",))
    y = transformed.read("boost",x,units=(UNIT,)*4).value.fractions()
    def norm(z):
        return z[0]**2-sum(t*t for t in z[1:])
    def four_det(z):
        n,a,b,c = z
        return 4*((n+c)/2*((n-c)/2)-(a*a+b*b)/4)
    # Rest invariant: boost a dimensionless rest vector (4,0,0,0).
    rest=transformed.read("rest",(4,0,0,0),units=(UNIT,)*4).value.fractions()
    # Compare determinant in a two-by-two complex scalar chart and Minkowski norm.
    return checked("lorentz",(norm(y),four_det(y),g*g-gb*gb,norm(rest)),
                   (norm(x),four_det(x),1,16),
                   (norm((y[0]+1,*y[1:])),four_det(y),1,16),
                   {"boosted_vector":y,"invariant":norm(x),"beta":gb/g,"boosted_rest":rest})


def einstein_vacuum():
    """MG-4: nonflat Schwarzschild-de Sitter vacuum at an equatorial point."""
    m, lam, r = Q(1),Q(1,100),Q(5)
    g,G,curv = spherical_geometry(m,0,lam,r)
    lhs = tuple(G[i][j]+(lam*g[i] if i==j else 0) for i in range(4) for j in range(4))
    wrong_lam = tuple(G[i][j] for i in range(4) for j in range(4))
    if curv == 0:
        raise ValueError("nonflat fixture unexpectedly has zero selected curvature")
    return checked("einstein-vacuum",lhs,(0,)*16,wrong_lam,{"R^t_rtr":curv,"radius":r,"Lambda":lam})


def einstein_maxwell():
    """MG-7: charged electrovac, normalized kappa*T, independent radial F."""
    m,q,lam,r = Q(1),Q(1,2),Q(1,100),Q(5)
    g,G,_ = spherical_geometry(m,q,lam,r)
    lhs = tuple(G[i][j]+(lam*g[i] if i==j else 0) for i in range(4) for j in range(4))
    rhs = flat(electromagnetic_source(g,q,r))
    wrong = flat(electromagnetic_source(g,0,r))
    # sqrt(-g) F^{rt} = r² F_tr at the equator; its radial derivative vanishes.
    flux = r*r*(q/r**2)
    flux_next = (r+1)**2*(q/(r+1)**2)
    return checked("einstein-maxwell",lhs+(flux_next,),rhs+(flux,),wrong+(flux+1,),
                   {"radial_flux":flux,"nonzero_Ttt":rhs[0],"radius":r})


def observer_curvature():
    """R8.1: retain the complementary excursion; flat observed is not flat full."""
    A,B=((0,1),(1,0)),((0,-1),(1,0))
    P=((1,0),(0,0)); C=sub(identity(2),P)
    sandwich=lambda x:mm(mm(P,x),P)
    observed=comm(sandwich(A),sandwich(B))
    full=sandwich(comm(A,B))
    excursion=sub(mm(mm(mm(mm(P,A),C),B),P),mm(mm(mm(mm(P,B),C),A),P))
    return checked("R8",flat(observed),flat(sub(full,excursion)),flat(full),
                   {"compressed_full":flat(full),"excursion":flat(excursion)})


def paired_fields():
    """R29.3–5: source-derived fields on a declared cyclic three-address quotient."""
    phi=((Q(2),Q(-1),Q(3)),(Q(0),Q(4),Q(1)))
    def shift(v,k): return tuple(v[(i-k)%len(v)] for i in range(len(v)))
    def delta(v,k=1): return tuple(a-b for a,b in zip(shift(v,k),v))
    def evolve(p):
        a,b=p; ta,tb=shift(a,1),shift(b,1); ia,ib=shift(a,-1),shift(b,-1)
        return (tuple((x+y+u-v)/2 for x,y,u,v in zip(ta,a,tb,b)),
                tuple((x-y+u+v)/2 for x,y,u,v in zip(a,ia,b,ib)))
    def diff(a,b):return tuple(tuple(x-y for x,y in zip(u,v)) for u,v in zip(a,b))
    def norm(p):return sum(x*x for x in flat(p))
    nxt=evolve(phi); nxt2=evolve(nxt)
    e,b=diff(nxt,phi),tuple(delta(v) for v in phi)
    en,bn=diff(nxt2,nxt),tuple(delta(v) for v in nxt)
    a,c=b
    nb=(tuple((x+y)/2 for x,y in zip(a,c)), shift(tuple((x-y)/2 for x,y in zip(a,c)),-1))
    b_change=flat(diff(bn,b)); de=flat(tuple(delta(v) for v in e))
    e_change=flat(diff(en,e)); db=tuple(-x/2 for x in flat(tuple(delta(v,-1) for v in bn)))
    actual=flat(e)+(2*norm(e),)+b_change+e_change
    expected=flat(nb)+(norm(b),)+de+db
    return checked("R29",actual,expected,(actual[0]+1,*actual[1:]),
                   {"field_norms":(norm(e),norm(b)),"addresses":3})


def causal_dispersion():
    """R38/R35: exact leading quadratic coefficient, not the full cone proof."""
    # Actual rational unit phases via Cayley coordinates t_i=eps*d_i/2.
    # Their angle is eps*d_i+O(eps³). Compute L_* from their real parts.
    direction=(Q(3),Q(4)); k_squared=sum(k*k for k in direction)
    ratios=[]; reference=[]
    for eps in (Q(1,10),Q(1,20),Q(1,40),Q(1,80)):
        t=tuple(eps*k/2 for k in direction)
        cos=tuple((1-x*x)/(1+x*x) for x in t)
        lx,ly=(2-2*x for x in cos)
        ratios.append(( (lx+ly)/2-lx*ly/16 )/eps**2)
        # Independent common-denominator evaluation of the same source pencil.
        a,b=direction; den=(1+eps**2*a*a/4)*(1+eps**2*b*b/4)
        reference.append((k_squared/2+3*eps**2*a*a*b*b/16)/den)
    if not all(x<y<k_squared/2 for x,y in zip(ratios,ratios[1:])):
        raise ValueError("expected approach to the leading coefficient from below")
    return checked("R38-leading",ratios,reference,[k_squared]*len(ratios),
                   {"direction":direction,"c_squared":Q(1,2),"L_over_eps_squared":ratios})


def native_phase():
    """R42.1 real two-role Cayley chart; not a physical energy calibration."""
    I=identity(2); J=((0,-1),(1,0))
    V=scale(add(scale(I,3),scale(J,4)),Q(1,5))
    # Real midpoint J=2(V-I)(I+V)^-1, equivalently (I-J/2)V=I+J/2.
    left=mm(sub(I,scale(J,Q(1,2))),V)
    right=add(I,scale(J,Q(1,2)))
    vt=tuple(zip(*V))
    norm=mm(vt,V)
    return checked("R42",flat(left)+flat(norm),flat(right)+flat(I),
                   flat(mm(sub(I,J),V))+flat(norm),{"tick":flat(V),"midpoint":flat(J)})


def wheeler_dewitt():
    """H57: one expanding positive-frequency mode (k1,k2)=(3,4)."""
    k1,k2,p0=Q(3),Q(4),Q(5)
    # Generator of A(t)=exp(-i E t)A(0) on the real/imag coordinate pair.
    # Compute first and second jets using the SDK fixed-word action, not a float exp.
    schema=Schema("H57-mode",(Axis("real",UNIT),Axis("imag",UNIT)))
    src=identity_view(schema); action=View(schema,schema,((0,p0),(-p0,0)))
    first=compile_word_readout(src,src,{"D":action},("D",))
    second=compile_word_readout(src,src,{"D":action},("D","D"))
    d1=first.read("jet1",(1,0),units=(UNIT,UNIT)).value.fractions()
    d2=second.read("jet2",(1,0),units=(UNIT,UNIT)).value.fractions()
    schrodinger=linear("iA-prime",d1,((0,-1),(1,0)))
    return checked("H57",(-p0*p0+k1*k1+k2*k2,d2[0]+k1*k1+k2*k2,d2[1],*schrodinger),
                   (0,0,0,p0,0),(0,0,0,-p0,0),{"energy":p0,"wave_number":(k1,k2)})


def thermo_maxwell():
    """Declared smooth Helmholtz potential, exact mixed-partial Maxwell control."""
    # F(T,V)=-2T²+3TV+5V²-20V, normalized variables.
    # Compute S=-dF/dT, p=-dF/dV independently by exact central differences.
    potential=lambda t,v:-2*t*t+3*t*v+5*v*v-20*v
    t,v,h=Q(2),Q(1),Q(1,7)
    entropy=lambda t,v:-(potential(t+h,v)-potential(t-h,v))/(2*h)
    pressure=lambda t,v:-(potential(t,v+h)-potential(t,v-h))/(2*h)
    ds=(entropy(t,v+h)-entropy(t,v-h))/(2*h)
    dp=(pressure(t+h,v)-pressure(t-h,v))/(2*h)
    # A one-sided extra term in p breaks common-potential integrability.
    bad=(pressure(t+h,v)+t+h-pressure(t-h,v)-t+h)/(2*h)
    return checked("thermo-Maxwell",(ds,),(dp,),(bad,),{"mixed_partial":ds,"T":t,"V":v})


def maxwell_wave():
    """Standard source-free plane-wave comparator in c=1 vacuum units."""
    # E_y=B_z=f(x-t), f(s)=3s²+2s at s=1/3; exact first derivative.
    s=Q(1,3); f=3*s*s+2*s; fp=6*s+2
    # div E=div B=0, curl E along z, curl B along -y.
    curl_e=(0,0,fp); dt_b=(0,0,-fp)
    curl_b=(0,-fp,0); dt_e=(0,-fp,0)
    faraday=tuple(x+y for x,y in zip(curl_e,dt_b))
    ampere=tuple(x-y for x,y in zip(curl_b,dt_e))
    # energy density (E²+B²)/2 equals flux E×B along x.
    density=(f*f+f*f)/2
    return checked("Maxwell-wave",faraday+ampere+(0,0,density),(0,)*8+(f*f,),
                   (0,0,2*fp,0,-2*fp,0,0,0,density),
                   {"E_y":f,"B_z":f,"energy_density":density})


def thermodynamic_first_law():
    """Standard finite closed-system energy-balance comparator, Q in/W out."""
    # These are declared normalized observations, not inferred material data.
    u0,u1,heat,work=Q(5),Q(8),Q(7),Q(4)
    total=linear("first-law",(u0,u1,heat,work),((-1,1,-1,1),))
    adverse=linear("first-law-bad",(u0,u1,heat,work+1),((-1,1,-1,1),))
    return checked("first-law",total,(0,),adverse,{"delta_U":u1-u0,"Q_in":heat,"W_out":work})


def yang_mills_rates():
    """YM52 declared free compact protocol: rates, not the 4D mass gap."""
    # Odd linear quaternion coordinates: generators are half of left
    # multiplication by i,j,k. Even adjoint coordinates use cross-product
    # rotations. Build the two actual finite negative-square generators.
    quaternion=(
        ((0,-1,0,0),(1,0,0,0),(0,0,0,-1),(0,0,1,0)),
        ((0,0,-1,0),(0,0,0,1),(1,0,0,0),(0,-1,0,0)),
        ((0,0,0,-1),(0,0,-1,0),(0,1,0,0),(1,0,0,0)),
    )
    adjoint=(
        ((0,0,0),(0,0,-1),(0,1,0)),
        ((0,0,1),(0,0,0),(-1,0,0)),
        ((0,-1,0),(1,0,0),(0,0,0)),
    )
    def finite_rates(weights):
        def generator(actions,factor):
            n=len(actions[0]); out=scale(identity(n),0)
            for w,J in zip(weights,actions):
                out=add(out,scale(mm(J,J),-w*factor))
            if any(out[i][j] for i in range(n) for j in range(n) if i!=j):
                raise ValueError("expected diagonal generator for diagonal protocol")
            return tuple(out[i][i] for i in range(n))
        odd=min(generator(quaternion,Q(1,4))); even=min(generator(adjoint,Q(1)))
        return min(odd,even),even,odd
    selected=finite_rates((Q(0),Q(2),Q(3)))
    rank_one=finite_rates((Q(0),Q(0),Q(5)))
    # Full-source rate theorem quoted from YM52; these are its finite witnesses.
    return checked("YM52",selected+rank_one,(Q(5,4),2,Q(5,4),0,0,Q(5,4)),
                   (Q(5,4),2,Q(5,4),Q(5,4),0,Q(5,4)),
                   {"rank_two":selected,"rank_one":rank_one})


def solve(a,b):
    """Independent rational Gaussian elimination for finite circuit node equations."""
    matrix=[list(map(Q,row))+[Q(v)] for row,v in zip(a,b)]
    n=len(matrix)
    for i in range(n):
        p=next((j for j in range(i,n) if matrix[j][i]),None)
        if p is None:raise ValueError("singular circuit")
        matrix[i],matrix[p]=matrix[p],matrix[i]
        d=matrix[i][i]; matrix[i]=[v/d for v in matrix[i]]
        for j in range(n):
            if j!=i:
                d=matrix[j][i]; matrix[j]=[x-d*y for x,y in zip(matrix[j],matrix[i])]
    return tuple(row[-1] for row in matrix)


def resistor_ladder():
    """R46: independent KCL node solve vs native paired return and power balance."""
    s=(Q(1),Q(2),Q(1)); g=(Q(1,2),Q(1),Q(2)); ell=Q(1,3); v0=Q(2)
    n=len(s); a=[[Q(0)]*n for _ in range(n)]; b=[Q(0)]*n
    for i in range(n):
        a[i][i]=1/s[i]+g[i]+(1/s[i+1] if i<n-1 else ell)
        if i:a[i][i-1]=-1/s[i]
        else:b[i]=v0/s[i]
        if i<n-1:a[i][i+1]=-1/s[i+1]
    voltage=(v0,*solve(a,b))
    flow=tuple((voltage[i]-voltage[i+1])/s[i] for i in range(n))
    y=ell
    for sj,gj in reversed(tuple(zip(s,g))):
        y=(gj+y)/(1+sj*(gj+y))
    input_power=v0*flow[0]
    dissipated=sum(sj*fj**2 for sj,fj in zip(s,flow))+sum(gj*vj**2 for gj,vj in zip(g,voltage[1:]))+ell*voltage[-1]**2
    return checked("R46",(flow[0]/v0,input_power),(y,dissipated),(flow[0]/v0+1,input_power),
                   {"node_voltages":voltage,"normalized_admittance":y,"input_power":input_power})


EXAMPLES = {
    "special-relativity": sr_lorentz,
    "general-relativity": einstein_vacuum,
    "einstein-maxwell": einstein_maxwell,
    "observer-curvature": observer_curvature,
    "paired-field-dynamics": paired_fields,
    "causal-dispersion": causal_dispersion,
    "native-phase": native_phase,
    "wheeler-dewitt": wheeler_dewitt,
    "maxwell-wave": maxwell_wave,
    "thermodynamics": thermo_maxwell,
    "first-law": thermodynamic_first_law,
    "yang-mills-rates": yang_mills_rates,
    "resistor-ladder": resistor_ladder,
}


def run(names=None):
    baseline=verify_engine_sources()
    selected=tuple(EXAMPLES) if names is None else tuple(names)
    if not selected or len(set(selected))!=len(selected) or any(n not in EXAMPLES for n in selected):
        raise ValueError("select unique known examples")
    return {"engine_baseline":baseline,"scope":"exact synthetic/model examples; no empirical validation",
            "examples":{name:EXAMPLES[name]() for name in selected}}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--example",choices=tuple(EXAMPLES),action="append",help="repeat to select multiple examples")
    p.add_argument("--list",action="store_true")
    p.add_argument("--json",action="store_true")
    args=p.parse_args()
    if args.list:
        print("\n".join(EXAMPLES)); return
    result=run(args.example)
    if args.json:
        print(json.dumps(result,default=str,indent=2,sort_keys=True))
    else:
        print("Pinned SDK baseline:",result["engine_baseline"])
        for name,row in result["examples"].items():
            print(f"PASS {name}: {len(row['residual'])} exact residual(s); adverse control detected")
        print("Scope:",result["scope"])


if __name__=="__main__":
    main()
