# NRLE v0.5 — Native Exponential Curvature Learning (NECL-1–4)

Monty · 1 January 2027. Additive continuation of [NRLE v0.4](NATIVE_CURVATURE_LEARNING.md)
at [1c55401](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/commit/1c55401d333b9db1071a33bda98b03b670b063c1).
The earlier exact count model, joint rank certificate and geometric
restoration experiment PR #54 are unchanged. This is a supervised
frozen-routing learning extension, not universal physical dynamics,
RH or P vs NP. No new foundational axiom; the operational retention
factor and supervised observation protocol are declared design choices.

## Original exponential change operator: source audit

The exact title is [Exponential change operator: a finite seam generator,
8 December 2026](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/verified/vault-latex/operator_exponential/main.tex).
For X=aR+bK, R²=-I, K²=I, RK=-KR, one has X²=(b²-a²)I and
exp(tX)=C_delta(t)I+S_delta(t)X with circular, parabolic and hyperbolic
regimes, inverse and C²-delta S²=1. v0.4 already executed it; this is
not a missing or newly discovered identity. v0.5 additionally exposes:

- [NJC-1 T1/T4/T5](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/native-jacobian-cut-certification/THEOREM.md):
  direct J(z)=iota conjugate(z), exp(tJ)z=z cosh(t)+iota conjugate(z) sinh(t),
  and the bounded restoring exponential of the complementary projector.
- [F00-E §6](../../theorems/foundation/F00E_NATIVE_EULER_FROM_IOTA_COMPLEX.md):
  commuting central scalar phase times the sheet involution exponential;
  must not commute the original plane rotation through a real-linear J.
- [SGC-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/layered-shunya/GENERATOR_CLOSURE.md),
  [SCE-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/layered-shunya/shunya-change-equivalence/THEOREM.md):
  intrinsic marked change G=(D_s J)J, anti-dagger and odd;
  stationary relative cut path J(s)=exp(sG)J(0).
- [RC-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-einstein/RESTORATION.md):
  native route discrepancy D=(U-V)^dagger(U-V)=2I-W-W^-1 for
  isometric matched routes, W=V^dagger U. A restoring sign alone does
  not imply decay; access/pooling rule required.

### NECL-1. Typed signed change and restoration, not interchangeable

Use the admitted real pair (x,y), J(x,y)=(y,x), R(x,y)=(-y,x).
J²=I, RJ=-JR. The even/odd factorial-series split gives the explicit
exp(tJ) above. The implemented j_exp uses v0.4 rational interval
coefficients, never represents irrational values as exact rational.
The F00-E factor is on the complexified pair with central iota:
exp((aJ-iota xi I)t)=exp(-iota xi t)(C_(a²)(t)I+a S_(a²)(t)J).
Its real and imaginary parts are separately enclosed by the same
coefficient intervals. Commutation justifies the factorization by
the binomial expansion of absolutely convergent series.

For a marked stationary cut J0=J, choose G=omega R.
Then J0GJ0=-G and G^T=-G. Thus J(t)=exp(tG)J0 is self-adjoint:
J(t)^T=J0 exp(-tG)=exp(tG)J0, and J(t)^2=I by anticommutation.
It satisfies J'=GJ and J'J=G constant. The explicit
marked_cut_change adapter certifies the entries of this signed relative
cut. Neither this rotation nor the unmodified exp(tJ) is the dissipative
learning rule: exp(tJ) has a growing eigenchannel. These source operators
are exposed as callable adapters with independent rational Taylor
enclosures; no physical TVSP constitutive state is selected.

### NECL-2. Exact anchored native curvature learning

For a supplied supervised target q in the C-class probability simplex
and acquired probability vector p, encode each class as the real pair
z_j=(p_j,2q_j-p_j). Its complementary (second) leg is a signed
coordinate, **not** a second probability. The midpoint is q_j.
Take matched routes U=I, V=J, then W=J=W^-1 and RC-1 yields

    D=2I-2J=4P_-,   P_±=(I±J)/2,
    ||(I-J) z_j||²=8 (p_j-q_j)².

Use NJC-1 T5's bounded restoration T=P_++rP_-, 0<r<1,
equivalently exp(-lambda t P_-) with r=exp(-lambda t).
This is a declared bounded response law, not a consequence of
reversibility or the stationary SGC action. For adjusted coordinate
pair Tz_j, the first entry is

    p'_j = q_j+r(p_j-q_j),    q_j remains the seam midpoint.

Proof: decompose z_j=q_j(1,1)+(p_j-q_j)(1,-1); T fixes the first
summand and multiplies the second by r. Thus p' is a convex
combination, preserves mass and nonnegativity, and the signed
residual and RC-1 squared defect contract by r and r² respectively
for the **same** target. Composition with the same anchor multiplies
r. A changed target can increase instantaneous loss. A signed pair
can be reconstructed from the new p and the anchor; if one discards
the anchor or mixes all targets into one unmarked average, no such
reconstruction of individual observations is claimed.

For one-hot q=e_k, loss L(p)=||p-e_k||²/2 has gradient p-e_k.
Conventional SGD with learning rate 1-r is EXACTLY the same update
and has the same accuracy for the same p, ordered data and route.
This is a native operator derivation/representation of a known
exponential moving average, not a new gradient objective. In this
experiment choose r=3/4 (no test tuning). The real rate is -log r
per unit comparison step, not assumed physical time.

