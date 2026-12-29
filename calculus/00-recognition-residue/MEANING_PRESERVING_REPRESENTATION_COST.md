# MPRC-1–7 — Minimum meaning-preserving representation cost

29 December 2026 IST. Written continuation of JRSR and RHA. The word cost here has a specified mathematical unit: independent scalar linear channels, or auxiliary labels/fixed-width bits for a finite set. No physical work, time, probability, entropy, universal energy functional, or novel global axiom is postulated. Meaning means a declared target on an identified source, including all allowed futures when that is the target. Individual algebraic ingredients (rank-nullity, subspace dimensions and pigeonhole) are standard; this is a synthesis and application within the native recognition ontology.

## 0. Source contract

Dependency is Recognition-Kernel-Framework draft PR #13 head 5f07511033f7028775628b4341694d176a79dc83. Use [JRSR](JOINT_STRUCTURAL_RECONSTRUCTION.md), [URRC](UNIVERSAL_REPRESENTATION_CLOSURE.md), [RHT](REPRESENTATION_HORIZON.md), [RHA](../geometry-topology/HORIZON_APPLICATION_MILESTONE.md), [MR-02](../../theorum/morphic_recognition/02_path_blindness_minimal_memory_repair.md), [MR-04](../../theorum/morphic_recognition/04_future_complete_linear_recognition.md), [MR-05](../../theorum/morphic_recognition/05_seam_memory_gluing.md), [CH](../01-recognition-seam/CALCULUS_HORIZON.md), [T48](../../theorum/48_emk_algebra_cut_graded_curvature_theorem.md), [N07](../../operator_foundation/theory/02_COMPLETION_AND_MEMORY.md), [MH](MASS_TO_HILBERT_HORIZON.md). Inherited actual RST-1/G3 pins in RHA unchanged. Written derivations only; historical source certificates not rerun. These sources and their typed carriers are not assumed to be a common physical carrier.

## MPRC-1. Fixed meaning and the exact recognition-cost balance

Let V be an admitted finite-dimensional linear carrier over its field F, M:V→W a declared meaning (linear target), B:V→Y a current representation, all on the same V. Replace the codomains by their images if discussing effective dimension. Meaning-preservation is ker B⊆ker M, equivalently existence of a unique linear decoder on im B sending Bx to Mx. Exact meaning-equivalence is ker B=ker M, not merely an injective decoder for M while retaining other distinctions. The intrinsic meaning dimension is r=rank M, by the quotient V/ker M. Any meaning-preserving linear representation has rank at least r. Equality holds iff ker B=ker M; such representations differ by invertible linear coordinate changes on their images. A representation B=M attains r. This is a minimum independent-channel statement, not a minimum circuit or encoding-length theorem for arbitrary nonlinear maps.

Let J=(B,M), b=rank B, j=rank J. Define
    C_M(B)=j-b = dim ker B - dim(ker B∩ker M),
    E_M(B)=j-r = dim ker M - dim(ker B∩ker M).
C is the missing meaning dimension. E is the dimension of B's information that varies inside a fixed meaning fibre, namely rank(B restricted to ker M). It is surplus ONLY relative to this target; a different or future target may need it.

By the existing MR-02 theorem, C is the exact minimum number of additional scalar linear channels to append to B so that M is decodable, not just a lower bound. Brief proof: on K=ker B, any added bank G must satisfy ker(G|K)⊆K∩ker M, so rank G≥dim K-dim(K∩ker M)=C. Conversely choose a basis of the quotient K/(K∩ker M), use its coordinate map into F^C, and extend linearly to V; then (B,G) decodes M. Its kernel is exactly K∩ker M so its effective rank is j.

The symmetric argument gives E as the minimum extra scalar channels starting with M to recover B. Subtraction of the two rank identities yields the exact balance:
    b+C_M(B)=r+E_M(B)=j.                               (1)
This is not a dynamical conservation law. It is a representation-dimension ledger with fixed meaning. If B is written in p scalar slots (p≥b), let rho=p-b be linear slot redundancy. Then
    p+C_M(B)=r+E_M(B)+rho.                             (2)
