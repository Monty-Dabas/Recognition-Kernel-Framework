# Adaptive Nonlinear Semantic Return (ANR-1–5)

Author: Monty · 1 January 2027 · PNP algebra / RIA decision support.

Source continuity: [SRB-1–5](SEMANTIC_BOUNDARY.md), merged PR #46
at `d4ebeaf93d8f6677e59cdd97431d0438dd04907a`;
[DSC](DECISION_SEAM_COMPRESSION.md) and [NZR](NATIVE_ZERO_RECOGNITION.md).
The affine leakage obstruction is not discarded. Instead the return
uses a nonlinear, state-dependent selector on a translation orbit.
This is an exact finite Boolean result, related to classical
existential Boolean elimination (Davis–Putnam resolution / variable
projection), Boolean cofactoring and polynomial interpolation.
No priority claim, generic speed claim, physical EMK curvature,
Riemann prime–Gamma identity or Millennium problem solution.

## ANR-1. Native orbit and necessary/sufficient compatibility

Let X=GF(2)^n with a conjunction of local predicates F=AND_i f_i.
Let h be a nonzero direction and a a linear anchor with a(h)=1.
The quotient Y=ker(a) has dimension n-1. Every x is uniquely
y+t h, y in Y, t in GF(2); t=a(x), y=x+t h. Thus each orbit contains
exactly two points and can be represented without duplication.
For any affine source the identical construction uses its homogeneous
direction and an affine section. The execution adapter here implements
the full original Boolean cube (affine constraints may remain in CNF);
it takes a coordinate anchor at a pivot j whose h_j=1. It supports
noncoordinate shifts at one-step compilation, not yet general affine
anchors in the executable search.

For a local factor at y define its allowed return set
A_i(y)={t in {0,1}: f_i(y+t h)=1}.
Let U_i denote A_i nonempty, D_i^0 denote A_i={0}, D_i^1 denote
A_i={1}, and B_i denote A_i={0,1}. Define

    D^0 = OR_i D_i^0,  D^1 = OR_i D_i^1,
    C = D^0 AND D^1.

A selector s:Y->{0,1} that preserves all individually satisfied factors
from both points of each orbit exists iff C is identically false.
Necessity: if any factor uniquely demands 0 and another uniquely
demands 1, a common return would destroy one of the satisfied factors.
Sufficiency: choose s=1 on D^1 and 0 elsewhere. A factor true on both
accepts either, a factor true nowhere makes no preservation demand,
and every uniquely satisfied factor receives its demanded value.
The map R(x)=y+s(y)h is idempotent, retracts onto its graph, and
preserves the conjunction's SAT decision. Its graph need not be affine.
This is compatible with SRB-2, which only classified linear anchors.

## ANR-2. Exact negative conflict cut (unconditional decision identity)

Even if C is nonempty, an orbit satisfies F at some representative
iff **every factor has at least one return and no opposite demands
occur**. This is exactly intersection_i A_i(y) nonempty.
Equivalently the support formula and double-return formula are

    Q(y) = (AND_i U_i(y)) AND NOT C(y),
    B(y) = AND_i B_i(y).

Proof of Q: if a common t exists, each A_i is nonempty and no pair
of singleton sets demand opposite t. Conversely if all sets are
nonempty and no opposite singleton demands exist, choose t=1 if
any D^1, else 0. Every factor accepts it. An empty A_i or conflicting
demands makes both F(y),F(y+h) false; these are exact rejected orbits,
not an assumption that conflicting systems do not exist.
Thus SAT(F) iff SAT(Q). For any satisfying quotient witness y,
choose t=0 if all original factors at y pass, otherwise 1; Q ensures
that some t works. This is an adaptive nonlinear selector on the
viable orbit space. On nonviable orbits no factorwise-safe return
is claimed.

For a concrete control, (x OR a) AND (NOT x OR b) projected along x
has Q=(a OR b), B=(a AND b). The opposite-demand guard forbids
(a,b)=(0,0). This is the conventional resolution of the two clauses,
so no novelty over existential variable elimination is asserted.

### Symbolic construction without global 2^n enumeration

A factor on scope S sees only y restricted to S minus the pivot,
and the fixed local shift h restricted to S. Evaluate both truth
tables, at most 2^k local quotient values for arity bound k.
If the direction does not touch S, the original factor is unchanged.
A U or B rejection pattern is encoded as one forbidding CNF clause
on the local quotient scope. Each D singleton predicate is a union
of local assignment cylinders. An opposite-demand pair of cylinders
has nonempty intersection iff they agree on their shared coordinates;
the intersection is precisely the joined assignment on the union
scope. Emit a forbidding CNF clause for each compatible opposite pair.
This checks all possible conflicts without global enumeration.

