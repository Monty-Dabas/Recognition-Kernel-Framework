# PDRC v0.1 — Purpose-driven typed operator-network synthesis

**Current runtime continuation:** [PDRC v0.2 incremental intrinsic execution](PURPOSE_EXECUTION.md) preserves this frozen v0.1 proof and task evidence while optimizing joint image validation on the existing Network. The timing records below remain historical.

Monty · 1 January 2027 · proof and finite implementation

Pinned parent [3b8e776](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/3b8e7766fb12964720481c4ed1be9ed0fa9a6775).
This is an additive planning and proof-carrying network-selection layer over
existing URE/RIP, not a second recognition engine, a new foundational axiom,
a self-generated human goal, a theory of consciousness, or proof of AGI.

## 0. Audit: what already exists, what is different

- [N01–N06](../../operator_foundation/theory/01_NATIVE_ALGEBRA.md) already
  give lawful operator composition, exact algebra saturation, future closure
  and the distinction between a state quotient and an algebra ideal.
- [REP-1](https://github.com/Monty-Dabas/Publications/blob/d24e58540f3b3c6ac44244ce53c63d264ee8379b/papers/native-recognition-representations/REP1_COMPOSITION.md)
  and [RIP v0.2](PREPARED_REPRESENTATION.md) give prepared quotient,
  port substitution and minimum future memory. No repetition of those proofs
  as new original foundations.
- [MR-05](TYPED.md), [DNRC-1](DEMAND_NONLINEAR.md) and
  [ECC-1](compositional.py) compile demand on a supplied graph or word, not
  a cost-optimal graph chosen among alternative producers. Use existing
  MR-05 row closure for mandatory world actions and existing decoder/Kernel
  for the materialized computation ports.
- [Recognition Completion](../external_benchmarks/RECOGNITION_COMPLETION.md),
  [WG-01](../external_benchmarks/WITNESS_GUIDED_PLANNING.md),
  [WG-02](../external_benchmarks/ROBUST_DISCOVERY.md) already optimize
  observation policies over candidate-world hypotheses and nondeterministic
  reports. Do not relabel their decision-tree theorem here.
- [NIGR](INCREMENTAL_GRAPH.md) already reuses unchanged graph evidence.
  PDRC's state is a **set of materialized typed representations of one
  record**, and the selected network is an AND/OR recipe program; PDRC
  does not replace NIGR or general graph algorithms.
- Draft [RROC #22](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/22),
  [SMRC #23](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/23),
  [ROML #24](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/24)
  address recognizing operators, revising recognizers and learning operator
  algebra from responses. PDRC does not assume these drafts merged, infer
  new sensor capabilities, or claim to learn an unknown algebra.

The synthesis is to choose a concrete proof-carrying **operator network
jointly for a declared purpose**, and to reconstruct it when a declared
source port is unavailable. The finite state-search, AND/OR hypergraph
closure, relevance pruning and linear factorization are standard
mathematical and planning methods. The contribution is this scoped
integration and its precise evidence, not historical priority.

## 1. Declaration and two different kinds of operators

One fixed source record x in Q^n has a declared typed Schema. A finite
catalogue has named facts f, each a typed RIP View M_f. The actual fact
value is M_f x. Equal matrices do NOT imply interchangeable names:
different materialization contracts, access prerequisites, acquisition
costs or operational availability can distinguish them. The named fact
catalogue has at most 64 labels, 128 recipes, source width at most 32.
No eviction, mutation of x, unmodeled side effect, or concurrency.

Each recipe r declares a prerequisite set I_r, a nonempty output set
O_r, positive integer additive cost c_r and kind:

- Compute: all its output rows Y_r must factor through the stacked
  prerequisite rows X_r. URE constructs the exact coefficients D_r and
  checks D_r X_r=Y_r. It then executes the existing sparse integer
  Kernel. Thus deterministic computation never manufactures information.
- Read: an authorized external declaration supplies actual typed
  values for O_r, only once I_r has been materialized. The prerequisites
  are contract gates, not a claim that the physical measurement is
  derivable from them. Missing source returns explicit Unavailable;
  bad schema, record, conflicting data or inconsistent values refuse.

All facts held are checked for joint image consistency by the existing
decoder. This only certifies compatibility with **some** source in the
declared carrier, not physical authenticity or an independent sensor
measurement. The reader must in fact supply the same actual record.
Computed recipes check their entire declared output (including empty
input only for the zero map). Acquired facts are held in a trusted
in-process store, not authenticated proof artifacts.

A second, distinct catalogue consists of mandatory possible **world
actions** A_s, typed square linear maps. These specify futures the
purpose must recognize, not planning recipes the agent may omit.
Do not optimize away a world transition to obtain an artificially
smaller representation.

## PDRC-1 — Purpose-conditioned semantic admission

Let a target L and the mandatory world catalogue be declared. On the
unrestricted finite source, MR-05/N03 constructs the least row-space W
containing row(L) and closed under right pullback by every A_s. Its
basis Q_P satisfies L=D Q_P and Q_P A_s=D_s Q_P, and
W=span{rows of L A_w over every admitted word w}. The handwritten
proof is by induction on words and finite-dimensional rank stabilization
as in N03; this is the inherited closure, not a new primary theorem.
This version concerns an unrestricted finite carrier and no new external
input injection into world dynamics. Prepared injection uses REP-1/RIP
v0.2 separately; no silent change of contract.

Given available materialized facts S, put M_S = stacked M_f over S.
Then S is sufficient for the semantic purpose iff

    W subset row(M_S).

Necessity: if any demanded row does not factor through M_S, it does
not annihilate ker M_S; there exists h with M_S h=0 but a future
response differs between x and x+h. No decoder, however complicated,
can distinguish those two values on this unrestricted carrier.
Sufficiency: a linear factorization Q_P=C M_S exists. From actual
fact values compute z=Q_P x, evolve z by D_s and read D z.
Induction proves all future target responses. The minimum state rank
is dim W, independent of how many facts are retained by the chosen
recipe network. This is REP-1's sufficiency admission used as the
**goal test for synthesis**, rather than a preselected representation.

An alternative goal is materialization of a specified finite set G of
named output facts. That requirement is stronger/different: if the
contract demands named outputs, a mathematically sufficient alias does
not satisfy it unless an admitted recipe connects the ports. For a
semantic goal, terminal linear decoding cost is not charged in the
recipe objective; it is explicitly a sufficiency/acquisition objective,
not minimum total arithmetic. The codec supplies the decoder and the
minimum future state. A separate nonzero terminal cost must be modeled
if optimizing end-to-end compute work.

Example: target x0, mandatory coordinate swap, W has rank two rather
than rank one. Available reads x0 and x1 cost 2 each; x0+x1 costs 1.
The exact minimum acquisition cost for current x0 is 2; for its mandatory
future under swap it is 3, attained by x0 and x0+x1 (or x1 and sum).
All future responses match the original actions, even though no particular
full representation was prescribed. No learning of the world law or
physical sensor calibration has taken place.

## PDRC-2 — Purpose cone: exact selection of relevant producer alternatives

Fix a named target set G, currently materialized seed S0, and explicitly
disabled recipe labels. Backward saturation starts from G minus S0.
Whenever an enabled-catalogue recipe produces a demanded name, include
that recipe and add all its prerequisites not already in S0. Continue
until the demanded set is unchanged. Include *every* alternative
producer, not only a locally inexpensive one. At most m strict increases
for m named facts. Let the resulting recipe catalogue be C_G.

**Exact purpose-cone theorem:** if any feasible finite network exists
for G then a feasible one using only C_G exists at no greater cost.
In particular, the exact optimum cost is unchanged.

Proof. Take any executable recipe sequence and scan it in reverse.
Mark the goals not already in S0 as demanded. Whenever a recipe's
outputs meet current demand, retain it, remove its outputs from demand,
and add its prerequisites except seed facts. Otherwise discard it.
The scan is finite. Every newly demanded fact must have been supplied
by the original seed or an earlier recipe in the feasible sequence.
Thus after the scan no unfulfilled demand remains. Restoring chronological
order makes the retained subplan executable and achieves every goal.
Every retained recipe was included by backward saturation because its
output was a goal or a recursively demanded prerequisite. Positive
additive costs cannot increase upon deletion. Conversely, every plan in
C_G is a plan in the original catalogue, so the two optima coincide. QED.

The cone is conservative, not necessarily the set of individually
compulsory operators: irrelevant cycles and alternative branches may
remain. This theorem is for named materialized goals. For semantic
row-space goals the implementation conservatively keeps all recipes,
because two individually nonmatching views may jointly preserve the
target. Naively pruning by output names is unsound in that case.

## PDRC-3 — Minimum shared recognition network

Let the availability state be exactly S, a subset of the finite fact
catalogue. Recipe r gives the directed transition S -> S union O_r
if I_r subset S, and at least one new fact is added, at cost c_r.
No hidden mutable resource state is omitted. Ready compute/read
operators may be composed only through their actual typed ports.
Positive costs and monotone availability mean no optimum needs a
recipe adding no new fact. Fact labels, rather than only scalar rank,
are necessary to characterize future enabled recipes.

**Minimum network theorem.** Every feasible monotone executable network
has a realization as a path in this finite availability graph, and each
goal-reaching path describes an executable recipe program of exactly the
same declared cost. A finite DAG whose dependencies and costs obey this
contract has a topological execution order; reused materialized outputs
are paid for once. Conversely, a path yields such a dependency DAG by
choosing an earlier producer for each prerequisite (or an initial seed).
A goal reachable path of minimum additive cost therefore represents a
minimum feasible network **within the declared recipe catalogue and cost
model**. For a semantic goal, substitute the exact rank-inclusion test
of PDRC-1; the same correspondence and optimality hold. The path/state
construction is finite, with at most 2^m possible available sets;
the implementation uses ordinary Dijkstra/uniform-cost search and a
200,000 expanded-state cap, not a polynomial algorithm claim.

A forward monotone reachability closure (firing all enabled recipes)
contains every fact obtainable by any sequence, and its own rounds
are executable because prerequisites never disappear. If it does not
meet the materialized or semantic goal, FAIL is an exact infeasibility
verdict relative to the complete declared catalogue. If the search
budget is reached before an optimum is certified, HOLD is returned
without an invented answer. PASS gives the ordered recipe witness and
exact cost. The verifier independently checks prerequisites, costs,
goals and the optimum on small fixtures by exhaustive recipe subsets.

### Joint-purpose non-additivity

Let c(G|S0) be the optimum for named goals. Whenever both goals are
feasible, concatenate an optimal G1 plan with an optimal G2 plan,
omitting operations whose outputs are already available. All
prerequisites remain available, so

    max(c(G1|S0), c(G2|S0)) <= c(G1 union G2|S0)
                               <= c(G1|S0)+c(G2|S0).

The lower bound holds by restriction of the goal; the upper bound
holds by monotone composition. The inequality may be strict. For
two named scalar facts a,b, each direct acquisition costs 4; a shared
two-row read costs 5 followed by separate verified projections costing
1 each. Individual minima are 4, but the joint optimum is 7 versus 8
for the independent plans. Exhaustion of the simple alternatives
shows cost 7 is attainable and minimal; the shared read+projections
costs 6 for an individual target, hence individual optimizers do not
choose it. This is a 12.5% improvement in the specified abstract
cost, not a claim about general CPU speed or intelligence.

For a single goal the search reduces to standard costed planning
over a monotone space. Selecting optimal networks for arbitrary
catalogues may be combinatorial. No solution of P vs NP follows.

## PDRC-4 — Adaptive conditional reconstruction

If an external operation is explicitly unavailable, keep previously
validated materialized facts and mark that recipe disabled for this
session; re-solve using the current set and unchanged source identity.
Correctness of every subsequent compute follows by the same checked
factorization, and every new actual read still passes source
consistency. A finite number of distinct recipe failures can occur,
since each disables one previously available recipe, and each
successful transition increases the fact set. The exact planner
returns PASS, FAIL or HOLD on each revised declaration.

On a fixed revised catalogue the new plan has **minimum remaining
successful recipe cost**, by PDRC-3. Previously paid cost is sunk; it
does not appear in the remaining objective. There is no optimality
claim about the entire earlier online trajectory without a model of
failures. Failed attempts are not priced in this version. Invalid,
contradictory or mismatched data are rejected, not interpreted as
an unavailable recipe or a license to fabricate a source. A changed
source record needs a separately validated store. If a purpose or
world-action catalogue changes, compute the new semantic demand;
a previously sufficient representation may no longer be sufficient.
This is not ROML's unknown algebra discovery or SMRC's general
adaptive probing under uncertainty.

## 5. Exact finite and archived evidence

[Implementation](purpose_network.py) · [replay](purpose_network_replay.py) ·
[certificate](purpose_network_certificate.json) · [local benchmark](purpose_network_benchmark.json).

- 128 seeded finite catalogues / 384 goal-seed-disabled queries, 768
  cost/status comparisons (purpose-pruned and full search) against
  independent exhaustive recipe-subset feasibility. 231 feasible,
  153 infeasible queries. Verified selected execution order/cost.
- 48 independent two-dimensional semantic rank and recipe-subset
  oracle comparisons, with and without mandatory coordinate swap.
  The all-future semantic example verifies the actual response.
- Joint-purpose strict inequality, retained-state replanning, FAIL,
  budget HOLD, zero-return empty-input kernel, false-computation
  rejection, incompatible aliases, inconsistent record and missing
  actual read controls. Written proofs establish general claims,
  finite replay is regression evidence only.

### Matched planner costs

The fixed eight-coordinate catalogue models declared alternative
single, grouped and fused feature acquisition/compute recipes with
synthetic positive integer costs. These are experiment contract
units, not measured physical cost, actual economic cost or CPU time.
For 0, 4, 6 unrelated available source views, compare exactly the same
positive-cost network objective using (i) conventional full forward
uniform-cost search, (ii) the same algorithm restricted to the proved
backward purpose cone. The second is itself standard relevance-pruned
planning; this is not an advantage over an equally pruned conventional
algorithm. Timing medians of three local runs; see JSON. Exact counts:

| Unrelated views | Purpose | Cost both | Full states | Purpose-cone states |
|---:|---|---:|---:|---:|
|0| newest/change | 4 | 40 | 7 |
|0| rolling four | 18 | 892 | 754 |
|4| newest/change | 4 | 143 | 7 |
|4| rolling four | 18 | 13,818 | 754 |
|6| newest/change | 4 | 276 | 7 |
|6| rolling four | 18 | 53,121 | 754 |

Thus in the last controlled case 98.58% fewer expanded states,
the optimum unchanged. The distractors intentionally show the effect
of irrelevant materializable alternatives, not natural distribution
or scaling across all planning problems. The test is for named goals;
semantic-goal search conservatively uses the unpruned catalogue.

### Same archived source values, exact generated execution

Reuse [RIP source manifest](representation_sources.json), SHA-pinned
selected data and existing parser/chronological window checks. For
each of environment, climate, energy, financial market, supply chain,
take first and last sixteen eligible eight-observation windows
(32 distinct windows per archive; 160 in total). Construct purpose
plans for (last, latest adjacent change) and (last, sum8, last-first,
sum of last4). Both exact selected plans match conventional full
planner execution and independent direct rational arithmetic: 320
task outputs, no mismatches. The prototype's available grouped views
are **simulated declarations over archived full records**, not proven
actual read interfaces or newly measured environmental sensors.
Original archival provenance/unit/chronology limits from RIP v0.1
remain. No prediction, trading, operational, climate or physical
decision claim is made.

The generic verifier checks the typed joint image after each operation,
and is much slower here than direct raw arithmetic, which already has
the raw values and does not need a costed acquisition plan or proof
checking. Both planning time and execution time are reported separately;
neither the pruned search timing nor synthetic cost is a raw-input
speed advantage. Use direct raw arithmetic whenever it is already the
right task contract. Reuse certified plans only for the same static
catalogue and purpose; changed availability requires replanning.

    python -B -m applications.recognition_unified.purpose_network_replay --cache .representation-data
    python -OB -m applications.recognition_unified.purpose_network_replay --cache .representation-data

All old RIP evidence remains unchanged. The existing RIP CI workflow
adds this replay using the same verified archive cache. Independent
scientific peer review, actual sensor-network measurements, dynamic
world-state planning with observation uncertainty, unknown algebra
discovery and unconstrained nonlinear program synthesis are not
established. These are separate research questions.
