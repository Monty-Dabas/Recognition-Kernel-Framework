# NGRE v0.3 — Adaptive Geometric Recognition Learning (AGRL)

**Monty · 1 January 2027.** Experimental continuation of
[NGRE v0.2, commit 8f13b34](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/8f13b3400d7d46d6f29bfcf59385010eebe5b1c3).
PR #54 remains draft. Frozen main control is f2c0367 (NRLE v0.1); neither
main nor earlier certificates are modified. The new comparison is against
the v0.2-style estimator and a matched conventional exact selector, not
a benchmark of any subsequently developed NRLE release.

## AGRL-1: adaptive cut innovation and rank preservation

Let the observed integer feature matrix be E (rows are observations);
Y is an integer target matrix (one-hot labels or integer regression targets).
The feature bank is the constant, singleton binary tests, and pairwise
products of declared binary tests. A cut is an admitted column in this
bank. The bank itself is a **declared representation**, not a derived
innate TVSP-to-VTSP curvature generator. The term “geometry” here has
the precise algebraic meaning of a column span and its Gram metric.

For a selected independent column matrix A of E, write G=AᵀA,
P=A G⁻¹ Aᵀ and R=(I−P)Y. In the empty case P=0. This projection is an
algebraically derived elimination map; it is not an additional physical
Hilbert-space primitive. NGRE v0.2's complementary-reset equilibrium
on A solves G W=AᵀY. That gives residual R and the exact squared loss
L=tr(RᵀR).

For candidate column f define z=(I−P)f, a=zᵀz, b=zᵀR. If a=0, z=0
and b=0; f is dependent and adds no rank or predictive information.
If a>0, the admitted new span is the direct orthogonal sum of the old
span and span(z); its projection is P'=P+zzᵀ/a. Hence

    R' = R − z b/a
    L' = L − ||b||²/a.

The identity follows by expanding the squared Frobenius norm: the
cross term is −2||b||²/a and the last term is +||b||²/a.
Therefore the exact one-step gain is Δ(f)=||b||²/a, rank increases by
one, and L never increases. All candidate gains can be compared using
only moment statistics. A candidate with a>0 and b=0 is rank-new but
not target-informative at this step. Do not permanently remove it:
its gain can change after another cut. A pair cut may be predictive
even though both singleton gains vanish (XOR negative control).
The intercept is admitted by explicit policy even if its gain is zero.

Greedy largest gain (ties: lowest bank index) is optimal among
**single** candidate additions to the current span, not globally
optimal at a prescribed rank. When every remaining gain is zero,
each unselected f is orthogonal to R, including dependent columns.
Then EᵀR=0, so the current solution is a full-bank least-squares
optimum, although coefficients may differ from the full-bank
minimum-norm solution. A budget stop is not such a certificate.

## AGRL-2: lazy fraction-free cut restoration

Let I be the selected index sequence, D=det(E_IᵀE_I)>0,
with D=1 initially. Define integer witnesses

    K_ij = D e_iᵀ(I−P)e_j
    B_i  = D e_iᵀ(I−P)Y
    ℓ    = D L.

Integrality of K_ij and each B_i follows from a bordered
determinant, with the selected Gram matrix in its upper-left block.
Integrality of ℓ follows from D tr(YᵀY) −
tr(Hᵀ adj(G) H), H=AᵀY. No fractional coefficient or rounding
operation is necessary during selection.

For accepted index q let p=K_qq>0. The Schur determinant identity
gives D'=p. Applying the projector update and scaling:

    K'_ij = (p K_ij − K_iq K_qj)/D
    B'_i  = (p B_i − K_iq B_q)/D
    ℓ'    = (p ℓ − ||B_q||²)/D
    Δ_i   = ||B_i||²/(D K_ii)   if K_ii>0, else zero.

Each division is exact by the bordered-minor invariant. The recurrence
is a form of fraction-free Schur/Bareiss elimination, not a newly
claimed foundational identity of linear algebra. Because D is common,
the ranking gate compares ||B_i||² K_jj and ||B_j||² K_ii directly.
Zero diagonal forbids rank admission; zero numerator alone excludes
only a positive-gain admission at the current step. These are exact
rank/innovation gates, distinct from the original EG-v5 binary gate.

**Lazy realization.** Keep the diagonal, target cross rows, loss,
and the full scaled residual column c_t of each admitted cut.
At stage k, reconstruct only the chosen pivot column q. Begin
x=original Gram(i,q), and replay earlier pivots t=0,...,k−1:

    x ← (p_t x − c_t[i] c_t[q])/D_t.

An induction over t using the recurrence proves x=K^(k)_iq.
The unselected rows and columns were active at all previous stages,
so every stored column entry used is valid. Then update diagonal,
cross rows, and the loss in O(p(c+1)) integer operations for p
candidate columns and c targets. (Here p in complexity statements
denotes width, not the pivot value.) The original Gram entries
are retrieved directly from the union-moment ledger.
Snapshot semantics prevent later ledger learning from silently
altering an already-started path; initialization is not a concurrent
writer API. A public mutable ledger is assumed to be constructed
by its validated learn/merge methods, not supplied as untrusted
arbitrary moment dictionaries.

