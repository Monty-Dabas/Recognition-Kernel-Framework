# NIGR-1–6 — Native incremental graph recognition

Author: Monty · 1 January 2027

**Development goal:** retain valid recognition of an unchanged region rather
than perform the same search and conditional proof repeatedly. This is an
additive exact execution route of [RSR](RECURSIVE_SEPARATOR.md); its proof
format, independent verifier and old certificates are unchanged. The new
indexed verifier independently replays each distinct small certificate
inside one verification call. It does not trust the solver's cache.

## Native source map and mathematical scope

- RH [metric-graph boundary quotient, Stage 3C](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/b2a065ec7e862ce5f04a532e053f4e5a63d8c99b/theorum/35_native_metric_graph_boundary_pairing.md)
  and [graph-null adapter, Stage 3D](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/b2a065ec7e862ce5f04a532e053f4e5a63d8c99b/theorum/36_native_prime_gamma_debt_source_adapter.md):
  equality modulo an observation-kernel is enough for the boundary
  functional. Those are **operator graphs**, not finite adjacency graphs.
  NIGR-1 constructs the corresponding finite response quotient explicitly.
- [RCG-1–7](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/cut-recognition-generated-change/THEOREM.md):
  a retained recognition projector changes only on its exact innovation
  support. NIGR-2 uses an explicit finite dependency support for edits.
  Arbitrary graph edits need not be monotone partition refinements; no
  RCG orthogonality assertion about such edits is imported.
- [MR-05](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/b2a065ec7e862ce5f04a532e053f4e5a63d8c99b/theorum/morphic_recognition/05_seam_memory_gluing.md):
  compatible, future-complete linear quotient memory on typed edges.
  NIGR-1/3 derive the finite weighted, possibly nonlinear region analogue
  directly using complete boundary responses, not an assumed extension of
  the linear theorem.
- [IWM](WEIGHTED_MEMORY.md), [DWC](DYNAMIC_WEIGHTED.md),
  [RSR](RECURSIVE_SEPARATOR.md): exact CNF profile masses, exclusion-graph
  gates, weighted returns, original witness and residual bucket certificates.

Classical separator decomposition, DFS lowlink, memoization, finite
partition functions and exact proof transport are established mathematics.
The development is the source-mapped recognition integration and the measured
reduction in repeated search. Neither RH nor P vs NP is solved by this route.

## NIGR-1 — Exact boundary-null recognition quotient

For the finite RSR exclusion graph with nonnegative integer unary masses,
fix a proper nonempty region R and its actual interface B=N(R)\R. For
each admissible assignment x_B, let M_R(x_B) be its conditional partition
function. RSR-1 proves that after eliminating R the full weighted count is

$$Z = \sum_{x\ \mathrm{admissible\ outside}} M_R(x_B) \prod_{i\notin R}w_i(x_i).$$

Define the finite boundary response map on the vector space of signed
rational interior configuration weights by summing the weights of exactly
the compatible interior assignments for each admissible marked boundary
state. Two interiors (or signed ledgers in a common presentation) are
recognition-equivalent when their boundary response vectors agree, with
the same marked interface. Their difference is in the kernel of this
linear response map. The assertion concerns this finite linearization of
weights; the original physical-bit constraints may be nonlinear.

**Theorem.** Equality of the two boundary response vectors is necessary
and sufficient for equality of the resulting count in every exterior
weighted context compatible with the common boundary graph.

**Proof.** Sufficiency is the displayed exterior sum, term by term.
For necessity, fix any admissible boundary assignment. Give its selected
boundary state weight 1 and the other state weight 0 at each boundary
vertex, and pin every other exterior vertex to good by masses (1,0).
This exterior configuration is admissible and has weight 1, so the
resulting count equals precisely that boundary coordinate. Equality in
all contexts forces that coordinate to agree. Consequently every
difference invisible to all exterior contexts is in the kernel just
defined. The quotient of the interior ledger by that kernel is isomorphic
to the range of the response map. Any linear read sufficient for every
exterior context has kernel contained in this kernel and thus rank at
least the response rank. The boundary response attains the rank (after
choosing a basis). This is a minimum *linear* context-complete record,
not a claim of minimum bit encoding or universal compression.

