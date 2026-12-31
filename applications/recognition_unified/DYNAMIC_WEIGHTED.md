# Dynamic Weighted Recognition Closure (DWC-1–5)

Author: Monty · 1 January 2027 · PNP algebra / RIA exact count.

Source continuity: [IWM-1–5](WEIGHTED_MEMORY.md), merged PR #48 at
`d3af9804cffb53f6300e48c133a42b4a96c8a440`; [ANR](ADAPTIVE_RETURN.md),
[SRB](SEMANTIC_BOUNDARY.md), [DSC](DECISION_SEAM_COMPRESSION.md).
IWM covers exact profile quotienting and graph twin modules before
the bucket phase. This development interleaves graph recognitions
with local weighted elimination; the new reduction handles any
simplicial vertex, not only leaves. Classical connections:
weighted independent-set recurrences, simplicial vertex elimination
and factor reparameterization, normalized sum-product and twin
reductions. No general novelty, polynomial bound, P vs NP, RH,
physical curvature, or universal performance claim.

## DWC-1. Context-conditioned weighted closure invariant

IWM converts the original Boolean CNF, without approximation, to
integer class-mass factors and a replayable cofactor-profile quotient.
When its exclusion-graph gate applies, each vertex has binary states
good (0) and bad (1), masses (a_i,b_i) in nonnegative integers,
and an edge forbids simultaneous bad. The original model count is

    Z = S * sum_{I independent in G} product_{i not in I} a_i
                                      * product_{i in I} b_i,

initially S=1. The invariant extends to a nonnegative rational
scalar S and nonnegative integer masses. Exact local transformations
may change S, graph, and masses; correctness means equality of
the induced partition mass for every feasible remaining external
assignment, not merely a matched total on samples.
For a nonzero integer pair keep its primitive pair
(a/g,b/g) with g=gcd(a,b), and multiply S by g. A zero pair
can stay (0,0), with no multiplier. This is exact as the pair
contributes one mass per external state. For any rational pair
(u,v), write u=A/d,v=B/d over a common positive denominator;
keep the primitive integer pair (A/g,B/g) and multiply S by g/d.
The rational factor is kept as reduced numerator/denominator.
The original unweighted count is integer; at the end the solver
requires exact integer conversion and 0<=Z<=2^n. It never rounds
a rational residual count. On zero mass the result is zero
with no witness.

A forced-good vertex (b=0) deletes itself, multiplying S by a.
A forced-bad vertex (a=0,b>0) deletes itself and all neighbors
(which must be good), multiplying S by b times the product of
neighbor good masses. A zero factor produces zero original count
irrespective of the remaining graph. These rules are exact direct
constraints on every surviving external assignment.
IWM true/false-twin contractions remain valid with the global
positive scale and primitive integer normalization.

## DWC-2. Simplicial weighted return theorem

Let v have neighbor set N, with N a clique (the empty and singleton
sets count as cliques). Write its two masses as (a,b), T=a+b>0.
In a feasible assignment to all remaining vertices, there are at
most one bad neighbor of v. The marginal at v is exactly

    M(x_N) = T if every neighbor is good,
             a if exactly one neighbor is bad.

Necessity: in the first case both v states are feasible; in the
second only good is feasible. No remaining feasible pattern with
two bad neighbors exists, because N is a clique. For fixed remaining
assignment the same multiplier is obtained by multiplying S by T,
and replacing each neighbor mass (g_i,h_i) by
(g_i, h_i * a/T). With no bad neighbor only T contributes; with
one bad neighbor the factor becomes T*(a/T)=a. Hence delete v
and its incident edges, transfer its entire marginal locally
to the neighbor masses, and preserve the exact context-conditioned
partition. For a leaf this reduces to integer transfer
(g_i*T,h_i*a) without a residual fractional coefficient. For
degree zero it is just absorption of T into the scalar.
If T=0, a zero/forced-state rule gives zero directly. All operations
are defined for nonnegative a,b, including zero, subject to T>0.
The implementation prioritizes explicit forced-state rules.