For r admitted cuts, lazy column reconstruction uses
sum_{k=0}^{r−1} k(p−k) exact divisions. Diagonal updates use
sum_{k=0}^{r−1}(p−k−1) divisions. Dense triangular elimination uses
sum_{k=0}^{r−1}(p−k−1)(p−k)/2 Gram updates (including diagonals).
Thus selection arithmetic operation bounds are O(pr²+prc) lazy
versus O(p²r+prc) dense. The additional residual storage is
O(pr+pc+p) versus O(p²+pc); the ledger snapshot adds O(u) cells
for u union moments. Large integer operands are not constant-cost;
the claim is an arithmetic operation count, **not a bit complexity
theorem**. For r≈p this approach need not be beneficial, and small
width overhead can dominate. A conventional implementation of
the same lazy recurrence can attain the same improvement.

For binary features phi_s, phi_s phi_t = phi_(s union t).
Only moments of degree ≤4 are needed for the pair bank,
and original Gram entry lookup is O(1) expected dictionary time.
Integer target cross rows and one target squared norm complete
the sufficient statistics. For d base tests the bank has
p=1+d+binom(d,2), and the ledger has
u=sum_{j=0}^4 binom(d,j) unlabelled union keys.
This does not eliminate the O(d⁴) worst-case ledger storage;
the optimization is in the residual selection stage. Count
updates are additive under partitions. Only active submasks
are enumerated at ingestion; up to 512 mask cache entries are kept.
The existing v0.1 UGD-1 exact positive-event counting interpretation
applies to nonnegative union counts at a declared scale; arbitrary
signed cross-targets, determinant products and rational weights are
ordinary exact integer/rational arithmetic, not newly certified UGD
field arithmetic. The admission criterion is loss-based, not a proof
that nature physically measures entropy at a TVSP cut.

## AGRL-3: adaptation, replay and exact readout

Fit-only threshold binarization and feature ranking (between-cell target
energy) builds the observation bank. Fit-only greedy paths define
nested geometries. Dev data select rank by classification correctness
or regression squared error, ties favoring the smaller rank. The
frozen support is refitted on fit+dev with the v0.2 exact equilibrium;
adding rows preserves the selected independent columns. The v0.2
common positive denominator gives exact scores. For classification,
the existing EG-v5-inspired quantized margin guard at scale 256
certifies a unique model argmax or HOLD with exact fallback; this is
not a correctness guarantee relative to external labels.

The v0.3 exact certificate covers 186 cases (exhaustive 2-bit label
and count cases plus signed randomized cases), 3,931 candidate
witnesses, 33,133 lazy residual-column entries, 610 accepted pivots
and 610 equilibrium checks. Dense path and merge agree in every
case, plus invalid inputs, XOR and snapshot controls. Independent
reference computes projection in sample space by explicit exact
Gauss–Jordan solves, not the tested Schur update. Both normal and
optimized Python (-O) replay, with explicit exceptions.

## Frozen experimental protocol and findings

The experiment uses sklearn 1.8.0, NumPy 2.3.5 and SymPy 1.14.0.
Seed 20270103; approximately 50/25/25 fit/dev/test, stratified for
classification. At most 12 fit-ranked binary base features; degree-2
bank; greedily choose at most 32 independent cuts; dev candidates
ranks 1,2,4,8,12,16,24,32 and terminal rank. No test-based rank,
feature choice or tuning. Previously used classification datasets
are **fresh partitions of familiar data**, not independent external
replications. Diabetes adds a regression workload. Exact dataset
and partition hashes, weights/prediction hashes and dev path metric
are frozen in the new certificate; no earlier certificates replaced.

| Dataset | Test n | Adaptive / bank width | v0.2-style old bank correct | v0.3 adaptive correct | full expanded bank correct |
|---|---:|---:|---:|---:|---:|
| Iris | 39 | 4/11 | 32 | 32 | 32 |
| Wine | 45 | 12/79 | 38 | 38 | 36 |
| Breast cancer | 143 | 16/79 | 128 | 129 | 128 |
| Digits | 454 | 24/79 | 323 | 340 | 361 |
| Total | 681 | — | 521 | 539 | 557 |

Same new split for all models. Old-bank model reproduces the v0.2
feature schema on this split, not its previously reported old split
accuracy. No clinical use. On diabetes heldout n=111, adaptive rank 2
of 56 achieves MSE 4213.698 vs 4261.244 full bank; fixed raw-feature
Ridge achieves 2971.218 (lower is better). Fixed raw-feature logistic
regression also beats the adaptive classifier on all four datasets
(Digits 438/454). This is a compression/precision experiment rather
than a claim to outperform general-purpose ML.

Matched dense integer forward selection returns every identical path
and loss. Independent SymPy exact coefficients and 5,189 heldout
scalar scores match. The float conventional selector returns the
same path in these runs but is not an exact-semantic guarantee.
The classification margin guard passes 667/681 cases (14 HOLD),
zero false PASS relative to exact model argmax, not label accuracy.