### NECL-3. Exact demand-driven chronological block closure

For integer 0<a<b, r=a/b, an ordered word k_0,...,k_(m-1) of
class observations in a leaf has the affine operator

    A=a^m, B=b^m,
    w_j=(b-a) sum_(0<=i<m, k_i=j) a^(m-1-i)b^i,
    p_out=(A p_in+w)/B.                          (1)

Proof by induction on m: one more update transforms (A,B,w) into
(aA,bB,a w+(b-a)B e_k). Expanding the recurrence gives (1).
Sum w=B-A by telescoping or the same induction. All weights are
nonnegative and the empty word is (1,1,0). This proves simplex
preservation and exact agreement with every sequential gradient
update for every possible initial simplex vector, not just the
replayed initial points.

For first block (A,B,w) followed by (C,E,v), substitution gives

    (C A, E B, C w+B v).

Associativity follows directly from this formula or affine map
composition, with identity the empty block. Reversal need not agree:
with two classes the words (0,1) and (1,0) have different w.
The complete block is future-sufficient for this fixed affine
update interface. It is not a certificate of raw history, not a
minimal rank proof for order-sensitive memory and not the earlier
unordered count memory. Exact rational numerators can grow with m.

Compute (b-a)b^(m-1) once, traverse backward and replace the weight
by weight/b*a only while i>0 (division exact since it has factor
b^i); accumulate only in the observed class. Initial vector is
mixed once. With m events and C classes this uses O(m+C) integer
arithmetic operations plus integer exponentiation and C rational
final evaluations, vs O(mC) for the direct dense forward recurrence;
this is not a bit-cost bound. Bit length of powers/weights is
O(m log b), and exact input probability denominators add their own
cost. Conventional arithmetic can implement the identical closed
form. No unique universal speed advantage is asserted.

### NECL-4. Integration with the native learner

Reuse v0.4 exact integer T48 curvature tree cut selection, fit-only
nonlinear feature menu, 25-tree ensemble and smoothed leaf counts.
Freeze tree routing on fit. Each subsequent supervised observation
updates every reached leaf, once per tree. For a finite dev block,
gather events by leaf preserving their relative order; other leaves
do not change, so per-leaf blocks commute when their supports are
disjoint. Applying (1) to each initial leaf proves equality with the
full chronological update execution. At inference, average the new
leaf probability vectors; signs and direct class decisions are
identical to the matched SGD. This does not alter the v0.4 static
tree, rational tournament or v0.3 joint-memory interface. In
particular the old raw class-count rank compression cannot be
assumed to compress the new ordered affine summaries. A future
order-sensitive minimal memory theorem is an open engineering goal.

## Real data matched replay

Fixed sklearn 1.8.0 bundled Iris, Wine, Breast Cancer and Digits.
The old seed 20270101 stratified split is reused, but trees fit only
on the fit split; dev provides the ordered update stream; test never
updates the learners. The dev order is seeded shuffled order, not a
temporal dataset. No target-dependent test feature or training;
class alphabet and split are declared. Same fit model, routes,
data, probability and arithmetic for block vs exact SGD and
conventional forward integer affine recurrence; float gradient is
a separate non-exact optimized baseline. Frozen fit-only and
cumulative fit+dev same-route counts are different estimators,
reported separately, not speed matches. Timing is update-only,
including grouping, excludes shared routing/training/test scoring.
Read the benchmark JSON for medians and environment. Timing is not
a correctness test; small samples and hardware vary.

| Data | Test | Native = exact SGD correct | Frozen | Cumulative | Native Brier | Frozen Brier | Cumulative Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Iris | 39 | 36 | 36 | 36 | .153041 | .152186 | .150445 |
| Wine | 45 | 44 | 43 | 43 | .081401 | .096437 | .086126 |
| Breast Cancer | 143 | 136 | 136 | 135 | .084451 | .082277 | .082835 |
| Digits | 454 | 426 | 428 | 426 | .177430 | .260253 | .230838 |

The Brier score is mean summed squared class probability error
(smaller better). No general accuracy improvement: Digits Brier
improved vs the two count estimators but two fewer top-1 decisions
than frozen; Iris and Breast Cancer Brier worsened. No diagnosis,
clinical deployment, drift adaptation on temporal data or external
replication is inferred. Direct float SGD is faster on all four;
exact sequential gradient is slower in the local replay. The
strong conventional integer recurrence wins on small binary/three
class tasks, while the sparse reverse block can win on Digits.
These numbers do not establish a hardware energy or asymptotic
bit-complexity advantage.

Reproduce from repository root with pinned learning_requirements.txt:

    python applications/recognition_unified/native_exponential_learning_replay.py
    python -O applications/recognition_unified/native_exponential_learning_replay.py

[Code](native_exponential_learning.py) · [Replay](native_exponential_learning_replay.py) ·
[Exact certificate](native_exponential_learning_certificate.json) ·
[Benchmark](native_exponential_learning_benchmark.json).

10,541 finite checks include independent Taylor interval overlap
controls, marked stationary cut action, RC-1 exact contraction,
every binary/ternary word through length five over three rates,
all split points, order reversal, malformed inputs and HOLD.
General statements follow from the written algebra; finite cases
are not proofs by enumeration of the entire domain.
