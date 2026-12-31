# Semantic recognition boundary minimization (SRB-1–5)

Author: Monty · 1 January 2027 · PNP algebra / decision-specific RIA.

Continuation of [DSC-1–5](DECISION_SEAM_COMPRESSION.md), merged PR #45,
pinned main `f63fb15c3e830f5cb3fdfea73520753c396f20f0`, and
[NZR-1–5](NATIVE_ZERO_RECOGNITION.md). The shift/anchor gate is derived
over the existing finite binary affine source, not imported as a physical
EMK metric or an assertion about actual Riemann prime–Gamma arithmetic.
It is a decision-only extension, not an alternative model counter. The
generalization of pure-literal selection uses noncoordinate affine
directions. No claim of priority over classical SAT preprocessing,
autarkies, symmetry or dominance reduction.

## SRB-1. Semantic affine return — decision preservation

Let X=x0+V be the affine source left by the verified NZR closure inside
GF(2)^n, with homogeneous direction space V. Let f_i:X->{0,1} be the
existing local factor truths and F their conjunction. Let h be a nonzero
member of V, a a linear form with a(h)=1, and b in GF(2). Define

    R(x) = x                 if a(x)=b
           x+h               otherwise.

This is equivalently R(x)=x+(a(x)+b)h. It maps X onto
X'=X intersect {a=b} because a(h)=1, fixes every point of X', and is
idempotent. X' has affine dimension dim V-1, since a is nonconstant.
Suppose every factor satisfies the individually checked implication

    a(x)!=b and f_i(x)=1  =>  f_i(x+h)=1, for every x in X.

On the target slice R is identity. Else the implications give
F(x)=1 => F(R(x))=1. Conversely every satisfying point of X' is a
satisfying point of X. Thus F is SAT on X iff it is SAT on X'.
This argument includes UNSAT and needs no new conjecture; the local
implication is a finite certified gate, not presumed true. Composing
such returns gives a retraction to the final nested affine source,
and any residual SAT witness is an original witness. A residual UNSAT
proof certifies original UNSAT by repeated contraposition.

The rank-one cut does **not** preserve every input truth vector or the
number of satisfying assignments. For a parity-pair complete graph on
h=4 logical bits the original count is 80, but the selected three
parity cuts retain 32 solutions. Both decision values are SAT. The
existing DSC count route is unchanged. SRB exposes no model count,
and rejects residual count-mode objects. Coordinate anchor a=x_j,
shift h=e_j, and uniform satisfying polarity recover the classical
pure-literal argument; the engine also recognizes noncoordinate
relations, e.g. a=x_j XOR x_k with h=e_j.

## SRB-2. Exact direction-wise synthesis (leakage-affine criterion)

For a fixed nonzero h in V define the leakage (factorwise adverse
source) set

    L_h = union_i {x in X : f_i(x)=1, f_i(x+h)=0}.

The factorwise implication of SRB-1 holds for (a,b,h) if and only if
every point of L_h has a(x)=b: a leakage on the wrong side is exactly
a violation, and leakage on the target side is not moved. If L_h is
empty, all factor truths are invariant under h: by involution any
0->1 gain would imply the reverse 1->0 loss. This is a truth-period
direction already compatible with NZR, not a strictly improving return.

If L_h is nonempty choose any l0 in L_h and let
D_h=span{x+l0:x in L_h}. Then **an arbitrary linear anchor permitting
a strict factorwise return along h exists if and only if h is not in D_h.**

Proof: constancy on L_h is equivalent to annihilating D_h, with
b=a(l0). If h lies in D_h, every such a has a(h)=0. Otherwise extend
a basis of D_h by h and then to the ambient space; define a=0 on
D_h, a(h)=1 and arbitrary values on the remaining basis. This gives
b and the implication. Any leakage point l has a(l)=b, and l+h is
on the wrong side and improves at least its losing factor under
the return; thus strict improvement holds somewhere. All exactly
safe linear anchors for this direction are the solutions of these
linear equations. This is necessary and sufficient for factorwise
preservation, not for every conceivable globally SAT-preserving map.

### Computing D_h without a global truth table

Each local f_i depends only on its scope projection pi_i of arity k_i.
Compute reachable local values pi_i(X) and local shifts pi_i(h).
For each reachable y with f_i(y)=1 and f_i(y+pi_i(h))=0, the fiber
X intersect pi_i^{-1}(y) is a nonempty affine space with homogeneous
space K_i=V intersect ker pi_i. A linear solve in free coordinates
produces a single representative r_iy and a basis of K_i, the latter
shared by all losing fibers of the same factor.

The span of all differences from a fixed first representative l0
is exactly the span of these K_i bases (for factors with nonempty
leakage) and all r_iy+l0. Inclusion in one direction: each difference
from a fiber point equals representative difference plus a kernel
vector. The reverse: representative differences occur in the
leakage set, and any kernel vector is the difference of two points
of the same losing fiber. Thus exact Gaussian elimination on this
generator bank gives D_h, tests h in D_h and solves for an anchor.
At most m 2^k local values, polynomial-size bit-linear solves.
No enumeration over 2^dim(V) is required for a fixed direction.
The generated anchor can be dense; the current implementation
only executes anchors of original-coordinate weight <=8, matching
the inherited CNF factor arity. It does not claim to find a sparse
anchor whenever one exists.

## SRB-3. Boundary rank reduction

In current free coordinates retain the exact local quotient spaces
W_i from NZR. For a DSC cut with leaves S and complement O, set
A=sum_{i in S} W_i, C=sum_{i in O} W_i and B=A intersect C.
Let alpha be the pullback of a to the current homogeneous free
space, nonzero by a(h)=1. The new affine hyperplane has homogeneous
dual restriction rho with kernel exactly span{alpha}. Any local
truth that factored through W_i still factors through rho(W_i)
on that hyperplane, up to affine offsets. Its recomputed *minimum*
truth row span therefore lies in rho(W_i).

