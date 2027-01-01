# Native Recognition Learning Engine (NRLE) v0.1

Author: Monty · 1 January 2027

**Status:** implemented finite, supervised, binary-cut relational learner; mathematical
identities are exact in the declared contract. Not a new foundation postulate, a
universal learning theorem, a neural replacement, or a P vs NP/RH result.

## Source and contract

This is a direct typed specialization of the existing recognition architecture:
[URE finite memory](SCALABLE.md), [adaptive nonlinear repair and complementary returns](ADAPTIVE_NONLINEAR.md),
[demand-driven nonlinear closure](DEMAND_NONLINEAR.md),
[intrinsic weighted memory](WEIGHTED_MEMORY.md) and
[incremental graph recognition](INCREMENTAL_GRAPH.md). More directly, the existing
[learning memory](../external_benchmarks/global_challenge_pilots/MEMORY_LEARNING.md)
and [dimensionless transfer](../external_benchmarks/global_challenge_pilots/TRANSFER_LEARNING.md)
motivate the retention and transfer contracts. The proofs below are self-contained
specializations; they do not assume a general EMK geometry, UGD execution,
spectral/curvature learning theorem, or a proof of any open problem. They are also
recognizable as standard marginal sufficient statistics, Boolean Möbius inversion,
and empirical-Bayes-style shrinkage.

A record is (x,y), x in {0,1}^d and y in {0,...,C-1}, C>=2. Fix a finite catalogue
F of observed coordinate sets (cuts), with the empty cut included; D is its
downward closure. Only these cuts may be queried. Labels are supplied and exact;
the learning state is for a multiset, not ordered history. No IID, smoothness,
stationarity, separability, transferability or data-generating assumptions are
used in the four proofs. The finite schema and estimator are *definitions of the
implemented task*, not assertions about all intelligence. A changed cut outside F
requires new evidence or replay; it cannot be inferred in general from this state.

For a multiset H of records let h(x,y) be its histogram. Define the anchored
recognition moments m(T,y)=sum_{(x,z) in H} 1[z=y] product_{j in T} x_j,
for T in D (empty product 1). For cut S in F and pattern a in {0,1}^S, put
P={j in S:a_j=1}, Z=S\P. N(S,a,y) counts records with x|S=a and label y.

## NRLE-1 — Intrinsic Recognition Learning Theorem

For all admitted H,S,a,

    N(S,a,y) = sum_{U subset Z} (-1)^|U| m(P union U,y).

The unique optimizer over p in the C-class probability simplex of

    L(p) = sum_y (N(S,a,y)+1) ||p-e_y||_2^2

is p_y=(N(S,a,y)+1)/(sum_z N(S,a,z)+C). Under this empirical augmented
distribution, a top-1 optimal decision is a largest p_y (ties by label index).
Each +1 is a declared virtual record per class, keeping all probabilities
strictly between zero and one; it is not a probabilistic prior assumption.

**Proof.** The indicator that x agrees with a is
product_{j in P} x_j product_{j in Z}(1-x_j). Distributivity gives the displayed
alternating sum, and all terms are stored since P union U is a subset of S.
Expanding squared norms gives L(p)=W||p||²-2 sum_y w_y p_y+W where
w_y=N_y+1, W=sum_y w_y. Complete the square: L(p)=W||p-w/W||²+
W-||w||²/W. Since W>0 and w/W is in the simplex, it is the unique minimum.
For the same augmented distribution the probability of correct top-1
prediction when choosing label k is p_k, so its maximizer is optimal. QED.

This minimizes the **local declared empirical objective**, not unseen risk,
the global optimum of a neural architecture or general intelligence. Dev-set
cut selection is finite search (minimum exact mean Brier, then smaller cut,
then lexicographic tie); selection does not imply future generalization.

## NRLE-2 — Minimum Sufficient Learning Memory Theorem

For the fixed F, the complete vector m is equivalent to all cut histograms.
Two histories are indistinguishable under every finite sequence of further
admitted records and every future probability query iff their m vectors agree.
Moreover, among exact rational-linear summaries of h supporting these queries
and updates, the minimum number of scalar coordinates is C|D|, attained by m.

**Proof.** NRLE-1 reconstructs N from m. Conversely, for T in D choose S in F
containing T. Sum the N(S,a,y) over patterns a with a_j=1 for all j in T; this
equals m(T,y). Hence the two linear maps have the same row span.

