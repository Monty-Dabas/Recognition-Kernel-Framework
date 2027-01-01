# NRLE v0.7 — Adaptive Recognition Capacity & Sparse Demand Execution (ARCD-1–5)

Monty · 1 January 2027. Additive exact continuation of
[IEMC-1–6 / NRLE v0.6](INTRINSIC_EXPONENTIAL_MEMORY.md) at
[0561b13](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/commit/0561b1391fc2c5a4eff57e927d478c589895c450).
Preserves original model, fixed rate, frozen routing, exact probability
and previous certificate. No new foundational assumption, no RH/P vs NP
conclusion. Target is post-routing exact decision recognition with a
known finite route plan and an authorized label source. The demand reader
must actually supply authentic labels; a failed external read is not
invented as a label. Explicit read budgets return HOLD.

## 0. Mathematical audit and choice

- [IEMC-3/6](INTRINSIC_EXPONENTIAL_MEMORY.md): exact missing mass, sharp
  all-completions decision gate and query-specific normalized return weights.
  This is the engine's actual mathematical contract.
- [DNRC-1](DEMAND_NONLINEAR.md): compute only demanded future response
  features; in this specific finite affine model we can avoid materializing
  the entire query return. We do not claim its linear feature-rank
  theorem for arbitrary nonlinear encodings.
- [NIGR-1–6](INCREMENTAL_GRAPH.md), [MR-05](../../theorum/morphic_recognition/05_seam_memory_gluing.md):
  reuse invariant local information and update only affected incidence
  support. Here the graph is the explicit event-to-query incidence
  graph, not the RH operator graph or CNF separator proof format.
- [IMC](../../calculus/04-emk-connection/INTRINSIC_MEMORY_CALCULUS.md)
  and [CRF](../../calculus/04-emk-connection/COMPLEMENTARY_RECOGNITION_RETURNS.md):
  preserve ordered contributions and their residual effects. The earlier
  [native exponential](NATIVE_EXPONENTIAL_LEARNING.md) supplies the
  nonnegative rational weights. We do not evaluate extra curvature,
  circular rotations, thermodynamic entropy, or Śūnya arithmetic gates
  merely to accelerate this finite integer calculation.

Sparse row compilation, inverted indices, positional integer arithmetic,
priority queues and threshold aggregation are familiar mathematical and
algorithmic tools. The contribution is adapting them exactly to the
existing source-bound recognition contract, a sharp local stopping
condition, and the certified batch acquisition/capacity comparison.
There is no literature-wide novelty claim or hardware energy result.

## ARCD-1. Compile the unchanged exponential return once per leaf

Use v0.6 notation with 0<a<b fixed integers, r=a/b, known ordered
event indices g_i visiting leaf i, m_i=|g_i|, smoothed prior p_i,
C classes. Let s_i be the lcm of the prior denominators;
d_i=s_i b^m_i, A_i=a^m_i. Store the **integer row**

    B_i = s_i A_i p_i,
    W_(i,j) = s_i (b-a) a^(m_i-1-t) b^t
              when j is the t-th event visiting i, otherwise 0.

All entries are nonnegative integers. By NECL-3 the numerator
for that leaf is B_i + sum_j W_(i,j)e_(k_j) and
sum_c B_(i,c)+sum_j W_(i,j)=d_i. The coefficient sequence depends
only on visit count and the declared rate, not the label. Reuse
its exact integer powers for all leaves of the same visit count.
The descending list is the reversed visit sequence because
b/a>1. A lookup keyed by event is a derived index.

For query route S with no duplicate leaf, let D=lcm_(i in S)d_i,
f_i=D/d_i. Its plan is

    B_S=sum_(i in S) f_i B_i,
    W_(S,j)=sum_(i in S) f_i W_(i,j),
    D_S=|S|D.

By distributivity and the sum identity, this is exactly the
previous IEMC-6 demand_plan (including its denominator), not an
approximate interpolation. Its materialized event list is ordered
descending by W_(S,j), ascending by event ID on ties. Repeated
identical routes share the same immutable constructed plan. No
label source has been read. The row compilation, plan building,
readout and full-source comparator are timed separately. A
changed rate, prior, visit schedule or route identifies a
different input; the old compiled bank is not used as proof of a
changed one. No inferred geometry is silently cached.

