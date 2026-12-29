# JRSR-1–6 — Joint Recognition and Structural Reconstruction

29 December 2026 IST. Written theorem milestone extending URRC-4/5, RHT and the actual RHA applications. No new closure axiom, no new dynamics, no numerical replay, no physical identification or RH claim. "Joint" always means representations of an identified common carrier. These are scoped linear reconstruction and exact applications, not a claim of novelty over standard linear algebra or of universal recovery of unrelated mathematical structures.

## 0. Source contract

Pinned dependency: Recognition-Kernel-Framework draft PR #12 head d43015fb1453c971e403079a7e3115f55f9a8114, which includes draft #11. Consume [URRC](UNIVERSAL_REPRESENTATION_CLOSURE.md), [RHT](REPRESENTATION_HORIZON.md), [RHA](../geometry-topology/HORIZON_APPLICATION_MILESTONE.md), [MR-04](../../theorum/morphic_recognition/04_future_complete_linear_recognition.md), [MR-05](../../theorum/morphic_recognition/05_seam_memory_gluing.md), [T48](../../theorum/48_emk_algebra_cut_graded_curvature_theorem.md), [CH](../01-recognition-seam/CALCULUS_HORIZON.md), [MH](MASS_TO_HILBERT_HORIZON.md), [N07](../../operator_foundation/theory/02_COMPLETION_AND_MEMORY.md). RHA's G2/G3 source pins remain unchanged. Source text inspected, historical certificates not replayed. The cut probes below are explicitly constructed mathematical observations on the existing EMK matrix carrier, not assertions that all are independently measured physical channels.

## JRSR-1. Exact multi-representation gluing without an independence assumption

On an admitted MR-04/MR-05 linear carrier V over its field, let N_i be the invisible subspace of target i, taken as the full future kernel if future recognition is requested. The individual recognized linear spaces are Q_i=V/N_i, i=1,...,m. All use the same source and permitted operations. Define J:V→⊕Q_i by J(x)=(x+N_i)_i. Its kernel is N=∩N_i, and its image is the canonical joint recognized quotient V/N (URRC-4/5). Individual surjectivity onto Q_i does not entail joint surjectivity.

**Exact sequential gluing law.** Suppose a subfamily S has already been jointly realized by x. Set N_S=∩_(i in S) N_i. For a new target j with record y+N_j, the enlarged tuple is realizable iff

    x-y ∈ N_S+N_j.                                     (1)

Proof: the set of realizations of S is x+N_S. A joint realization z of the enlarged tuple satisfies z-x∈N_S and z-y∈N_j, hence (1). Conversely write x-y=n_S+n_j and take z=x-n_S=y+n_j. All enlarged realizations are z+(N_S∩N_j). Condition (1) is independent of either chosen representative, and repeating it yields precisely J(V), independent of order. At |S|=1 this is URRC-5. Crucially one must retain the intersection of already glued kernels, not separately test each marginal with the new target. If ∩N_i=0 then a realized joint record has exactly one source representative; otherwise its ambiguity is exactly one affine coset of N. No additional choice of complement is necessary to state reconstruction.

## JRSR-2. Exact hierarchy of joint-compatibility obstructions

For any nonempty subset S of targets, J_S is the restricted joint map. Let pi_S project the full record to S and put

    P_k = ∩_(1≤|S|≤k) pi_S^(-1)(im J_S),    1≤k≤m.

Thus P_1=⊕Q_i, P_m=im J, with P_(k+1)⊆P_k. Every P_k is a linear subspace. Define the obstruction vector space

    O_k = P_k/im J.

For a tuple already passing every test of size ≤k, its class in O_k vanishes iff there exists a single source realizing ALL its entries. No splitting or inner product is needed. In finite dimensions dim O_k = dim P_k - (dim V-dim N). In particular dim O_1=Σ codim N_i-codim(∩N_i).

For k=2, URRC-5 supplies an explicit difference map
    d((x_i+N_i)_i)=(x_i-x_j+(N_i+N_j))_(i<j)
to ⊕_(i<j) V/(N_i+N_j). It is well-defined because changing either representative changes the difference in the displayed sum. It is linear and ker d=P_2 by the two-target theorem. Also dJ=0. Consequently
    O_2=ker d/im J.
This is the precise residual obstruction after all pair checks. The construction is standard linear quotient mathematics; what matters here is its use on an actual native cut system.

