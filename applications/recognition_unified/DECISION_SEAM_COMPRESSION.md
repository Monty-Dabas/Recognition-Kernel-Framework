# Decision-specific Śūnya compression (DSC-1–5)

Author: Monty · 1 January 2027 · PNP algebra / RIA advisory recognition.

**Scope.** Exact finite SAT, #SAT and witness recovery on the existing NZR
binary factor model, with a supplied factor order (balanced binary decomposition
in this implementation). No new hypothesis is introduced: every identity below
holds for every finite factor family; efficient execution is parameterized by
the measured interface rank, not presumed small. This is a finite GF(2)
dual-space implementation inspired by seam memory, not an assertion about a
real EMK curvature tensor, RH, or the Millennium P vs NP solution.

## Source continuity

- [NZR-1–5](NATIVE_ZERO_RECOGNITION.md), pinned main
  `8a73b555a7bbca82d61fb32e4e18c272887f2ae7`: affine closure and minimum
  linear local-truth quotient. Previously every global quotient signature
  was enumerated subject to a rank cap.
- [MR-05](../../theorum/morphic_recognition/05_seam_memory_gluing.md):
  compatible boundary records and gluing; here derive a discrete GF(2)
  specialization from first principles. Complementary return is the shared
  row restriction; interior memory is existentially forgotten.
- [PRCL](PRIME_CURVATURE.md): finite prime-weighted anchored critical-line
  curvature sign is positive exactly when SAT. DSC reads this binary sign
  without constructing the weighted moment DAG. Neither its exact numerical
  curvature nor the signed Riemann prime–Gamma curvature is computed.

## DSC-1. Affine source and local cut

Let F be the conjunction of m finite Boolean factors on n declared binary
variables, grouped by scope as in NZR. Substitute the terminal affine
parametrization x=x0+Vt, t in GF(2)^d, with V injective. Each added affine
row is a consequence of one factor restricted to the current affine source.
Induction therefore retains every solution; a factor with no reachable
allowed assignment proves UNSAT. At most n independent rows can be added.
The substitution is a bijection from GF(2)^d onto the final affine source.
This is the NZR closure, not an additional assumption.

For each factor i, let H_i be its translation-period subspace in the free
coordinates: h belongs to H_i iff the factor truth at t+h equals its truth
at t for all t. It is a subspace, by identity and composition of translations.
Let W_i=H_i^ann (annihilator in the dual row space). Then the function factors
through t restricted to W_i, i.e. through the evaluation functional lambda_t
on W_i. Indeed the kernel of that restriction is H_i by finite-dimensional
duality. Conversely any linear quotient preserving the truth has kernel
contained in H_i, so its row span contains W_i. NZR computes these rows
by exact local projection and pullback of period annihilators. All possible
functionals on W_i are realizable by some t (extend a basis to the whole dual).
Define A_i as the allowed set of such functionals.

The engine accepts maximum local scope arity 8, so the computation has no
global enumeration at this stage. Its verifier checks closure row-by-row,
checks every proposed cut's kernel generators on the entire local reachable
truth table, then checks each allowed signature using one representative.
Linearity and invariance under the generators imply invariance under the
whole kernel. Verification of correctness does not rely on minimality.

## DSC-2. Exact decision seam

Let S be the leaves of a subtree of any rooted binary factor tree. Define

    W_S = sum_{i in S} W_i,
    W_O = sum_{i not in S} W_i,
    B_S = W_S intersect W_O.

The boundary state is a functional b in B_S^*. Let M_S(b) be the number
of linear functionals lambda on W_S extending b and satisfying each local
truth condition lambda|W_i in A_i, i in S. Define E_S(b)=1 iff M_S(b)>0.

Any compatible outside partial functional mu on W_O can extend with a
given inside functional if and only if their restrictions agree on B_S:
necessity is immediate; for sufficiency use nu(u+v)=lambda(u)+mu(v).
This is well-defined because two decompositions differ by an element of
the intersection. Thus the interior rows need not be retained for future
factor joins. This is an exact cut for the conjunction observation, not
a claim to retain the full truth vector, all possible future arbitrary
constraints, or a minimum number of states for general decision processes.
For arbitrary linear tests from the outside span, unequal boundary
functionals differ on a boundary row and can be distinguished by an
outside equality test; the fixed original factors may distinguish fewer.

At a leaf i, enumerate only A_i and restrict to B_i. Accumulate counts
or Boolean support. A stored representative reconstructs one witness.

## DSC-3. Complementary return and gluing theorem

For a parent S=L disjoint-union R, write I=W_L intersect W_R
and O=W_{complement S}. Then I is contained in both B_L and B_R.
Also B_S is contained in B_L+B_R: for p in B_S choose p=l+r
with l in W_L, r in W_R. Since p is in O, l=p+r is in O+W_R,
hence in B_L, and symmetrically r is in B_R.

Take b_L,b_R that agree on I. Their sum induces, independently of the
decomposition, a functional J on B_L+B_R. Restrict it to B_S.
The pairs of inside functionals counted by M_L(b_L) and M_R(b_R)
are then compatible on the full overlap I. Each pair has a unique
gluing on W_L+W_R by the DSC-2 construction, satisfying exactly all
factors from both sides. Conversely any satisfying parent functional
restricts to a unique such pair. The correspondence is bijective. Hence

    M_S(b) = sum_{compatible (b_L,b_R), J|B_S=b}
                M_L(b_L) M_R(b_R).