For fixed row visit counts and priors, compilation uses linear
integer operations in row visits/classes plus denominator/power
cost. Query accumulation uses the sum of visited row supports;
sorting materialized distinct events costs ordinary comparison
sort. Integer bit lengths depend on m_i and lcms; these are
operation counts, not uniform unit-time bit complexity.

## ARCD-2. Lazy exact demand threshold without the full query plan

The same query denominator, prior and initial unread mass
R=D_S-sum B_S are known from the rows. At each row keep a pointer
to its descending coefficient list, skipping events already
discovered (discovery means a coefficient, NOT its label, has
been computed).

Let h_i be its next undiscovered scaled coefficient, or zero
on exhaustion. For every globally undiscovered event j,

    W_(S,j) <= U := sum_(i in S) h_i.

Proof: on each list an undiscovered event is either absent,
or occurs at or after the next undiscovered entry; its
contribution is bounded by the head. Add nonnegative bounds.
When an event j is discovered, evaluate its exact aggregate
from all queried row lookups and put it into a heap of discovered
but unread events. Maintain the exact U by the indexed head
ledger: advance only heads equal to the newly discovered event,
skipping any other already discovered IDs. Choose a largest
head for additional discovery (ties deterministic); this is a
scan heuristic, not an observation read. Every discovery
advances at least one pointer, so the total number of scanned
row entries is at most the original total.

The globally best next unread event is the heap maximum
whenever its exact mass is strictly greater than U, or U=0
(all undiscovered masses vanish). Equal weight against nonzero
U must trigger further discovery, not an arbitrary tie decision.
Once the condition holds, no unknown candidate can outrank it;
the heap's event-ID tie rule therefore returns exactly the same
event as the materialized descending order. In case of equality,
event discovery eventually exhausts the conflicting bound. By
induction, the complete sequence of released events is exactly
the materialized acquisition sequence, including ties.
After each actual label read, update the prior numerator and
unread mass and apply the IEMC-3 exact gate. Hence for any budget
and valid labels the decision, HOLD and entire acquisition trace
are identical to materialized v0.6 mass-first recognition. No
unread label has been used in weight sorting or threshold tests.

This is a demand-driven **coefficient discovery** improvement,
not a different classifier. The lazy path can require every
coefficient in a low-margin case; it can be slower than
materialization because of pointer/index/heap cost. It retains
the row payload and derived lookup indices, not a full query
weight bank. At most one discovered exact coefficient per event
is computed; integer sums, head and candidate heaps incur
their ordinary cost. On repeated routes materialization/cache
may be simpler and faster. Both modes remain available.

## ARCD-3. Joint adaptive acquisition and exact capacity

For a batch of query plans q, each has denominator D_q,
nonnegative numerator vector B_q and sparse integer weights
W_(q,e). An authenticated read at event e supplies one class
for every incident query. Let K be the set of acquired labels.
Maintain L_q=B_q+sum_(e in K)W_(q,e)e_(label(e)) and
R_q=sum_(e notin K)W_(q,e). IEMC-3 states that q is ready iff
its robust pairwise margin exceeds R_q (equality allowed
against a larger class index). This predicate is sharp for the
declared unrestricted one-hot missing labels. A PASS is stable
under additional legitimate labels: the set of completions
shrinks and already all had the same winning class.

Let A be the unsettled queries. For each unread event define

    score(e) = sum_(q in A) W_(q,e)/D_q.

It is the exact decrease in the **current active queries'**
total normalized unresolved mass caused by observing e, before
any queries retire. All terms are nonnegative. Thus selecting
a largest score is optimal for that one-step objective. No
claim of globally minimum label reads, maximal number of PASS
at every budget or optimality under unequal observation
costs follows. For equal mass, choose lower event ID.

Clear score denominators by the lcm of D_q. Use the sparse
reverse incidence list e -> [(q,W)] to update only incident
active queries; dependencies of all nonincident queries are
zero. When a query passes, subtract its coefficients from the
scores of every remaining unread event and mark it retired.
Induction on the acquisition prefix verifies each L_q,R_q,
all scores and active set. A priority heap with stale keys
rejected gives the same choice as exact full rescanning.
An event is acquired at most once. A noncertified query has a
positive still-unknown mass and therefore an available positive
score; with all authorized sources accessible, unbounded
execution terminates and matches every full exact decision.
At an explicit budget it returns the certified subset and HOLD
for the rest. The capacity curve counts certified queries at
each actual acquisition prefix, and is monotone.

