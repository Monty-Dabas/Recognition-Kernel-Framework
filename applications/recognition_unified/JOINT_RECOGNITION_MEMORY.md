# NRLE v0.3 — intrinsic joint recognition memory / signed curvature closure

Monty · 1 January 2027 · finite, exact, supervised routing memory.
Continues [NRLE v0.2 ANRLC-1–5](ADAPTIVE_RECOGNITION_LEARNING.md) at
[ef0751f](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/commit/ef0751f41d8fa51d834f7635e5945a71b7b9614b).
The separate [NGRE v0.1–v0.3 draft PR #54](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/54)
at [3ac5411](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/3ac5411ea0bc73a68993d86b41495d4447d98322)
is an **independent experiment** and is not merged, copied, or modified here.

## What connects the two directions?

The draft [NGRE-1/2](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/3ac5411ea0bc73a68993d86b41495d4447d98322/applications/recognition_unified/NGRE.md)
uses the actual TET ordered TVSP curvature response, the signed IDS graph
cut, and RC-1 symmetric pooling. [NGRE-C1/2](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/3ac5411ea0bc73a68993d86b41495d4447d98322/applications/recognition_unified/NGRE_COUPLED.md)
builds a coupled restoring operator; its target-aware reset solves a
declared quadratic task. [AGRL-1/2](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/3ac5411ea0bc73a68993d86b41495d4447d98322/applications/recognition_unified/NGRE_ADAPTIVE.md)
selects nonlinear feature innovations by exact Schur residual and
least-squares gain. Main NRLE, in contrast, retains exact class-count
probabilities from nonlinear tree cuts; it does not optimize that global
least-squares model. The draft's same-new-split comparison reports
539/681 NGRE vs 648/681 NRLE v0.2, with different models and faster NGRE
training/query. This motivates preserving the latter's exact decisions
while seeking shared geometry and faster readout, not choosing a winner
by unmatched timings.

Source chain:
* [RC-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-einstein/RESTORATION.md):
  signed operator difference, route curvature D, and conditional
  restoring pool; coherent isometry alone is not decay.
* [IDS-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-recognition-geometry/INTRINSIC_DIRECTION_SELECTION.md):
  marked missing response selects graph cut and signed rational rotation.
* [Layered Śūnya T1–2](https://github.com/Monty-Dabas/Publications/blob/51ee7f2a8872bec6b13e78c0d500b3acd4a878bf/papers/layered-shunya/THEOREM.md):
  exact complementary cut and source-selected midpoint in its admitted
  positive sector. We use cut/complement algebra, not the RH-dependent
  all-order source premise or its actual arithmetic operator.
* [AEG-1](../../calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md),
  [IMC](../../calculus/04-emk-connection/INTRINSIC_MEMORY_CALCULUS.md),
  [CRF](../../calculus/04-emk-connection/COMPLEMENTARY_RECOGNITION_RETURNS.md),
  and NRLE-2/3, ANRLC-2/3: least orthogonal response extension, exact
  memory of distinctions, and complementary reconstruction.

The proofs below define curvature on a **declared finite recognition
response geometry**, not actual TET curvature, physical spacetime,
an autonomous TVSP-to-VTSP exchange law, or an RH proof. Ordinary sparse
rational elimination implements the zero/nonzero curvature predicate;
we do not claim it is novel classical linear algebra, that every
learning signal is a curvature, or that exact pooling computes faster
than a direct decoder.

## Contract

Fix K nonempty trained nonlinear routing trees with respective leaf
index ranges, one leaf selected per tree by each encoded record. Let a
routing signature s be the K-tuple of global leaf IDs; the class alphabet
has C>=2 fixed ordered labels. Declare a nonempty finite admissible
**update support** S of signatures. Initially S is the distinct training
signatures from fit+dev; the labels and chosen trees are frozen as in v0.2.
For arbitrary new query features the trained tree routes are always
available: S limits **new labeled updates**, not frozen inference.

Let A be the L-by-|S| integer incidence matrix, A[i,s]=1 if leaf i belongs
to signature s. The joint class histogram H is |S|-by-C, arbitrary
nonnegative integer entries (multiset). All individual tree count
responses are F=A H. Different tree leaves can overlap across trees;
a single tree's own partitions are disjoint. The total number L of leaves
across trees need not equal the rank of their indicator rows. Routing
contract identity includes frozen menu and tree topology digest, source
support and class alphabet; tag binding is a caller/source contract, not
a cryptographic authentication of arbitrary third-party models.

### IJRM-1. Joint intrinsic memory theorem (exact rank and future completeness)

Let r=rank_Q A. Choose r independent original rows, collect them in B,
and retain M=B H, exactly r C integer count coordinates.

**Proof.** Since the rows of B span A, each leaf response has a fixed
rational linear decoder A=T B, thus F=T M. For future admissible update
(s,y), M increases by the selected column B[:,s] in class y; repeated
updates and multiset batch merges add. Every future leaf count and
NRLE-1 smoothed probability is therefore preserved. Conversely suppose
a rational-linear encoding of H supports every future leaf probability
query. The one-extra-record proof in NRLE-2 identifies each h_i from
current and future query probabilities: for each nonempty leaf choose
any admitted signature in it, add a class k, and use
p'_k-p_k=(1-p_k)/(n_i+C+1) with p_k<1. Empty incidence rows are identically
zero. Hence the state must distinguish any different A H. The row
matrix for all class copies has rank r C (disjoint class coordinates).
If the encoding has fewer scalars, rank-nullity yields a rational
kernel vector outside this row-map kernel, scaled to the difference
of two nonnegative integer histograms. These histories have equal
encoding but different future leaf responses, contradiction. QED.

This is exact minimum **linear-coordinate** storage for the full
individual-tree read/update interface on S, not minimum nonlinear bits,
total RAM, or a lower bound for the smaller service "only average class
decision." Tree metadata, support and decoder are separate. Independent
leaf histograms retain L C coordinates; a full joint signature histogram
retains |S| C. Either can be more redundant than the shared row bank.

### IJRM-2. Adaptive signed curvature recognition of shared memory

In the rational positive counting pairing on signature coordinates,
for a current independent row bank B denote its orthogonal projector
P=B^T(B B^T)^(-1)B (empty bank P=0). For candidate leaf indicator row a,
define the signed missing response e=(I-P)a^T and innovation κ=e^T e.
Then κ=0 iff a is recoverable from B. If κ>0, the least rank extension
retaining a is exactly one, with P'=P+ee^T/κ. Orthogonality of e proves
idempotence, self-adjointness and the claimed rank; expansion by e
suffices and rank smaller than one cannot contain the missing row.
The Schur expression κ=a a^T-a B^T(BB^T)^(-1)B a^T is precisely the
row-side analogue of AGRL-1's cut innovation. This identity does not
require a target label distribution or a matrix inverse in execution.

Form a marked map E:Q->Q^|S|, E x=e x, and skew signed IDS lift
S_e=[[0,-e^T],[e,0]]. Its Cayley comparison W=(I+S_e)(I-S_e)^(-1) is
orthogonal (because S_e^T=-S_e), and RC-1 pooling gives M_e=(I+W)/2
=(I-S_e)^(-1). For input (x,y), direct block solution is

    x'=(x-e^T y)/(1+κ),   y'=y+e x'.

This is the **same signed restoration algebra** as NGRE-C1, on the
newly constructed leaf-response innovation, not on the original TET source.
On the active plane spanned by (1,0) and (0,e), -S_e²=κ I. The
induced native comparison curvature is
D_e=(I-W)^T(I-W)=4κ/(1+κ) I on that plane; it is zero on its complement.
Since M_e^T M_e=(I-S_e²)^(-1), pooled squared norm contracts by
q=1/(1+κ) on the active plane on each return, so q^n at comparison n.
Passive directions are unchanged. If e=0, the map is identity and the
candidate is already recognized. Swapping e to -e reverses the signed
comparison but does not change κ,D_e or q. Thus even curvature alone
cannot identify the missing direction (IDS); the sign/row is retained.
No finite nonzero active iterate becomes exactly zero. Pooling is a
chosen computational policy, not an assertion of physical decay.

The full-data recognition compiler uses the exact **zero/nonzero** gate
equivalent to κ, not repeated relaxation or numerical tolerance.
The small rational certificate explicitly evaluates signed orthogonal
innovation, the Cayley/RC-1 pool identity, reversal and passive controls.
This preserves the distinction between rank recognition and target
predictive gain: a new independent row may be label-uninformative.
No claim that κ is an empirical loss, entropy, or an actual physical
curvature scalar. This is the precise bridge to the separate restoration
experiment; TVSP/VTSP and stricter UGD dynamics remain independent.

### IJRM-3. Exact sparse joint closure

Process each original incidence row in deterministic order of increasing
nonzero entries, then leaf ID. Reduce by the normalized previously
retained echelon rows (leading smallest coordinate). A zero residual
supplies an exact decoder; a nonzero residual is normalized by its
nonzero leading coefficient, and its original query becomes a new bank
row. Every echelon row is a linear combination of original accepted
rows; each processed row has a recipe in the echelon basis. Distinct
leading indices imply independence, by sorting rows by leading index
and looking at the first nonzero coordinate. Each new nonzero residual
is therefore an exact implementation of the positive innovation gate
of IJRM-2; zero is algebraically exact, not small curvature tolerance.
After all L rows, the stored bank spans A and has exactly r rows.

The certificate checks every pivot expression and every leaf recipe
against the original sparse incidence rows, independently of the learned
class counts. Decode in admission order: if the new normalized row is
(a_i-sum_j c_j e_j)/p, its class moment is (F_i-sum_j c_j Z_j)/p.
All F_i of accepted originals are retained; every other leaf count is
sum of its recipe coefficients times Z. Exact divisibility is not
assumed for intermediate Z; rational arithmetic retains signs. All
final leaf counts for genuine histories are exact nonnegative integers.
The executable refuses noninteger or negative decoded counts, but this
alone does not authenticate arbitrary supplied states or prove existence
of a nonnegative underlying joint histogram. Proof is for histories
and valid updates. Merge checks contract tag, support, row bank and
class count.

Sparse reductions can grow dense and rational bit lengths can grow;
no general speed or polynomial bit-bound improvement over conventional
exact elimination. Metadata coefficients may be substantially more
numerous than learned counters. A cold minimal bank can store the support
and chosen original query counts, then recompile the decoder. A hot
inference cache stores additional derived data. Do not count the latter
as free.

### IJRM-4. Complementary support expansion without replay

Let S' be S union one or more newly admitted signatures, with the same
routing tree schema and class alphabet. Adding one column per new
signature to the same row map cannot reduce its row rank, and increases
it by at most the number of added columns. The pre-expansion history
has no records on S' minus S by the declared complete update ledger,
so its full leaf counts on S' equal the old decoded F.

Compile a fresh independent **original** row bank B' on S'. Initialize
its selected class counts by taking just those rows of F, which are
already available by IJRM-1. Then its complete decoder reproduces F,
and all required future updates can be made by its new bank columns.
No old full-signature histogram or original sample needs to be
reconstructed, even if old joint histograms were non-identifiable.
This is an exact complementary memory expansion within the fixed
leaf-query family, not recovery of discarded feature distinctions.
Before the explicit extension, update at an unknown signature is HOLD;
inference remains well-defined. The implementation checks decoded
old counts unchanged before accepting expansion. Recompiling can cost
more than direct independent leaf count updates. New tree structures,
new raw feature queries, authenticated event IDs and concurrency need
additional contracts.

### IJRM-5. Exact integer readout without changing learning semantics

For decoded nonnegative leaf count rows h_i define d_i=sum_c h_i,c+C,
D=lcm_i d_i and w_i,c=(h_i,c+1)D/d_i in ordinary unbounded integers.
For any query routed to signature s of K leaves (even outside S),
the existing v0.2 mean of smoothed probabilities is exactly

    P_c(s) = (sum_{i in s} w_i,c)/(K D).

Expand w_i,c/D=(h_i,c+1)/d_i and average to prove the identity.
No division is needed for argmax with identical tie rule; for exact
probability vectors only one division per class after integer summation.
The compiled integer cache is rebuilt when state changes; its
L C derived entries do not belong to the minimal stored rank state.
LCM magnitude and numerator bit size can grow with count sizes.
A conventional compiler of the same rational sum has the identical
advantage. Strict UGD mixed-order arithmetic and EG-v5 release gates
are not assumed, and the result is not physical entropic hardware.

## Locked data evidence and baselines

Same 2,694 real sklearn rows, same v0.2 model and menu hash, same fit,
dev, and held-out test. Rebuild unchanged ensemble; mask test labels
outside training. The observed training route support has no
test-label/feature influence. Every stored leaf count matches direct
histogram construction; each exact output vector matches the full
v0.2 Fraction evaluator and independently compiled conventional integer
sum. For each dataset with a new test signature, after static scoring
one such record is admitted by explicit support expansion and its
label update compared to direct leaf histograms. This is a separate
incremental correctness diagnostic, not a second held-out performance
experiment.

| Dataset | Old leaf class counters | Minimum joint class counters | Full signature counters | Unchanged heldout correct |
|---|---:|---:|---:|---:|
| Iris | 825 | 33 | 33 | 36/39 |
| Wine | 1,008 | 207 | 213 | 45/45 |
| Breast cancer | 1,306 | 322 | 378 | 135/143 |
| Digits | 37,120 | 10,810 | 11,460 | 434/454 |

Digits: 70.88% fewer learned count coordinates vs independent leaf counts,
5.67% fewer than full signature histogram; 1,081 independent leaf queries
of 3,712 over 1,146 training signatures. 382 of 454 heldout signatures
were not in training support, yet every frozen output matches exactly.
The old model accuracy is 95.59%; no new accuracy claim. Conventional
same-menu forest remains 440/454, as archived in v0.2. Total 681
exact matched vectors and 40,259 decoded count coordinates.
Every distinct leaf response remains available, not just the argmax.

Observe the strong tradeoff: Digits decoder has 54,195 nonzero recipe
coefficients; cold support and metadata also take storage. Raw scalar
rank reduction is **not** an end-to-end RAM reduction. The local benchmark
records separate rank-compile, count ingest, leaf decode, feature-route,
integer cache compile, full exact inference and independent conventional
integer comparison (median of repeated local runs; no timing assertions).
Pickle protocol-5 byte measurements compare counts alone with a cold
joint state including support and a materialized schema; they are
serialization diagnostics, not process memory or deployment measurements.
On Digits the hot full route+probability query measured 26.269 ms versus 148.572 ms v0.2 Fraction readout (~5.66×); independent conventional integer route+compile+query 36.009 ms (includes compile, so not a matched hot-cache speed claim). Our separate cold leaf decode 52.096 ms and cache build 7.073 ms, plus rank compile 65.243 ms when schema is new. Cold joint count+support pickle 113,259 bytes versus direct leaf counts 85,400 bytes (and materialized joint schema+state 604,662 bytes): actual serialization is worse on Digits despite learned-coordinate savings.
The stronger conventional integer comparator uses identical model,
routing and common denominator, and may be faster. Amortization must
include compile and decode; no universal superiority claim. Do not
silently compare already routed inputs to old route+query runtime.

## Replay

[Engine](joint_recognition_memory.py) · [Exact replay](joint_recognition_memory_replay.py) ·
[Deterministic certificate](joint_recognition_memory_certificate.json) ·
[Local benchmark](joint_recognition_memory_benchmark.json).

```sh
python -m pip install -r applications/recognition_unified/learning_requirements.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python applications/recognition_unified/joint_recognition_memory_replay.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -O applications/recognition_unified/joint_recognition_memory_replay.py
# Optional fresh local timings, no replacement of frozen evidence:
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python applications/recognition_unified/joint_recognition_memory_replay.py --benchmark
```

11,862 exact algebra checks and 6,298 real-support symbolic rank/decoder witnesses. Exhaustive all 255 nonempty supports on a 2x2x2 routing cube, independent
rational rank, every symbolic decoder row, exact curvature/restoration
identities and signed reversal, incremental merge, novel support
extension and fixed/flat/typed controls. Both normal and optimized
Python use explicit checks. No new mathematical foundation assumption
or data-generating distribution required; finite domains and pairing
are explicit task definitions. The technology is a common
recognition-response rank/restoration interface for future research,
not consolidation of the separate experimental NGRE branch.

Next: sparse decoder/metadata optimization, latency with frequent online
updates, and fresh independent dataset/routing tests. A genuine
curvature-first classifier could compare target-aware signed response
gain to the main conditional predictor on the *same* independent
workload. Proof of a universal source-selected TVSP/VTSP restoring rule
and direct strict UGD/entropic execution remains open.
