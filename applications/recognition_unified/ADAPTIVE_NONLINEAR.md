# Adaptive Nonlinear Recognition Engine v0.2
Monty · 31 December 2026 · additive prediction/diagnostic under URE.

Preserves [v0.1](NONLINEAR.md), its frozen evidence and URE linear spectral/authorization gates. This connects three existing theorem families to one exact finite polynomial observable carrier. It does not derive physical EMK geometry, an unconditional energy law, or arbitrary nonlinear control.

## Source trace
Pinned RKF parent revision `14382861041b145a069c18433fc2195a3c0adc25`:

- [AEG-1,3](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/14382861041b145a069c18433fc2195a3c0adc25/calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md): least orthogonal residual extension, joint Gram rank and bracket refinement. We use the declared **forward pullbacks**, not the adjoint hull or the doubled visibility bound of AEG-4.
- [CRF-2](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/14382861041b145a069c18433fc2195a3c0adc25/calculus/04-emk-connection/COMPLEMENTARY_RECOGNITION_RETURNS.md): first-visit decomposition and conditional positive energy identity. We extend the finite block algebra to switched words; the source's unitary energy assumption is not automatic.
- [IMC-1–3](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/14382861041b145a069c18433fc2195a3c0adc25/calculus/04-emk-connection/INTRINSIC_MEMORY_CALCULUS.md): hidden recursion, preparation-aware memory and observable/reachable quotient. Our finite switched specialization retains the actual action labels.
- [NSB1/NSB2 adapter](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/14382861041b145a069c18433fc2195a3c0adc25/applications/recognition_unified/NONLINEAR.md): exact polynomial pullback closure, no trajectory truncation. Existing source bytes and certificate are unchanged.

| Source | Running engine ability |
|---|---|
| AEG-1 | Automatic least future-output observation layers; joint residue rank |
| AEG-3 | Exact coefficient-bracket defect, repaired by next layer |
| SR-04 / v0.1 repair | Current-state minimum-cost feature acquisition, reusable recipe, binding to snapshot |
| CRF-2 | Ordered first returns, renewal identity, conditional isometric energy ledger |
| IMC-1–3 | Switched minimal additional hidden linear memory for actually declared preparations/action subset |
| NSB1 | HOLD on blind or nonclosing finite polynomial representation |

These are finite specializations and compositions of established linear realization, Gram-Schmidt, exact polynomial pullback and the cited source theorems; no literature-wide novelty claim.

## 1. Adaptive layers and exact trajectory
Let F_a be declared rational polynomial actions, T_a f=f composed with F_a on the real polynomial function space, and E the target function span. Equip the finite polynomial coefficient space with the positive dot product of monomial coefficients. This is a **declared engineering pairing**, not a physical metric. Let V_0=span E, V_{h+1}=V_h+sum_a T_a V_h. Let P_h project orthogonally to V_h, Q_h=I-P_h. The residuals Q_h T_a V_h span the unique least addition W_h that retains all original features and covers all next responses. Their Gram rank is dim W_h because a Gram kernel equals the residual map kernel. Therefore rank increment is dim V_{h+1}-dim V_h. Induction gives V_h exactly the word-output span through length h. A zero increment is a genuine fixed point for the complete **declared** action list, not a finite-data inference.

The compiler orthogonalizes each new polynomial exactly over Q, processes only the previous frontier (older images already lie in the new bank), and stops only on an exact zero increment. Every substituted polynomial is exact; no term discarded to force closure. Resource overflow returns HOLD. On completion, an ordered orthogonal basis b_1,...,b_r with squared norms g_i>0 has layer prefixes. Each T_a b_i=sum_j M_a[i,j]b_j is an exact polynomial identity. Thus the actual evaluated feature state z=b(x) satisfies z'=M_a z at every rational input and every finite declared word, with the same identities over R.

All-word linear-read/linear-update minimality follows from v0.1: every word output must lie in the span of any such feature encoding; dim V_infinity is a lower bound attained by this basis. At finite h the rank is minimal for linear recovery of every word output through h, not for arbitrary nonlinear decoding, a restricted realized manifold, or a single chosen action. Count constants as features. The 64-variable, degree<=12 and adaptive-rank<=64 budgets are executable scope, not new foundational assumptions. An unbounded-degree model x->x² and target x refuses. The compiler requires full closure; it does not separately solve an infinite-closure finite-horizon task.

