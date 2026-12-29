# RHA-1–4 — Applied representation horizon: future recognition, return memory and spectral transfer

29 December 2026 (IST). Written application milestone, not a new foundational axiom. The exact derivations apply the 29 December horizon to inherited, explicitly specified sources. The channels below are not asserted to be one universal physical carrier. No new numerical replay, CI claim, RH claim, or empirical advantage is made.

## Source pins

- Recognition-Kernel-Framework PR #11, head 4f9d7d3d9dc1f808605310bd4492993035524391: [URRC](../00-recognition-residue/UNIVERSAL_REPRESENTATION_CLOSURE.md), [RHT](../00-recognition-residue/REPRESENTATION_HORIZON.md), [TH](TOPOLOGY_HORIZON.md), [GH](GEOMETRY_HORIZON.md), [HH](HOLONOMY_HORIZON.md), [CH](../01-recognition-seam/CALCULUS_HORIZON.md), [MH](../00-recognition-residue/MASS_TO_HILBERT_HORIZON.md). These are a draft dependency, not assumed merged.
- Publications main at 7761e93a2a2ba2e588d2a4438a1de3b2963ee294: [RST-1 exact source](https://github.com/Parveen117/Publications/blob/7761e93a2a2ba2e588d2a4438a1de3b2963ee294/papers/recognition-seam-topology/certificates/rst1_recognition_seam_topology.py), [G2 exact source](https://github.com/Parveen117/Publications/blob/7761e93a2a2ba2e588d2a4438a1de3b2963ee294/papers/emk-recognition-geometry/certificates/emkg2_global_quotient_holonomy.py), [G3 exact source](https://github.com/Parveen117/Publications/blob/7761e93a2a2ba2e588d2a4438a1de3b2963ee294/papers/emk-recognition-geometry/certificates/emkg3_helical_sheet_memory.py). Sources read, not rerun.

## RHA-1. Future-complete topology on actual RST-1, with exact memory lower bound

The inherited six states are 0,...,5. The target is precisely the RST-1 recognition chi(x)=x-(x mod 2), not every possible native observable. The declared total cut monoid is {Id,kappa,c,kappa_c}, where c takes 0 to 2 and fixes all others, kappa swaps 4 and 5 and fixes all others; kappa_c=kappa∘c. The source verifies monoid closure. URRC future recognition identifies x,y iff chi(f(x))=chi(f(y)) for every declared composite f, including Id.

The complete signatures in this cut order are obtained by substitution:

| x | Id | kappa | c | kappa_c |
|---|---:|---:|---:|---:|
| 0 | 0 | 0 | 2 | 2 |
| 1 | 0 | 0 | 0 | 0 |
| 2,3 | 2 | 2 | 2 | 2 |
| 4,5 | 4 | 4 | 4 | 4 |

There are exactly four future classes F0={0}, F1={1}, F2={2,3}, F3={4,5}. Longer words cannot distinguish further because every word is a monoid element. The quotient is deterministic: c sends F0 to F2 and fixes F1,F2,F3; kappa acts as identity. Its readout is (0,0,2,4). TH-2's topological quotient has two classes {0,1,2,3} and {4,5}; the instantaneous Eye has three. Thus the actual hierarchy, from appearance through the three targets, has cardinalities 6→4→3→2. These are quotient maps; the latter two alone are not claimed to be dynamic representations of the original cuts.

For exact future readout from a topological class and an auxiliary label, the first topological fibre contains three distinct future classes. Hence at least three auxiliary labels are necessary (pigeonhole). Label F0,F1,F2 by 0,1,2 there and F3 by 0 on the second fibre, and decode uniquely. This attains the bound. Two labels suffice given the Eye, distinguishing F0,F1; one label does not. Full raw-state reconstruction is a different target and requires four labels over the first topological fibre.

Concrete application: use the four-state quotient as the minimum deterministic recognition controller for this source. If a controller declares "c preserves recognition" from identity of topological classes alone, it admits the false case x=0, since chi(c(0))=2≠0. The future controller preserves the distinction and rejects exactly this case. It also preserves the source's lawful/unlawful composite recognition defect for the declared comparison Id versus kappa∘c. No full-state, action-side-effect, or arbitrary-guard sufficiency is inferred. This is an application of URRC on the inherited model, not a claim of new automata-minimization mathematics.

## RHA-2. Topology, geometry, calculus and holonomy applied to G2/G3

In the actual G2 positive symmetric metric double the quotient r(u,v)=(u,|v|) preserves the invariant metric on the half and the curvature K(v)=-kappa/(1+kappa v²)² of the quadratic warp. It does not preserve signed side. With A=sqrt(W), the connection on this chart is omega=A'(v)du. Reflection sends A' to -A'; a circle at fixed v has oriented integral L A'(v), and its reflected circle has the opposite integral. Their folded path and scalar K agree; oriented lifted connection integrals can disagree. This is an exact sign distinction independently of whether a particular phase is equal modulo 2pi. At the actual seam v=0, A'(0)=0, hence its Levi-Civita loop integral vanishes exactly. The G3 flat lifted connection is separate and need not share that holonomy.

On the inherited G3 mapping-torus fibre the displacement after n∈Z positive or negative oriented circuits, relative to a specified initial fibre f, is

    d(n)=(3n mod 6, 2n/5, 2n),

where L=5, Kmod=6, alpha=3, beta=2/5, q=2 are source constants. Local flatness and the zero seam metric holonomy do not imply d(n)=0. Visible phase return occurs iff n is even; full return iff n=0. In particular n=2 gives (0,4/5,4), an explicit false closure for a phase-only return decision.

For exact branch-memory transport on the entire generated orbit, write the unique Euclidean decomposition n=2m+r, r∈{0,1}, m∈Z. Then

    d(n)=(3r, (4m+2r)/5, 4m+2r).

Store the visible phase bit r and one signed memory coordinate m; no second independent memory register is needed on this orbit. Decode n=2m+r, then d(n) exactly. Composition is

    r'=(r1+r2) mod 2,
    m'=m1+m2+floor((r1+r2)/2).

This is HH's branch-cocycle applied to the exact G3 return subgroup; associativity follows by bijection with integer addition. The carry is compulsory: composing n=1 twice produces r'=0,m'=1, not the origin. Full-return admission must test both r=0 and m=0; the exact controller distinguishes every nonzero even return. Every visible fibre is countably infinite, so no finite auxiliary alphabet can recover every circuit count even when phase is retained. One signed integer suffices. This is a minimum of one unbounded register in this representation, not an information-compression ratio in bits or a physical storage claim.

Exact source consistency repair (HH-4 application): the actual G3 deck is D_n(u,v,f)=(u+nL,v,rho^(-n)f). The deck-invariant readings are phi+(3/5)u modulo 6, sigma+(2/25)u, k+(2/5)u (the last need not remain integer); substitution cancels each deck shift. In particular the previously documented minus-pitch scale reading changes by -4n/5 under this deck. Its positive-simultaneous-shift check is not a check of the actual inverse-fibre deck. The existing archived source/certificate is not edited; a repair of the corresponding prose and check requires its own targeted review. The exact result uses the existing deck sign, not a new pitch assumption.

## RHA-3. Transfer of the EMK circle calculus into the actual N07 operator algebra

The CH-2 circle rotation is U=c I_2+s R, R=[[0,-1],[1,0]], c²+s²=1. Choose two of N07's existing countably infinite face coordinates and let E:C²→ell² be their isometric inclusion in the MH conventional representation. Construct the native element x=(1,k) where k has support only on those two coordinates and equals U-I_2 there. This is an explicit finite-support construction in the existing native mass carrier, not an identification of all EMK physical carriers with N07.

Under MH, B(x)=I+E(U-I_2)E*, i.e. U on the two-coordinate subspace and identity on its orthogonal complement. Consequently the assignment of circular states to these units preserves the circle group law and inverses: multiply block diagonals, use CH-2's group law and U^-1=c I_2-sR. The construction is faithful (compression recovers U), and unitary in the ordinary adjoint. The exact spectrum is

    sigma_AΣ(x) = {1,c+i s,c-i s}.

Indeed B(x)-zI is block diagonal; if z is none of the three numbers, inverse blocks are (U-zI_2)^-1 and (1-z)^-1 I and their difference from scalar identity has finite support. If z is one of them it fails invertibility on the corresponding subspace. MH-6 transfers that spectrum to the native algebra, including coincident eigenvalues. No convergence or Hilbert-space axiom is added to the native carrier. This applies functional analysis to the actual circle calculus by explicit construction, not by analogy. It does not assert that this group map is a linear unital algebra embedding of M_2.

Control against erasing seam orientation: hold P=(I_2+diag(1,-1))/2. The compression of R is zero but P R*R P=P, so the exact positive multiplication defect is the identity on the retained one-dimensional subspace. The full bridge does not erase it. This is the inherited EMK compression obstruction in operational form.

## RHA-4. Milestone acceptance and limits

The following are closed by written proofs on their indicated carriers:
- exact future-state minimization and minimum auxiliary labels for actual RST-1 recognition;
- exact lossless signed branch-memory return controller for actual G3 generated history and deck-convention audit;
- explicit transfer of the CH circle group into the N07 algebra with its native spectrum, and a projection negative control.

The individual bridges retain their declared scope. Geometry alone does not decide full holonomy. The finite controller is not automatically valid on every topology; the orbit controller does not minimize arbitrary fibre-state memory; the spectral case is a constructed finite-support subfamily of the infinite native algebra, not a new infinite-dimensional spectral theorem. The general universal joint reconstruction of unrelated source carriers and empirical comparisons remain open. No assumptions about RH, a universal generator, physical time, or dynamics beyond the cited source are introduced. No new certificate, test execution, CI result or merge is asserted.

Next research step, after reviewing this application milestone: exact compatibility of multiple typed representations on a genuinely common source, with joint-realization obstruction and an all-depth scope audit. Do not infer that compatibility merely from individual faithful bridges.
