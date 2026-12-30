# ROML-1–9 — Recognition Observation-Model Learning

30 December 2026 IST · additive mathematical continuation of SMRC. Reconstruct an observation model and its lawful operator relations when their matrices, states, and meanings are not known to the learner beforehand.

## 0. Contract: what may be learned, and what cannot be presumed

Use the existing [SMRC draft PR #23](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/c3e4459c886f3bd489bc3e8f1a28b0f7a7c45fcf/calculus/00-recognition-residue/smrc/THEOREM.md), [RROC draft PR #22](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/a91a5099de37325f79e037a24c03cae15ff2167a/calculus/00-recognition-residue/rroc/THEOREM.md), and [URRC](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/00-recognition-residue/UNIVERSAL_REPRESENTATION_CLOSURE.md). Audit the following existing paths:

| Source | What was previously supplied | What ROML changes |
|---|---|---|
| [MR-04](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/4da2777df88f968e47051b80e93780ffa60f6002/theorum/morphic_recognition/04_future_complete_linear_recognition.md) | State carrier, linear actions and observation map | Derive a minimal realization and its maps from raw responses instead. |
| [MR-06](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/4da2777df88f968e47051b80e93780ffa60f6002/theorum/morphic_recognition/06_guarded_lopa_future_equivalence.md) | Deterministic guarded transition table and outputs | Discover a minimal guarded table from repeatable experiments. |
| [WG-02](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/4da2777df88f968e47051b80e93780ffa60f6002/applications/external_benchmarks/ROBUST_DISCOVERY.md) | Complete declared catalogue of world/probe responses | Learn the response model itself; do not assume the candidate table. |
| [SE32](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/4da2777df88f968e47051b80e93780ffa60f6002/research/lambda_counting/SE32_READING_COMPLETION_AND_COUNTING_CALCULUS.md) | Finite counting support and known counting actions | Use raw word observations; no prescribed multiplication/derivative action. |
| [IMC](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/04-emk-connection/INTRINSIC_MEMORY_CALCULUS.md) | Known doubled return carrier, Hankel memory and preparation model | Recover behavioral memory without the hidden carrier; test its dimension, not its physical interpretation. |
| [Layered Śūnya / SGC](https://github.com/Monty-Dabas/Publications/blob/b2416e7428773856edc3f893cae06dcfd10414be/papers/layered-shunya/GENERATOR_CLOSURE.md) | Marked source and principal generator recognition | Positive moment examples below quantify how late two distinct finite source responses may first differ; no new branch or positivity law. |

Source texts are pinned; older proof and evidence files are unmodified. No new foundational axiom is posited. We use the existing typed finite relations / characteristic-zero linear sectors. The machinery is classical behavioral minimization, Hankel realization of recognizable series, finite-dimensional algebra generation and polynomial interpolation. We do not claim priority for these tools. ROML makes the operator-model acquisition and its proof/certification obligations explicit inside the recognition calculus.

**Minimal raw interface.** There is an identifiable repeatable source preparation and an experiment that takes a finite sequence of raw tokens (opaque labels for executable interactions) and returns an exact report. The learner knows neither the meaning of the tokens, their state changes, their multiplication relations, the hidden states nor the sensor map. Token order is the supplied experimental order, not physical time. A finite enumerable token manifest is needed for whole-manifest claims; alternatively learn only the tokens actually discovered. Repeatability, source identity, token accessibility and exact reporting are experimental contracts, not recovered from no data. A global rank/state bound, when used, is an independently justified source-sector contract, not inferred from a finite rank plateau. No such bound is required for a provisional learner. Nothing here invents an interaction channel or identifies a physical observation if no access to it exists.

## ROML-1. A source-defined recognition object from raw histories

Let Σ be the finite named interaction manifest and Σ* the set of finite words, with empty word ε and chronological concatenation uv (u before v). Start only with raw scalar reports f:Σ*→F, where F is the admitted field. No linearity of f as a word function and no matrix generators are assumed; define the prefix-future response h_u(v)=f(uv). Form
```
H[u,v]=f(uv),   V=span_F{h_u : u∈Σ*}.
```
These are a Hankel array and its row span of functions. Define on generators h_u · a = h_(ua) and extend linearly. The operation is well defined: if Σ_i c_i h_(u_i)=0 as a function of v, then Σ_i c_i f(u_i a v)=0 for every v, so Σ_i c_i h_(u_i a)=0. The evaluation E(h)=h(ε) is linear, with distinguished initial state h_ε. Consequently f(w)=E(h_ε · w). Composition is induced by concatenation; order is not commuted or flattened. This is a construction of a response carrier and an action from the raw behavior, not a presupposed transition matrix. The scalar zero state is the null response function; it is not identified with the framework's primitive cut.

The dimension r of V equals the rank of H, meaning the supremum of finite submatrix ranks. Every finite set of independent functions can be separated by finitely many evaluation coordinates: if their evaluation vectors failed to span their full dual, a nonzero linear combination would vanish everywhere. Thus finite rank of H is exactly finite dimension of V. If r is finite, this representation is reachable (span of the marked histories is V) and observable (all future reports identify each element of V). Any other d-dimensional linear realization f(w)=α M_w β factors H into a prefix row bank and suffix column bank and hence d≥r. The canonical state dimension is minimal, and every reachable-observable realization is isomorphic to V by mapping its reached states to their future functions. The map is onto by reachability and injective by observability. It intertwines all actions and the output, and fixes the marked preparation.

This derives the unknown observation map as evaluation at ε and the unknown recognition operations as shifts on *recognized future behavior*. If r is infinite the algebraic response carrier still exists, but no finite-dimensional linear model is implied. A vector-valued report can be treated by suffix/component columns and the identical argument; the executable linear adapter here uses exact scalar reports. No positive form or metric is needed.

## ROML-2. Exact finite operator discovery using a rank cap

Suppose the behavior has finite rank r≤R, with R supplied as a valid bound rather than a learned operation. If r>0, the reachable prefix bank of words of length ≤r−1 spans V: start from h_ε≠0, add all right actions at each step, and if a step adds no direction it is invariant under every letter, hence final. Strict steps raise dimension by at least one. The dual suffix bank spans the dual in the same way: start from E≠0 and close under pullback by each letter. Observability implies that its span is all V*. Thus the Hankel rectangle for prefixes and suffixes through length R−1 has full rank r.

Select r prefix words P=(p_i) and r suffix words Q=(q_j) with invertible B=[f(p_i q_j)]. Use row coordinates x_u=(f(u q_j))_j. The coordinate operations and observation are **reconstructed, not guessed**:
```
B_a=[f(p_i a q_j)],    b=[f(p_i)]_i,
M_a=B^{-1} B_a,        β=B^{-1} b,
α=(f(q_j))_j,
x_(ua)=x_u M_a,        f(w)=α M_w β .
```
The marked coordinate map is an isomorphism by rank; the basis rows x_(p_i) form B, so the actual induced action must obey B M_a=B_a and actual observation B β=b. This gives uniqueness in those coordinates. No orthogonal basis or normalization of the source is assumed. The zero-rank case is identically zero. All required words have length ≤2R−1 (if R≥1). Entries are exact source readings.

A sharper distinction test between two finite linear models of dimensions r_1,r_2: if their behavior differs, there exists a separating word of length ≤r_1+r_2−1. Form the direct sum of both marked row states and letter actions with output covector giving the difference. Its reachable span is generated within that horizon by the same strict-growth argument. If every report in that span vanishes, every word report vanishes. Therefore a constructed r-dimensional candidate tested against the source through length R+r−1 is exactly the actual behavior under rank cap R. When a measured nonsingular minor reaches size R, the rank is forced equal to R and the minor formulas already suffice, with no further exhaustive test.

No finite check can validate the rank cap universally. On a verified cap, the formulas derive every lawful repeated observation of the raw interface, not only the fitted prefix. A mismatching report or singular proposed basis must not be silently overwritten.

## ROML-3. Counterexample-driven self-modification without a supplied operation list

We need not acquire the entire rectangle in advance. Maintain an invertible measured minor B using adaptive word choices and form the candidate in ROML-2 even before knowing whether its rank is full. Compare with actual requested reports. For a failing word w, there is a constructive update that raises the measured rank by exactly one.

If the current rank is zero, any f(w)≠0 supplies the 1×1 minor P=(w), Q=(ε). Otherwise inspect prefixes u of w and next token a. Let x_u=(f(u q))_{q∈Q}. If a component of x_(ua)−x_u M_a is nonzero, choose that suffix q. Add the prefix u and suffix a q to the bank. The Schur complement of the enlarged measured minor is
```
δ = f(u a q) − x_u B^{-1} [f(p_i a q)]_i ≠ 0.
```
It is exactly the failed next response. If every prefix comparison agrees, induction gives x_w=α M_w. As f(w) differs from the prediction, add prefix w and suffix ε. Its Schur complement is δ=f(w)−x_w β≠0. In both cases det B_new=det B·δ, so the enlarged basis is independent. This proves rank innovation, not a heuristic fitting step; the selected prefix/suffix are new in the respective basis (otherwise the Schur complement is zero).

The exact learner builds candidates from raw data and tests the finite bound R+r−1 for a counterexample, or stops on saturation r=R under the verified cap. Each refinement strictly raises the measured rank and there are at most R refinements. If the full behavior has rank r_actual, a successful candidate is minimal: its dimension is both a lower bound from the measured minor and an upper bound from its exact realization. The query cache never charges a raw word twice. The algorithm does not have a general polynomial query bound: exhausting all words may be exponential in horizon and manifest size. It often avoids full-bank acquisition when it encounters a rank-saturating minor early, but no uniform speed superiority is claimed. Adaptive basis probes can reach beyond the exhaustive rectangle horizon; we therefore report their maximum queried word length too. The comparison is actual distinct ideal word experiments, not token count, runtime, energy or hardware shots.

Without a verified rank cap use a declared finite test horizon H. The same counterexample update can refine a provisional model, whose independent prefixes are drawn from the finite bank through H; its loop has finite rank growth bounded by that bank's cardinality (plus the size of any separately supplied retained basis). Model construction can request additional shifted contexts beyond H. If the candidate disagrees with any acquired record outside the test bank, report unresolved. A model matching all acquired reports is still provisional, never globally certified just from those reports. The measured minor is an unconditional lower bound on the required memory even in this case. This gives useful self-modification without pretending finite observations prove a global ceiling.

## ROML-4. Sharp positive-source identification horizon

The depth 2R−1 is not merely an artifact of reconstruction. For each R≥1 choose 2R distinct rational numbers t_1<...<t_(2R) strictly between zero and one. Put
```
c_i = 1 / product_{j≠i}(t_i−t_j).
```
Lagrange interpolation of x^k, comparing its degree-(2R−1) coefficient, gives Σ_i c_i t_i^k=0 for k<2R−1 and =1 at k=2R−1. The signs alternate (each denominator has 2R−i negative factors), so exactly R c_i are positive and R negative. Define two unary response series
```
f_+(a^k)=sum_{c_i>0} (c_i/S)t_i^k,
f_-(a^k)=sum_{c_i<0} (-c_i/S)t_i^k,
S=sum_{c_i>0} c_i=sum_{c_i<0}(-c_i)>0 .
```
They are normalized positive moments of R distinct interior atoms each. Each has rank exactly R: the R×R moment Hankel is a Vandermonde matrix times positive diagonal weights times its transpose, so is invertible, and the atomic realization has dimension R. Each admits a positive contraction Y=diag(t_i) with normalized cyclic mark e (entries sqrt(weight)). They are distinct at depth 2R−1 by the exact nonzero difference 1/S but agree on every shorter unary word. On a larger nonempty manifest define the other letters to be identity in both sources, and the shorter-word obstruction persists.

Thus no universal learner, adaptive or not, using only reports of word lengths ≤2R−2 can identify all rank-≤R behaviors, even on this admitted positive finite moment sector related to the Λ source. This is a sharp worst-case **depth** lower bound, not a lower bound on total probes. It does not imply that the actual Λ source has either constructed spectrum or rank R, nor that its all-depth positivity is known.

Without any verified bound at all, take the identically zero raw response and a delayed impulse f(a^k)=1 iff k=L+1, zero otherwise (extend to other labels by making words containing them zero). The latter has a finite nilpotent shift realization but agrees with zero on all words through L. For any finite adaptive transcript on the zero source choose L covering every queried word length; both sources induce the same transcript. No finite universal halt-and-certify policy can identify arbitrary finite-rank sources with no bound or equivalent source evidence. Similarly if an executable token has never been enumerated or cannot be queried, its action is unconstrained by the earlier manifest; no completeness over all possible interactions follows. This is an exact impossibility result, not a new foundational postulate.

## ROML-5. Discover the operator algebra itself, not just a fitted action table

Let r be the minimal finite response dimension and M_w the reconstructed chronological matrix product. For formal finite combinations x=Σ_i c_i w_i in the free associative word algebra define the two-sided observational radical
```
I = { x : Σ_i c_i f(u w_i v)=0 for all words u,v }.
```
It is a two-sided ideal: prefix/suffix multiplication merely translates the contexts in its defining condition. On the learned minimal model,
```
x∈I iff Σ_i c_i M_(w_i)=0.
```
One direction follows by evaluating all contexts; for the other, reachability says α M_u spans the state row space and observability says M_v β spans its dual columns. Thus every matrix element of the combination is forced zero if all context reports vanish. The canonical quotient algebra F⟨Σ⟩/I is represented faithfully by the discovered matrix algebra. Its dimension d≤r² (the trivial zero algebra when r=0). Neither a hidden coordinate choice nor arbitrary assumed multiplication identities enter the definition.

For r>0 start with identity word ε, and repeatedly extend the current independent word matrices by right multiplication by each learned letter, retaining a new basis vector exactly when rank increases. Once all extensions lie in the span, induction on words proves that the span is the full generated algebra. At most d−1 strict additions after identity, with basis words of length ≤d−1 when processed in increasing length. For each basis word b_i and letter a, express uniquely
```
b_i a = sum_j c_(i,a,j) b_j       modulo I.
```
These relations form a complete linear presentation: in the free algebra modulo the two-sided ideal they generate, every word reduces inductively from ε to a linear combination of the b_j by appending one letter. Hence the quotient is spanned by d words; their learned matrices are independent, so this quotient maps isomorphically onto the actual observed operator algebra. The complete multiplication table is obtained by matrix multiplication and the same basis decoding. Every exact relation of the observed algebra follows from this finite presentation. This is stronger than producing a plausible sensor matrix or checking a handful of predeclared identities.

Uniqueness is source-observational: all equivalent marked minimal realizations differ by one invertible change of basis, and their learned matrix algebras are conjugate. We do not identify extra unreachable or unobservable hidden directions, and cannot identify operators there. A single marked source may fail to distinguish operations that become distinguishable with additional source preparations or readouts; RROC-3 governs the expansion.

## ROML-6. Native EMK structure recovered when not given to the learner

Consider the established [N01](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/4da2777df88f968e47051b80e93780ffa60f6002/operator_foundation/theory/01_NATIVE_ALGEBRA.md) two-dimensional EMK rational block, with rotation R and swap K:
```
R=[[0,-1],[1,0]],  K=[[0,1],[1,0]],
alpha=(1,0),      beta=(1,0)^T .
```
Only the raw opaque labels r,k and the reports f(w)=α M_w β are exposed to the learner; these matrices are used solely by the synthetic experiment oracle and independent verifier. The learner does not receive the table or relations. It reconstructs rank two and the full four-dimensional observed operator algebra. The resulting presentation includes the relations R²=−I, K²=I, RK=−KR in learned coordinates, as follows from the recovered multiplication table and basis independence. Additional relation checks compare directly with the oracle's hidden truth, not a fitted target set supplied to learning.

This is a native algebra **recovery control**: it shows a previously developed algebra's recognition operations emerge from raw repeated source responses. The control does not derive the physical existence of the EMK algebra, nor does every source have those relations. The test suite also has operators with different algebra dimensions to prevent bias toward this example.

## ROML-7. Learn unknown guarded recognition from raw symbol reports

Alternative inherited MR-06 sector: exact deterministic repeatable symbol reports o(w), not necessarily numbers, and no provided state set or operations. A guard refusal, if used, is a distinct external report tag and terminates the current episode (all extensions give refusal). We do not infer refusal from an ordinary equal numeric report.

Define words u≃v iff o(uz)=o(vz) for every suffix z. Then the shift [u]→[ua] and output o(u) are well defined by the defining equivalence. This is the canonical reachable deterministic behavioral quotient (URRC on the path-generated source). If its finite state count is at most N, including an absorbing refusal state when reached, every state has a representative word of length ≤N−1: a shortest path to a state cannot repeat a state. Future-output partitions after suffix lengths 0,1,... refine until stable; if a step is stable, its equivalence is preserved by every letter and all future suffixes, by induction. Each strict step adds a block, so suffix lengths ≤N−1 suffice to distinguish all distinct reachable classes.

Acquire all prefix signatures for |p|≤N−1 with all suffixes |q|≤N−1; group equal signatures and use one actual prefix per group. Read the signatures of their one-letter successors similarly and match each to its unique group. This constructs the entire unknown minimal deterministic transition table and output map. With the verified state cap, every group is a true behavioral class, all successor groups occur, and the resulting table predicts all words, including refusal, by induction. Remove the absorbing refusal class to obtain live partial maps whose domains are exactly the transitions not returning refusal. Mark refusal explicitly; an artificial after-refusal transition is not an admitted live operation. The maximum queried depth is 2N−1. A manifest with no actions is allowed. Model inconsistency found in acquired traces is a refusal, not a proof that a passing cap is true. Without the cap/equivalence evidence use provisional behavior, with the same finite-data obstruction as above.

This sector uses exact symbolic equality, not arbitrary hidden-state inference or a numeric rank heuristic. A noise/stochastic table would need a different observation and confidence contract.

## ROML-8. Recognition of the learned model and recursive completion

The learned tuple consists of marked preparation α, newly recognized future-coordinate basis Q, observation β and discovered operations M_a (or the symbolic state/guard table), with raw source records and proofs of independence. It is itself a typed RROC object. In coordinates α M_u M_w M_v β, a library of experiments may now evaluate its operator word as the target. RROC-4/5 and SMRC apply to this **learned** operator bank rather than a presupposed generator catalogue. Additional raw contexts can expose an ambiguity or enlarge the model via ROML-3; no original observed distinctions are erased. Coordinate changes of the learned basis preserve observed words and the quotient algebra. A common microscopic carrier, metric, physical units, noise law and external meaning of the report have not been identified by this behavioral model.

**Recognition learns a newly discovered interaction.** Let Σ⊆Σ' be an actual manifest extension on the same repeatable marked source, and let f' restrict to f on all old words. The old Hankel array is a subarray of the new one, so r_old≤r_new and every independently measured old minor remains independent. Retain that minor and the raw readings without reacquisition, acquire the new letter's shift entries, then invoke ROML-3. The exact rank iterations start at r_old, and under a verified enlarged rank cap R need at most R−r_old new independent directions. Exact new behavior restricts to the old behavior; no old trace is modified. The implementation accepts an optional same-source prior bank and its basis, not an unverified claim that two different sources agree.

But the *operator identities* of the old interface are only relative to it. If I_old and I_new are the radicals of ROML-5, then I_new intersect F⟨Σ⟩ is contained in I_old, because all old contexts are among the new contexts. Therefore the subalgebra generated by the old letters in the enlarged observable algebra surjects canonically onto the old observed algebra. Its kernel consists of distinctions newly exposed by the extended contexts. Equality of radicals need not hold. Example: marked e1 in dimension two, a=diag(1,2), b=swap, output e1. On the old manifest {a}, all reports equal one; the learned rank is one and a=I. Expose raw label b, and f(bab)=2 while f(bb)=1. The old relation a−I is now distinguished in context b(·)b and the enlarged marked state rank is two. The old readings remain exact. This is a genuine self-modifying recognition update when the executable interface grows, with a sharp algebraic guard against treating older quotients as eternally complete.

If the initial preparation or raw interface is changed, transport only under a verified source-compatible map. Additional source preparations may reveal previously unseen modes; the old model remains scoped to the original interface. A further hierarchy can treat the learned model or its learning update as another object provided a new actual raw source/interface is declared. Recursive closure does not supply independent evidence from self-application alone. SMRC's innovation/refusal requirements remain in force.

## ROML-9. Acceptance gate and verification

The learner has no source transition matrices or candidate tables supplied. It receives only a callable raw word experiment and named executable tokens, plus an independently justified cap for exact finite completion or a finite provisional horizon. Reports of exact closure are scoped to that contract. The learner cannot certify the contract from finite observations; the delayed impulse and sharp positive-source controls prove this limitation.

Replay uses synthetic rational or symbolic deterministic black boxes, independent model equivalence/realization checks, noncommutative algebra relation checks, explicit negative controls and positive moment sharpness witnesses. The written proofs establish the general statements. There are no actual hardware, RH, physical-realization or independent scientific validation claims. Known classical realization/automaton methods are re-used. No older certificate was rerun or changed.

Integration: add this chapter after SMRC under calculus/00-recognition-residue/roml. Use the existing SMRC rational elimination module rather than changing its evidence. Run `python3 -B verify.py --check` and `python3 -O -B verify.py --check` in the chapter directory. Repository CI and independent review are separate.