For a bracket of pullbacks [T_a,T_b], rows encode M_b M_a-M_a M_b. With the visible/hidden block split, the difference from the compressed commutator is the cross term B_b L_a-B_a L_b. This is obtained by inserting P+Q. The next layer contains every Q_h T_a V_h, so intermediate hidden directions outside that layer cannot enter this old-cut bracket, proving one-layer bracket repair. This is a coefficient bracket with no frame term (an identical declared frame subtraction would cancel). It is not measured curvature. The optional joint Gram diagnostic is bounded to 128 marked rows.

## 2. Online adaptive acquisition theorem
A Bank retains a prefix V_h on an authenticated current state. For a declared action a, a row of M_a z can be linearly evaluated from that bank iff its nonzero coefficients are in the retained prefix (basis independence as polynomial functions). Compute the greatest entire new layer with this property; if even V_0 is incomplete, HOLD rather than fabricate the reading. For h>=1 the available output bank after one action includes V_{h-1}, by definition of the closure. For a closed bank it never shrinks. A particular action can permit greater depth than the guaranteed minimum. This implementation deliberately retains only complete prefixes; it is not optimal among all irregular partial banks or all policies with measurement costs over time.

For horizon extension from V_h to V_k, current features and a catalogue of exact polynomial measurements recover the target by a linear decoder iff the required prefix lies in their joint span. Minimum unrestricted new scalars = dim V_k-dim V_h; attain via basis extension. Positive-cost catalogue subsets (at most 12) are enumerated exactly, with minimum total cost, cardinality, then lexicographic indices. Nonlinear decoders may need fewer sensors. The recipe stores exact coefficient decoders for the independent observation rows plus consistency for all selected rows. Cache it when plan, layer, catalogue and target are unchanged. A cached recipe is rebound to the current Bank; a ticket for an old bank cannot be applied to a different bank object. The observation values must originate at the same physical state. This is not a cryptographic authentication or freshness protocol and does not check nonlinear manifold membership, noise or calibration.

Dropping to a shallower cut is explicit. Future extension requires fresh sufficient evidence; erased values are not reconstructed without a valid decoder. Irreversibility is a property of this retention protocol, not of the source dynamics.

## 3. Complementary first returns for switched words
For each lifted action split the state matrix on the current visible prefix and its complement:
M_a=[[A_a,B_a],[L_a,T_a]]. Then x'=A_a x+B_a h, h'=L_a x+T_a h. For a nonempty word w=(a_1,...,a_n) (state actions applied in listed order):
- R(w) is the visible block of M_{a_n}...M_{a_1}; R(empty)=I.
- F(a)=A_a; for n>=2, F(w)=B_{a_n}T_{a_{n-1}}...T_{a_2}L_{a_1}.

Every hidden path from an injected visible state either first revisits the visible bank at position k or remains hidden. Splitting by that first position proves the **ordered** renewal identity
R(w)=sum_{k=1}^n R(w[k:]) F(w[:k]).
Expansion of the corner equations gives the same identity; factors need not commute. The first-return kernel counts no intermediate visible visit. For arbitrary initial hidden h_0 there is also a source term from the initial complement, even if every delayed F is zero. A finite zero prefix does not prove all-word absence.

Energy is separate: the polynomial orthogonal basis has dual feature metric G=diag(1/g_i), with cut blocks Gv,Gh. Only if a supplied action passes the exact identity M_a^T G M_a=G may the module use the CRF-2 energy accounting. From H_1=L, H_k=T H_{k-1}, F_1=A and F_k=B H_{k-1} for k>=2, orthogonal split gives
H_{k-1}^T Gh H_{k-1}=F_k^T Gv F_k+H_k^T Gh H_k
for k>=2, and Gv=F_1^T Gv F_1+H_1^T Gh H_1. Telescoping yields Gv=sum_{k<=n} F_k^T Gv F_k+H_n^T Gh H_n. A nonisometric lift explicitly refuses this energy diagnostic; generic nonlinear flow does not inherit unitary, half-capacity, or recurrence hypotheses. No physical joules are inferred.

## 4. Intrinsic running memory for a declared switched action subset
For an explicit allowed label subset let C be the span of T_w L_a columns over all finite words w and labels a. Let O be the span of rows B_a T_w. These are finite reachability and observability closures in the d-dimensional complementary feature space. Their ranks are computed by exact sparse echelon elimination. For marked coherent preparations, hidden reachable span equals C: every projected full-word state is in C by the block recursion; conversely L_a is a first projected full word, and T_b applied to a projected word is the next projected word minus L_b times its visible part. Thus C is precisely the span of hidden directions from marked prepared words. Arbitrary initial lifted feature states instead use the entire hidden space as C. The coherent source is a linear feature-space preparation, not necessarily a realizable nonlinear physical initial state; the module cannot encode unknown arbitrary hidden data under that contract.

