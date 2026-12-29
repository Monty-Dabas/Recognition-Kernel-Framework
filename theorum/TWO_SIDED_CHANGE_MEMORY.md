# Two-sided change extension of Recognition Residue Calculus

29 December 2026 (IST). Written development, not a new executable certificate. A transfer from the [TCM arithmetic and EMK transport derivation](https://github.com/Parveen117/Publications/blob/b55bc41ca4b344ae1bf632d48a950600d627b16c/papers/layered-shunya/prime-gamma-flux/TWO_SIDED_CHANGE_AND_PRIME_MEMORY.md) ([review PR #400](https://github.com/Parveen117/Publications/pull/400)). Use the native cut, observer, residue and memory types of [T24](24_clock_free_recognition_seam_cut_calculus.md), [MR-02](morphic_recognition/02_path_blindness_minimal_memory_repair.md), [SC-12](singularity_calculus/12_normal_crossing_no_spurious_double_delta.md) and [RT-01](recognition_topology/01_winding_sector_stability_and_seam_event.md). The symbols 0^+ and 0^- denote the two ordered sides relative to an admitted cut; they are not new scalar constants.

## 1. Recognition and morphic calculus: paired transport is compositional

For each object x let V_x be a declared real or complex carrier after identifying the two side types. A two-sided arrow x→y is an ordered pair of linear maps (U_+,U_-) from V_x to V_y. This is a specialization of the arrow system, not an assertion that every recognition object admits two same-typed traces. Set M=(U_++U_-)/2 and D=(U_+-U_-)/2. Then U_±=M±D. For composable arrows a:x→y and b:y→z, compose on each side, in declared order. Expansion gives

    M_ba = M_b M_a + D_b D_a,
    D_ba = M_b D_a + D_b M_a.

No commutation, time, metric, positivity or limit is needed. Associativity and the identity (I,0) follow by the inverse reconstruction to the componentwise composition. Under compatible changes of carrier T_x and T_y both coordinates transform as T_y (.) T_x^{-1}. Swapping sides sends D to -D, fixes M and preserves composition. None of these statements identifies D with T24's projector transition differential P_y U-U P_x; that is a separate typed operator.

Consequences: retaining only M loses the D_b D_a contribution to a later common reading. Retaining only D loses the mixed terms. Even if D_ba=0, its two constituent defects need not be zero: take a=(2,1/2), b=(1/2,2), on R. The composed pair is (1,1) while D_a=3/4, D_b=-3/4. This is exact visible return, not a proof of path erasure. The ordered composition record must be preserved for path-sensitive targets.

For a pair of observations on a finite-dimensional V, the linear target T:V⊕V→W can be recovered from D alone iff T(v,v)=0 for every v. By MR-02 applied to E=D, the exact minimum number of extra scalar channels is rank(T restricted to the diagonal). Indeed the restriction of any sufficient supplement to ker D must have rank at least this rank. Conversely select a basis of the image of T on the diagonal and record the corresponding coordinates of T(M,M); the remainder T(D,-D) is known from D. This proves achievability without imposing faithfulness to any target beyond T. Complete pair recovery requires dim V channels, supplied by M. Nonlinear targets and full ordered paths require their respective recognition tests, not this rank formula.

## 2. Singularity calculus: four sectors as a lossless cut cube

Take exactly the SC-12 four-sector arrangement with compatible one-sided traces alpha_00, alpha_10, alpha_01, alpha_11 at the junction (or smooth extensions in a shared chart as in that theorem). Denote side signs s_i in {-1,+1}, with 0 represented by -1 and 1 by +1. Define

    M   = (alpha_00+alpha_10+alpha_01+alpha_11)/4,
    D_1 = (-alpha_00+alpha_10-alpha_01+alpha_11)/4,
    D_2 = (-alpha_00-alpha_10+alpha_01+alpha_11)/4,
    D_12= (alpha_00-alpha_10-alpha_01+alpha_11)/4.

The inverse on each sector is alpha(s_1,s_2)=M+s_1 D_1+s_2 D_2+s_1 s_2 D_12, by substitution. The SC-12 mixed jump is exactly 4D_12. Individual seam jumps are 2(D_1+s_2 D_12), 2(D_2+s_1 D_12). Hence all sector jumps vanish iff D_1=D_2=D_12=0. The common trace M is not forced to vanish. If only the sum of the two face jumps is read, D_12 is lost, even though the individual jumps can be large. In a positive inner-product carrier orthogonality of the four sign functions gives sum ||alpha||²=4(||M||²+||D_1||²+||D_2||²+||D_12||²); this identity is optional and not part of the distributional construction.

The mechanism generalizes on a finite admitted normal-crossing cut cube: for signs s in {-1,+1}^k set D_S=2^{-k}sum_s prod_{i in S} s_i alpha_s. Inversion follows because sum_S prod_{i in S} s_i t_i=prod_i(1+s_it_i), equal to 2^k if s=t and zero otherwise. Thus the complete 2^k sector records and their typed signed coefficients are equivalent; a scalar balance is not. The jump across cut i is 2 sum_{S containing i} prod_{j in S minus {i}}s_j D_S. This is a finite algebraic coordinate change in the existing admissible sector traces; it neither changes SC-12's distributional differential nor introduces a product of delta distributions. Its signed interaction coefficients describe genuine sector mixing, not independently postulated seam sources.

## 3. Recognition topology: differential blindness to branch and radius

In RT-01's continuous nonvanishing closed scalar phase carrier, a positive continuous multiplier r does not change degree, since z and rz are homotopic via ((1-s)+sr)z, never zero. For z_k(theta)=exp(ik theta), integer k, every endpoint equals 1 but degree is k. Thus the common returned trace fixes neither lifted phase memory nor radial magnitude. A recognition representation combining the returned trace with a valid lifted winding record distinguishes k; extra path memory may still be needed as in MR-02/MR-04. A phase state that reaches zero has no winding under this carrier definition; a replacement carrier and loop must first be justified. No claim is made that arbitrary prime-sector innovations admit such a homotopy.

## 4. EMK geometry and actual prime adapter

The TCM proof on the actual RPT comparison carrier gives C(t)=J(t)exp(-tH/2), where H=K+K† and J(t)=exp(tA)Z is selfadjoint involutive. There is no physical time in t: it is the inherited arithmetic log-scale chart. In this chart the two orientation-aligned sides are exp(±tH/2)x; M=cosh(tH/2)x, D=sinh(tH/2)x, and ||M||²-||D||²=||x||². This is a scoped metric comparison after a positive carrier is established, not a primitive Hilbert-space assumption of RRC. RPT normality and parity are needed; one cannot extend this polar law to arbitrary nonnormal transports by analogy.

TCM also uses every actual von Mangoldt prime-power mass in a consecutive-prime interval to show that the corresponding positive radial half-difference has kernel exactly ker H. Its separate unnormalized arithmetic calculation pairs the two Möbius contributions for prime-power exponent ≥2 and identifies the unpaired source terms at a truncation boundary. Both statements are exact; no arithmetic-to-radial intertwiner has been proved. The [exact actual divisibility cut cube, TCM-6](https://github.com/Parveen117/Publications/blob/54393ba33e8de6af08a0e32e189bfd9971c39961/papers/layered-shunya/prime-gamma-flux/TWO_SIDED_CHANGE_AND_PRIME_MEMORY.md#tcm-6--actual-divisibility-cut-cube-and-unnormalized-signed-refinement) now constructs that finite source map on the Möbius arithmetic: each sector is an actual membership pattern under a finite set of primes. For C_T the unnormalized signed cut-cube reading, adding the next actual q retains C_T exactly and introduces C_(T union q)=-(Iop+A_q)(Iop-A_q)^(-1) C_T, with A_q f(t)=f(t-log q)/q and the causal inverse a finite sum at each t. This proves a genuine arithmetic refinement, not an artificial phase symmetry. What is still unproved is the compatibility of these signed channels with the adverse RPT radial readout at all depths; this is a precise next target, not RH closure.

## Evidence boundary

Exact written algebra, functional-calculus identity via the pinned TCM note, and symbolic controls. Established MR, T24, SC and RT certificates and source pins are unchanged. No new replay, numerical verification, physics law, or RH result is claimed. The general ordered side model requires an admitted common-carrier identification, and every actual-source adapter must prove that identification independently.
