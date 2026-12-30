# SMRC-1–8 — Self-modifying recognition calculus

30 December 2026 (IST). Continuation of RROC: a recognizer is an admissible object; now decide when and how its recognition can be improved. Exact written results and a standalone rational replay. No additional foundational axiom.

## 0. Source contract and what is new

- [RROC-1–8, PR #22 head](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/a91a5099de37325f79e037a24c03cae15ff2167a/calculus/00-recognition-residue/rroc/THEOREM.md) provides typed evaluation, contextual equivalence, operator blindness and the pq rank theorem.
- [URRC](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/00-recognition-residue/UNIVERSAL_REPRESENTATION_CLOSURE.md), [MPRC](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/00-recognition-residue/MEANING_PRESERVING_REPRESENTATION_COST.md), and [JRSR](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/00-recognition-residue/JOINT_STRUCTURAL_RECONSTRUCTION.md) supply the fixed-target quotient, rank ledger and joint realizability.
- [AEG](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md) supplies positive joint Gram residues and the least invariant cut; [ARG](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/04-emk-connection/AUTONOMOUS_RECOGNITION_GEOMETRY.md) distinguishes forced continuation from ambiguity; [IMC](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/04-emk-connection/INTRINSIC_MEMORY_CALCULUS.md) fixes minimum future memory; [RDT](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/05-emk-vector-tensor/RECOGNITION_DEPENDENT_TENSORS.md) retains typed vector and dual slots.
- [Recognition Completion](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/4da2777df88f968e47051b80e93780ffa60f6002/applications/external_benchmarks/RECOGNITION_COMPLETION.md), [WG-02](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/4da2777df88f968e47051b80e93780ffa60f6002/applications/external_benchmarks/ROBUST_DISCOVERY.md) provide deterministic candidate refinement, exact refusal, and finite probe policies. They can have adaptive savings on discrete non-affine carriers. Do not identify these with a full affine linear source.

The first four sections below derive a recognition-innovation law and its exact moving-target/composite-operator versions. SMRC-5 proves a restriction on adaptive acquisition that is not the fixed-target MR-02 rank count. SMRC-6 gives a contrasting constructive positive-source branch in which adaptive acquisition genuinely reduces matched fixed coordinate queries. SMRC-7 builds the operational improvement loop. This is not a claim of novelty over standard exact sequences, subspace algebra, decision-tree lower bounds or pivoted Schur/Gram factorization individually. The source texts are pinned separately; no source certificates changed or replayed. The draft RROC dependency is not assumed in main.

The scalar units throughout are independent exact linear channels or, where an actual coordinate-probe catalogue is supplied, the number of scalar queries. They are not time, energy, bits, experimental shots or processing speed. Orders count actions, not a physical clock.

## SMRC-1. Self-recognition cannot manufacture a distinction

Use the declared finite linear source V over the existing characteristic-zero field, with current linear readout B and target T, and exact readout b. Allow a known affine source x0+V (pull observations and targets back to V and subtract the known offsets). Treat B as a map-object as in RROC. A self-modification computed solely from the present record Bx, its labels and fixed source contract, possibly involving arbitrarily many deterministic higher-order evaluations, is a function of Bx. Proof: composition with each deterministic computation preserves equality on B-fibres, by induction, including guards and refusal. Such a modification can choose a new question, reorganize existing data, or change its target, but cannot answer an unresolved fixed target without acquiring a new source distinction. A physically applied observation on the source is not merely computation on Bx.

If b has no compatible state, refuse; do not treat an empty fibre as proof. Otherwise choose any compatible x*. Its complete fibre is x*+K, K=ker B. Then T(x*)+T(K) is the exact set of compatible targets. It is a singleton iff T(K)=0, equivalently row(T)⊆row(B). If not, any z∈K with Tz≠0 provides the two compatible source witnesses x*, x*+z. A nullspace basis with a nonzero target reading finds such a z without knowing which source state is actual.

Thus the observer can recognize **what is missing** and certify the need to acquire it without claiming to know its unknown value. For nonlinear guarded or finite carriers use the exact source fibre, not a linear rank surrogate. For non-invertible transformations of the source one must retain the appropriate preimage/transition record; this theorem is for nonintervening readings.

## SMRC-2. Canonical recognition innovation sequence

Let a newly acquired linear bank A be appended, retaining B. Put K'=K∩ker A, J=T(K), J'=T(K'). The new blind target space J' is a subspace of J; it is equivalent to the target-relative blind quotient in RROC-6. Define the innovation channel I=A(K), representing the variation in new readings on the prior fibre, not the complete raw A-coordinate space.

There is a canonical short exact sequence
```
0 -> A(K∩ker T) -> A(K) --ψ--> T(K)/T(K') -> 0
ψ(Az) = Tz + T(K'), z in K.
```
If two z give the same Az, their difference belongs to K', so ψ is well defined. Every Tz class is attained. If ψ(Az)=0, find z'∈K' with Tz'=Tz; z−z'∈K∩ker T and A(z−z')=Az. Conversely every such vector maps to zero. This proves exactness without metric or chosen complement.

Consequently the independent new information is partitioned exactly:
```
dim A(K) = [dim T(K) − dim T(K')] + dim A(K∩ker T).
```
The first bracket is actual reduction of target blindness. The second is new variation that can occur without changing the target; it is nuisance **relative to T**, not universally useless. This refines the fixed-target MPRC ledger to a map of innovation channels, including a concrete decoder into the removed blind quotient. In actual readings, given x* as above, A(x−x*) is known after the query, so ψ supplies precisely the determined class T(x)−T(x*) modulo remaining T(K'). There is no need to choose a noncanonical splitting of J into coordinate representatives.

If a free scalar linear probe from a supplied admissible space may be measured, a probe in row(T)\row(B) reduces the blindness dimension by one and introduces no nuisance. More generally let S be the span of a declared freely measurable linear probe space. The recoverable portion of the missing target row space is exactly ((M+B)∩(S+B))/B, where M=row(T), B=row(B). Its dimension is dim(M+B)+dim(S+B)−dim(M+S+B)−dim B. A basis lifted to probes in S gives that many independent pure target innovations; no other probe in S can add a target row outside that intersection. This proves both necessity and attainability under the stated measurable-combination capability. This does not authorize measuring arbitrary formal combinations of inaccessible probes: with individually priced catalogue entries, a target combination may require several physical queries (SMRC-5).

For ordered append-only updates K_i decreasing, the gains telescope to dim T(K_0)−dim T(K_N), and the removed subquotients form the successive filtration of T(K_0)/T(K_N). The associated graded dimensions add exactly; no canonical direct-sum splitting or independence of histories is assumed.

## SMRC-3. When the observer and its target both change

Use the dual-row-space formulation on the same declared source. Write B,M for the spans of current readout and target rows. Let
```
c(B,M)=dim(B+M)−dim B.
```
It equals dim T(ker B) by rank-nullity. Take monotone revisions B⊆B' and M⊆M' in the admitted contract. Define the target-expansion demand a_B=dim((B+M')/(B+M)), and the learned target gain g_M=c(B,M)−c(B',M). Then
```
c(B',M') = c(B,M) + a_B − g_M'
          = c(B,M) − g_M + a_B'.
```
Indeed each line expands and cancels rank differences. More strongly the balance has a canonical overlap space
```
H = ((B'+M) ∩ (B+M'))/(B+M),
a_B − a_B' = g_M' − g_M = dim H ≥ 0.
```
The quotient map (B+M')/(B+M) -> (B'+M')/(B'+M) is onto with kernel H; this proves the first equality and nonnegativity. Substitute the two path balances for the second. Thus a newly acquired distinction can remove some of the demand of a newly declared target; this overlap is counted exactly once whichever update is processed first. This is a dimension/quotient identity, not an EMK curvature law or physical conservation equation.

Blindness increasing across changing targets need not mean forgetting, and blindness decreasing need not mean learning if the target was contracted. The fixed-target gain of SMRC-2 is the valid test for information gained. E.g. B=0, M=span(e1), M'=span(e1,e2), B'=span(e2): a_B=1, a_B'=0, g_M=0, g_M'=1 and H has dimension one. These separate contracts matter when a self-improving recognizer changes what it asks.

Non-monotone revisions need an explicit retention obligation. The least joint row bank that can reproduce both old and new records (up to source-compatible linear decoding) has span B+B'. It needs dim(B+B')−dim B extra independent channels before discard or recoding, by MR-02/MPRC. An arbitrary source transport or a new physical probe cannot be inferred from this row algebra.

## SMRC-4. Exact operator-recognizer migration and mixed-context deficit

Use the full Hom(V_in,V_out) sector of RROC-4. A rectangular recognition object is specified by output dual subspace U and input subspace W; its observation row space is R=U⊗W, pairing canonical pure tensors with A by u(Aw). Let another recognized context have R'=U'⊗W'. Write p=dim U, q=dim W, p'=dim U', q'=dim W', a=dim(U∩U'), b=dim(W∩W').

**Intersection law.**
```
R∩R' = (U∩U')⊗(W∩W').
```
Extend bases of the two intersections to bases of U,U' and W,W'; the two complementary extensions within each summed space are independent, by definition of intersection. Extend again to ambient bases. The two rectangular row spaces are then spans of subsets of the same ambient tensor basis. Their intersection is exactly the shared subset. This proof does not assume an orthogonal coordinate frame.

Therefore the exact number of extra independent scalar channels needed for migration, retaining the old record, is
```
c(R->R') = p'q' − ab;
c(R'->R) = pq − ab;
joint rank = pq+p'q'−ab.
```
Source restrictions reduce these numbers to ranks of restricted rows. For a sequence of revised contexts preserving every acquired bank, the least joint retained rank is dim(sum R_i), and incremental independent channels at step k are dim((sum_{i≤k}R_i)/(sum_{i<k}R_i)); the sum telescopes. This is a constructive basis extension, not a minimizer of arbitrary query cost. E.g. going from A11 to A22 then back to A11 needs only two independent channels when both are kept; discarding the first may force reacquisition.

Now take the combined input/output contexts independently, so the *newly declared* target is (U+U')⊗(W+W'). Even knowing both full rectangular records may not suffice. The exact number of missing mixed readings, relative to the joint record, is
```
D_mix = (p−a)(q'−b) + (p'−a)(q−b).
```
This follows by subtracting joint rank from (p+p'−a)(q+q'−b). In the common bases used above, the missing rows are precisely the two crossed rectangles between the exclusive parts; no other rows are missing. This is a sharp obstruction to combining two individually complete recognizers and calling their merged context complete. In 2×2 with diagonal target rows A11 and A22, D_mix=2: A12,A21 are independently blind. In nested paired U⊆U',W⊆W' the deficit vanishes. The combined context must actually be admitted; row algebra cannot create cross probes that were never supplied. This is a quantitative extension of RROC's operator budget and JRSR's common-source compatibility, distinct from matrix product compression.

## SMRC-5. Affine adaptive learning has an exact acquisition boundary

Fix an initial nonempty affine compatible source x*+K. Keep a fixed linear target T and a finite catalogue of deterministic, total scalar linear nonintervening source readings A_j at known positive costs c_j independent of values and query order. The catalogue includes any externally supplied change of probe coordinates as separate priced capabilities. Adaptivity may choose the next named probe on the basis of previously read values; it cannot access x except through these queries. Every terminal branch must either correctly return the target for every compatible source or declare the true catalogue-wide impossibility (no arbitrary abstention when solvable). We measure acquisition cost only.

For any feasible completed trace with queried set S, the compatible states are x_trace+K∩⋂_{j∈S}ker A_j. Proof by induction: fixing readings fixes every subsequent deterministic query choice on this fibre. Hence at every successful leaf
```
row(T) ⊆ row(B)+span{A_j:j∈S}.
```
The containment is independent of readout values. It is also sufficient (linear decoder on the fibre). Any successful leaf has cost at least the minimum weighted static bank
```
C* = min { sum_{j∈S} c_j : row(T) ⊆ row(B)+span(A_S) }.
```
A minimum such static bank is a valid policy achieving C* on every feasible input. Thus worst-case adaptive acquisition optimum equals static optimum, and even each terminating successful trace costs at least C*. When all available rows fail, one nullspace witness separates target values while giving identical readings to the entire catalogue; no policy can succeed. This argument works over any field on the **full affine fibre**, not on a finite clipped grid, cone, low-rank set or state-dependent observation contract. It does not rule out adaptivity reducing computational effort, handling changing targets or changing probe costs.

There is no guarantee that a probe giving zero immediate target gain is useless. With B empty, T(x,y)=x, and available readings x+y and y, neither by itself reduces dim T(K)=1; together they eliminate it. A greedy rule choosing only strictly positive target gain stalls. The exact solver must examine joint completeness (or a valid weight-sensitive optimization). If arbitrary independent linear probes are physically supplied, dimension C_M(B) is sufficient; with a restricted catalogue this number is only a lower bound on scalar query count. The standalone engine returns an exact minimum by subset enumeration, not a polynomial-time optimality claim.

## SMRC-6. Positive low-rank response: a constructive adaptive advantage

Separate admitted sector: the unknown response is an n×n real symmetric positive semidefinite Gram matrix G of rank at most r, with 1≤r≤n. This is the existing positive finite Gram/residue type (AEG/ARG), restricted to a declared rank cap; it is not inferred for arbitrary signed sources. The goal is full matrix recovery. One query returns one exact upper-triangular coordinate of G; no hidden access to its factorization. Same catalogue and unit cost for both comparators.

**Static lower bound:** a fixed coordinate bank that is faithful for every such G must include all n(n+1)/2 positions. If diagonal ii is omitted, 0 and e_i e_i^T have identical retained coordinates. If offdiagonal ij is omitted, the rank-one matrices (e_i+e_j)(e_i+e_j)^T and (e_i−e_j)(e_i−e_j)^T differ only in that symmetric coordinate. All are admitted even for r=1. Hence every coordinate is compulsory for some source pair; reading all is sufficient. The bound is on a fixed subset of coordinate probes, not general linear sensing.

**Adaptive Schur recognition:** first read all n diagonals. Let residual initially be G. Maintain an exact known decomposition
```
G = sum_{k<j} u_k u_k^T/d_k + H_j,
H_j PSD, rank(H_j) = rank(G) − j,
```
where residual diagonal entries are known and the residual vanishes on previously selected pivots. When all residual diagonals vanish, PSD implies H_j=0 by its 2×2 principal minors; stop and return the reconstruction. Otherwise choose a pivot p with d=H_j,pp>0. Compute u=H_j e_p using the **actual** queries G_ip for unpivoted i with positive residual diagonal, subtracting the known rank-one contributions; zero-diagonal residual rows vanish without queries. Set
```
H_{j+1}=H_j−u u^T/d.
```
The standard block elimination by a unit triangular congruence on the pivot split takes H_j to diag(d, Schur complement). Thus the new residual is PSD with pivot row/column zero and rank decreased by exactly one. Its diagonal updates are known exactly. Induction gives reconstruction after rank(G) pivots. This observer uses its own acquired Gram defect to select a new probe and to certify when no more probes are required, rather than assuming a future pivot sequence.

For k pivots (actual rank k≤r), at pivot j starting with j=0 there are at most n−j−1 unqueried offdiagonal entries incident to that pivot; prior pivots and zero residual rows need no query. So
```
queries ≤ n + kn − k(k+1)/2 ≤ n + rn − r(r+1)/2.
```
The difference between the static minimum and this universal adaptive upper bound is
```
(n−r)(n−r−1)/2.
```
For r≤n−2 the improvement is strict, over **every** fixed coordinate-subset policy on the same positive rank-capped source. No assertion that this adaptive policy is globally optimal among all adaptive algorithms.

**Native adaptive-cut realization.** In AEG-1 take a one-dimensional retained mark P=|e0><e0| and an admitted finite r-dimensional complementary active space Q. For m named self-adjoint source letters T_i, put v_i=QT_i e0. The joint residue Γ_ij=<v_i,v_j> is precisely an n=m coordinate Gram source with rank at most r. Its exact entries are the original cross-response targets, not new fictitious probes. If those coordinates are actually measurable, the preceding acquisition bound applies to this native target directly. Conversely every real PSD rank≤r m×m Gram is realized by some vectors v_i in that complement and letters T_i=e0 v_i^T+v_i e0^T on P⊕Q, which are finite self-adjoint endomorphisms satisfying the AEG source conditions. Thus the static lower-bound witnesses really occur in this declared AEG comparison class (not in any more restricted already known EMK multiplication table). The result also applies with a higher-dimensional retained cut by indexing coordinates by (letter, marked basis direction), if the active complementary rank bound is separately supplied. The algorithm does not create or physically measure these entries by itself.

For rank one, if s positive diagonal coordinates remain, exactly s−1 additional offdiagonal readings suffice in this diagonal-first protocol (zero if s=0). Necessity conditional on the known diagonals: each nonzero coordinate fixes relative magnitudes; signs are undetermined up to joint reversal. The observed cross entries define edges on s active indices. If their graph is disconnected, flipping signs on a component leaves observed values unchanged and changes an unobserved cross entry. Connecting s vertices needs at least s−1 edges. A pivot star achieves it. This is exact conditional optimality within diagonal-first coordinate protocols.

Example n=16,r=2: fixed coordinate bank needs 136 entries; the adaptive guarantee is at most 45, saving at least 91 scalar entries (66.91%) in the worst-case query-count upper-bound comparison. This is a theorem about ideal exact Gram probes, also a familiar pivoted factorization principle, not an experimental energy or speed measurement. Matched tests below use rational Gram matrices, not hardware, actual RH sources or application archives.

The source restriction matters: the indefinite matrix [[0,1],[1,0]] has zero diagonal but is nonzero, so stopping from diagonal evidence without the PSD contract fails. A rank cap cannot be asserted from a single prefix. The algorithm's internal checks can detect some inconsistent records (negative residual diagonal, rank-cap violation, inconsistent cached entries); cannot authenticate the unobserved source or prove the PSD promise from its own sparse observations. This is the precise distinction between faithful self-modification and self-certified assumptions.

## SMRC-7. A certified self-modification loop

The lawful operation is a higher-order map on a recognizer *and its source contract*:
1. Keep source type, marked target, exact current bank, values and history. Verify the compatible record is not empty.
2. Recognize the recognizer's blindness by SMRC-1; retain a witness or the decoded target.
3. If unresolved, select an actually admissible bank by SMRC-5, or use a verified structural promise (e.g. positive Gram sector SMRC-6) to choose and evaluate a new query.
4. Append the actual response; verify the new source record, type, guard and innovation dimension. Record which target distinctions are gained and which are still ambiguous by SMRC-2. Never fabricate the unknown value.
5. If the target changes, use SMRC-3 and, for operator contexts, SMRC-4 to distinguish learning from target revision, and preserve required historical recognition.
6. Release only on a faithful decoder. If full declared catalogue is insufficient, release a blind witness instead. Nonempty source consistency remains essential.

On a finite linear carrier with fixed target and freely measurable missing target combinations, a strict useful acquisition decreases dim T(K) by one. Thus exactly c(B,M) such channels suffice and are necessary. Under a finite restricted catalogue the solver chooses a whole faithful set when possible; non-target-gain queries may precede useful ones. Every acquisition still shrinks or preserves K. Recomputing on the new bank without a fresh source query gives no additional target information. In the positive Gram branch progress is residual rank reduction under its proved guard. The meta-operation is a typed operation in RROC; applying it to a recognizer of previous meta-operations requires another declared source/target catalogue and the same checks. There is no unconstrained self-evaluation or inevitable infinite progress.

## SMRC-8. Closure boundary, verification and engineering integration

For each fixed finite declared contract the procedure terminates by rank (free probes / Gram branch) or by exhaustion of the finite probe bank. It does not show existence of a stable infinite self-modifying operator, uniform decoder bounds, or physical ability to apply every algebraic row to a source. The RROC/URRC/N10/SE32 realization and convergence boundaries persist, as do SCE/SGC's marked branch conditions. No RH positivity, new physical dynamics, time law or autonomous unrestricted intelligence is inferred from a finite certificate.

The useful next theoretical question is the acquisition of the **observation model itself** when even the target and available probe maps are uncertain. This requires a joint source carrier for state and probe parameters; products can be bilinear and neither the affine lower bound nor the PSD rank-capped shortcut transfers automatically. This remains an explicit gate, not an unproved result.

Local implementation: [self_recognition.py](self_recognition.py). Exact replay: [verify.py](verify.py). All earlier RROC files and source evidence remain untouched. Replay exercises finite-set and rational linear fixtures, including exact finite-field policy comparisons as separate algebraic controls, rational Gram acquisitions and negative examples. The written proofs establish the quantified results; no finite enumeration is a substitute for them. Use `python3 -B verify.py --check` and `python3 -O -B verify.py --check` from this folder.