For a clique B, only |B|+1 admissible states occur, and RSR-2 absorbs their
exact messages into unary weights and global scale. No exterior context
can observe a difference in the interior that is boundary-null. This
finite quotient is the operative counterpart of the RH graph-null seam
and MR-05 context-complete retained memory. It is not an identification
of the respective carriers or their source signs.

## NIGR-2 — Exact edit-support and invalidation theorem

For a fixed marked R define the structural dependency record to consist
of R's vertex membership, **all** incident edges (including the distinction
of absence/presence of a new cross-edge), and the edges inside its actual
interface B needed to check the clique gate. Its numerical record consists
of the induced graph on R, the weights on R, and for each marked boundary
state the set of R vertices forced good.

**Theorem.** An edit outside these dependencies preserves the applicable
region, its boundary gate and every conditional response. In particular,
a change to outside weights alone cannot change the conditional messages
of R. It can of course change the enclosing count, and the RSR exterior
transfer must use the *new* outside weights. If a required dependency
changes, the old region may still be valid or have the same response, but
reuse is not justified by the support test alone.

**Proof.** The actual interface depends only on incident edges. Its
clique condition depends on the edges inside B. For fixed boundary
state, the allowed interior assignments are exactly the independent sets
of the induced internal graph with the stated forced-good restriction;
their weights depend only on the masses on R. Thus all inputs to the
finite sum in NIGR-1 remain identical. If a cross-edge appears or a
boundary-clique edge disappears, the gate may fail. If an interior
weight or edge changes, at least the numerical input changes. Testing
equality of the actual resulting record is sufficient even when no
trusted edit list is supplied. A changed record need not imply a
different count; the implementation conservatively recomputes or
finds a different exact cache key.

The retained innovation support is explicitly the set of changed
dependency coordinates. Its complement needs no numerical recomputation
provided the stored response was exact. This is the finite edit-support
specialization motivated by RCG, with an elementary direct proof;
no assertion that arbitrary updates have the same rank-increasing
projection or intrinsic time law as the RCG carrier.

The implementation never assumes guessed candidates survive edits.
It rechecks R's membership, its *actual* B and the clique gate, and
applies the inherited RSR transfer, including zero mass. Hints whose
region IDs refer to different quotient blocks after an edit are harmless
because they are only proposals. The original CNF profile is reused
only for a type-checked, identical canonical input and partition;
it is recomputed on a genuinely changed CNF.

## NIGR-3 — Exact relabeling and within-region proof reuse

For a conditioned internal problem with vertices i_0 < ... < i_(n-1),
record its exact sorted adjacency lists in positions 0,...,n-1 and
its ordered pairs of nonnegative integer masses (including every
forced-zero bad mass). This is an **order-preserving normal form**,
not a general graph-isomorphism or equality-of-counts oracle.

**Theorem.** Equal records have a weight- and adjacency-preserving
bijection. Their counts and positive-mass witnesses correspond, and
an RSR proof of one transports to a proof of the other by the order
preserving relabeling.

**Proof.** The ordered bijection sends each admissible assignment to
one of the same weight, so the finite partition functions agree.
The relabeling preserves every RSR gate (membership, adjacency, clique,
twin module, forced weight), all arithmetic values, the conditional
boundary ordering, each marginal scope ordering, and witness
compatibility. Induct over the reduction steps and recursive child
proofs. All numerical identities remain identical, and the sorted
labels and scopes remain sorted. The transported proof therefore
replays with the frozen verifier. A changed *effective* weight or
internal edge changes the exact key unless the ordered normalized
data coincide; a cache hit does not rely on a hash equality alone.