An exact support/both compilation uses O(poly(N) * (m 2^k +
(m 2^k)^2)) bit work and polynomial-size clauses per pattern pair,
where m is the original factor count and N input length. Invariant
clauses are copied, identical demand cylinders deduplicated. Per-step
width may grow to 2k, and repeated elimination can cause exponential
formula growth. This is not a polynomial bound for arbitrary SAT.
The implementation caps input/output arity at 8, factor count at 512,
clauses at 8192 and opposite pattern pair checks at 2,000,000.
Exceeding a cap yields HOLD for that direction. The adaptive solver
tries the first eight active coordinate directions, at most 64 accepted
returns; if none succeeds or the step budget is exhausted it tries
DSC on the residual. It never treats HOLD as UNSAT. Arbitrary supported
noncoordinate shifts are available in the one-step API, not searched
by the adaptive solver. General optimized variable-order search
is not included.

## ANR-3. Complementary memory and exact one-return counting

The fiber multiplicity is

    F(y)+F(y+h) = 1_Q(y) + 1_B(y).

If neither return satisfies F, both sides vanish; if exactly one
satisfies, Q true B false gives 1; if both satisfy, Q and B true
give 2. Since the orbits partition X, sum the identity to get

    #SAT(F) = #SAT(Q) + #SAT(B).

This explicitly restores the lost complementary return information
from a decision-only cut. No multiplication by a uniform factor is
valid unless the multiplicity is uniform. The exact one-step count
adapter compiles Q and B and uses the existing DSC exact count proof
for each. Its verifier independently replays both projections and
both counts. Example: the four-bit obstruction in ANR-5 has
10 models, separated into 7 viable orbits and 3 double-return orbits
along the first coordinate. The previous SRB decision-only API
and original DSC count API remain unchanged. The adaptive multi-step
pipeline is **decision-only**; repeatedly applying the count identity
can branch into two count problems and does not prove a fast general
#SAT algorithm or permit using the final support count alone.
Recover witnesses by going backwards through each checked quotient;
each successive lifted witness satisfies the corresponding input CNF,
so induction returns an original witness. UNSAT is certified by
exact support equivalence and residual proof.

## ANR-4. Exact minimum nonlinear selector degree

For a small quotient of d bits, let P_0,P_1 denote points where only
the corresponding original conjunction branch satisfies. On viable
orbits these partial labels are necessarily disjoint; elsewhere a
selector is free. Write a Boolean algebraic normal form

    s(y)=sum_{|S|<=r} c_S product_{j in S} y_j over GF(2).

A selector of degree at most r exists iff the finite linear system
of its evaluations on P_0 union P_1 with prescribed labels is
consistent. Necessity is direct evaluation. Sufficiency uses any
coefficient solution; free labels need not be matched. At r=d,
all Boolean functions have a multilinear representation: the
evaluation matrix of squarefree monomials on Boolean points, indexed
by subset inclusion and in any linear extension of inclusion, is
triangular with unit diagonal. Thus checking increasing degree and
exact inconsistency of preceding systems gives minimum degree.
The diagnostic enumerates the quotient truth points with a hard cap
of eight quotient bits and uses exact GF(2) elimination; this
exponential diagnostic is not part of the production projection.
Degree<=1 gives an affine graph, exactly a linear-anchor return for
a single factor (a linear form t plus a linear form on quotient
coordinates equals a constant). Therefore a strict SRB obstruction
on a single factor means no degree<=1 graph. This supplies an exact
distinction between affine and nonlinear returns.

For the published SRB six-bit mask `0x99cbb003411fbd2a`, all 63
directions were obstructed for linear anchors; minimum degree is
2 for 37 directions and 3 for 26 (pivot is the first active coordinate
of each direction). For the new four-bit mask `0x1b7d`, all 15
directions require minimum degree 2. Every generated polynomial is
checked on all its viable orbit points, and all direction-wise
support and both-return counts independently match the mask count.
The exact inconsistent lower-degree systems are checked by elimination
rather than a claim about learned models.

## ANR-5. Dense separation beyond SRB and DSC

Let g be the four-bit local truth mask `0x1b7d`, indexing integers
from the least significant bit. There are 10 true points:
0,2,3,4,5,6,8,9,11,12. Its true set has full affine hull. For each
nonzero shift u in GF(2)^4, the leakage L_u has four points, with
difference span of rank 3 containing u (exact finite replay for all
15 directions). So g has no nonzero truth period, and SRB-2
certifies no strict linear return even with arbitrary anchor weight.
For every coordinate, projection of the true set after eliminating
that coordinate has 7 of 8 points; eliminating any second
coordinate yields all 4 possible projected points (12 checked
ordered pairs).