Exact transport: for a typed arrow F:V→V' with F(N_i)⊆N'_i for every i, the induced map on records sends P_k into P'_k. Indeed each compatible restricted record is realized by some x_S and its image is realized by F(x_S); J(V) maps into J'(V'). Thus F induces O_k→O'_k independent of the representatives. The maps compose by the same rule. Under a source equivalence with both arrow directions satisfying the kernel contract these obstruction spaces correspond isomorphically. A noninvertible arrow may erase an obstruction. This uses MR-05's already declared kernel-preserving arrows, not a claim that every naked readout is future-invariant.

## JRSR-3. Actual EMK cut system: every three views agree, all four can fail

Use T48/RHT-4's real (or rational) primitive A=a I+b K+c R+d RK:
    B(A)=[[a-d,b-c],[b+c,a+d]],
where K swaps coordinates, R is the oriented quarter-turn, and RK=diag(-1,1). The inherited first-coordinate cut P and complement are P_1=diag(1,0), P_2=I-P_1. The EMK seam cuts are P_+=(I+K)/2 and P_-=(I-K)/2 (CH). These four rank-one projections are already available, not a new cut axiom.

Define a scalar observation q_i(A)=tr(P_i B(A) P_i). For real blocks these readouts are the quadratic values on their cut lines. Expanding the actual matrices yields

    u=q_1=a-d,       v=q_2=a+d,
    p=q_+=a+b,       m=q_-=a-b.

Thus exact joint realization by an EMK block requires and is equivalent to

    u+v=p+m.                                           (2)

Necessity follows from these formulas (both sides equal 2a). For sufficiency set a=(u+v)/2, d=(v-u)/2, b=(p-m)/2; any c is allowed. Then a±b=p,m by (2), and a±d=u,v. All realizations differ exactly by cR. Every choice of any three records is realizable: the remaining record is solved from (2). Therefore every pair and every triple compatibility check is vacuous for this particular family, yet full compatibility requires one exact equality. For example (u,v,p,m)=(0,0,0,1) passes every triple test and fails (2). The source's obstruction space O_3, and also O_2, is precisely the one-dimensional quotient by (2); the map to the scalar u+v-p-m gives that identification. This is not the assertion that some already measured experiment gave an inconsistent tuple; it is a constructed exact control on the existing algebra and cuts.

The obstruction is also an exact source balance: two independently generated complementary resolutions of the identity (P_1+P_2 and P_++P_-) must produce the same trace. Calling both local records "closed" cannot substitute for the joint equality. No extra positivity or normalization is required.

## JRSR-4. Independent necessary Smriti and recovery of actual curvature

There are two DISTINCT failures:
1. realization obstruction u+v-p-m, for incompatible records;
2. missing information cR, even for compatible records.

They cannot cancel each other. The first vanishes on every source record, including records of blocks differing by a nonzero cR; the second is a source-fibre ambiguity. Since the joint readout has rank 3 and kernel span(R), one extra scalar linear channel is necessary and sufficient for full block recovery. An explicit native-oriented channel is

    w=(B(A)_21-B(A)_12)/2=c.

Then (u,v,p,m,w) belongs to the four-dimensional hyperplane u+v=p+m in five scalar coordinates, exactly and uniquely. The inverse is

    A=((u+v)/2) I+((p-m)/2)K+wR+((v-u)/2)RK.           (3)

Every point of that hyperplane is realized; no hidden compatibility conditions remain for this carrier. Equation (3) gives a full linear algebra bridge if the operations on the constrained record space are defined by transport through (3): product is J_full(A B), dagger is J_full(A^dagger), unit is J_full(I). All their identities follow from the bijection and the inherited native algebra. This does not show that naive coordinatewise products, or an independently specified operation, agree. In fact the four cut readouts alone cannot define the full product: they agree for R and 0, whereas R²=-I and 0²=0 have distinct readouts.

More concretely, apply the same memory separation to T48's already established curvature law. For a generator G=a I+b K+c R+d RK, its inherited cut-even/odd parts are G_e=aI+bK and G_o=cR+dRK. T48 gives F=[G_e,G_o]. The generator relations imply
    [K,R]=-2RK,     [K,RK]=-2R,
hence
    F=-2b(c RK+d R)
     =-(p-m) ( w RK+((v-u)/2) R ).
This is an exact curvature reconstruction from compatible joint records and a single oriented memory scalar. Example G=K and G'=K+R have identical four cut readings (0,0,1,-1). Their curvature is respectively 0 and -2RK. All four scalar observations are compatible in both cases; the missing orientation is still load-bearing. The existing T48 algebra proves this distinction without imposing time or a metric. It is a scoped application to the actual algebraic generator, not an identification of this curvature with arbitrary physical or metric curvature. If b≠0, the missing c is needed to recover this curvature for the full fibre; if b=0 both yield zero and that narrower curvature target alone need not retain c. The one-scalar minimum above is for FULL block recovery, not every narrower target.

## JRSR-5. Actual G3 return subgroup: a contrasting case where pair tests suffice

Use RHA-2's pinned G3 displacement d(n)=(3n mod 6,2n/5,2n), n∈Z relative to its specified initial fibre. Let record be (r,s,k) with r the visible phase in {0,3}, s the additive scale, k the sheet displacement. Exact realizability is equivalent to
    k∈2Z,    s=k/5,    r=3(k/2) mod 6.
Necessity by substitution; sufficiency take n=k/2 and reconstruct all entries. In contrast to JRSR-3, the sheet observation alone is injective on the generated history, so checking each of the other two channels against it suffices: its unique preimage n must realize both. This is a set/abelian-group result, not an application of the vector-space obstruction dimension formula to integers. A zero metric seam holonomy on this orbit adds no discrimination, as RHA already proved. The actual model demonstrates why the hierarchy must be computed on the source rather than imposing a universal three-way defect or independence axiom. The source's visible phase closure alone never suffices for full corridor history. No new geometry or physical law is postulated.

## JRSR-6. All-depth realization on the actual N07 mass carrier

The abstract finite record laws do not grant surjectivity onto arbitrary compatible infinite records (URRC-6). The actual N07 algebra supplies a precise positive result and an equally precise rejection criterion.

Enumerate the existing countably infinite faces. Keep the central scalar lambda as a separate inherited coordinate of (lambda,k) in C_Sigma 1 ⊕ K_1; do not try to recover it by silently merging it with diagonals. At every finite depth n retain diagonal kernel readings u_i=k_ii (i≤n). For every pair i<j≤n take the two complementary seam readings
    p_ij=(u_i+u_j+k_ij+k_ji)/2,
    m_ij=(u_i+u_j-k_ij-k_ji)/2,
and oriented reading w_ij=(k_ji-k_ij)/2.
These are JRSR-3/4's coordinate formulas on the principal 2×2 block. They are linear over the admitted cut-complex scalar field; no claim that a complex block is real self-dagger is required. Retain overlapping diagonals consistently and the same lambda across depths. The exact compatibility conditions at every pair are
    p_ij+m_ij=u_i+u_j.                                (4)
If (4) holds, define b_ij=(p_ij-m_ij)/2 and recover
    k_ii=u_i,   k_ij=b_ij-w_ij,   k_ji=b_ij+w_ij.
Every finite record satisfying (4) is realized by its uniquely determined finite kernel (zero outside the corner). Every coherent nested record determines a unique array via these formulas. To decide realization in N07 rather than merely in a formal array, compute its exact monotone mass at depth n:
    M_n=Σ_(i≤n) D(u_i)
       + Σ_(i<j≤n)[D(b_ij-w_ij)+D(b_ij+w_ij)],
where D(z)=|Re z|+|Im z| as in N07.

**All-depth reconstruction criterion.** A finite-depth coherent family of such records comes from an element of the actual N07 native completed carrier iff
    sup_n M_n < infinity.                              (5)
For necessity evaluate the finite partial sum of the native mass. For sufficiency every entry is uniquely determined as above. Each summand of the mass is nonnegative and each finite set of entries is contained in some corner, so its total mass is sup_n M_n by the definition of a sum of nonnegative terms. Therefore (5) puts precisely this array in K_1. Moreover the zero-extended finite corners converge in native mass norm, with exact tail mass M(k)-M_n→0. Uniqueness follows from all entries and lambda being fixed. This is a necessary-and-sufficient realization test, not an added assumption that arbitrary records satisfy (5). With the element recovered, MH-2 and MH-6 apply to its full bounded operator representation and native spectrum. The finite corner maps are not assumed to preserve products: compositions can pass through omitted coordinates. Native norm continuity of multiplication gives recovery of products in the actual completed carrier, not componentwise finite-section multiplication in an inverse-limit algebra.

Sharp control: lambda=0, u_i=1/i, off-diagonal entries zero, p_ij=m_ij=(u_i+u_j)/2, w_ij=0. Every finite pair and every finite-depth reconstruction is exact, but M_n=Σ_(i≤n)1/i diverges. The conventional diagonal operator is compact (finite truncations converge in operator norm); it is NOT in the N07 mass algebra (MH-3). Thus exact local balance, exact finite reconstruction and conventional operator-norm convergence together do not force native all-depth realization. The all-depth boundary here is the inherited mass, not an arbitrary new convergence axiom.

## Acceptance ledger / next boundary

- Exact finite multi-target sequential gluing and obstruction hierarchy proved within the existing linear setting, typed naturality stated on the inherited kernel-preserving arrows.
- Actual EMK four-cut compatibility balance and independent one-scalar orientation memory proved; exact T48 curvature control and reconstruction obtained.
- Actual G3 contrasting joint history reconstruction proved on its generated orbit.
- Actual N07 coherent corner-record realization criterion proved; its all-depth refusal control prevents false analytic closure.
- No universal joint source for unrelated geometry, topology, calculus and holonomy carriers has been inferred. A common carrier/adapter is an input that must be constructed and audited for each application. No claim that standard constituent linear algebra is new. No certificate or CI replay; draft dependency remains open. No claim of physically applicable geometry, RH, or numerical advantage.

Next: apply the canonical reconstruction test to independently specified operations on a genuinely common source (not merely define transported operations); examine their differential/holonomy compatibility and needed analytic estimates. This is a separate source-adapter task.