If two histories have the same m, adding any common sequence adds the same
moment increments, so all future predictions coincide by NRLE-1. Conversely,
suppose all future predictions coincide. For any S,a choose a binary record
extending a and any class k. At the current query, let p_k be its common
probability, and W,W' be the two augmented totals. After adding that record,
the new probabilities are p_k+(1-p_k)/(W+1) and
p_k+(1-p_k)/(W'+1). Because C>=2 and the virtual counts are positive,
p_k<1. Equality implies W=W', hence each N_y=Wp_y-1 agrees. This holds
for all S,a and therefore m agrees.

For linear minimality, the functions f_T(x)=product_{j in T}x_j are linearly
independent on the entire binary cube: if sum_T b_T f_T(x)=0 for all x,
evaluate at the indicator vector of every subset A. Then sum_{T subset A} b_T=0
(with coefficients outside D zero); induction on |A| gives all b_T=0.
Class-indexed copies have disjoint support and thus rank C|D|. If a rational
linear summary has fewer coordinates, its rational kernel cannot be contained
in the moment-map kernel (rank-nullity); a vector in the first kernel but not
the second can be scaled to an integer difference of two nonnegative integer
histograms. Such histories have identical summary but different future
recognition behavior, contradicting exact sufficiency. The given m attains
the bound. QED.

This is **linear-coordinate** minimality, not a universal bit lower bound or a
claim about compressed nonlinear encodings. Memory for label dictionary, cut
bank, exact integers, feature metadata and interpreter is not included in the
scalar-slot count. A query bank spanning all cube coordinates has no saving
over the full joint histogram (Iris here). Converting moment storage into a
fast read trades computation for memory.

## NRLE-3 — Incremental Learning without Unnecessary Relearning

For any admitted next record (x,y), its exact new state is

    m'(T,z)=m(T,z)+1[z=y] product_{j in T} x_j.

For disjoint batches in multiset semantics m(H union H')=m(H)+m(H').
Thus sequential learning, partitioned learning followed by merging, and full
reconstruction give identical responses; previously observed records need not
be replayed.

**Proof.** Split each defining sum into old and new terms; similarly split a
disjoint multiset union. Addition of integers is associative and commutative.
NRLE-1 and NRLE-2 guarantee that every represented response agrees. QED.

Let q=|D|, w=max cut width. The implementation examines q support products
per update, with at most O(qw) bit tests and q counter increments, not a scan of
history. A query performs at most 2^|Z| C integer additions plus rational
normalization. Exact integers grow with history size; these are arithmetic
operation counts, not constant bit-cost claims. The conventional materialized
marginal ledger also avoids history replay and has faster direct lookups.
Deletion, duplicate-event identity, ordered temporal learning, changing
feature schema, causal intervention and distributed consistency are not
implemented here. Merge means multiset concatenation, not deduplication.

## NRLE-4 — Cross-Domain Recognition Transfer Theorem

Define shared **role semantics**, not shared class labels: global, strongest
single cut, strongest-feature pair, strongest-feature quartet. For each role
j, reward r_j=1 if the domain's locally trained role predicts its own label
correctly, else 0. A bijection of a domain's label names applied consistently to
the prediction and truth preserves r_j; a feature relabeling that preserves the
role's mapped cut preserves its counts and estimator (tie resolution must also
be transported for top-1 equality). This is a typed interface for transferring
dimensionless correctness, not comparing raw features.

Let source development contain n_s>0 labels and role successes s_j, so
p_j=s_j/n_s. Given target successes t_j after n target feedback records and
a fixed nonnegative transfer weight w with n+w>0, the transferred reliability is

    R_j=(t_j+w p_j)/(n+w).
    R'_j=((n+w)R_j+r_j)/(n+w+1).

If n>0, R_j is the convex combination of target empirical accuracy t_j/n
and source p_j; the exact displacement from the target-only value is
w/(n+w)*(p_j-t_j/n), bounded in absolute value by w/(n+w).

**Proof.** Substitution yields the update and convex combination. Both rates
are in [0,1], yielding the bound. Role reward preservation under a consistently
transported label bijection follows from the equivalence of equality before
and after an injective mapping. Hence only the role signature and source rate
are required, independent of source class names or measurement units.
The whole update reduces to additive sufficient statistics for rewards; the
maximizer of the transferred rate is exactly that of the conventional
pseudo-count estimator with the same w and source rates. QED.

No guaranteed benefit: a two-role source with rates (1,0), a target with
successes (0,1) after n=1, and w=16 selects the wrong role relative to observed
target success. The negative-transfer fixture checks this. Even if source and
target roles are correctly typed, their true predictive quality may differ.
No target risk or cross-domain equivalence is inferred from the algebra.

## Locked data and matched evaluation