### Synthetic scaling (512 fixed sparse observations, 2 targets, r=16)

| Base d | Candidate p | Dense exact selection ms | Lazy exact selection ms | Speed ratio |
|---:|---:|---:|---:|---:|
| 8 | 37 | 4.287 | 2.981 | 1.44 |
| 12 | 79 | 20.911 | 6.455 | 3.24 |
| 16 | 137 | 71.014 | 13.577 | 5.23 |
| 24 | 301 | 381.752 | 32.844 | 11.62 |

Same validated ledger, rank budget, loss, path and service; median
of three local timings, selector construction included. For p=301,
686,960 dense Gram-entry updates compare to 34,880 lazy reconstruction
divisions plus 4,680 diagonal updates; allocated dense residual cells
90,601 versus 4,816 history cells (not total memory bytes).
These are **synthetic**, not a real-dataset 11.62× advantage.
Real selection speed is mixed: for digits 36.737 vs 22.873 ms
(~1.61×) on matched exact service; approximate floating selector
9.560 ms is faster. For iris, lazy is slower than dense.
Digits exact cold readout including compilation: full bank 28.947 ms
versus selected 11.632 ms; different estimators and accuracies.
No blanket speed or prediction advantage. Exact fit/query timing
is stored separately from deterministic certificates.

## Reproduce

From repository root:

    python -B -m applications.recognition_unified.ngre_adaptive_replay --check
    python -OB -m applications.recognition_unified.ngre_adaptive_replay --check
    python -B -m applications.recognition_unified.ngre_adaptive_scale --check
    python -OB -m applications.recognition_unified.ngre_adaptive_scale --check
    python -m pip install -r applications/recognition_unified/ngre_requirements.txt
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -m applications.recognition_unified.ngre_adaptive_real --check

The degree-2 bank supports d≤24 (301 candidates) in this experimental
ledger; the selected exact normal solver in v0.2 has width 128 limit.
Real-data protocol uses only d≤12; scalability beyond the synthetic
cases, streaming invalidation with concurrent writers, richer native
cut bank, global optimality, unbounded precision cost and universal
UGD/TVSP curvature recovery are open. No main integration requested.

## Cross-branch decision: current main NRLE v0.2 versus NGRE v0.3

After the above frozen NGRE experiment, the other chat's main head
[ef0751f](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/commit/ef0751f41d8fa51d834f7635e5945a71b7b9614b)
was inspected. Its NRLE v0.2 ANRLC engine is a different geometric
realization: adaptive partition indicator contrasts, nonlinear XOR
menu and a 25-tree ensemble. It also contains exact atom closure/repair
with explicit HOLD on a limited budget. NGRE v0.3 is a global sparse
linear projection over pair products, with lazy integer normal
moments. Both implement exact projection gain in their own geometry,
so they are complementary, not competing foundational proofs.

The secondary same-partition comparison uses the unmodified NRLE code
at that commit (source SHA-256 pinned by the harness), its original
25 trees/depth 13/min leaf 2/mtry 48 hyperparameters and original
fit-only menu policy, on precisely the v0.3 20270103 partition.
No model settings were changed after examining test results.
The NGRE scores exactly reproduce the prior v0.3 certificate.
NRLE's own original published partition is not used for this comparison.

| Dataset | NGRE v0.3 | NRLE v0.2 |
|---|---:|---:|
| Iris | 32/39 | 36/39 |
| Wine | 38/45 | 41/45 |
| Breast cancer | 129/143 | 136/143 |
| Digits | 340/454 | 435/454 |
| All four | 539/681 (79.15%) | 648/681 (95.15%) |

On this data, main NRLE v0.2 is clearly the higher-accuracy
classifier. Separately, the median-of-three local end-to-end
training pipeline on Digits took NGRE 290.822 ms versus NRLE
2,654.265 ms (~9.13×); exact heldout query took 14.452 ms versus
167.514 ms (~11.59×). NGRE timing uses cold compilation of its
rational coefficients; NRLE includes exact probability-vector
averaging. Input feature encoding is included in training, not query.
These are different trained estimators, capacities, and output
semantics (regression scores vs probability vectors), not a
same-exact-service speedup. On Digits the fixed NGRE model has 240
rational coefficient slots, its learning ledger 1,585 scalar
slots, and NRLE 37,780 leaf class-count slots, excluding metadata,
arbitrary precision operand size, caches and tree structures.
These counts do not measure real bytes. Wine's NGRE ledger even
has more scalar slots than NRLE's leaf counts (1,032 vs 906).
Current main must remain separate. Suggested next experiment:
use a richer NRLE leaf/menu bank as candidates to AGRL, or an
independently calibrated router that chooses NGRE only where
acceptable predictive fidelity is validated, with NRLE fallback.
Neither is implemented here; margin safety relative to the NGRE
model is not a calibrated accuracy guarantee.

The dedicated workflow checks the exact comparison against the
pinned main source in a second checkout; it does not merge,
rebase or change that source.

    python -B -m applications.recognition_unified.ngre_branch_compare /path/to/pinned/adaptive_recognition_learning.py --check