A minimal appended bank can keep B unchanged but cannot eliminate its pre-existing E or rho under that constraint. If one may discard/recode the old readings after decoding M, then the target can be written in r independent coordinates. Thus append-only cost and free-recoding cost are distinct mathematical tasks.

For shared information let U=im B* and T=im M* denote the algebraic dual row spaces (star here means dual pullback, not any metric dagger). Then rank J=dim(U+T), and dim(U∩T)=b+r-j. Missing C=dim T-dim(U∩T); surplus E=dim U-dim(U∩T). Neither should be identified with the JRSR consistency obstruction: an unrealizable tuple has no source state, while missing and surplus dimensions describe the linear maps on admitted source states.

## MPRC-2. Directed representation-change law and zero-cost equivalence

For any two such linear observations A,B on the same carrier define
    c(A→B)=rank(A,B)-rank A.
It is the minimum supplemental channels to recover B while retaining A, by MPRC-1. c≥0; c(A→B)=0 iff B factors linearly through A on its image. The asymmetry is exact:
    c(A→B)-c(B→A)=rank B-rank A.                      (3)
The triangle inequality follows constructively. First append a minimum bank recovering B from A. Next append the source probes of a minimum bank recovering D from B. Together they decode D from A and at most c(A→B)+c(B→D) new scalar channels. Since direct repair is minimal,
    c(A→D)≤c(A→B)+c(B→D).                             (4)
The symmetric cost d(A,B)=c(A→B)+c(B→A) is a metric on row spaces (equivalently on kernels): symmetry and triangle inequality follow from (4); d=0 iff both factorizations hold iff kernels coincide. It equals dim(U_A+U_B)-dim(U_A∩U_B). On raw maps it is only a pseudometric, since changing coordinates can preserve the same kernel. Zero is zero additional *source information*, not zero arithmetic, storage movement, economic or physical cost of doing a coordinate conversion.

For a linear source arrow F:V'→V, c(AF→BF)≤c(A→B). Pull back a minimal supplemental bank for A→B along F; its channel count suffices on V'. This includes non-injective F and does not assert equality. For a succession of typed arrows F:V_x→V_y, G:V_y→V_z with declared target M_x,M_y,M_z,
    c(M_x→M_z G F)
       ≤ c(M_x→M_y F)+c(M_y F→M_z G F)
       ≤ c(M_x→M_y F)+c(M_y→M_z G).
This proves an upper bound on endpoint information repair, not equality of costs across a path. If declared source target is MR-04/MR-05 future-complete, each legal transition has zero repair cost for the induced future target; obtaining that future-complete record from a current projection may still require nonzero Smriti.

For fixed M, if row(B)⊆row(B'), the exact gain in target-relevant information achieved by the refinement is
    C_M(B)-C_M(B')=dim(T∩row(B'))-dim(T∩row(B)).
This follows from MPRC-1. Gains telescope along nested refinements; adding more scalar observations is not guaranteed to reduce C by their number. The same meaning can survive arbitrary coordinate changes that preserve its kernel without paying additional source-information channels.

## MPRC-3. Actual EMK: fixed target decides the cost; return cost differs from path cost

JRSR-3 uses the inherited EMK block A=aI+bK+cR+dRK, with cut observations
    u=a-d, v=a+d, p=a+b, m=a-b.
Their joint image is exactly u+v=p+m. On the full algebra take meaning M(A)=A in four independent coordinates. The existing four raw slots have rank b=3, rho=1, surplus E=0 and missing cost C=1. Append w=c. The five raw entries (u,v,p,m,w) then have one linear dependency and exactly four independent coordinates. Equation (2) certifies 4 original slots+1 new slot=4 intrinsic coordinates+1 redundant slot. If recoding is permitted, (a,b,c,d) is a minimal four-channel record. The extra scalar does not repair inconsistent cut records: JRSR compatibility u+v=p+m must be checked separately.

