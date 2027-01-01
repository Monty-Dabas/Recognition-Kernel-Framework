# PDRC v0.3 — intrinsic semantic sufficiency during planning (ISSP-1–3)

Monty · 1 January 2027 · in-place continuation of [PDRC v0.2](PURPOSE_EXECUTION.md),
[purpose-driven recognition](PURPOSE_DRIVEN_RECOGNITION.md), and [RIP](REPRESENTATION_INTEROPERABILITY.md).
Reviewed parent [e3740f8](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/e3740f81089e00a507bf7b29a2530bd39119d4c3).
No geometry branch merge, new computational layer, learner, observation, cost
model, tolerance or foundational axiom. The archived predecessor certificates
are unmodified. This is an implementation and proof-preserving specialization,
not a universal performance, physical energy, or mathematical novelty claim.

## 1. Existing source contract and measured bottleneck

The [MR-05 typed closure](TYPED.md), [REP-1](https://github.com/Monty-Dabas/Publications/blob/d24e58540f3b3c6ac44244ce53c63d264ee8379b/papers/native-recognition-representations/REP1_COMPOSITION.md),
and PDRC v0.1 semantic rank criterion already establish the required all-future
row space W on the declared rational source. A materialized fact set F has
row space U_F. A semantic purpose is available exactly when W is contained
in U_F. A named fact may be missing even with equal row spaces: permissions,
recipe prerequisites and actual acquired values are distinct.

PDRC v0.2 invoked the general URE decoder for every popped semantic state
and the forward reachability cover, constructing factorization coefficients
that were immediately discarded. This is useful when a value is required,
unnecessary when only inclusion is asked. Preserve the original decoder
for actual recognized values and for compute recipes and image consistency.
The new gate uses integer row lines and residual rank without building
decoder coefficients. The declared finite carrier is the same as PDRC;
the full lambda-family, nonlinear feasible-set, arbitrary-precision cost
and physical geometry integrations are not constructed here. The identity
specialization on the existing representation leaves every output unchanged.

## ISSP-1 — Recognition of sufficient row lines

For a nonzero rational row r, clear positive denominators, divide all
integer coordinates by their positive gcd, and choose the sign giving a
positive leading nonzero entry. Call the resulting primitive line p(r).
For a zero row set p(r)=0.

For each named fact store a bitset of its distinct nonzero p(r) lines in a
fixed sorted-fact catalogue. Let sigma(F) be the union (bitwise OR) of those
bitsets, retaining no numeric observations. The rational span of the
selected primitive lines is exactly U_F: each row and its primitive
representative are nonzero rational multiples, and discarding duplicates
or zero rows does not change span. Thus equal signatures imply equal
U_F and equal answers to W subset U_F. The converse need not hold;
distinct line signatures may span the same subspace. We do not claim
a minimum or canonical encoding of the entire subspace.

Crucially, sigma is a **predicate cache key only**, not a graph-state
key. Equal-line facts can have different acquisition costs or permissions.
The Dijkstra state remains the full named-fact bitset, and all producer
alternatives survive. The negative control uses a cheap a and a scaled
alias, only the latter unlocking the required b. Merging them would
change available actions; the implementation does not merge them.

## ISSP-2 — Exact residual gate and bounded structural reuse

Maintain a forward echelon bank of integral primitive rows b with distinct,
increasing leading pivots j, with b_j nonzero. For another integral row r
and v=r_j nonzero, set g=gcd(b_j,v) and replace r by

    (b_j/g) r - (v/g) b,

then divide by the new coordinate gcd and fix leading sign if nonzero.
Each operation adds a member of the bank span and multiplies by a nonzero
rational scalar. Consequently it preserves whether the row belongs to
that span. Earlier pivot zeros are preserved because the current bank
row has zero entries before j. After all pivots, the residual belongs to
the bank span iff it is zero: any nonzero linear combination of echelon
rows has a nonzero entry at its earliest used pivot. A nonzero residual
has a fresh pivot, so insertion into the bank enlarges its span by exactly
the line of the original row. Induction proves the bank spans exactly
the selected input rows and is independent.

Process selected lines in increasing catalogue index. The highest set
bit determines the final line; deleting it gives the exact preceding
prefix signature. Reuse that immutable prefix basis or reconstruct it
by the same rule. The iterative traversal handles the full row
catalogue without recursive depth dependence. For every wanted row
w in W, its residual vanishes iff w is in U_F, proving the gate gives
the old decoder's success/failure answer. A rank-zero purpose is
trivially sufficient.

Cache at most 256 prefix bases and 1,024 inclusion answers per plan call.
Cache entries depend only on a fixed typed catalogue and the current
purpose; no prior source record, real measured value or authorization is
cached. Eviction only recomputes exact structure. At most n bank rows
of width n per entry with n<=32; integers have variable bit lengths.
The bitset can contain up to 64*64 distinct lines. The cap is therefore
an entry bound, not a fixed byte bound or a uniform integer bit-complexity
or RAM guarantee. A primitive row reduction uses at most n pivot
eliminations, each with O(n) integer-coordinate operations plus gcd;
a cold predicate may process all selected lines and W rows. Dijkstra
may still explore exponentially many named-fact states; no reduction in
its explored-state count is claimed. Full integer rebuild can outperform
LRU reuse on small/simple cases. The algorithm uses standard exact
integer elimination and memoization; its contribution is integration
into the existing recognition contract.

## ISSP-3 — Exact plan and execution preservation

For a valid frozen Network and compiled Purpose, ISSP-1/2 prove identical
completion predicates on every named-fact mask. All reachability, costs,
prerequisite tests, disabled recipes, heap ordering, tie breaks, budget
counts and state keys in Network.plan are unmodified. The forward
cover has the same result. Induct over popped queue entries: identical
frontiers and completion results produce identical successor keys and
frontiers. Thus the entire Plan (status, optimum cost, order, explored
count, cone count and missing witness) is the same, including FAIL and
budget HOLD. A caller supplying invalid manually constructed row widths
continues to FAIL rather than succeed.

Actual readout still constructs and independently checks the original
decoder. The v0.2 typed record validation, conditional read consistency,
computed-value preservation, explicit Unavailable fallback and source
authentication boundary are unchanged. Because the exact same Plan is
selected after each valid prefix and after any disabled-source change,
resolve follows the same successful/failed callback sequence and cost on
the same deterministic reader; no missing label is invented. Neither
this semantic predicate nor image consistency establishes external truth.

## 4. Verification and archive evidence

The [replay](semantic_planning_replay.py) has an independent rational
row-swap rank oracle and exhaustive small recipe-subset oracle; the
prior v0.2 decoder predicate, rational rank-only control and integer
signature/full-basis rebuild control all use the identical production
search. The changed gate is the only benchmark variable. Tests include:

- 96 seeded rational catalogues, 6,144 all-mask rank comparisons, 1,536
  old decoder comparisons, 288 whole Plan matches over three budgets,
  96 independent optimal-cost subset oracles. Mixed world actions,
  multiview/zero rows, scale aliases and disabled sources included.
- 2,341 cache pressure/eviction checks, 16 large-denominator mask checks,
  a 1,280 distinct-row catalogue, a named alias/permission counterexample,
  rank-zero and unavailable-read fallback, and exact recognized response.
- The same five SHA-pinned archive slices used by RIP/PDRC (environment,
  climate, energy, financial-market and supply-chain; no raw data vendored).
  160 eight-position windows, 320 task executions and 960 scalar readouts
  match direct arithmetic, the frozen v0.1 output digests and the exact
  selected plans of v0.2. Actual callback traces are recorded.
  The semantic plans here cost 3 vs the earlier named-port task's 4,
  and 13 vs 18 for the zero-distractor catalogue. Those are different
  obligations and the semantic savings already existed in v0.2;
  do not count them as a new planner speedup or actual monetary cost.

The [frozen certificate](semantic_planning_certificate.json) records
only deterministic results. It was verified locally with Python 3.12
normal and optimized execution, not independent peer review.
The [benchmark](semantic_planning_benchmark.json) reports three
interleaved cold per-plan samples per workload. It isolates planning;
construction, actual acquisition, compute, verification and physical
energy are not timed. Each compared arm has the same complete Plan
and explored-state count. Local timings are machine/load dependent.
The four sparse window catalogue tasks are structural fixtures used by
the actual archive pilots; the additional dense 10-row case is a synthetic
strictly diagonally dominant complete-acquisition control. All baselines
and adverse comparisons are retained. Conventional implementations can
use the same residual/cache method; no universal computational advantage.

Replay from root using the existing pinned source cache or downloads:

    python3.12 -B -m applications.recognition_unified.semantic_planning_replay --cache /tmp/rip-source
    python3.12 -OB -m applications.recognition_unified.semantic_planning_replay --cache /tmp/rip-source

Normal/optimized CI gates are additive to the existing workflow.
