# Intrinsic Weighted Recognition Memory (IWM-1–5)

Author: Monty · 1 January 2027 · PNP algebra / RIA exact counting.

Continuation of [ANR-1–5](ADAPTIVE_RETURN.md), merged PR #47 at
`ed3ccaf011d11b570c3771b84a1c7e3baff2d12b`, and earlier DSC/SRB
finite recognition. ANR's one-return count is two quotient counts;
here a single evolving integer-valued memory retains multiplicity
through successive eliminations. This is an exact finite combinatorial
construction with classical connections to sum-product variable
elimination, weighted model counting, functional cofactor
equivalence, and graph twin/module reduction. No priority claim
over these established ideas, general polynomial bound, P vs NP
or RH solution, numerical curvature value, or hardware acceleration.

## IWM-1. Intrinsic local-profile partition

Let F=AND_i f_i be a Boolean conjunction with local scope S_i, and
let B_1,...,B_m be any partition of its physical variable set.
For every block B_j and state x_B define its local recognition
profile as the vector of all cofactors

    rho_j(x_B) = ( f_i(x_B restricted to S_i, u) :
                   S_i intersects B_j, u ranges over S_i minus B_j ).

Only bits of B_j actually occurring in the scope are read.
Declare x_B equivalent to y_B iff their profiles agree.
This is an equivalence relation, even for empty profiles (unused
variables). Its classes are a canonical quotient up to names and
choice of representative. Any deterministic code that preserves
**each local factor for every outside assignment** must distinguish
two states with distinct profiles: the differing entry supplies an
explicit factor and external completion for which the code would
give the same input but a different required output. Conversely
the cofactor equality guarantees each local factor is constant
under changes of state within its class, with other blocks fixed.
Hence this is the coarsest such per-block truth-preserving
partition, or minimum number of classes for that precise contract.
It need not be minimum for the conjunction only, and does not
preserve arbitrary new observables unless they factor through it.

Let c_j be a class label, r_j(c_j) any representative, and
w_j(c_j) the number of original block states in that class.
For each original factor define g_i on incident block class
labels by evaluating f_i at the chosen representatives. Replacing
one block at a time proves the exact factor identity for any
original x: f_i(x)=g_i(rho(x)) (where rho(x) denotes the tuple
of class labels). This also proves independence of representative
choice. Each class tuple has exactly product_j w_j(c_j) physical
preimages because the blocks are disjoint. Thus

    #SAT(F) = sum_c [product_j w_j(c_j)] [product_i g_i(c)].

No assumption about satisfiability or linearity is used. Conversely
a quotient state of positive mass with all factors true yields an
original satisfying witness by lifting its representatives. An
empty quotient variable family is handled by the empty product;
a false constant factor gives count zero.

The executable auto-partitions variables by equal incidence sets
of local factor scopes, splitting large sets into at most eight
physical bits. A caller may supply any checked disjoint cover.
This is a deterministic heuristic for the partition, not a claim
to find optimal blocks. CNF clauses are grouped by complete scope
as in ANR/NZR. Each canonical clause in such a group forbids exactly
one local assignment; builder recovers its truth table by those
forbidden patterns. Verifier computes each truth entry independently
by direct signed literal evaluation. Both reconstruct exact
cofactors, class memberships, masses and quotient tables.

## IWM-2. Weighted marginal memory (multiple exact returns)

At any stage keep a finite family of nonnegative integer-valued
factors on remaining class variables. Initially these are all g_i
and unary mass factors w_j. To eliminate variable t collect exactly
the bucket K={f:t in scope(f)}; let N be the union of these scopes
minus t. Replace K by a single marginal factor

    M_N(y) = sum_{a in domain(t)} product_{f in K} f(y,a).

All other factors bypass the bucket. The finite distributive law
gives equality of total partition sums before and after replacement,
because other factors do not depend on t. Induction over any
elimination order proves exact full original model count, with
no addition of assumptions beyond the constructed quotient.
When all variables have been eliminated, the product of constant
factors is that count. For a positive result the elimination
history reconstructs one class assignment: in reverse order,
the marginal selected by the already reconstructed neighbors is
positive, so at least one term is positive. Choosing such a t and
continuing gives positive original factors. This is verified against
the original CNF after representative lift.