If instead fixed meaning is only the trace coefficient a, then the same four readings are already sufficient, C=0, intrinsic r=1 and surplus E=2 (three independent readings minus one target). Another actual comparison uses u and v. Each alone has C=1 for meaning a, since changing a and d together can leave u fixed, and changing a and -d together can leave v fixed. Jointly a=(u+v)/2 gives C=0, with E=1. Individually incomplete source records can therefore be jointly sufficient; no independent contribution of each scalar reading is assumed. If only T48 generator curvature is the chosen nonlinear target, JRSR-4 already proved w necessary on fibres with b≠0 and unnecessary on the b=0 fibre. This is an exact source-specific distinction, not an application of the linear rank formula to a nonlinear curvature map.

There is also an actual ordered-algebra path cost. Keep B=(u,v,p,m) as above and use the native product operation F_R(A)=RA with the inherited quarter-turn R (R²=-I). This is a chosen admissible algebraic operation on the actual block, not a newly asserted physical transition law. From the generator relations,
    RA=-c I-d K+a R+b RK.
Thus B(RA) exposes c in its a-coordinate -c; e.g. A=0 and A=R have the same B but B(R·0)=0 and B(R²)=B(-I)≠0. Exactly one extra scalar c repairs the readout after the first multiplication (only one hidden direction existed). Therefore
    c(B→B F_R)=1.
After two ordered multiplications, R²A=-A, so B(R²A)=-B(A) and
    c(B→B F_R²)=0.
The full two-step recognition target H=(B,B F_R,B F_R²) still needs one extra scalar starting at B, since its first step needs c and c suffices for both. No physical time is needed. An endpoint with zero information repair need not imply zero intermediate memory cost. This is a strict-control illustration of (4) and an application of the native ordered calculus; it is not a claim that scalar information has been dissipated or that endpoints are literally the same state.

## MPRC-4. Finite-set version: exact labels, not linear rank

For a nonempty finite source X and arbitrary finite observation B and meaning M, define
    L(B→M)=max_(b∈B(X)) |{M(x): B(x)=b}|.
A separate auxiliary label bank of size L is necessary and sufficient for exact recovery of M from the given B and that label. Necessity: in a largest fibre distinct M values must carry distinct signals. Sufficiency: label the distinct M values within each B-fibre using the same alphabet, and decode using B; collisions across different B-fibres do not matter. If a fixed-width separate binary bank is required its minimum width is ceil(log2 L); no source probabilities or entropy are used. If entirely free recoding is allowed, the target can be represented by |M(X)| symbols, with minimum fixed-width bits ceil(log2 |M(X)|). A fixed representation in separate fields can cost more than freely encoding the joint record. Label minima depend on whether a field must be retained, and on the specified target.

For a third observation D, L(A→D)≤L(A→B)L(B→D): an A-fibre meets at most L(A→B) different B-fibres, and each of those contains at most L(B→D) values of D. Logs give a corresponding directional triangle bound (ceil preserves the upper bound by the sum of integer widths). There is no generally valid additive rank formula for arbitrary finite fibres.

## MPRC-5. Actual RST-1: semantic cost measured in labels and bits, not guessed

RHA-1's pinned source has appearance states {0,...,5}. Fix its four-class future meaning F: {0}, {1}, {2,3}, {4,5}. Its topological shadow T has two classes (first three future classes collapsed; fourth alone); the current Eye has three (first two future classes collapsed; other two alone).
- Intrinsic F size: 4 symbols, fixed-width 2 bits, with no obligation to retain the old separate fields.
- T has a largest F-fibre of 3, so L(T→F)=3; a separate fixed-width auxiliary binary field needs 2 bits. Storing T itself in one fixed-width bit plus the separate field gives 3 fixed-width bits. This is not an assertion that all encodings need 3 bits: freely recoding the four joint classes needs only 2.
- Eye has a largest F-fibre of 2, so L(Eye→F)=2; precisely one additional bit is necessary and sufficient with Eye retained. If meaning is instantaneous Eye instead, L(Eye→Eye)=1, zero added bits.
- Full raw appearance identity (6 states) is a different target; the four-class future quotient is minimal for the stated RST recognition and allowed cuts, not universal state recovery.

The distinction between preserving a target and preserving arbitrary appearance is operational: c cut distinguishes 0 from 1 despite identical Eye at the start; retaining future meaning preserves this difference. The coarser T does not. An apparent saving obtained by using T alone silently changes the meaning. These are derived field-size statements on the actual finite source, not experimental memory/throughput benchmarks.

