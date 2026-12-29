# CH-1–4 — Exact calculus horizon without a primitive clock

29 December 2026 (IST). Exact written continuation of [RHT](../00-recognition-residue/REPRESENTATION_HORIZON.md), [T24](../../theorum/24_clock_free_recognition_seam_cut_calculus.md), [T48](../../theorum/48_emk_algebra_cut_graded_curvature_theorem.md), [T55](../../theorum/55_generalized_euler_emk_dock_theorem.md), [EMK-C1](https://github.com/Parveen117/Publications/blob/main/papers/emk-ugd-algebra/CONNECTION_CALCULUS.md), and [SC-03](../../theorum/singularity_calculus/03_distributional_seam_curvature.md). No new external time, positivity or convergence hypothesis is imposed. A conventional angle or smooth chart is used only where the inherited source admits such a representation.

## CH-1. Native finite differential and its exact ordered calculus

On T24's declared event arrows U_gamma:x→y with P_x,P_y cut projectors, set D_gamma=P_y U_gamma-U_gamma P_x. For composable delta:y→z, gamma:x→y, expand:

    D_(delta gamma)
      = P_z U_delta U_gamma - U_delta U_gamma P_x
      = D_delta U_gamma + U_delta D_gamma.

No inverse, metric, differentiability or commutation is required. Ordered associativity gives, for an actual composable path of n arrows,

    D_(n...1)=sum_{j=1}^n U_n...U_(j+1) D_j U_(j-1)...U_1,

where empty factors are identities. Proof by induction using the two-arrow law. This is the exact ordered Leibniz rule for the finite transition differential on a typed path. It is not division by a time step.

For an invertible admitted transport, compare cuts in the terminal carrier by right multiplication with U_gamma^(-1):

    D_gamma U_gamma^(-1)=P_y-U_gamma P_x U_gamma^(-1).

Thus the horizon to the conventional conjugation representation is an exact cut discrepancy, not a new derivative axiom. Under invertibility this discrepancy vanishes iff native cut compatibility holds. In any given faithful linear coordinate bridge preserving the cut and each arrow, the displayed finite laws are transported identically. T24's four-corner compression correction is essential if only a non-faithful recognized block is kept.

## CH-2. Actual EMK circle chart — classical derivative is a representation

Use the inherited EMK block R²=-I, K²=I, KR=-RK; P=(I+K)/2. The native circular state U(c,s)=c I+s R has inverse c I-s R whenever c²+s²=1. Multiplication directly gives

    U(c,s)U(c',s')=U(cc'-ss', cs'+sc').

This is exactly the conventional unit-circle group law in the already proved RHT-4 matrix representation. Fixed cut differential is

    D=P U-U P=s[P,R]=-s RK.

Proof: [P,R]=(KR-RK)/2=-RK. Thus the entire native transition differential is an explicit algebraic expression, with no small increment approximation. In the standard conventional circle chart (c,s)=(cos theta,sin theta), already represented by the same quarter-turn generator T55, the classical chart derivative exists and has

    dU/dtheta=R U,  dD/dtheta=-cos(theta) RK,
    dD/dtheta at 0 = -RK.

This is a recovered conventional derivative in the supplied angular chart. Theta is not asserted to be physical time or a primitive native coordinate. The native finite law exists even before choosing that chart. For the alternative transported cut P_theta=U P U^(-1), one instead has P_theta U-U P=0 identically. The same native rotation can be cut-compatible for a moving cut and cut-incompatible for a held reference. Thus derivative and cut comparison require the declared reference.

## CH-3. Exact conventional matrix connection, derivation and curvature

Use B from RHT-4, the bijective native EMK block-to-M_2 algebra representation on its compared scalar carrier. EMK-C1 has actual inner direction operators delta_i x=[G_i,x] with G=(R,K,RK) and exactly derived frame constants c_ij^k, regular-module connection nabla_i x=delta_i x+A_i x with supplied A_i. Apply B to each term:

    B(delta_i x)=[B(G_i),B(x)],
    B(nabla_i x)=[B(G_i),B(x)]+B(A_i)B(x).

This is the conventional inner matrix derivation and module connection on the full matrix algebra, not a similarity of expressions. In particular B commutes with the derivation, preserves the right-module Leibniz identity and intertwines the corrected noncommuting-frame curvature

    B(F_ij)=[B(G_i),B(A_j)]-[B(G_j),B(A_i)]
            +[B(A_i),B(A_j)]-sum_l c_ij^l B(A_l).

Because B is injective, F_ij=0 iff the corresponding conventional matrix curvature vanishes. B also intertwines gauge transformation where the already admitted gauge element is invertible, since products and inverses are preserved, and hence preserves the existing Bianchi identity by algebraic substitution. This is a full faithful calculus bridge for the actual inner EMK frame. It does not identify its noncommuting directions with arbitrary commuting spatial derivatives or pick a physical connection. An observer compression needs EMK-C1 C6's independent descent and target-faithfulness test; without it observed flatness is not native flatness.

## CH-4. Singular calculus horizon is invariant under seam-coordinate changes

In the actual SC-03 regular cooriented seam chart, let rho=0 define the seam, and let alpha_minus,alpha_plus be the admitted one-sided C¹ process forms. The native seam-supported contribution to the ordinary distributional exterior derivative is

    Omega_seam = dH(rho) wedge (alpha_plus-alpha_minus).

Here dH(rho)=delta(rho) d rho in the distributional sense, not a pointwise scalar or a finite boundary width. If the same cooriented seam is described by a second regular defining function rho_tilde with the same positive and negative cells (for example rho_tilde=a rho with smooth a>0), H(rho_tilde)=H(rho) as locally integrable functions up to the null seam, so their distributional derivatives are equal. Consequently Omega_seam is unchanged. This is an exact coordinate-invariance proof by equality of distributions, rather than a formal product or division of delta functions.

If coorientation is reversed, H(rho_tilde)=1-H(rho) almost everywhere, hence dH changes sign. The two traces must also exchange; their jump changes sign, making the seam current unchanged. The bulk and the seam parts together are the distributional d alpha of the same piecewise process form. Thus the conventional current is an exact representation of the declared native jump, independent of arbitrary seam defining coordinates. A common nonzero trace does not create a delta source. At two transverse seams the existing SC-12 mixed-jump law still controls branch labels; CH-4 does not create a double-delta term or address arbitrary nonregular/accumulating seams.

CH-1–4 give exact finite-to-coordinate differential, faithful finite matrix connection, and distributional seam correspondence on the existing admitted domains. These are written proofs, not new certificates; no global classical calculus identification beyond these sectors is claimed.