For a binary 0/1 conjunction the first sum yields 0,1,2 in agreement
with ANR's support-plus-double-return identity. Repeated marginals
instead retain integral fibre weights even when neither uniform
multiplicity nor unweighted count identity applies; the executable
multi-step counting route is weighted coordinate/class elimination,
not a claim that every ANR nonlinear decision return preserves count.
The verifier replays every original bucket and exact resulting
table, in the declared order, and checks the final count and lift.
No global truth enumeration is used by the general counting path.

Let d_j be current domain sizes and K_t the bucket factor count.
A table elimination costs O(K_t * product_{j in N union {t}} d_j)
integer operations times polynomial indexing work, and output memory
is product_{j in N} d_j cells. The initial local profile work is
bounded by explicit scope classifications: for b physical bits per
block and k factor arity, O(m_inc * 2^(b+k)) local truth bit work
suffices (caching often reduces this), plus the sizes of quotient
tables, where m_inc is the number of block/factor incidences.
Intermediate count integers have at most n+1 bits in this unweighted
physical model: each intermediate product/sum is a count over a
subset of disjoint eliminated block states, with remaining unary
mass factors included at most once. Graph module mass products
have the same bound. No unit-cost assumption for giant integers.
Neither small physical block size nor small class counts guarantee
small induced bucket width. Implementation bounds cells per bucket
at 65,536 and total bucket arithmetic work proxy at 2,000,000;
input caps inherit 256 variables, 8192 clauses, 512 original
scopes, arity 8. Quotient profile/table work also capped.
Excess is HOLD, never a false count or UNSAT.

## IWM-3. Weighted exclusion graph and intrinsic module contraction

A checked special case of the quotient is a graph of binary
exclusions. Ignore factors identically one; absorb unary
truth constraints into class masses. Every remaining factor must
be a pair factor with exactly one forbidden class pair, and each
vertex must have the same forbidden class in all incident factors.
Otherwise this gate does not apply and generic bucket elimination
is used. Constant false is handled by the general path.
For each vertex i, let bad class mass b_i be the mass of that class
after unary filtering and good mass a_i the sum of all remaining
classes. Isolated vertices use any chosen bad label, so their two
masses sum to the full mass. Pair factors now prohibit two adjacent
bad states; the graph count is the weighted independent-set
partition sum. Recover a physical class by choosing the bad label
or any positive-mass remaining class respectively.

Consider a vertex group U with a common external neighborhood
N, and assume the induced subgraph on U is either complete
(true twins) or empty (false twins). There is an exact two-state
module interface: none bad, or at least one bad. For complete U

    A = product_{i in U} a_i,
    B = sum_{i in U} b_i product_{j in U, j!=i} a_j.

For independent U

    A = product_{i in U} a_i,
    B = product_{i in U}(a_i+b_i) - A.

Proof: if any external neighbor is bad, every member of U must
be good, giving A. If no external neighbor is bad, the allowed
internal patterns are zero or one bad in a clique, and arbitrary
in an independent group; hence mass A+B by disjoint expansion.
Replace U by a single binary vertex of weights (A,B) with
neighbor set N. For every external pattern the same inside
partition mass is induced. This proves exact replacement even
when weights vanish. It is stronger than comparing global counts.
For clique module, the forward recurrence starts A=1,B=0 and
updates A'=Aa, B'=Ba+Ab; for independent module B'=B(a+b)+Ab.
Each is O(|U|) arithmetic operations, no division. The verifier
checks identical outside neighborhoods and complete/empty inside
edges, and recomputes B by the independent closed sum/product
formula. Then it reconstructs member binary states from positive
aggregate mass; a positive bad clique module has exactly one
bad member of positive pattern mass, and a positive bad independent
module has at least one. Reversing all modules and weighted
marginals produces the original satisfying witness when count>0.

The implementation discovers true/false twins by closed/open
neighborhood equality, iteratively contracts the largest
detected group before generic weighted bucket elimination, and
does not search general modules or interleave contractions with
marginals yet. Recognition is polynomial in the explicitly
constructed graph; repeated contractions strictly decrease its
vertex count. This is algebraic weighted graph reduction, not
a lower bound or universal optimization for all CNFs.

## IWM-4. Dense ANR obstruction: exact original count now available

