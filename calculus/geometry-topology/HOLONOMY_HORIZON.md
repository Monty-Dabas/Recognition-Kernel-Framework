# HH-1–5 — Holonomy horizon, exact branch cocycle and deck-memory audit

29 December 2026 (IST). Exact written development from [RHT](../00-recognition-residue/REPRESENTATION_HORIZON.md), [RT-02](../../theorum/recognition_topology/02_abelian_holonomy_variation_transgression.md), [RT-03](../../theorum/recognition_topology/03_principal_holonomy_blindness_and_lifted_memory.md), [MR-03](../../theorum/morphic_recognition/03_cocycle_lifted_path_recognition.md), and the actual [EMK-G2/G3 global geometry/archive](https://github.com/Parveen117/Publications/tree/main/papers/emk-recognition-geometry). The source audit in HH-4 records a sign-convention mismatch in the existing G3 T2 prose/check, with an explicit correction relative to the actual deck map. No historical evidence or certificate is overwritten.

## HH-1. The scalar holonomy horizon is a nontrivial extension

RT-03 gives q:R→U(1), q(Phi)=exp(-i Phi), with kernel 2pi Z. Thus 0→2pi Z→R --q--> U(1)→1 is an exact group sequence (addition on R, multiplication on U(1)). Surjectivity follows from the ordinary circle parameterization and exact kernel from RT-03. Choose the principal representative theta in (-pi,pi] of the *lift*, meaning q(theta)=q(Phi); equivalently theta is the representative of -Arg(q(Phi)) with the designated endpoint convention. Write Phi=theta+2pi k with k integral.

This principal representative is a set-theoretic section, not a continuous global section. Proof: if s:U(1)→R were a continuous right inverse, then s(e^(-it))-t would be a continuous function on [0,2pi] with values in 2pi Z, hence constant. Its values force s(e^(-2pi i))=s(1)+2pi, in contradiction with e^(-2pi i)=1. It is also impossible to split by a group homomorphism: the circle element -1 has order two, but R under addition is torsion-free. A group section would have to map -1 to 0, contradicting q(0)=1. Thus the branch repair cannot simultaneously be a global continuous choice of lift or a split group product with naive composition. This is a stronger precise horizon obstruction than mere non-injectivity of the principal phase. The integer is sufficient for exact reconstruction; each principal phase has countably infinitely many distinct lifts, so no finite alphabet repairs all of them.

## HH-2. The necessary branch-memory composition cocycle

Let pr(t) be the unique representative of t modulo 2pi in (-pi,pi]. For theta,eta in that interval define

    c(theta,eta)=(theta+eta-pr(theta+eta))/(2pi) ∈ Z.

Transport addition of real lifts into the exact pair coordinates:

    (theta,k)⋆(eta,l)
       = (pr(theta+eta), k+l+c(theta,eta)).

Proof: expand (theta+2pi k)+(eta+2pi l) and use the defining equation. Associativity follows from ordinary addition by the bijective coordinate reconstruction, and the explicit MR-03 cocycle identity is

    c(theta,eta) + c(pr(theta+eta),xi)
     = c(eta,xi) + c(theta,pr(eta+xi)).

Both sides are (theta+eta+xi-pr(theta+eta+xi))/(2pi); reduction modulo 2pi is compatible with repeated reduction. c(theta,0)=c(0,theta)=0. Thus the principal phase product alone omits a necessary, exactly generated integer Smriti. Example theta=eta=3pi/4: pr(sum)=-pi/2 and c=1, rather than zero. This is the exact abelian MR-03 cocycle in the actual RT-03 scalar carrier, not a claim that one integer suffices for nonabelian holonomy.

## HH-3. Actual EMK-G3 holonomy: visible winding kernel vs full memory kernel

Read the actual public [G3 source](https://github.com/Parveen117/Publications/blob/main/papers/emk-recognition-geometry/certificates/emkg3_helical_sheet_memory.py). Its algebraic fibre translation is

    rho(phi,sigma,k)=(phi+alpha mod Kmod, sigma+beta,k+q),
    D_n(u,v,f)=(u+nL,v,rho^(-n) f).

Here phase is an exponent mod positive integer Kmod; sigma is additive (rational source sector), k integral, alpha and q integral; actual L=5, Kmod=6, alpha=3, beta=2/5, q=2. Deck action is free since nonzero n changes u; the source declares the mapping torus. One positively oriented base circuit at fixed lifted f reaches (u+L,v,f), which is equivalent to (u,v,rho f) by applying D_(-1). Hence actual positive monodromy is rho, and after n circuits it is rho^n. This explains why the deck map uses the inverse of the positive holonomy translation.

The map of circuit counts to visible phase is n↦n alpha mod Kmod, so its kernel is m Z, m=Kmod/gcd(Kmod,alpha). Proof: divide both congruence integers by their gcd, leaving coprime factors. Full return additionally requires n beta=0 and n q=0. Since these additive coordinates are torsion-free, if either beta or q is nonzero the full kernel is {0}; otherwise it is m Z. With the actual source constants, visible return kernel is 2 Z, but full kernel is {0}. After two circuits the visible phase closes while scale/branch increments are 4/5 and 4. This is a precise horizon of global monodromy, not a model of numerical tolerance. The visible quotient is a cyclic group of two circuit classes while the full generated history is isomorphic to Z in this example.

## HH-4. Source sign-convention audit — actual deck and compensated variables

The archived G3 T1 source implements deck(pt,n)=(u+nL,v,rho_power(f,-n)) as above. Its separate T2 function compensated(u,phi,sigma) returns (phi-alpha*u/L, sigma-beta*u/L) and checks it under (u+L,phi+alpha,sigma+beta), a simultaneous *positive* fibre translation. That check is exact for the positive coordinate shift, but that shift is NOT the T1 deck map (which uses the inverse fibre translation). T2 prose calls it invariance under the deck. To make the combined source correspondence consistent, the two conventions must be distinguished. No archived test is rerun or changed by this audit.

For the actual T1 deck define the compensated coordinates

    theta_hat = [phi+(alpha/L)u] mod Kmod,
    sigma_hat = sigma+(beta/L)u,
    k_hat = k+(q/L)u.

All are invariant under D_n by substitution: the change -n times the fibre increments cancels the +nL pitch. The last coordinate is real/rational as a compensated coordinate, not a new integer sheet label. The phase coordinate is defined modulo Kmod; a real lifted version of the same formula is invariant for the lifted deck without the mod reduction. These are separate from the integer label k in a chosen fundamental domain. In particular the T2 minus-sign formula changes by -2n beta in its scale coordinate under the actual T1 deck; for n=1, beta=2/5, the mismatch is -4/5, nonzero. For lifted phase the analogous change is -2n alpha; in the particular phase modulus 6, -6 is invisible at n=1, so the scale coordinate is the decisive exact negative control.

The minus-pitch chart is lawful for the simultaneous positive shift (or for the separately chosen mapping-torus convention with positive fibre deck), but must not be described as invariant under the existing T1 inverse deck. The corrected plus-pitch invariants and HH-3 preserve the source's positive monodromy rho; the source's flat connection and visible/full return tests are not invalidated by this convention mismatch. This is a scoped correction to the stated comparison, not blanket disqualification of the G3 certificate.

## HH-5. Geometric curvature does not decide global recognition holonomy

GH-4 recovers the actual G2 metric connection and proves its conventional curvature flux formula; in particular the seam integral L A'(0)=0. G3's constant pitch connection A_mem=p du has dA_mem=0 identically, so any contractible rectangle has zero circulation, but a full circle has integral pL=alpha (or a corresponding declared lift increment). The noncontractible winding records a genuine period even in flat local geometry. HH-3 further distinguishes a visible phase period from full fibre return.

These are exact statements on the inherited cylinder and abelian translation data. They do not identify a scalar connection's circulation with a general nonabelian path memory or physical dissipation. The horizon packet must distinguish metric Levi-Civita holonomy, local curvature, principal phase, integer branch/circuit history and full recognition monodromy. Faithfulness is target-relative: dropping the additive sheet or scale coordinates can preserve conventional phase while erasing actual native memory.

HH-1–5 supply classical group extension, branch cocycle, actual mapping-torus holonomy classification and a source-grounded sign correction. Existing frozen source and certificates remain untouched. Written proofs only; no new executable replay or physical hypothesis.