Reproduce on Python 3.12; pinned dependencies are in
[learning_requirements.txt](learning_requirements.txt). The data are bundled
scikit-learn 1.8.0 real datasets, not generated fixtures: Iris (150),
Wine (178), Wisconsin diagnostic breast cancer (569), handwritten optical
Digits (1,797). See the loader-provided dataset descriptions and references
in that release. No clinical use. Raw values and labels are hashed by canonical
float.hex and label rows; split index hashes, selected features and cut
thresholds are recorded in [the exact certificate](recognition_learning_certificate.json).
No new data is embedded or downloaded by the replay.

* Fixed seed stratified fit/dev/test (50/25/25% rounded by class); thresholds,
  ranked features and role definitions fit-only. Median binary cuts; highest
  exact empirical class separation features (at most eight). All cuts for four
  features; otherwise all singleton/pair cuts plus the top-four cut; empty
  cut always included. The quartet is not a claim of an optimal four-feature
  subset.
* Exact dev Brier selects a cut; refit counts on fit+dev; query held-out once.
  All declared cuts are compared to an independent conventional materialized
  marginal histogram with identical information and estimator, not a strawman.
* Raw-feature logistic regression, random forest and MLP get the same fit+dev
  labels, held-out rows and fixed hyperparameters, but retain all original
  feature precision. They are stronger task-level rather than same-representation
  baselines. Timing includes training and inference separately (not feature
  selection or CSV loading); seven-repeat median for matched exact ledgers,
  single observational run for ML; no cross-machine runtime promise.
* Separate prequential transfer: fix Iris source dev role accuracy before
  target stream. For each other domain, train common role experts only on
  target fit; target dev unused; score each test record before revealing its
  label, then update **all** role experts and reliability counters. Cold,
  fixed source selector, warm (w=16), and conventional matched pseudo-count
  warm share exact same experts/feedback/order; no target label leakage. This
  is not a zero-shot or raw-representation transfer experiment. Fixed source
  selector does not freeze the target classifiers themselves.

### Observed evidence (local Python 3.12)

| Dataset | Test correct NRLE (matched histogram identical) | Logistic | Forest | MLP | NRLE / marginal / full-joint scalar slots |
|---|---:|---:|---:|---:|---:|
| Iris | 33/39 | 38/39 | 37/39 | 36/39 | 48 / 243 / 48 |
| Wine | 41/45 | 45/45 | 45/45 | 45/45 | 126 / 435 / 768 |
| Breast cancer | 133/143 | 138/143 | 135/143 | 139/143 | 84 / 290 / 512 |
| Digits | 234/454 | 440/454 | 440/454 | 440/454 | 420 / 1450 / 2560 |

Total 2,694 real rows; 25,020 matched held-out probability-vector checks plus
39,183 exact algebra assertions (256 rank masks, 768 two-record histories,
probability and negative transfer controls). Exact counts plus rational Brier
are frozen; observational timing and floating ML outcomes are in a
[separate measured artifact](recognition_learning_benchmark.json).
The selected cut alone could be stored more cheaply than the complete schema;
memory comparisons cover all declared future cut queries, not only a frozen
final predictor. Digits is a strong negative accuracy control: coarse cuts
discard essential information. Query latency of the marginal baseline is
lower on all four datasets; no general runtime advantage is claimed.

| Target (Iris source) | Stream n | Cold correct | Warm correct | Fixed source role | Conventional matched warm |
|---|---:|---:|---:|---:|---:|
| Wine | 45 | 37 | 39 | 39 | 39 |
| Breast cancer | 143 | 129 | 131 | 131 | 131 |
| Digits | 454 | 228 | 230 | 230 | 230 |

Observed +2 correct per target vs cold, exactly tied with ordinary pseudo-count
transfer and the fixed source role in these streams. Single deterministic
split/order, small positive gains should not be interpreted as robust statistical
superiority. The first 32-stream records per target also show +2 correct vs
cold; source-only selection happens to tie warm. No independent multi-seed
statistical validation yet.

## Replay and integration

```sh
python -m pip install -r applications/recognition_unified/learning_requirements.txt
python applications/recognition_unified/recognition_learning_replay.py
# Optional observational benchmarks; does not overwrite archived results:
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python applications/recognition_unified/recognition_learning_replay.py --benchmark
```

Use ordinary Python, not -O (assert-based exact certificate).
`RecognitionLedger` is the native integer moment backend; its typed interface
`learn, merge, counts, probabilities` is available for URE/RIA adapters.
This addition does not replace the old observation-learning, URE/RIA or
graph backends and does not yet wire an application-wide learning router.
Next: higher-information adaptive nonlinear context selection and calibrated
abstention; a retained-state expansion certificate identifying what new
observations are required when the old cut bank is insufficient.