To use only integer unary weights, equivalently replace each
neighbor (g,h) by the primitive pair of (g*T,h*a) and multiply S
by its gcd/T, after the initial S*=T. If both products vanish,
use the canonical zero pair and no neighbor multiplier. The
verifier computes the rational pair (g,h*a/T) directly, takes the
LCM of denominators and primitive integer normalization, rather
than the builder's scaled integer product. The recorded normalized
updates and reduced scalar must agree exactly. No divisibility
assumption or approximate coefficient is used.

An example showing the necessity of checking adjacency:
if v has two **nonadjacent** neighbors with positive masses a,b,
its pair marginal has matrix [[a+b,a],[a,a]] on their binary
states. Its determinant is ab>0, so it is not an outer product
of two unary vectors with a global scalar. Treating it as if
the neighbors were adjacent would wrongly alter the feasible
both-bad entry. The current reduction refuses such a vertex;
the general exact bucket route handles it within budget.

## DWC-3. Dynamic closure and replay

After every successful reduction recompute current graph structure.
In each stage the finite implementation chooses, in priority order,
a forced vertex, a true/false-twin module (IWM), or a simplicial
vertex of minimum current degree. Otherwise use existing generic
weighted buckets on the remaining graph. When the IWM graph gate
is inapplicable, keep the original weighted general-factor
bucket path. Every structural step removes at least one current
vertex; the proof includes the chosen group, external neighborhood,
changed normalized masses, exact rational scale and final buckets.
Verifier checks all local gates and arithmetic, replays the
original local profile quotient by direct literal truth
evaluation and verifies the exact residual bucket count.
Zero scale needs no residual bucket proof. For positive count
the verifier reconstructs a positive assignment backwards:
forced rules restore fixed bits; a simplicial return chooses
good if it has positive mass, otherwise bad only if all
neighbors are good; twins reconstruct a positive compatible
internal pattern; the bucket history lifts positive terms.
Finally, representative lift to the original CNF is directly
checked. No original SAT witness is emitted for zero count.

All reductions leave the graph induced by a subset of its
current vertices (a contracted twin group keeps one member,
which already has the common outside neighborhood). If an initial
recognized graph admits a perfect elimination order, i.e. each
vertex has clique neighborhood among its later vertices, every
induced subgraph admits one by restricting that order. Hence every
nonempty residual graph has some simplicial vertex, and the
dynamic closure reaches empty graph or certified zero without
generic buckets, subject to resource gates. This does not require
the engine to know the order in advance. It also permits more
reductions than simplicial elimination alone. We do not claim
that all graphs admit such an order, that this greedy policy finds
an optimal reduction sequence, or that rational arithmetic bit
growth is always small.

There are at most the original quotient vertex count structural
steps; adjacency gate checks and scalar normalization are
polynomial work in the explicit graph and operand bit lengths.
The graph replay uses exact rational arithmetic; normalized
masses have a hard bit cap 16,384, scalar components 65,536 and
a conservative selected arithmetic/residual proxy cap 1,000,000.
These are finite execution limits, not a polynomial bit-size
theorem. Generic bucket limits from IWM remain.
Any exceeded resource gate returns HOLD, not UNSAT or an
uncertified model count. An integer count can be small even when
intermediate normalized ratios are not; no hidden unit-cost
arithmetic claim. The old IWM implementation is unchanged.

## DWC-4. Old obstruction eliminated — two structured nonlinear families

Use the ANR-5 four-bit mask 0x1b7d, with 10 good and 6 bad
physical states, on each vertex of a graph. Each edge constraint
OR of the two block truths is encoded by 36 width-eight clauses.
Exact IWM cofactor quotient discovers two weighted classes
(10,6) on every block in these fixtures (no supplied graph,
mask or partition).