The analogous E formula replaces plus by OR and multiplication by AND.
It is identical to thresholding M>0 because all counts are nonnegative
integers. This proves exact existential forgetting without a new assumption.
At the root, B=0, W=sum_i W_i of rank r. Restriction from GF(2)^d to W^*
is surjective with fibers of size 2^(d-r). Thus

    #SAT = M_root(0) * 2^(d-r);
    SAT iff E_root(0)=1 iff PRCL anchored curvature is positive.

An empty table is a certified rejection, not an untested approximation.
Follow stored successful child choices to leaf signatures; agreement
inductively gives a global functional on W. Solve the linear equations
of its evaluations, then lift through V. The returned signed assignment
is checked directly against the original canonical CNF. An empty source
conjunction has count 2^d, and an affine contradiction count zero.

## DSC-4. Rank-separated complexity

Let k bound local arity, w=max_S dim B_S the measured seam width,
N the explicit input size (including declared variables), and m the factor
count. With a supplied binary tree, row bases and intersections use GF(2)
Gaussian elimination. For example, independently check that each proposed
intersection lies in both spans and has rank dim A+dim B-dim(A+B).
Computing affine closure in at most n+1 sweeps and all local period
and annihilator tables requires poly(N) * 4^k bit work: local projections
have at most 2^k values, and their periods/annihilators can be scanned in
quadratic table work. Leaf enumeration is at most 2^k each.
At each internal join there are at most 2^(dim B_L+dim B_R) <= 2^(2w)
pairs; indexing on I can skip incompatible pairs. Each pair is computed
by polynomial-size linear maps, count additions and multiplications.
Counts have at most d+1 bits (at the root at most n+1), so no unit-cost
unbounded integer assumption is needed. Overall bit complexity is
poly(N) * (4^k + m*2^(2w)), and stored certificate space is
poly(N) * (m*2^w + m*2^k), including row bases and leaf truth tables.
Verifier obeys the same form. Decision-only mode stores Boolean support,
not model multiplicities. These are upper bounds; no optimal tree search
is claimed. Current implementation is balanced by supplied order, caps
w<=12, and joins at most 2,000,000 compatible pairs; excess yields HOLD.
This is a separator/branch-decomposition dynamic program over a linear
representation, closely related to classical tree-decomposition and
matroid connectivity methods. No general novelty or universal speed claim.

**Capacity separation.** For n>=3, the positive pair chain has factors
x_i OR x_(i+1). Each truth table has a unique forbidden point, so no
nonzero translation period and no nontrivial affine consequence. The
global rank is n. A contiguous interval of factors shares only its two
endpoint coordinates with outside factors; w<=2. Count is the ordinary
two-state recurrence (a,b)->(b,a+b) starting at (0,1), hence Fibonacci
F_(n+2). For even n=2h, instead let z_i=x_(2i-1) XOR x_(2i), and
require z_i OR z_(i+1). Each four-variable factor is encoded by exactly
four CNF clauses; its accepted set has full affine hull and its period
kernel consists exactly of translations preserving both parity readings
(the quotient has a unique forbidden point). Therefore the row banks
are spans of adjacent independent parity forms, global rank h, seam
width <=2 for contiguous order, count 2^h F_(h+2). For n=256, h=128,
this replaces a global 2^128 signature sweep by small local tables and
771 compatible joins. Each join and each returned count is checked,
not a heuristic sample. This is not a 2^128-fold wall-time claim.

## DSC-5. Dense obstruction: why this does not settle P vs NP

Take n>=3 variables and a factor x_i OR x_j for every edge of the
complete graph. Again each truth table has full affine hull and no
nonzero period; the row span of a factor subset has coordinate basis
exactly its incident vertices. In any binary factor tree with M edges
as leaves, choose a node whose leaf count is between M/3 and 2M/3:
descend from root along a largest child until the count first becomes
<=2M/3. Its parent had >2M/3 leaves, so the chosen child has >M/3.
Color its edges red, other edges blue. There cannot be both an
exclusively red vertex and an exclusively blue vertex, since their
connecting edge would have to be both colors. Thus one color's entire
incident vertex set lies in the shared set of w' vertices. That color
has at least M/3 edges and at most binom(w',2). Therefore

    3 w'(w'-1) >= n(n-1).

The interface rank is exactly w', so every tree has width Omega(n).
This is a representation-width obstruction, not a lower bound on all
SAT algorithms. Indeed all-positive formulas have a trivial satisfying
assignment. Decision-specific algebraic/semantic simplification can
beat this particular row representation (and is the next research target).
Neither a polynomial bound for arbitrary CNF nor P != NP follows.

## Reproduction and matched controls

```sh
python -m applications.recognition_unified.decision_seam_replay --verify
python -O -m applications.recognition_unified.decision_seam_replay --verify
python -m applications.recognition_unified.decision_seam_replay --benchmark --repeats 3
```

`decision_seam_example.json` is a portable proof; the frozen certificate
hashes sources and proof. Tests compare exact counts against independent
truth enumeration and existing RCE, including arbitrary factor orders,
period-based cuts, affine systems, nonlinear contradiction, tampered
proofs, budget refusal, direct enumeration of small intersections, and
balanced dense cuts. Capacity controls use the independent conventional
two-state recurrence on the same formula family. Benchmarks measure
build and verification separately, and compare count-only with
count-only; the recurrence is given the chain structure and does not
produce a general CNF proof. NZR is held for rank>18, rather than run
past its declared cap. RCE is tested on tractable sizes; no timing or
speedup is imputed for unmeasured runs. See `decision_seam_benchmark.json`
for local Python pilot timings (not frozen CI performance thresholds).
`decision_report` is an advisory RIA-compatible SAT/sign/witness read,
not an operational release gate. The PRCL sign correspondence is finite,
not a physical or Riemann statement.