The bounded solver memo stores only exact completed proofs for internal
regions of at most eight vertices. It remaps the proof including child
steps, marginals and witness, never just the word "SAT" or the count.
No root answer is cached. Same root input can retain its exact profile
and previously discovered region hints; edited input must pass the
new profile and each refreshed boundary gate. Expanded proof nodes
are charged even for a reused subtree.

## NIGR-4 — Batch and lowlink discovery, with unchanged RSR gates

Discovery attempts retained small region hints first, as allowed by
NIGR-2. A degree-band partition proposes several regions at once:
remove the high-degree band at the largest degree gap (only if the
gap is at least two), take connected components of the remainder,
and check each actual interface. This is a heuristic to propose
candidates, **not** an assumed property of the input or a reason to
accept a transfer. Any valid region passes the same RSR gate.

For completeness of discovery of proper disconnected remainders with
boundary cardinality <=2, use the following exact fallback:

1. If disconnected, take a component.
2. In a connected graph find articulation vertices via DFS lowlink.
3. If no articulation vertex exists, G-u stays connected for every
   vertex u (except the trivial empty case). An adjacent pair u,v
   disconnects the remainder iff v is an articulation of G-u.

To justify lowlink, in an undirected DFS every non-tree edge from a
descendant can reach only an ancestor (otherwise the endpoint would
have been visited within the earlier DFS subtree). For a non-root u,
a child subtree separates from the earlier ancestors after removing u
exactly when it has no edge to an ancestor strictly before u, that is,
its minimum reachable discovery index is >= the index of u. A DFS
root separates its child subtrees exactly when it has at least two.
The recursive lowlink update takes the minimum of the child's lowlink
and all visited non-parent neighbor indices, proving the criterion
by postorder induction. Apply this to each G-u. Adjacent-pair testing
then uses the actual component and actual clique boundary. No
claim is made for larger or arbitrary nonclique cuts.

One full fallback discovery costs O(n(n+m+n log n)) primitive graph
operations for n vertices and m edges, including deterministic sorting;
it replaces testing every edge by a new whole-component scan.
This is per pass, not a bound for every recursive solve. Retained
hints use only membership and actual interface checks. The existing
RSR scan budget, arithmetic bounds, residual bucket caps, and 1,024
expanded proof graph nodes remain in force; at most 512 region hints
and 256 cached small child proofs are retained. If an alternative
ordering encounters HOLD, a fresh frozen RSR attempt preserves its
previous coverage. Both routes may still HOLD. Fallback can increase
total work; its separate scan proxy is recorded.

## NIGR-5 — Fresh independent indexed verification

The unchanged RSR verifier is always available and accepts each
produced proof with no solver memory. The new verifier starts an empty
private cache **on every call**, independently reconstructs the
original quotient from literal truth, rechecks each exact RSR step
using its rational replay, and replays every distinct small conditional
proof with the frozen RSR verifier.

A repeated child is reused only on the same complete normalized
weighted-graph input AND if its entire typed proof is identical to
the order-preserving transport of the independently verified proof.
Type-exact equality traverses the finite tuple/dataclass payload,
including count, scale, updates, marginals, and witness (bool is not
accepted as an integer alias for a cache hit). If unequal, replay it
rather than accept the cache. The root always replays, including the
original signed CNF witness.

**Proof of soundness.** Induct in computation order. Newly verified
children are exact by RSR; reused children are exact by NIGR-3 and
type-exact identity with such a proof. At the parent, the interface
gate and rational transfer are independently recomputed from these
child counts, and residual marginals are verified. RSR-1–3 give
the exact parent count and witness. Induction reaches the root.
The unchanged verifier is an independently executed regression
control. Expanded proof nodes, rather than cache misses alone,
are still subject to the original cap.

## NIGR-6 — Exact evidence, changed-input and performance contract