**Private-leaf clique.** Let m centers form a clique, and attach
one private leaf to each center. Initially distinct leaves and
distinct external neighborhoods of centers prevent twin
contraction (m>=3). The old IWM performs no dynamic twin
recognition after removing leaves. At m=20 the generic weighted
bucket cannot eliminate the central clique, as its first center
requires at least 2^20 cells, exceeding 65,536.
DWC repeatedly absorbs leaves (simplicial returns) and recognizes
new twin groups as they emerge; final graph empty, no residual
bucket enumeration. Independently, the exact count is
(no bad center) 10^m 16^m + (one bad center)
m*6*10^m*16^(m-1). For m=20 this is

    1027586946672434798500249600000000000000000000.

This fixture has 40 blocks, 160 physical variables, 210 edge
factors, 7,560 clauses, 40 dynamic reductions and zero residual
buckets; actual old IWM HOLD and exact new original count and
witness replay are frozen. Nonlinear mask proof from ANR-5 also
applies: each nonisolated block's shift leaks in an incident
OR factor, and the leakage difference span contains the embedded
block direction; every strict global affine return is obstructed.

**Paired-attachment clique (sun).** Let m centers form a clique,
and attach one private satellite to each consecutive pair of
centers (cyclically), no satellite-satellite edges. For m>=4 no
initial true/false twins, and no leaves. Satellites have degree
two and their two neighbors are adjacent. Exact degree-two
simplicial transfer triggers new modules and collapses all
vertices. Conditional count:
if no center bad, all satellite states free: 10^m*16^m.
If one center bad, exactly its two adjacent satellites must
be good: m*6*10^(m+1)*16^(m-2). At m=18 (144 physical
variables, 6,804 clauses) this is

    24644850082475960958976000000000000000000.

There are 36 checked dynamic reductions, zero residual buckets,
and actual nonintegral intermediate normalization scales whose
final count is exactly integral. Old IWM HOLD at this fixture.
This verifies the degree-two theorem beyond merely applying
leaf elimination. Both families have conventional easy count
recurrences given their structure; conventional weighted
independent-set recursion is an independent matched count
baseline and no general hardness claim is made.

## DWC-5. Remaining structural obstruction

Take a 17-vertex center clique and attach a disjoint private
five-cycle to each center by one bridge edge. Use ordinary
positive binary edge CNF. Each center has its own private
neighbor so it is not simplicial and centers cannot be twins.
A five-cycle vertex has nonadjacent cycle neighbors; cycle
attachment adds another nonadjacent neighbor. Distinct cycle
open/closed neighborhoods prevent twin merges (and different
components have distinct vertex labels). All binary weights
are positive. Hence no forced, twin or simplicial reduction
is available at the initial closure. Eliminating private groups
in the generic factor route doesn't remove the center clique;
before the first central elimination all 17 central variables
remain, requiring at least 2^17 cells. The implementation
actually returns HOLD. This is a representation/budget limit,
not a computational hardness theorem: articulation-aware
weighted separator transfer can help, and is a concrete next
research target.

## Reproduction and current implementation

```sh
python -m applications.recognition_unified.dynamic_weighted_replay --verify
python -O -m applications.recognition_unified.dynamic_weighted_replay --verify
python -m applications.recognition_unified.dynamic_weighted_replay --benchmark --repeats 3
```

The frozen portable trace and source hashes cover exact original-CNF
counts (direct enumeration, IWM and RCE), all 1,024 labeled simple
five-vertex graphs, all 64 four-vertex graphs with heterogeneous
masses, 240 weighted planted simplicial contexts with pointwise
outside mass conservation, independent rational normalization,
zero-mass propagation, 80 generated graphs with perfect elimination
orders, residual C5 fallback, old IWM HOLD, both nonlinear capacity
families, tamper rejection and remaining private-cycle HOLD.
The matched benchmark measures full original count build and
verification separately for DWC and old IWM where available; RCE
on tractable smaller fixture; a conventional given-graph weighted
recursion returns the same count but does not discover the graph
from CNF or produce a general certificate. Timing is local and
not a CI threshold. The dynamic_report API supplies exact original
count and original witness, plus finite PRCL sign advisory.
No exact numerical curvature or operational authorization.