If alpha belongs to B, then

    rho(A) intersect rho(C) = rho(B).

For inclusion from right to left use linearity. For the reverse,
rho(u)=rho(v), u in A and v in C means u+v belongs to span{alpha},
contained in both A and C. Thus u belongs to C as well as A.
Since alpha is nonzero, dim rho(B)=dim B-1. The new minimum
seam span is contained in this intersection and has dimension
at most dim B-1. This is an exact structural upper bound, not
necessarily equality after fresh local truth reduction. If a cut
anchor does not lie in B, intersection need not decrease; no
global monotonic width claim for an arbitrary selection sequence.

Together SRB-1 and SRB-3 show that a certified semantic return
can remove a shared recognition dimension *without* preserving
assignment multiplicity or all full truth-vector observations.
The implementation chooses recurring local period-annihilator
rows, followed by ordinary coordinate rows, and attempts
homogeneous directions. It does not globally optimize the
tree, anchor or width. If that menu fails, exact SRB-2 synthesis
is used for basis directions; dense generated anchors are skipped.

## SRB-4. Capacity — dense parity family and matched controls

Take h independent logical parity coordinates
z_i=x_(2i-1) XOR x_(2i). For every pair i<j place one factor
z_i OR z_j, encoded by four arity-four clauses excluding precisely
the four assignments with both parities zero. Full affine hull
means no NZR row, each factor has exact quotient span of its
two parity forms. Global rank is h. As in DSC-5, every binary
factor tree for the complete graph has some seam dimension w with
3w(w-1)>=h(h-1). At h=24 the bound forces w>=15, above DSC's
hard cap 12. This refers to the stated factor representation only.

For each i choose a=z_i, h_i=e_(2i-1) (here h_i is a shift, not
the number of pairs), and b=1. All factors not containing i
are invariant; all factors containing i change only z_i from
0 to 1 on the wrong half, so local OR cannot lose truth.
After h-1 such cuts every edge has an endpoint fixed true;
all factors become constant true. Residual global rank and
seam width are both zero (free bits need not be assigned).
In the 48-variable, 1,104-clause instance, 23 accepted returns
are enough; the original formula has 25*2^24 models because
at most one parity can be false, and each parity vector has
2^24 preimages. The SRB result verifies a SAT witness, not
that count. Neither a speedup over arbitrary SAT solvers nor
hardness of this easy SAT family follows from the separation.
Ordinary DPLL with unit propagation, pure literals, and early
witness return is included as an independent decision baseline.
An original-variable pure-literal pass alone cannot address
the initial parity CNF: every physical variable occurs in
both polarities. Dedicated parity-aware methods can also
solve this family.

## SRB-5. Exact obstruction and limits

Nontrivial semantic-return existence is not automatic. Consider
one six-variable factor whose truth-table bit mask is
`0x99cbb003411fbd2a` (least-significant bit indexes zero
assignment; bit i is truth on integer assignment i). Its 30
allowed points have full affine hull. For every nonzero
h in GF(2)^6, compute the finite leakage set and its difference
span. All 63 ranks are six, so h lies in D_h for every
direction. Hence no nonzero direction admits a factorwise
strict linear return, even without anchor sparsity limits.
The replay checks every one of the 2,016 (h,a) pairs
with a(h)=1 and verifies both target choices fail, through
both values occurring in each leakage set. This is an exact
finite counterexample with an explicit truth table, not an
NP-hardness result; the single explicit truth table has
trivial SAT recognition.

A return shrinks affine dimension, so at most n are accepted.
Local verification costs polynomial in explicit input and 2^k
(the verifier projects with one extra anchor bit). Direction-wise
synthesis costs polynomial in input times 2^k. Finding useful
directions by the finite menu is not an exhaustive search over
all 2^d directions. Bounded attempt search and cut budgets
exhaustion merely stop preprocessing, after which original-plus-
semantic-rows CNF is sent to DSC; if DSC holds, the result holds.
The final problem can still exceed any inherited arity/variable/
factor/clause/width/pair budget. No partial result is promoted
to UNSAT. Final solve/verification inherits DSC's parameterized
cost. Added equalities may add factor scopes; the implementation
does not claim that final width is smaller for every input.

## Implementation and reproduction

```sh
python -m applications.recognition_unified.semantic_boundary_replay --verify
python -O -m applications.recognition_unified.semantic_boundary_replay --verify
python -m applications.recognition_unified.semantic_boundary_replay --benchmark --repeats 3
```

Builder checks local truth on the wrong-side affine slice.
Verifier independently reconstructs the full local reachable
table with an extra anchor bit, checks original NZR closure,
shift membership, strict gain and every factor implication,
then checks the exact residual DSC support certificate and the
original CNF witness. Initial and semantic equalities are kept
distinct; semantic equalities are not claimed to be implied by
the original constraints. Optional search accounting (attempts,
stop reason) is not a correctness assertion and is not
independently re-run by the verifier. Frozen example and
certificate preserve mathematical replay, including small
explicit assignment retractions, direct DPLL and DSC decision
comparison, fixed-direction synthesis against all anchors,
400 seam quotient rank tests, 63-direction obstruction, negative
controls and dense-capacity HOLD. Matched benchmark uses same CNF,
SAT decision and verified witness, with DSC/SRB build and proof
verify timed separately. Direct DPLL supplies a witness, not a
general replayable proof of UNSAT. Times are local pilots, not
CI performance thresholds. `semantic_report` provides a
finite PRCL sign / RIA-compatible advisory read (SAT iff positive),
not exact numerical curvature, RH, P=NP or operational authorization.