On the 252-variable / 357-clause nonlinear two-bit family (126 logical
vertices), the old RSR uses 1,701 discovery visits and a 776,033
vertex/edge-visit proxy. The cold NIGR run uses nine discovery visits
and proxy 1,785, plus 42 local region checks; it executes four fresh
graph proof nodes instead of 64 expanded nodes (60 cache hits, three
distinct cached child inputs). The warm same-input run uses zero
whole-graph discovery visits, 21 local region checks and 63 cache
hits; root computation still occurs. Fresh indexed verification
independently verifies three small child inputs and the root, reusing
60 child proofs. The expanded certificate remains 64 nodes, not
four: materialized proof size is not claimed to shrink.

All five previous RSR capacity wins remain exact; the 156-variable
paired case uses 2,496 old discovery visits versus nine cold.
An actual CNF edit adds a positive unit literal on one internal
two-bit block, changing its good/bad counts from (3,1) to (1,1).
A fixed original partition is used for both edited baselines. The
new count is
158344017859496742100374144680564245704865703158682744569612677804586269,
not the old 72-digit count. The retained-input run recomputes the
original quotient (0 profile hits), revalidates 21 region hints,
uses 60 exact child hits, three misses and seven discovery visits
versus six misses and 16 discovery visits for cold edited NIGR.
A separate genuine topology edit links two formerly private
regions; stale candidate gates are rechecked.

The frozen certificate covers 1,024 labeled five-vertex graphs,
6,144 articulation comparisons, 520 general CNFs, 220 weighted
relabelings with edge and weight invalidation, delta context tests,
capacity, changed input, fallback and tamper controls. The independent
old RSR and indexed verifiers both agree. The old 68-variable
three-vertex-interface obstruction remains HOLD.

The benchmark JSON records local five-repeat interleaved medians for old RSR build and
verify, cold and warm NIGR build, both verifiers, a conventional
component-cached include/exclude counter on the **same original CNF
after the same quotient**, and the stronger given-graph count-only
control. Count-only controls do not build/replay a proof. Warm
measurement excludes the explicitly primed old computation; the
changed-CNF timing includes reconstruction of the new profile.
Local pilot (ms; sums of stage medians, not a single end-to-end quantile):

| Input | RSR build | NIGR cold build | NIGR warm/retained build | RSR verify | NIGR indexed verify | Shared-quotient conventional count only | Given graph count only |
|---|---:|---:|---:|---:|---:|---:|---:|
| 156-variable paired | 171.37 | 18.14 | 7.53 | 43.65 | 24.36 | 16.60 | 3.22 |
| 252-variable nonlinear | 98.56 | 20.46 | 5.06 | 37.40 | 25.71 | 15.72 | 2.68 |
| 252-variable changed CNF | 101.45 | 20.72 | 17.08 | 39.47 | 28.88 | 15.53 | 2.83 |

Cold build speedup against RSR: 9.45x (156) and 4.82x (252).
Build plus indexed verification: 5.06x and 2.94x using the sum of
stage medians. Retained edited build 5.94x vs old RSR and 1.21x vs
cold edited NIGR, excluding the priming cost. The 12-variable case
lost against RSR cold build, and the 240-variable nonlinear case was
essentially tied on build plus verification (large literal-replay cost).
Given-graph count-only remains faster; same-CNF count-only also wins
on these three larger fixtures. No universal runtime or novelty claim.

No whole-answer caching, no timing in the exact certificate,
no energy or universal runtime claim. Small cases may favor old
RSR or conventional solvers. The conventional graph count route
is not claimed to be historically derived from this programme.

No UGD arithmetic or physical entropic logic backend is added here;
the measured bottleneck was redundant graph search, not arithmetic.
Next: coupled non-clique message memory, followed by genuinely
matched native-arithmetic/entropy-gate backends.

Replay (Python 3.12):

    python -m applications.recognition_unified.incremental_graph_replay --verify
    python -O -m applications.recognition_unified.incremental_graph_replay --verify
    python -m applications.recognition_unified.incremental_graph_replay --benchmark --repeats 5

RIA advisory: incremental_report returns a verified SAT/UNSAT flag, count,
original witness, and bounded prime label when appropriate. It makes no
claim about the actual RH prime–Gamma source or operational authorization.
