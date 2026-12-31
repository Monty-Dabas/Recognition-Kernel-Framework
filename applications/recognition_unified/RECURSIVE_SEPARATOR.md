# RSR-1–5 — Recursive separator recognition

Author: Monty · 1 January 2027

**Scope.** Additive exact #SAT and witness route on the existing IWM quotient and DWC
weighted exclusion-graph carrier; no change to older certificates or operational
authorization. Classical clique-separator factorization, conditional partition
functions and variable elimination are the conventional mathematical counterparts.
The engineering result is their checked recursive integration with recognition
profiles and reversible integer memory, not a claim of mathematical priority.

## RSR-1 — Exact conditional memory (arbitrary region)

Let $G=(V,E)$ be a finite undirected exclusion graph. Each vertex has state 0
(good), 1 (bad), and nonnegative integer masses $w_i(0),w_i(1)$. An admissible
configuration never has adjacent bad vertices. Define $Z(G,w)$ as the sum of
products of vertex masses over admissible configurations. IWM derives these
masses from exact local truth profiles of the original CNF; non-graph quotients
retain generic exact bucket elimination.

Take a nonempty proper region $R\subsetneq V$, and compute its **actual**
interface $B=N(R)\setminus R$; no premise about the input topology is imported.
For a fixed admissible outside assignment $x$, set
$$
 M(x_B)=\sum_{y\in\{0,1\}^R:\ y\text{ admissible},\ y_i x_j=0\ (ij\in E,\ i\in R,j\in B)}
 \prod_{i\in R}w_i(y_i).
$$
Then pointwise, the original contribution after summing internal states is
$$
 M(x_B)\prod_{i\notin R}w_i(x_i).
$$
Proof: each edge lies wholly inside, wholly outside, or across $R,B$ by the
definition of $B$. Split the finite sum by the outside assignment and factor
the exterior product. This identity holds also with zero masses and for an
empty interface. No independence assumption on the original CNF is added.

## RSR-2 — Clique-interface attenuation theorem

If the *computed* $B$ induces a clique, the only admissible boundary states
are all-good, or exactly one bad vertex. Thus only $|B|+1$ conditional
messages are needed: $M_0$ for no bad boundary, $M_j$ for just $j$ bad.
Each $M_j$ is the exact weighted count of the induced graph on $R$, with
the bad masses of neighbors of $j$ set to zero. Nonnegative masses imply
$0\le M_j\le M_0$, since this counts a subset. If $M_0=0$, every boundary
message vanishes, so the full enclosing count is zero.

Otherwise, pointwise for every admissible outside configuration,
$$
 M(x_B)=M_0\prod_{j\in B}(M_j/M_0)^{x_j},
$$
where a factor for $x_j=0$ is one even if $M_j=0$. Hence the whole region
may be removed with a single global multiplier $M_0$ and each boundary
weight pair $(a_j,b_j)$ changed to $(a_j,b_jM_j/M_0)$.
Clear denominators by forming $(a_jM_0,b_jM_j)$, divide by their gcd $g_j$
if nonzero, and multiply the global scale by $g_j/M_0$. For the zero pair,
leave the zero pair and use a unit scale factor. Exact identity holds
because both weights are zero in that case. Fractions use Python's exact
rational type. Replay independently uses rational normalization.
DWC's simplicial return is the single-vertex special case.

## RSR-3 — Recursive count and positive return

Each message is itself a smaller weighted graph problem. Apply DWC forced,
twin and simplicial reductions first; then discover a proper region separated
by an empty, singleton or adjacent-pair boundary. Recursively certify all
boundary conditions, perform RSR-2, and continue. The finite residual graph
uses exact IWM buckets. All graph nodes decrease in vertex count along any
child path; every same-level reduction removes at least one vertex. The
recursion therefore terminates mathematically; implementation budgets may
return HOLD before termination.

Induction on vertex count and the number of same-level reductions proves
exact count restoration using RSR-1/2 and the DWC and bucket identities. If
the count is positive, at each reversed separator the surviving boundary
state has a positive message, otherwise the corresponding exterior weight
would vanish. Select that child's certified positive-mass assignment;
no other exterior edges can conflict. DWC lifts forced/twin/simplicial
states, and IWM lifts original quotient classes. Verify original CNF and
full weighted witness. The result is a nonnegative integer no larger than
$2^{|v|}$ for original Boolean variables. The verifier recomputes local
profiles by literal evaluation, gates each reduction against the actual
active graph, reconstructs child weights, replays every child and exact
rational update, then verifies count and original witness. This is a
proof-carrying algorithm, not a certificate-of-general-polynomial-complexity
claim.

Discovery enumerates empty, singleton and adjacent-pair cuts; for each
candidate, connected components of the remaining graph are found by graph
traversal. It is complete for finding some disconnected remainder after
removing such a clique cut, but not for arbitrary region/ordering choices.
One full candidate pass costs O((1+|V|+|E|)(|V| log(2+|V|)+|E|)) graph operations,
not including integer arithmetic, subsequent passes, or child proofs.
The explicit implementation meters cumulative discovery vertex/edge visit proxy (12 million),
recursive nodes (1,024), existing DWC integer/scale bits, original CNF/profile
caps and per-residual IWM bucket cells/work. No uniform bound on the
recursive proof tree or the full solver's polynomial runtime is asserted.