For RHA-2's actual G3 orbit n∈Z with fixed origin and phase readout 3n mod 6, a finite alphabet cannot recover meaning n since either parity fibre is infinite. One signed integer register m=(n-r)/2 with r=n mod 2 suffices and is necessary in the sense that zero registers or any finite alphabet fails. No finite fixed bit count or globally optimal integer code length follows. Retained sheet k=2n alone, on its actual generated orbit, already recovers n (no new source-information channel). The target "phase only" has two values and different costs. Neither claim is a physical storage bound on a general device.

## MPRC-6. Actual N07 all-depth cost demand and realization boundary

Apply JRSR-6 at finite corner depth n of the existing N07 complex scalar gauge carrier. Keep central scalar lambda separately. Meaning is the full corner kernel, i.e. r=1+n² complex-linear coordinates including lambda. (If using real-linear scalar slots, this count is doubled.) Retain current record B_n = lambda, n diagonal values u_i and both seam q+ and q- for each pair of faces i<j. Write h=n(n-1)/2. By JRSR compatibility, p_ij+m_ij=u_i+u_j for each pair. Given arbitrary n diagonal values and arbitrary h symmetric off-diagonal coefficients b_ij one constructs a finite kernel exactly; the oriented off-diagonal coefficients w_ij are independent invisible coordinates. Thus B_n uses p=1+n+2h raw complex slots, rank b=1+n+h, rho=h, E=0 relative to full kernel meaning. The exact added cost is
    C_n=r-b=h=n(n-1)/2.                               (5)
Append the h oriented coordinates w_ij. They recover k_ij=b_ij-w_ij, k_ji=b_ij+w_ij and saturate the minimum. The ledger p+C_n=r+rho (equation (2)) also holds. Going from n to n+1 adds precisely n missing orientation coordinates: C_(n+1)-C_n=n.

At infinite depth no finite number of complex scalar linear probes can repair the entire all-pair symmetric observation for full kernel meaning: restrict to arbitrary n×n finite-support kernels with lambda=0; missing h independent coordinates persist, growing without bound. All pair w_ij, a countably indexed family, are sufficient for *coordinate* reconstruction together with the retained record. That does NOT settle all-depth realization. For arbitrary coherent records the reconstructed native mass must pass JRSR-6's necessary-and-sufficient condition sup_n M_n<∞, using N07's existing nonnegative gauge. If it does not, no element in N07 realizes the record, regardless of the number of orientation channels. This separates independent-channel cost from analytic mass; neither fixes the other. E.g. the coherent diagonal 1/i control has zero orientation demand for that particular record but fails the native mass criterion. The h-minimum is uniform across the entire corner kernel carrier, not a case-dependent count applied to a known diagonal point. Do not conflate those.

## MPRC-7. Acceptance and limits

1. The fixed target determines intrinsic minimum linear rank, and exact append-only missing/surplus/slot-redundancy balance is proved. Existing MR-02 supplies the lower bound and attainability.
2. Directed change cost satisfies exact rank-asymmetry and triangle; equivalent meanings have zero incremental information cost, not necessarily zero recoding work. Typed arrow pullback gives the path upper bound. The actual EMK ordered product example separates path from endpoint cost.
3. Exact finite-set label minimum is established and applied to inherited RST-1 and G3; labels/bits are not ranks or physical energy.
4. Actual N07 finite-corner orientation cost obeys exact demand C_n=n(n-1)/2; infinite repair demand versus native mass realization are separate. No global scalar cost of representation is asserted for arbitrary continuous/nonlinear encoders, algorithms or physical systems.

No new source dynamics, convergence axiom, target probabilities, physical time, or RH hypothesis introduced. No certificate or CI run, no main-branch integration claim; this milestone is a written draft stacked on JRSR. Next: extend a genuinely declared cost functional (e.g. native mass or an independently specified operational resource) to lawful dynamics, with separately justified units and admissible operations. Do not infer a universal physical cost merely from the dimension ledger.
