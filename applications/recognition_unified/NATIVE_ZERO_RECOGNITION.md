# NZR-1–5 — Native Zero-Recognition by Affine Seam Closure and Nonlinear Truth Defect
**Author: Monty.** Additive PNP algebra continuation at
[PR #43 main 77e23cf5](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/77e23cf5f36bfa7d442fb32ba9955085ac75fde6).
No new foundational assumptions, no proof of P=NP or P≠NP, and no RH claim.
The exact target is the **sign** of [PRCL-1 critical-line curvature](PRIME_CURVATURE.md),
not its magnitude. The new solver does not call the old SAT/counting proof
compiler before establishing the sign. It accepts CNF constraints of bounded local
arity and computes an adaptive affine closure and a minimum linear truth-function
quotient. Its guarantees are parameterized by the resulting defect rank.

## 0. Relation to the latest framework

Use the exact source logic of [AEG-1](../../calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md)
(missing-response rank and minimal retained space), [MR-05](../../theorum/morphic_recognition/05_seam_memory_gluing.md)
(annihilator of future readings), and [ARG](../../calculus/04-emk-connection/AUTONOMOUS_RECOGNITION_GEOMETRY.md)
(changing the cut from admitted source responses). In the pinned base these source
blobs are respectively ff32b4ed52bf9b29ab86c19ff091b7d08b285902,
5514277f65c811463994412bb2964a71fffa967f, and
4cb9ce5df507311cc99fd800cb5ff6724413fb65.
[PRCL](PRIME_CURVATURE.md) supplies exact prime-labelled curvature positivity.
**Important carrier distinction:** AEG uses the admitted real positive pairing,
and MR-05 uses Q/R/C. Their Gram/orthogonal metric results cannot simply be
imported into GF(2). We derive the finite-field annihilator and affine seam
update directly below, with no real Gram/isometry assertion. It is the same
retained-information question in a new Boolean algebra, not an identification
of Boolean parity with physical EMK curvature. The computation recognizes
PRCL's curvature sign using the proved equivalence K_F>0 iff F is satisfiable.

## NZR-1 — Adaptive affine seam closure (no global assignment enumeration)

Let x∈F_2^n. Group the clauses by their exact variable scope S_j
(a finite ordered subset of coordinate indices) and define the local truth table
C_j⊆F_2^{|S_j|} consisting of the assignments satisfying all clauses in that
group. Grouping changes no conjunction. Bound maximum scope size k; this source
includes 3-CNF (NP-complete in general). Tautologies and duplicate literals
may be normalized without changing truth. No global satisfying assignment is
assumed. Let π_j be the coordinate projection.

Start with X=F_2^n, an affine candidate space containing every actual solution.
At a factor j compute its current projected affine set P_j=π_j(X) and feasible
local set A_j=P_j∩C_j.

- If A_j is empty, there is no global satisfying assignment. Every true solution
  was in X and would have a feasible projection. Return an exact zero certificate.
- Otherwise let H_j=aff(A_j). Replace X by X∩π_j^(-1)(H_j). This is an affine
  set and retains every global satisfying assignment.

**Proof of the update.** Take a∈A_j, W=span{z−a:z∈A_j}. Then H_j=a+W is the
smallest affine set containing A_j: any affine set containing a and all z must
contain their difference span. In a finite-dimensional vector space over a
field, W is the intersection of kernels of its annihilator (extend a basis
of W to a basis of the whole space and use the corresponding dual coordinates).
Thus the exact local affine consequences are u·y=u·a for every u∈W^⊥.
Pull these rows back by π_j and insert them into the current affine equation
system. Every genuine solution satisfies every inserted equation. Since A_j
was nonempty, some x∈X projects to a∈A_j and satisfies all these new equations;
the update itself cannot introduce an inconsistent affine system. Hence it
either leaves X unchanged or strictly reduces affine dimension. Repeated scans
of all factors terminate after at most n strict rank increments (at most n+1
sweeps with any change counted, plus a final stationary scan). Each update is
verified by testing its linear identity on the at-most-2^k actual projected
feasible local states, not by asserting truth on an unobserved global state.
The induction retains all genuine solutions throughout.

At stationarity X*=x0+V F_2^d with d=n−rank(A), where A is the retained affine
equation matrix and V has independent columns. Each nonempty feasible
local projection has affine hull equal to π_j(X*). This does **not** imply
π_j(X*)⊆C_j for a nonaffine factor. Local affine closure alone cannot decide
general SAT. QED.

The algorithm computes projected support directly from the projected
homogeneous basis columns by repeated set union with their translations.
All such support tables have size≤2^k. It uses GF(2) elimination with
an explicit rank-increase certificate, not exponential enumeration in n.

### Exact non-enumerative affine sector

If each local C_j is affine or empty (including CNF-encoded XOR/parity
relations and unary conditions), then either a local contradiction is exposed,
or at stationarity each A_j=π_j(X*)∩C_j is itself affine. Thus aff(A_j)=A_j;
the stationary condition means π_j(X*)⊆C_j for all j. Every x∈X*
is a solution. The exact count is 2^d and PRCL curvature is positive if X*
exists. No global search or pre-existing SAT proof is used. This includes
inconsistent parity cycles with every original local factor nonempty: the
global contradiction arises only after propagation of seam equations.
The method recovers the ordinary polynomial-time GF(2) linear solution
theorem directly from bounded-arity CNF tables rather than presupposing XOR
syntax. Specialized Gaussian elimination on already supplied XOR rows is a
stronger baseline and is cheaper on pure XOR examples.

## NZR-2 — Minimal nonlinear truth-recognition defect

Work on the stationary affine state x=x0+Vt, t∈F_2^d. At factor j let
z_j=π_j(x0), T_j=π_jV and U_j=im T_j. Write the factor truth function on local
translation coordinates as g_j(u)=1_{C_j}(z_j+u), u∈U_j.

Its exact translation symmetry is

    H_j={h∈U_j : g_j(u+h)=g_j(u) for every u∈U_j}.

**Lemma.** H_j is a linear subspace: zero is a period, and composing two
translations gives their sum, with additive inverses automatically equal in
GF(2). The global period space of that factor on t is K_j=T_j^(-1)(H_j):
since T_j is onto U_j, g_j(T_j(t+v))=g_j(T_jt) for every t iff T_jv is a local
period. The joint period space of the vector of ALL factor truth functions is

    K = ⋂_j K_j.

It is a linear subspace. Its annihilator B=K^⊥ is spanned by pullbacks
u T_j of the local forms u∈H_j^⊥ (ambient dual of the local coordinate space).
Indeed a pulled-back form vanishes on K_j iff the local form vanishes on
H_j; all local forms on U_j extend to the ambient local coordinate space
by basis extension, and the pullback annihilator has exactly the required
kernel. Intersecting kernels corresponds to taking the span of their
defining rows. This proves the row construction.

Choose an independent basis matrix B: F_2^d→F_2^r of that annihilator,
r=rank B=d−dim K. The complete vector of factor truths is constant on every
fiber of Bt; all 2^r signatures occur, with exactly 2^(d−r) vectors per fiber.
Conversely, suppose a linear feature map C on t preserves every individual
factor truth (two inputs with same C value give the same vector of factor
truths). Every v∈ker C is then a period of each function, hence
ker C⊆K and rank C≥r by rank-nullity. Therefore B achieves the minimum
rank among linear reads preserving the entire local truth vector.
This is a direct recognition/annihilator result over F_2; it is neither
a minimum for arbitrary nonlinear encodings nor for the conjunction's
truth alone or arbitrary SAT algorithms.

This differs from retaining all local coordinate observations: a Boolean
function can vary nonlinearly while being invariant under a large
translation subgroup. Example g=(x1 XOR x2) OR (x3 XOR x4). Its false
set is the four assignments with x1=x2 and x3=x4. It has a full four-dimensional
affine hull of satisfying states (12 out of 16, since a proper affine subspace
has size at most 8), but every simultaneous shift of both members of either
pair preserves it. Conversely the set of translations preserving its false
set is exactly that two-dimensional subspace. Hence r=2 rather than four.
Four forbidden-pattern clauses of width four express it directly, and no
XOR syntax is supplied to the solver. This is genuine nonlinear truth
compression, not an affine constraint being mistaken for nonlinear.

## NZR-3 — Non-enumerative support in the affine sector, exact defect enumeration otherwise

For each y∈F_2^r solve B t=y by elementary elimination and select one
representative t_y. Let A be the number of signatures for which all factors
are true at x0+V t_y. Then

    #SAT(F) = A · 2^(d−r),
    K_F > 0 ⇔ A > 0.

Proof: every solution lies in X*, every factor truth is constant on the
signature fiber, and every fiber has the same cardinality. Accepted fibers
give all solutions without overlap. The sign follows from PRCL's positive
anchor, not from an approximate curvature magnitude. An accepted representative
is itself a checked satisfying assignment and can be prime-labelled when the
PRCL executable prime-count gate admits it. If r=0, only the single
zero-dimensional signature is read, not a space of 2^d assignments.
If the affine update discovered contradiction, even that read is unnecessary.
The algorithm never silently rounds, samples or treats HOLD as UNSAT.
It produces exact counts, not the weighted prime-curvature magnitude:
different points of an accepted fiber generally have different prime weights.
No equality of weighted values across truth-equivalent states is claimed.
Consequently a positive sign need not supply a polynomial-sized representation
of the full Dirichlet polynomial.

Resource theorem: local projection, affine consequences, local periods and
annihilators use at most O(2^(2k)) finite local comparisons per factor
(up to polynomial factors in n and input length L). There are polynomially
many affine rank updates, and binary matrix elimination is polynomial in
n and number of equations; exact count has at most n+1 bits.
Signature evaluation uses 2^r representatives, each computed by polynomial
linear algebra and local truth checks. Thus fixed bounded k gives a
proof-size/runtime bound of the form poly(n,L)·(4^k+2^r), including finite
proof replay. This is polynomial when k and r are O(log(n+L)); in particular
the affine sector has r=0 and fixed small k. It is an input-dependent
tractability theorem, not an assertion that r is small on every CNF.

### Large capacity witness (not a universal runtime result)

In n variables, choose four independent roots x1,…,x4 and constrain
each later variable to the XOR of two distinct roots plus a fixed bit.
Encode each equality by the four 3-CNF clauses forbidding the wrong parity.
Require in addition the preceding parity-OR on the roots. Each later
variable equation includes a new coordinate so the rank is n−4
exactly; all four root bits remain free. The parity-OR truth quotient has
r=2, and three of four signatures satisfy. Thus 3·2^(4−2)=12 models for
every n≥4. At n=256 the actual input has 1,012 clauses, rank 252,
d=4, r=2, four signature reads and exact count 12.
The independent verification checks every affine implication and
minimal quotient without enumerating the original 2^256 assignments.
A separate nonaffine example with 64 variables (only four used) has full
affine rank zero, d=64 and truth quotient r=2; exactly 3·2^62 solutions
from four signature reads. This demonstrates both affine and nonaffine
compression in controlled families; unused variables are counted, not
silently dropped. A 256-variable inconsistent XOR seam verifies zero
with local projected contradictions and no full truth enumeration.
No conventional algorithm lower bound follows from these examples.

## NZR-4 — Concrete obstruction and Millennium boundary

A nonaffine local factor may have entire ambient affine hull and trivial
translation period. In fact a single non-tautological clause with k≥2
distinct literals forbids exactly one point of F_2^k. Its satisfying set has
2^k−1>2^(k−1) points, hence full affine hull. A translation preserves the
unique forbidden point only if it is zero. On a CNF with one such clause
per distinct scope, with all variables covered, the initial affine closure
does not shrink and the exact joint truth period is zero. The minimum
linear truth rank is n and the theorem's enumeration is exponential,
even on some easy SAT formulas. This is a direct obstruction to universal
polynomial truth-vector preservation. The existing order-uniform grid
residual lower bound in [RCE-1d](PNP_ALGEBRA.md) remains distinct: the
present quotient concerns translations of full assignments, not fixed
ordered partial-assignment residuals.

A three-pigeons/two-holes CNF is a concrete unsatisfiable control with
no affine reduction and defect rank 6 (distinct binary clauses);
local nonempty/full affine hull does not certify global positivity.
The solver exactly counts zero after projected search, and with a deliberately
lower defect budget it returns HOLD, not a guessed sign. This prevents
mistaking a rank plateau for a solution.

For arbitrary CNF, PRCL sign remains SAT-complete and the direct polynomial
global sign gate is open. The new method genuinely resolves an algebraically
recognized subfamily without a prior SAT solution, but neither proves all
SAT can be compressed into bounded rank nor excludes other direct
computations of the sign. A future advance must bypass preservation of
every local truth function when unnecessary, or prove a polynomial
decision construction in the general case, not assume these properties.

## NZR-5 — Executable certificate and RIA adapter

`zero_recognition.py` is an additive advisory endpoint:
`solve_zero` returns retained affine rows with factor provenance,
contradiction factor (if any), free dimension, defect basis, exact count,
accepted signatures and witness. `verify_zero` replays each introduced
linear equation by direct local projection, checks closure, tests each
kernel-generator shift against the actual local truth table, recomputes
minimum rank independently from local period tables, and rechecks accepted
signatures against the original normalized clauses rather than trusting
cached factor readings. A product of kernel-generator translations
preserves each factor because every generator does. The checker validates
the full signed witness. Thus the count and sign are source-bound for the
given finite model. The example JSON is serialized and independently
decoded/replayed; no proof from an unchecked supplied assignment.
`zero_report` bridges the PRCL sign target and optional prime witness label.
No new external quantum run, model discovery, or IEL authorization is
performed. This is a complementary RIA algorithm, not an edit to the
prior frozen RIA certificate. Trusted local API, not an adversarial
serialization authentication boundary.

Limits: existing CNF input gates up to 256 variables and 8,192 clauses,
scopes≤8, groups≤512, exact nonlinear defect rank≤18 by default.
HOLD at budget is not no-solution and the theorem itself does not assume
low rank. The solver groups by equal scopes; alternative grouping can
change the discovered affine consequences and local truth rank. The minimum
statement fixes the final affine space and that factor decomposition; it
does not claim optimal groups, global conjunction rank, a universal compiler
or globally shortest proof.

## Exact replay and matched baselines

Python 3.12 standard library, normal and optimized explicit exception checks:
```sh
python -Bm applications.recognition_unified.zero_recognition_replay --verify
python -OBm applications.recognition_unified.zero_recognition_replay --verify
python -Bm applications.recognition_unified.zero_recognition_replay --benchmark --repeats 5 --variables 16
```
2,839 finite exact checks including: exhaustive 256 normalized two-variable
formula subsets, 300 seeded bounded random CNFs, independent full truth table
and existing RCE checked counts, a separate exhaustive translation-period
minimum-rank oracle on small instances, 160 constructed affine systems,
256-variable controlled capacity and contradictory cycles, zero-report
positive/negative controls, malformed proof and resource failures.
[Certificate with source hashes](zero_recognition_certificate.json),
[portable example proof](zero_recognition_example.json),
[benchmark JSON](zero_recognition_benchmark.json). Not formal proof assistant
verification of the general complexity conjecture.

Benchmarks are local wall-clock medians, outputs/counts identical. The
mixed 16-variable parity-root source has 12 models, rank 12, free dimension 4,
defect rank 2, four signature reads, vs 63 existing RCE proof nodes.
The comparison includes each proof build and each checker separately;
a truth-table baseline returns count only. The pure affine 16-variable
cycle compares CNF recognition against conventional dense GF(2) elimination
on *already supplied* parity rows; the latter is much faster and has less
input work. The benchmark JSON includes a single 256-variable build/check
timing (no matched brute baseline at that size). These are scoped synthetic
capacity and timing observations, not claims of universal speed, physical
energy, measured RAM, or progress settling P vs NP.