## RSR-4 — Capacity test with matched counts

Take $m\ge3$ mutually adjacent central vertices. Attach one private
five-cycle to each center by a bridge (single), or attach consecutive core
vertices to two distinct vertices in each private cycle (pair), indices
modulo $m$. All logical states carry identical good/bad masses $a,b$.
A five-cycle has independent-set counts (1,5,5) by size, so
$A=a^5+5a^4b+5a^3b^2$. Blocking one ring vertex gives a four-vertex path:
$B=a(a^4+4a^3b+3a^2b^2)$.
A feasible core has zero or one bad vertex. Zero contributes $a^m A^m$;
one bad vertex constrains $t=1$ private ring for single attachment or
$t=2$ for pair attachment. Thus total is
$a^m A^m + m a^{m-1} b B^t A^{m-t}$.

Original-CNF recognition and independent given-graph component-cached
include/exclude counts agree with the closed form below. Small weighted
messages are also independently enumerated in the certificate:

| Topology | Variables | Clauses | DWC | RSR |
|---|---:|---:|---|---|
| 17 single (binary) | 102 | 238 | HOLD | 6,754,610,289,945,107,667 |
| 26 single (binary) | 156 | 481 | HOLD | 23,728,006,016,020,535,127,160,824,969 |
| 17 pair (binary) | 102 | 255 | HOLD | 5,050,293,036,823,522,059 |
| 26 pair (binary) | 156 | 507 | HOLD | 17,581,772,826,316,585,804,060,636,185 |
| 21 pair (2-bit nonlinear block) | 252 | 357 | HOLD | 356076873421586845970050544545183939334013269822501330011254962779507197 |
| 10 pair (4-bit nonlinear block) | 240 | 4,140 | EXACT | 197297057208736681984000000000000000000000000000000000000000000000000 |

The 252-bit case uses the two-bit mask 0b0111, good on three states and bad
on the remaining state (degree-two Boolean function). Automatic profile
construction yields 126 logical blocks. The 240-bit case uses the earlier
four-bit nonlinear mask 0x1b7d (10 good, 6 bad); it is **not** a new DWC
capacity win. For the 252-bit case: 21 pair interfaces, 64 proof graph
nodes, 225 DWC subreductions, 105 total bucket marginals (5 root marginals).
Separate nested attachment fixture has proof depth at least three. A
component-only conditional enumeration baseline would also work; given-graph
baseline does not pay CNF profile discovery and is reported separately.
Benchmark measures local build/verify separately; no universal speed or
physical energy claim. The exact certificate freezes checks, counts and
source hashes, not wall-clock timings.

## RSR-5 — Explicit falsification and next required mathematics

If two boundary vertices are **not** adjacent, all four boundary patterns
may be admissible. A unit-weight single interior vertex adjacent to both
gives message table (2,1,1,1), ordered 00,01,10,11. Its determinant
$2\cdot1-1\cdot1=1\ne0$, so no product of a scalar and two unary
factors equals this table. Reject the clique transfer gate; preserving a
coupled message is necessary. Further, build 17 central clique vertices with
17 private triangles, each triangle vertex attached to a different one of
three consecutive central vertices. Removing at most two vertices leaves
the surviving central clique connected, and every private triangle's
surviving vertices connected to at least one surviving distinct anchor
(each removed vertex can destroy at most one attachment). Hence no
separator of cardinality <=2 exists. No initial DWC reduction applies and
the bounded bucket route returns HOLD on this 68-variable graph. These are
honest limitations, not P vs NP hardness theorems.

Next target: preserve and compress non-clique conditional messages (or extend
clique width selectively), including coupled boundary factors and their
minimum exact memory. No claim of P=NP, a general SAT algorithm, or RH.

## Execution and native arithmetic boundary

Current engine represents Boolean truth, GF(2) recognition seams, exact
integer masses and rational normalization. These are software algebraic
operations, not a physical gate-energy measurement. The [published
Recognition Entropy Gates v5](https://github.com/Parveen117/Publications/blob/302a12a7bb749c0ee91bdf89fa126ff92dcd2760/papers/entropy-gates/THEORY_MAP.md)
and native UGD arithmetic are not direct execution backends of RSR.
A future backend must preserve the exact interface table and weights,
including zero, sign and witness returns, then be compared to the existing
integer/rational backend on matched inputs and outputs. No benefit is
assumed merely from a new representation.

Replay:
```sh
python -m applications.recognition_unified.recursive_separator_replay --verify
python -O -m applications.recognition_unified.recursive_separator_replay --verify
python -m applications.recognition_unified.recursive_separator_replay --benchmark --repeats 3
```

Source: [DWC](DYNAMIC_WEIGHTED.md), [IWM](WEIGHTED_MEMORY.md),
[decision seams](DECISION_SEAM_COMPRESSION.md). RIA advisory entry:
`recursive_report` returns verified SAT/UNSAT, model count, exact witness
and bounded prime label when available; no change to actual Riemann
prime–Gamma or deployment gates.