Take H>=2 independent four-bit blocks, and for every pair i<j
place f_ij=g(x_i) OR g(x_j). The full CNF uses 36 clauses per
edge (6 false states in each block). Each factor has full affine
hull: with the other block fixed true, its entire block may vary.
Every nonzero shift of a pair scope has leakage: if u_i is nonzero,
choose a leaking allowed x_i and choose x_j such that
g(x_j+u_j)=0, possible since g is not constant true. Then f_ij
changes true to false. Therefore exact local truth row space is
all eight coordinates; the global quotient rank is 4H.

**No strict affine return for any nonzero global shift.** Let h
split into block shifts u_i. For each nonzero u_i choose any
j != i and fix x_j with g(x_j+u_j)=0; fix all remaining blocks.
All x_i in L_{u_i} now yield leakage of f_ij. Differences of
these global points contain the embedded D_{u_i}, hence contain
the embedded u_i. Union of factor leakage spans contains each
nonzero embedded u_i, and therefore contains their sum h.
By SRB-2 no factorwise-safe strict linear return exists on this
full affine source, for *any* direction. Since each factor has
full affine hull NZR does not first add any affine rows. This
obstruction does not assert that no other preprocessing can help.

**DSC obstruction.** On any binary factor decomposition, the
complete-graph boundary argument in DSC-5 gives an edge cut with
shared vertex count w0 satisfying 3 w0(w0-1)>=H(H-1). Each shared
vertex contributes all four independent coordinates, so seam rank
>=4 w0. E.g. at H=20, w0>=12, seam rank>=48, exceeding the cap 12.
At H=8 the old DSC HOLD is exercised directly. No exponential
universal SAT lower bound follows.

**Nonlinear solution.** Eliminate the first coordinate of one block.
Every touching factor demands the same branch whenever the other
block is false and exactly one block-return satisfies g; other
factors are invariant. Opposite demands on a shared quotient point
cannot occur (they would demand opposite singleton values of the
same block function). Therefore the pair guard is empty. The new
factor is OR with existential projection of g on the remaining
block coordinates. After eliminating a second coordinate that local
projection becomes identically true, deleting all its incident
edges. Repeat for H-1 blocks. With the original sorted coordinate
order the implementation accepts precisely 2(H-1) returns and
reaches an empty CNF (the remaining block and free coordinates are
unconstrained). Witness reconstruction and the exact residual DSC
support proof certify original SAT. This family has ordinary easy
SAT witnesses (e.g. all zero); conventional DPLL is a fair separate
decision baseline and no claim of hard instances is made. The
advantage is in extending the framework's representational capacity
beyond the proven SRB/DSC gates, not in surpassing all algorithms.

At H=20 the controlled case is 80 variables, 190 factors, 6,840
clauses, 38 cuts and final seam/global recognition rank zero. All
38 cuts have zero compatible opposite-demand pattern pairs; none
requires exhaustive global assignment search. Exact certificates
also include nonempty conflict guards, noncoordinate shifts, empty
and unsatisfiable systems, input arity/budget HOLD and tampering.

## Reproduction and scope

```sh
python -m applications.recognition_unified.adaptive_return_replay --verify
python -O -m applications.recognition_unified.adaptive_return_replay --verify
python -m applications.recognition_unified.adaptive_return_replay --benchmark --repeats 3
```

Builder reads full-scope clause forbidden patterns (each canonical
clause forbids exactly one local assignment) and uses bitwise
cylinder compatibility. Verifier replays cofactors by direct
original-literal evaluation and pair compatibility by comparing each
shared coordinate independently. Both use the exact CNF guard
encoding; no global enumeration in the production solve or
proof verification. Small independent truth enumeration tests
both support and double-return values for every quotient orbit.
The frozen example stores the adaptive proof metadata and final
DSC certificate; verifier reconstructs every intermediate CNF
from input and declared shifts, verifies accounting, checks final
proof and independently lifts and compares witness. Model count
certificates are checked separately. Benchmarks compare the same
decision and witness output with ordinary DPLL plus direct witness
validation, plus old DSC proof where tractable. DPLL does not
emit general replayable UNSAT proofs. No timing threshold or
measured universal performance advantage. The finite PRCL sign
advisory (SAT iff positive) is exposed via adaptive_report;
no exact weighted curvature value or operational authorization.
