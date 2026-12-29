# MCC-1–5 — Multi-cut composition, recognition loss and compulsory memory

29 December 2026 (IST). Exact written development of the [two-sided change theorem](../../theorum/TWO_SIDED_CHANGE_MEMORY.md), [T24](../../theorum/24_clock_free_recognition_seam_cut_calculus.md), [MR-02](../../theorum/morphic_recognition/02_path_blindness_minimal_memory_repair.md) and [SC-12](../../theorum/singularity_calculus/12_normal_crossing_no_spurious_double_delta.md). This is the common algebraic stage for the calculus collection; it is not a new primitive metric, clock, source distribution or general proof system.

## MCC-1 — Compositional multi-cut coordinates

Let P be a finite set of admitted cuts. For every sign label s in {-1,+1}^P, let A(s):V_x→V_y and B(s):V_y→V_z be linear arrows on the same identified source and target carriers on each side. Use any real or complex vector spaces; no norm, commutation, invertibility or positivity is needed. Actual applications must justify a genuine full sector carrier or use the finite-fibre version below. Define chi_T(s)=prod_{i in T}s_i and A_T=2^(-|P|) sum_s chi_T(s) A(s), likewise B_T. The sign-character identity sum_T chi_T(s)chi_T(t)=prod_i(1+s_it_i) proves A(s)=sum_T chi_T(s) A_T.

Composition is pointwise in the actual sector, in its declared order. Since chi_U chi_V=chi_(U symmetric-difference V),

    (BA)_T = sum_{U⊆P} B_(T symmetric-difference U) A_U.

Proof: expand B(s)A(s) using the two inverses and use sign orthogonality. Matrix order is never exchanged. Associativity follows from pointwise association; the identity is I in the empty coefficient and zero in the others. For a single cut this is exactly the paired M,D law. A side reversal multiplies every coefficient containing that side by -1 and is an algebra automorphism. The factors 2^(-|P|) are a lossless coordinate convention, not imposed probabilities or a normalization of the arithmetic source.

## MCC-2 — Refine then compose versus compose after recognition

Write P=K disjoint-union Q, with K retained cuts and Q newly forgotten cuts. For any arrow A(k,q) let E_Q A(k)=2^(-|Q|)sum_q A(k,q), and use Q-coefficients A_U(k). This is a specified linear observation, not a physical statistical assumption. Then

    E_Q(BA) = (E_Q B)(E_Q A) + Delta_Q(B,A),
    Delta_Q(B,A) = sum_{nonempty U⊆Q} B_U A_U.

Proof: MCC-1 on the Q cube, empty coefficient. If K labels are themselves expanded, the coefficient of a retained subset T in Delta is sum_{V⊆K, nonempty U⊆Q} B_(T symmetric-difference V,U) A_(V,U). This is the exact cross-depth interaction, not a commutative approximation. It is the necessary correction to the coarse multiplication, possibly zero by signed cancellation for a particular B,A. It cannot generally be discarded.

For compatible triple arrows C,B,A at the same recognition scale, abbreviate E=E_Q. Associativity of the full product gives the exact defect identity

    Delta(C,BA)+(EC)Delta(B,A)
      =Delta(CB,A)+Delta(C,B)(EA).

Both sides expand to E(CBA)-(EC)(EB)(EA). Thus a consistent memory ledger can retain the defect without choosing a parenthesization. This is an associative algebra consequence, not an identification of Delta with T24's distinct projector differential.

For arbitrary finite actual fibres (including incomplete sign cubes), one may use E f=sum_s w_s f(s) for a declared positive counting/comparison rule with sum w_s=1; no new sign sectors are invented. Expand A=EA+(A-EA) and B similarly. The general identity is Delta(B,A)=E[(B-EB)(A-EA)]. It holds without a metric. In the arithmetic application use its own unnormalized sector sums; the averaging operator is only a coordinate readout, not a distribution on primes.

## MCC-3 — Minimum memory to recover full sector arrows

Let the vector of Q-sector arrows belong to Hom(V_x,V_y)^(2^|Q|) with finite-dimensional V_x,V_y, both nonzero. E_Q is surjective onto Hom(V_x,V_y), and all nonempty coefficients parametrize its kernel by MCC-1. Hence any linear supplement that recovers the full vector must have rank at least (2^|Q|-1) dim(V_x) dim(V_y) on the kernel. Recording those coefficients attains the bound. For a declared linear target L rather than complete recovery, MR-02 gives the exact smaller minimum rank(L restricted to ker E_Q): the lower bound is forced on the kernel; select coordinates of L on its kernel image and extend linearly to attain it. This does not claim minimal memory for nonlinear or path-sensitive targets.

Even if all observed coarse arrows agree, products can distinguish their hidden modes: for one cut, A(s)=s, B(s)=s, E A=E B=0, E BA=1. Thus coarse recognition is not a category of arbitrary sector arrows with naive mean composition; a faithful target either retains sufficient memory or proves the specific defect invisible.

## MCC-4 — Positive comparison diagnostic, when separately admitted

Now, and only here, let the identified carriers be finite-dimensional inner-product spaces (or Hilbert spaces with bounded arrows). Set B=A† with same sector adjoint. Then

    E(A†A)-(EA)†(EA) = sum_{nonempty U} A_U† A_U,
    <x, [E(A†A)-(EA)†(EA)] x> = sum_{nonempty U} ||A_U x||².

Adjoint commutes with real sign sums. The last equality proves positivity rather than assuming signed-sector positivity. It vanishes on x iff every nonempty A_U x=0, equivalently all A(s)x are the same. If each sector is isometric, E(A†A)=I; therefore I-(EA)†(EA) is exactly the hidden-sector Gram defect. A returned/isometric coarse map on a seed now has a precise condition, but without a positive comparison or sector isometry this implication is unavailable. No claim that actual Möbius sectors are isometries, or that this Gram operator is the RPT radial defect, is made.

For compatible bounded arrows, regardless of adjoint, the triangle and scalar Cauchy–Schwarz inequalities give ||Delta||≤sum_U ||B_U||||A_U||≤(sum_U||B_U||²)^(1/2)(sum_U||A_U||²)^(1/2), over nonempty U. This is a conditional norm estimate, not an arithmetic decay theorem.

## MCC-5 — Exact finite controls and transfer boundary

(1) Two cut scalar control: A(s,t)=st, B(s,t)=st; only the mixed mode is nonzero. Forget t: E_t A=E_t B=0, E_t BA=1. Pairwise coarse means miss the entire interaction. (2) Noncommuting matrix control: take A_1=[[0,1],[0,0]], B_1=[[0,0],[1,0]] and both means zero. Delta(B,A)=diag(0,1), whereas Delta(A,B)=diag(1,0). Reversing operator order changes the defect. (3) Two isometric scalar maps +1,-1 have mean zero and hidden Gram defect 1. This is loss of a recognized mean despite perfect per-sector isometry, not a physical dissipation claim.

These proofs specialize the established paired calculus to full admitted cut cubes and explicitly typed finite fibres. The companion developments derive connection, tensor, jet, tail, evidence, response and actual prime-source consequences. They are separate typed adapters, not a theorem that all their primitives coincide. Existing certificates are unchanged; the new statements are exact written proofs with symbolic controls only.