Define N={h in C : O h=0}. Because O is right-invariant under all T_a and C is invariant, N is invariant; all B_a kill N. Hence the two corner equations descend to a visible state and k=rank(O|C) hidden linear features. Select independent restricted O rows u_i; decode B_a and u_i T_a on C from those rows, keep u_i L_a as injection. These are the actual compiled update rows, not just a rank count.

Minimality: states with the same visible present differ by a hidden element. Their future outputs vanish in difference for every action word iff all B_a T_w h vanish. One implication follows by recursion; for the reverse, remove the prior zero visible contributions to identify the delayed hidden outputs one word at a time. So any linear supplement must separate the k-dimensional image O(C), and the constructed quotient attains k. For a single repeated action this is the finite IMC Hankel rank, since Cayley-Hamilton reduces reachability/observability to powers <d. For a switched family the same argument uses all words, not commutative power products. The source's weighted infinite pure-point formula is not used.

A coherent-only MemoryPlan starts with h=0 through seed() and rejects arbitrary encode(). For arbitrary actual feature values use the full-hidden contract. A label outside the compiled subset refuses; shrinking the allowed label list is a **caller-declared future protocol**, not prediction of future external behavior. To enlarge it after discarding memory requires fresh sufficient information. If the entire action family remains allowed, the previously minimal all-future bank cannot be reduced by silently ignoring directions.

## 5. Synthetic examples and matched baselines
A truly nonlinear conjugated cycle is obtained by p_i=y_i+x_i², x'_i=x_i, y'_i=p_(i+1)-x_i² (cyclic indices). Target p_0 returns at turn m, while every earlier marked return is zero. The engine recovers the actual cycle; with only a visible cut it needs m-1 complementary coordinates for all futures. The m=9 control first returns at order 9, even though the first eight returns were zero. A shear y'=y+x² has no coherent hidden departure from the mark but arbitrary hidden initial x² changes the future: coherent additional memory zero, arbitrary memory one. Multi-output coupled actions explicitly test noncommuting return order and bracket refinement.

Local [timing](ADAPTIVE_NONLINEAR_BENCHMARK_LOCAL.json): interleaved five repeats, 1,000 exact steps each. In a 64-physical-variable model with 32 full future features, declaring only the narrow local action requires two running features (93.75% fewer than the full family rank, not RAM). Old URE v0.1 recompiled for the same narrow action also needs two features. For this synthetic workload, median replay including initialization:
- optimized conventional direct full physical simulation 62.935 ms;
- v0.1 all-action compiled 121.128 ms, v0.1 local-only 13.089 ms;
- v0.2 intrinsic subset memory 9.836 ms;
- hand-specialized conventional recurrence 0.764 ms.

The same-action conventional specialized recurrence remains faster; no general superiority. The compiled full-bank initial acquisition is included in v0.2's timed arm (no sensor saving claimed for this initialization). Compilation separately timed, no process-RSS or joule measurement.

Separate adaptive cycle protocol: single initial visible observation, one fresh feature per step, at most two retained **features**. Source oracle generation excluded from both arms. Same observed values, word and outputs are used. At 64 physical variables, uncached catalogue planning 255.993 ms, cached exact recipe 41.989 ms, hand-coded same observation policy 0.102 ms. The ~6.1x cache improvement is internal, not superiority to conventional; both adaptive arms use the same number of observations. The manual baseline has pre-known structure and no automatic proof/selection overhead. No field savings established.

Frozen [certificate](ADAPTIVE_NONLINEAR_CERTIFICATE.json) binds unchanged v0.1 code, additive module and replay by SHA-256: **5,004 exact checks**, including 1,698 actual polynomial trajectory outputs, 2,564 reduced-memory comparisons, 340 switched renewal checks, 169 cut/Gram/bracket checks, 80 repair checks, 64 conditional energy checks, 44 late-return and 25 negative controls, 20 rank checks. These complement the proofs. Run normal and optimized Python 3.12:

```sh
python -Bm applications.recognition_unified.adaptive_nonlinear_replay --verify
python -OBm applications.recognition_unified.adaptive_nonlinear_replay --verify
python -Bm applications.recognition_unified.adaptive_nonlinear_benchmark
```

The new code is a trusted in-process research API. Do not deserialize fabricated plan or bank objects, accept uncalibrated observations as truth, or treat an exact polynomial identity as physical stability, operational release or safety authorization. Existing URE gates remain distinct. Source-specific model and uncertainty validation, production integration, larger coupled systems and faster cached data plane remain future work.