**Global-optimality obstruction on the admitted rate.**
A single binary leaf with p0=(4/5,1/5), r=3/4,
two ordered labels (0,1), has prior contribution (9/20,9/80)
and missing mass 7/16. Its largest weight is 1/4 (label 1)
and earlier weight is 3/16 (label 0). Acquiring the larger
first reduces mass but leaves the gate undecided. Acquiring
the smaller first gives margin greater than all remaining
mass, hence a PASS without the larger. Largest-mass requires
two reads for this word; one read suffices with the other
order. This counter-control prevents confusing optimal mass
reduction with an omniscient minimum certificate.

Strong matched shared-acquisition comparators: recent-first
and static initial-mass priorities use identical reverse
incidence/gates, same read source, stop and budget; two
sequential shared-cache comparators apply ALL already acquired
labels to each next query before requesting fresh ones (mass
or recent order). All five policies read each event at most
once. Capacity at a given cut is re-evaluated from exactly the
prefix of authentic reads, with an independently executed
quarter-budget control. Adaptive aggregation counts duplicate
queries with multiplicity in its objective; this is intentional
request capacity, not independent statistical examples.

## ARCD-4. Strong direct integer comparator and engineering selection

The direct post-routing exact baseline reads every development
label once and accumulates the same integer rows from ARCD-1,
without demand plans or uncertainty scheduling. Even stronger, a
demanded-direct comparator reads only the union of events in routed
leaves, accumulates only those leaves and caches identical route
argmax results. This is exact by ARCD-1: omitted rows cannot enter
any query and omitted events have zero weight. It can choose
row-local denominator argmax or global common-denominator
argmax using the exact same probabilities. Compare independent
ordinary forward-integer updates, exact v0.5 update/caches,
and approximate conventional float updates separately. Do NOT
compare a lazy certificate against full probabilities and
pretend the two outputs have identical guarantees: the matched
target here is argmax, the probability agreement is verified
additionally for all full-source variants against v0.5.

Let T_A and T_F be local measured post-routing times of adaptive
batch and optimized direct exact computation, and u_A,u_F
their unique source reads. If each external read costs ell
in addition to these local timings, the modelled difference is

    T_A + u_A ell < T_F + u_F ell.

When u_A<u_F and T_A>T_F, adaptive becomes favorable in this
simple equal-cost nonoverlapped read model only for
ell > (T_A-T_F)/(u_F-u_A). This is a conditional engineering
crossover, not an external device latency measurement, not
a claim of equal asynchronous IO/energy, and not a guarantee
of future read count. When the source is cheap and local,
prefer direct exact integer rows; when observations are
costly/limited and decisions rather than full probabilities
are sufficient, choose the demand path and report HOLD.
The same compiled sparse coefficients permit either mode.

## ARCD-5. Reproducibility and negative controls

Use the same four bundled sklearn 1.8.0 datasets and v0.5/v0.6
fit-only menu, deterministic 25-tree forest and seeded shuffled
dev order. No new labels, test-label fitting or changed model.
All 681 held-out exact probability hashes match v0.5. Every lazy
query reproduces the previous mass-first acquisition trace and
its exact decision, under the full read scope. All five joint
and sequential shared policies certify all 681 decisions without
a wrong PASS; budgeted and prior-only cases can HOLD.
Local benchmarks isolate common frozen training, feature
acquisition and routing (not measured as complete application
latency); each measured comparison has three repetitions.
Medians, byte estimates, separate cache preparation, read counts
and controls appear in the benchmark and exact certificate.

| Dataset | Test queries | v0.6 plan rebuild ms | v0.6 same-route cache ms | v0.7 row compile + cached plan ms | Lazy distinct coefficients / all |
|---|---:|---:|---:|---:|---:|
| Iris | 39 | 22.72 | 4.06 | 4.67 | 66 / 255 |
| Wine | 45 | 34.52 | 19.33 | 9.62 | 389 / 841 |
| Breast Cancer | 143 | 134.49 | 65.51 | 30.69 | 1,214 / 9,407 |
| Digits | 454 | 852.20 | 802.75 | 193.04 | 10,890 / 26,722 |

