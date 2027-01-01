# NGRE–NRLE lazy bridge: exact local innovation and demand-return columns

**Monty · 1 January 2027.** Experimental integration based on
[NRLE v0.6 main 0561b139](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/commit/0561b1391fc2c5a4eff57e927d478c589895c450)
and tested against the original
[NGRE v0.3 AGRL 3ac5411](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/3ac5411ea0bc73a68993d86b41495d4447d98322/applications/recognition_unified/NGRE_ADAPTIVE.md)
(PR #54). Neither branch is rewritten or merged. All existing v0.6
calculus modules, encoding formats, prediction semantics and archived
certificates remain unchanged. The bridge is an opt-in implementation,
not a new estimator and not a change to the default main execution path.

## Integration audit: choose the mathematics that actually applies

| Component in v0.6 | Decision |
|---|---|
| Curvature-based partition cut selection (NCLE, ANRLC) | **Integrate** AGRL-1/2 rank-one Schur specialization; exact lazy intersection moments, same candidates, ties and tree. |
| General NGRE multicut global residual solve | **Do not substitute.** Its objective is fit over a global linear feature span, not the v0.6 recursive partition forest. Test actual solver on local intercept-plus-one-cut problems instead. |
| Signed circular/hyperbolic operator and exponential affine restoration | Preserve actual v0.4/v0.5 identities. No additional matrix exponential or Schur elimination required for the already closed update. |
| IEMC-1–4 exact memory floor, lossless encoding, known-route and online tail states | Preserve. Signed/rank compression cannot erase ordered label information or invent lost routes. |
| IEMC-5/6 exact integer decision, demand acquisition | **Integrate reusable sparse return columns** with the lazy construction discipline. This is positive affine aggregation, not a Schur solve; retain exact nonnegative weights and mass gate. |

No new foundational assumptions, physical curvature claim, unrestricted UGD
arithmetic or entropy-gate hardware claim. The kernel uses standard exact
integer bitsets, population counts, cross multiplication and affine addition.
Conventional software can implement the same identities.

## LBR-1 — Exact local innovation specialization

Let U be an observed node with n>0 occurrences of integer-labelled samples,
H the class-count vector, and Y the corresponding one-hot response rows.
A candidate binary cut f has n_L=∑f, n_R=n−n_L, and left histogram L=Yᵀf.
Require both children to satisfy the unchanged NRLE minimum-size rule.

The intercept has Gram n, cross moment H and determinant n. After admitting it,
the residual cut is z=f−(n_L/n)1. Using f²=f and Yᵀ1=H:

    zᵀz = n_L n_R / n
    zᵀY = L − (n_L/n) H.

The exact scaled NGRE AGRL-2 diagonal and cross witnesses are therefore

    K_ii = n_L n_R
    B_i  = n L − n_L H.

AGRL-1 gives the decrease in empirical squared response loss

    Δ_i = ||B_i||² / (n K_ii).

Independently, NRLE's actual T48 curvature code uses left L and right
R=H−L, signed coefficient −2(n_R L−n_L R)=−2(n L−n_L H), squared numerator
4||B_i||² and denominator 4 n n_L n_R. The gain is identical after exact
cancellation. Ordinary cleared Gini/Brier gain is identical as well.
If n_L or n_R is zero, z=0 and B_i=0, hence no rank or loss improvement.

Consequently candidate gains at a fixed node can be ranked by comparing
||B_i||² K_jj with ||B_j||² K_ii; n is a common positive factor and cancels.
NRLE demands strictly positive gain, and sorted candidates with strict
replacement reproduce its smallest-index tie rule. The actual accepted
gain restores the factor n before the Fraction is accumulated. This is
exactly the original tree policy, not a novel objective.

For this **single** innovation after the intercept, every off-diagonal
K_ij is irrelevant: NRLE then recurses on the positive children and
fits each child intercept separately. Running NGRE's entire multicut
solver at every node would build/maintain unnecessary extra geometry.
The new implementation computes just the required diagonal and cross
witness. The tests use the actual pinned original NGRE LazySelector
with a read-only lazy intersection-moment provider (not a quadratic
prebuilt Gram table), and reproduce every tested candidate gain and
chosen cut. The actual generic solver is benchmarked against the
specialization at each real root.

## LBR-2 — Intersection moment realization and exact forest equivalence

Compile each admitted training occurrence as a distinct bit position.
Store binary column mask F_j and class masks C_k over these positions.
Repeated source indices remain repeated occurrences (a multiset), not a
deduplicated training set. For node mask M, obtain

    n = popcount(M)
    H_k = popcount(M & C_k)
    M_L = M & F_j
    n_L = popcount(M_L)
    L_k = popcount(M_L & C_k)
    M_R = M xor M_L.

The intersections enumerate exactly the same occurrences as the original
NumPy integer histogram. Hence LBR-1 gives identical admissibility,
gain, cut and children. The same depth-first order, RNG seed, sampled
candidate indices and stopping policy prove by induction on depth that
every node signature, class histogram, node count, candidate-check count
and exact accumulated gain is identical. The 25 original trees share
one compiled fit-only bit bank; no dev or heldout labels enter fitting.

CompiledCutBank implements this representation; its forest method
evaluates the original v0.6 tree schedule. fit_curvature_tree_lazy is the
single-tree opt-in provider. The conventional=True option on the same
bit bank runs the original T48 score with complementary counts; this
strong baseline isolates the Schur specialization from bitset encoding.
The original v0.6 NumPy T48 and independently cleared conventional gain
are also measured on the identical declared tree policy.

Costs: with n0 root occurrences, p menu columns, c classes, one shared
bit-packed bank requires at most (p+c)*ceil(n0/8) raw payload bytes,
plus arbitrary-precision integer/object metadata and temporary input
arrays. At a node, only the sampled candidate masks and c intersections
get counted, with no pairwise candidate Gram matrix. Python big-integer
operations depend on operand width, not constant time; sparse deep nodes
can still carry wide root masks. No asymptotic or hardware superiority
over optimized histograms is claimed. For small/large or sparse/dense
workloads timing may differ.

## LBR-3 — Lazy exact nonnegative demand-return columns

IEMC-6 fixes known leaf histories, initial priors π_i, rate a/b and
strictly increasing event-ID positions g_i. Let m_i be leaf visit count,
f_i=lcm(denominators of π_i), and d_i=b^m_i f_i. Define integer leaf column

    U_i = a^m_i f_i π_i,
    W_i(g_i[k]) = (b−a) a^(m_i−1−k) b^k f_i.

All entries are integers, nonnegative, and
sum U_i + sum W_i = d_i by the finite geometric sum. No discarded labels
are inferred. For query route S, let D=lcm(d_i : i in S). Original
v0.6 demand_plan is literally

    low = sum_(i in S) (D/d_i) U_i
    weight(j) = sum_(i in S) (D/d_i) W_i(j)
    denom = D * |S|.

The original code recomputes the same local exponent/denominator weights
per query. Building the column once (on first requested leaf), then
summing scaled integers by actual event identity yields identical low,
weights and denominator, including unreduced rate inputs. Sorting by
(-weight,event ID) preserves exact acquisition order. Because original
demand_recognize is reused without modification, every budget, mass- or
recent-order acquisition, exact class tie, HOLD, unread mass, and read
trace is unchanged. This follows from equality of input tuples and the
same authenticated read function, not from assuming statistical
independence or additional UGD rules.

LazyDemandCompiler(initial,pos,cap=512) snapshots the admitted plan.
A column is computed on demand and stored in bounded LRU by leaf ID.
Eviction discards only a derived column; recomputation from the
retained immutable plan is exact. Cap=0 is no cache; cap=None is
explicitly unbounded with respect to leaf-column count; eager() is
the matched same-kernel conventional precompilation comparison.
Column count is bounded, not integer byte size; the known-route source
and cache metadata/weights are additional storage. There is no
bounded-history claim for full exact probability memory, no recovery of
erased observations, and no promise that a small cache avoids thrashing.
A common weighted event is still read only once per demand query.

## Executable opt-in integration

The public providers are in ngre_nrle_lazy_bridge.py. For existing
v0.6 encoded features b, fit-only labels fy, class count c and locked fit
indices (with usual menu fitting), use:

    from ngre_nrle_lazy_bridge import CompiledCutBank, LazyDemandCompiler
    from adaptive_recognition_learning import leaves, probs
    from joint_recognition_memory import layout, signature_for
    from intrinsic_exponential_memory import positions, demand_recognize

    forest = CompiledCutBank(b, fy, c, fit).forest()
    trees = [tree for tree, stats in forest]
    ends, maps = layout(trees)
    initial = tuple(probs(n.counts) for tree in trees for n in leaves(tree))
    schedule = tuple(signature_for(trees, maps, b[i]) for i in dev)
    compiler = LazyDemandCompiler(initial, positions(schedule, len(initial)), cap=512)
    route = signature_for(trees, maps, b[test_index])
    plan = compiler.plan(route)
    winner, asked_ids, residual = demand_recognize(plan, authentic_label_read)

The exact old update_leaves, predict, archive codecs, row caches and
online tail APIs remain usable on the same forest. No new checkpoint
format or serialization of a cache as learned state is required. The
replay tests the ENTIRE pinned v0.6 trial with these two providers in
place of the original training and demand-plan functions, then compares
every archived outcome field (including horizon, storage, demand and
exact probability results). The runtime module is independent of the
old NGRE branch: the pinned NGRE source checkout is required for the
cross-branch reference test, not to execute the specialization.

## Exact reproducibility

Core tests use explicit exceptions and run with both normal and
optimized Python. 999 count cases; 1,136 generic NGRE candidate witnesses;
1,056 synthetic tree-policy comparisons; duplicate row/column and tie
cases; 6,000 literal demand-plan comparisons and 48,000 exact acquisition
trace comparisons across rates, budgets, labels, ordering and evictions;
eight negative controls and one frozen snapshot control.

Real-data: original v0.6 fit/dev/test split seed 20270101, original menus,
25 trees, parameters and all heldout records (Iris, Wine, Wisconsin
breast cancer, Digits). No model or test selection; no clinical use.
300 complete tree signature and stats comparisons (three references per
actual tree), 5,078 scalar exact probabilities, 681 literal demand plans,
4,086 exact acquisition trace checks. Actual full v0.6 outcome dictionaries
match on all four tasks. See NGRE_NRLE_BRIDGE_CERTIFICATE.json; the
source Git blob IDs are pinned. The exact read totals, probabilities,
class decisions and original IEMC memory/gate outcomes are unchanged.

Install existing pinned learning requirements; run from repository root
(path to original NGRE v0.3 checkout is explicit):

    python -m pip install -r applications/recognition_unified/learning_requirements.txt
    python -B applications/recognition_unified/ngre_nrle_bridge_replay.py --ngre-source /path/to/NGRE-v0.3/applications/recognition_unified --check
    python -OB applications/recognition_unified/ngre_nrle_bridge_replay.py --ngre-source /path/to/NGRE-v0.3/applications/recognition_unified --algebra-only

Source pins prevent silently comparing against a modified v0.6 reference
or another NGRE solver. Exact trace/check results are deterministic;
timings are local observations, not acceptance gates.

## Local matched benchmark (Python 3.12.16, sklearn 1.8.0)

All figures are median-of-three elapsed milliseconds from the final local
runs; individual runs and machines vary. Identical tree and query
semantics are checked before reporting timing. Forest measurements
include bit-bank construction but exclude common menu encoding.

| Dataset | v0.6 T48 forest | v0.6 conventional exact forest | Same-bitset T48 forest | Specialized lazy Schur forest |
|---|---:|---:|---:|---:|
| Iris | 46.442 | 52.043 | 20.263 | 10.777 |
| Wine | 116.824 | 110.243 | 53.623 | 30.536 |
| Breast cancer | 185.587 | 217.562 | 55.263 | 32.456 |
| Digits | 1036.392 | 987.916 | 567.129 | 335.920 |

Digits gives 3.09× versus the actual v0.6 learner, and 1.69× versus
the same-bitset conventional T48 score. This distinguishes the
representation gain from specialization; a conventional implementation
of the identical simplified integer score can match it. The actual
generic NGRE solver on the full Digits root with a lazy moment provider
takes 1.789 ms; one-rank local specialization (including child Node
construction) takes 0.661 ms. Both use the same already compiled root
bank and return the same cut and total gain.

| Dataset | Original v0.6 demand plan | 512-column cold | Unbounded lazy cold | Eager all-column cold |
|---|---:|---:|---:|---:|
| Iris | 30.519 | 9.566 | 8.428 | 8.704 |
| Wine | 30.544 | 8.481 | 7.769 | 10.415 |
| Breast cancer | 64.763 | 30.741 | 27.418 | 30.227 |
| Digits | 530.594 | 317.480 | 157.319 | 177.139 |

Cold includes compiler construction. Digits unbounded lazy builds 2,178
of 2,870 possible leaf columns (10,540 cached event weights) instead of
precompiling all 2,870 (11,175 weights). 512-column cache retains 5,835
event weights and evicts/recomputes 5,174 columns on this route batch;
128 columns thrash. The unbounded warm batch is 60.307 ms (8.80×
versus original plan time), but memory is extra and its source is known.
No-cache is not uniformly better, and eager baseline is close to
unbounded lazy on these datasets. These are counts, not measured heap
bytes; original exact archive byte sizes do not change.

### Full demand recognition, not just planning

Separate local median-of-three end-to-end run includes plan generation,
actual in-memory label callback(s) and the original exact mass gate.

| Dataset | Original v0.6 | 512 cold | Unbounded lazy cold | Unbounded lazy warm |
|---|---:|---:|---:|---:|
| Iris | 23.047 | 7.668 | 6.679 | 1.653 |
| Wine | 25.467 | 10.294 | 9.138 | 5.912 |
| Breast cancer | 114.600 | 43.047 | 57.222 | 40.666 |
| Digits | 1032.966 | 363.930 | 169.738 | 80.266 |

Every winner, acquired event sequence and residual mass matches.
Digits retained the original 3,970 event reads in this same
mass-first demand workload. Cold and warm speed ratios are distinct;
measurement noise is visible (e.g. bounded breast warm is slower than
cold), so do not extrapolate or combine ratios across runs.
When the full exact endpoint bank is **already** retained and
compiled, ordinary v0.6 exact integer argmax is much faster still
(e.g. 8.320 ms Digits query, plus 52.670 ms compilation in the
separate end-to-end run). That answers a different service: no
archive acquisition trace or demand-read budget. Use full exact bank
when available and appropriate; use the lazy compiler when the
demand-read contract is requested. No claim of fastest general
inference.

Benchmark JSONs record actual measurements; regenerate separately:

    python -B applications/recognition_unified/ngre_nrle_bridge_replay.py --ngre-source /path/to/NGRE-v0.3/applications/recognition_unified --benchmark
    python -B applications/recognition_unified/ngre_nrle_bridge_replay.py --ngre-source /path/to/NGRE-v0.3/applications/recognition_unified --e2e-only

The adaptive bridge never alters the v0.6 model accuracy (642/681
correct under the original frozen model), acquisition outcomes,
memory floor, or exact serialized state. The original NGRE draft and current main remain
untouched; deploy this execution path only after
review and matched workloads. Other ongoing main developments are
outside this pinned v0.6 comparison.