Use ANR-5's explicit four-bit mask `0x1b7d` (10 accepting and
6 rejecting states), and one OR factor g(x_i) OR g(x_j) for each
edge of a graph on H disjoint physical blocks. Each edge is
encoded by 36 width-eight CNF clauses. For H>=3 and a complete
graph, distinct blocks have different incidence signatures; the
auto partition is exactly the four-bit blocks. Each incident
factor's cofactor depends only on the accepting/rejecting
value g of its block, and the outside block can be rejecting;
the two profiles are distinct. So the minimum local memory has
exactly two classes with weights 10 and 6. ANR-5 proves every
strict linear factorwise return obstructed on this full dense
physical family, and the DSC all-order width bound. ANR solved
the decision with nonlinear orbits, but its multi-step route
did not count original models.

For a complete graph the quotient admits at most one rejecting
block. The true-twin mass is exactly

    Z_H = 10^H + H * 6 * 10^(H-1).

At H=20, original 80 variables and 6,840 clauses, the engine
recognizes 20 blocks from the input (no supplied graph or mask),
contracts them into one weighted vertex, computes one final
marginal, and verifies

    Z_20 = 1300000000000000000000.

That is full #SAT, not the count of a selected decision slice.
The generic quotient without the module contract exceeds the
bucket cell cap on the same dense input. An independent
memoized conventional weighted independent-set recursion given
the graph and weights also verifies the count, and is a strong
specialized baseline. A conventional algorithm supplied those
weights and graph need not pay quotient discovery cost.

256-variable scaling controls (64 four-bit blocks, 2268 clauses):
* Path: local profiles as above. Adjacent bad states excluded,
  conventional two-state recurrence A'=10(A+B), B'=6A, starting
  at (1,0), gives 66790646232515264966236051782692716203212800000000000000000000000000000000.
  The IWM generic weighted path uses 64 small marginals.
* Star: central good permits every leaf state, central bad
  forces all leaves good; count 10*16^63+6*10^63 =
  72370055773328622139731865630429942408293740416025352524660990004945706024960.
  The leaves are false twins, contracting to one weighted vertex,
  then the remaining pair are true twins; one final marginal.

These are structured families with easy conventional weighted
counts, not general 256-variable #SAT complexity claims.
Exact original counts (including all free states) and original
witnesses are checked. No global assignment enumeration occurs
on these capacity runs.

## IWM-5. Real obstructions and boundary of the result

Fixed partition into two b-bit blocks, equality factor f(x,y)=
1 iff x=y. Each x has a distinct cofactor on y (point indicator),
so all 2^b states remain distinct in any truth-profile quotient
for that partition. Explicit b=4 example uses one full-scope
factor, 16 distinct profiles of mass one per block and count 16.
This rules out a universal profile-size reduction; a different,
larger block may of course compress it.

For a graph clique of size m with one private leaf attached to
each central vertex, no initial true/false twins exist when
m>=3. The clique vertices' distinct private-neighbor labels
distinguish their closed and open neighborhoods, and leaves
have distinct singleton neighborhoods. For m=17 the weighted
bucket engine still HOLDs, since the 17-vertex central clique
remains after eliminating private leaves and the first central
bucket requires 2^17 cells. The formula is easy by another
method: all centers good gives 2^m leaf states, exactly one
bad center gives m*2^(m-1). This is a representation/work-budget
counterexample, not hardness. Interleaving leaf-weight
absorption with renewed module recognition is a clear next
target. No universal speed or P vs NP conclusion follows.

## Reproduction, matched controls and advisory RIA result

```sh
python -m applications.recognition_unified.weighted_memory_replay --verify
python -O -m applications.recognition_unified.weighted_memory_replay --verify
python -m applications.recognition_unified.weighted_memory_replay --benchmark --repeats 3
```

The frozen portable example and exact certificate cover original
CNF direct count and existing RCE proof, manual block partitions,
per-original-assignment quotient truth, class masses, all
four-vertex graphs with heterogeneous weights, independent
module context tests including zero masses, tampered profiles,
tables, traces, counts and witnesses, width HOLD and 256-variable
controls. The benchmark compares exact count with existing RCE
build/verify on tractable sizes and generic quotient count with
module contraction disabled, plus conventional given-graph
count-only recursion (no CNF parsing or certificate generation).
The latter is faster on structured cases; no performance
threshold is placed in CI. The adapter weighted_report provides
count, original witness and advisory finite PRCL curvature sign
(positive iff SAT), not the exact weighted prime curvature or
operational action authorization.