Rounded local medians, sum of separately measured row compilation
and plan creation medians. The optimized exact compiled query
bank gives about 4.42x plan preparation reduction on Digits
(4.16x versus v0.6 with identical-route caching). Iris is slower
than v0.6 with the same cache. These are workload-specific local
medians, not a machine-independent speed theorem.
Lazy scans 44,812 of 178,346 row entries there, but its
heap/lookup overhead can make it slower than compiled plan
plus readout. It is an optional demand-discovery route, not an
automatic replacement. For Digits the compiled row serialized
payload is 131,196 bytes vs 490,513 bytes of distinct
materialized query plans; the row lookup/hash indices and Python
heap allocations are extra, not counted in these serialized
payload estimates. The old v0.6 archive/full-probability payloads
have a different read interface and are not overwritten. Four
repeated request copies share the same distinct routes, measured
as a cache control not independent test data.

| Dataset | Dev source labels | Adaptive joint | Recent joint | Static joint | Sequential shared mass | Sequential shared recent |
|---|---:|---:|---:|---:|---:|---:|
| Iris | 36 | 10 | 10 | 10 | 10 | 10 |
| Wine | 45 | 36 | 42 | 35 | 36 | 41 |
| Breast Cancer | 142 | 42 | 116 | 62 | 42 | 114 |
| Digits | 447 | 293 | 409 | 351 | 310 | 405 |

All columns count **unique** actual source reads until every
query is PASS. Baselines include shared caching; they are
not the repeated-per-query read counts from v0.6. Digits adaptive
uses 28.4% fewer labels than same-graph shared recent-first and
5.5% fewer than strong sequential shared mass; Wine static
wins by one read. Strongest direct integer row comparator
can be faster locally, so use the source-cost crossover rather
than claim a universal speed advantage. Digits post-routing
local components sum to about 300.39 ms for adaptive (row compile,
query plan and joint gate), versus 110.49 ms for the strongest
demanded-direct integer variant (row compile, demanded source
union, row accumulation and cached exact readout). The required
event unions are 34/36 (Iris), 45/45 (Wine), 142/142 (Breast
Cancer), 447/447 (Digits), so the demanded-direct comparator
really does read all 447 Digits labels, not gratuitous labels.
The simple additional per-read-cost crossover from ARCD-4 is
about 1.23 ms/read (447−293=154 reads saved). No real external
read latency or physical power measurement is supplied.
Inexpensive local predictions favor ordinary direct integer
accumulation. This finding governs deployment selection.

At a **shared budget of 111 of 447 Digits source labels**, the
adaptive batch gives 350/454 PASS (104 HOLD) vs 283/454 recent,
321/454 static, 214/454 sequential shared mass and 194/454
sequential recent. At the smaller budget of 44 reads the static
policy has 190 PASS vs adaptive 160: the local active-mass theorem
is NOT a proof of universal capacity dominance. All read budgets,
including 0, quarter, half, three-quarters and full source, are
reported in the certificate; no forced uncertain prediction.
No new statistical accuracy claim.

Reproduce from repository root:

    python applications/recognition_unified/adaptive_recognition_capacity_replay.py
    python -O applications/recognition_unified/adaptive_recognition_capacity_replay.py

[Code](adaptive_recognition_capacity.py) · [Replay](adaptive_recognition_capacity_replay.py) ·
[Exact certificate](adaptive_recognition_capacity_certificate.json) ·
[Benchmark](adaptive_recognition_capacity_benchmark.json).

14,220 explicit finite algebra checks: multiple reduced rates and
all 32 binary label words on a crossing two-tree source; materialized
vs lazy exact same traces at each declared budget; exact normalized
Fraction oracle versus indexed adaptive heap; all possible latent
label completions for certified batch outputs; shared cache and
negative optimality/tie/malformed input controls. The real
data replay additionally checks every model hash, coefficient plan,
same exact acquisition trace, no duplicate acquisition in joint
and sequential policies, full integer reconstruction, budgeted
decisions, comparative capacity curves and approximate float
control. General proofs above establish the scoped results,
not finite enumeration alone or a formal proof assistant.
