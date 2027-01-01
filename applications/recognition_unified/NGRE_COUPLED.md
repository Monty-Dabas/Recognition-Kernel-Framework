# NGRE v0.2 — coupled restoration, exact target and recognition learning

**Monty · 1 January 2027.** Additive research continuation on PR #54;
v0.1 proofs, code, source snapshots and certificates remain unchanged.
The control is [RKF main f2c0367](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/f2c0367f730f6d565221785ff246fbfcf67922b8),
including NRLE v0.1. This extension is independent of main and is not a
new foundational assumption, universal solver, physical model or proof of
superiority to optimized conventional learning.

## Source gates

[NGRE v0.1](NGRE.md) uses actual TET-TVSP source-layer transport,
[RC-1 restoring sign/pool](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-einstein/RESTORATION.md)
and [IDS-1 marked graph cut](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-recognition-geometry/INTRINSIC_DIRECTION_SELECTION.md).
The [MR-04 future-complete memory](../../theorum/morphic_recognition/04_future_complete_linear_recognition.md)
and [NRLE v0.1](NATIVE_RECOGNITION_LEARNING.md) are control contracts.
The new finite response E is supplied, not chosen from nature by a TVSP
label exchange. Coherent transport alone is an isometry. Pooling and
complementary reset are explicit computational policies. No physical-clock
or thermodynamic rate is imported.

## NGRE-C1 — full coupled geometric restoration

For E:Q^n -> Q^m in an admitted positive Euclidean chart define the IDS
skew operator on the retained/complementary pair

    S=[[0,-E^T],[E,0]],   K=diag(I_n,-I_m).

S^T=-S, so I-S is invertible: (I-S)x=0 implies ||x||²=x^T Sx=0.
IDS gives W=(I+S)(I-S)^(-1). RC-1 gives its symmetric affine pool

    M=(I+W)/2=(I-S)^(-1).

Multiplication gives W^T W=I and M^T M=(I-S²)^(-1).
The fixed space is ker S = ker E ⊕ ker E^T; its orthogonal complement
contracts because -S²=diag(E^T E, EE^T) is positive definite there.
In the scalar case this is precisely NGRE v0.1. A genuine signed E is
retained: reversing E reverses the skew response while leaving E^T E
unchanged. Neither the original E nor the curvature of the source is
itself erased. Pure rotation, zero-rank and small positive modes are
explicit negative controls. No uniform rate for arbitrary E.

## NGRE-C2 — target-aware complementary return

Define a task E x≈b, with supplied target b, and one explicit computational
readout policy: start each comparison with (x,-b); apply M; read its first
component x' and the resulting complementary residual y'. Algebra gives

    (I-S)(x',y')=(x,-b)
    y'=E x'-b,
    x'=(I+G)^(-1)(x+h),   G=E^T E,   h=E^T b.

The reset/target injection is a declared policy, not an assertion of
conservative physical evolution or an equivalence with all original
full-state targets. It retains the actual residual whenever required.
The equilibrium condition is G x*=h, and

    ||E x-b||² = ||E x*-b||² + ||E(x-x*)||² .

Proof: expand the square; E^T(E x*-b)=0 kills the cross term.
The nullspace component of the initial x is fixed in every primal step
since (I+G)^(-1) acts identically on ker G and h is orthogonal to it.
Consequently the unique limit with that component is the closest
least-squares minimizer to the initial state. From zero initialization
it is the minimum Euclidean norm solution. All nonzero G eigenvalues
contract; on the active subspace the squared distance after k steps
is bounded by (1+delta)^(-2k) times the initial squared distance for
any valid lower positive spectral bound delta.

A nonzero least-squares residual r=E x*-b satisfies E^T r=0 and
r^T b=-||r||², so it is an exact left-null inconsistency witness.
The exact-equality task returns HOLD_EXACT rather than passing a
least-squares answer as exact. The declared least-squares task may
return its true optimum with nonzero loss. No universal conversion
of SAT, language, or arbitrary nonlinear tasks to this quadratic
equilibrium is claimed.

## NGRE-C3 — exact equilibrium jump, rank and spectral certificate

G is symmetric PSD; a zero diagonal in a PSD Schur complement implies
the entire active row is zero by considering two-coordinate test vectors.
Positive Schur pivots form a maximal nonsingular principal submatrix
G[I,I]. If h is outside the range, reject. For full rank solve G x=h
directly. With rank r<n, let A=G[I,:] and write the minimum-norm
solution x=A^T z. The selected equations give AA^T z=h[I].
Since A has full row rank, AA^T is positive definite. Check *all*
original rows Gx=h exactly, including omitted dependent rows. Range
consistency holds for h=E^T b because ker G=ker E. For a nonzero initial
state x0 solve only the correction with h-Gx0, preserving ker G.

The kth exact finite primal return is

    x_k=x*+(I+G)^(-k)(x0-x*).

Repeated binary powering gives the exact final output, not its full
trajectory. The direct equilibrium certificate uses no convergence
tolerance and does not pretend finite iterates have reached that limit.

Let d=det(G[I,I])>0, T=tr(G)>0. The rth elementary symmetric sum of G's
eigenvalues is the sum of its order-r principal minors; all are
nonnegative, and rank r makes that sum the product of nonzero
eigenvalues. Therefore lambda_min^+(G) >= d/T^(r-1).
This lower bound can be weak, particularly near singularity. Rank
zero has no active rate and is handled separately. No rate can be
claimed independently of the source. The exact implementation checks
PSD by Schur elimination (a negative pivot or zero pivot with nonzero
remaining row fails). With integer Gram, maintain an integer Schur
record a=det(G[I,I])*Schur; moving to a positive pivot d' updates
a_new=(d' a - a_col a_row)/det(G[I,I]). This is the usual determinant
identity, with exact division; skipped zero rows leave the determinant
unchanged. Rational inputs use the exact rational alternative. For
integer nonsingular solve, fraction-free Bareiss elimination uses
the same bordered-minor identity, followed by exact back-substitution;
zero pivots fall back to ordinary pivoted rational elimination. The
final equations are checked with integer cross multiplication or
exact fractions. These are conventional exact-algebra mechanisms,
not a claim of independent discovery.

## NGRE-C4 — recognition moment memory for real learning

Use the frozen NRLE binary feature cuts and their downward support
family D; feature phi_s(x)=product_{j∈s} x_j for s∈D. Train a
multi-target classifier by minimizing squared loss on the one-hot
label vectors Y from zero coefficients. It outputs scores and argmax,
not calibrated probabilities. The Gram and cross moments are

    G[s,t] = sum_records phi_(s union t)(x)
    H[s,c] = sum_records 1[y=c] phi_s(x).

The product identity uses binary idempotence x_j²=x_j. Therefore store
one unlabelled moment per distinct union U=D∨D and class moments per
s∈D. The child ledgers add exactly on batch merge and the original
examples need not be replayed. This representation is sufficient for
the complete declared normal-equation target. It is not claimed to be
linear-minimal in bits: unlabelled moments for s∈D are redundant with
class sums; we retain them for simplicity. All required associations
are computed, not supplied by a training fit. Existing NRLE singleton
moment equality need not fix a pair Gram: even histories 00,11 and odd
01,10 share class-singleton counts but have different joint moment.
Thus a schema extension needs the union moments or actual history,
not inference from a blind ledger. This is the precise missing
recognition gate.

The declared least-squares optimum is computed by C3 on G,H for all
classes. Its exact loss is N-tr(W^T H) for one-hot outputs. Each new
observation changes only the stored active moments. An integer common
denominator of W gives an exact compiled score numerator vector; ordinary
integer sums over active features give the full rational scores after
division, or the same argmax without division. Cache only active feature
indices, never held-out decisions. Strong dense integer scoring and
ordinary exact normal equations are equivalent comparators.

UGD v0.1 strict event count is unchanged: do not relabel this rational
equilibrium arithmetic an associative strict UGD carrier. This extension
does not claim general UGD acceleration.

## NGRE-C5 — multi-class entropic-style guard

The original [EG-v5](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/entropy-gates/THEOREM.md)
is a calibrated-binary-model formal contract, not an arbitrary
multiclass classifier. The following derived readout uses its
margin principle, not a claim that EG-v5 directly describes this
model. Quantize each exact coefficient w to round(Lw)/L with
positive integer scale L. Each coefficient error is <=1/(2L).
With k active binary features each class score error is at most
k/(2L); therefore if the top rounded integer score minus the
second score exceeds k, the true exact argmax is uniquely the same.
This is a sufficient, not necessary, certificate. A nonpositive
or marginal gap yields HOLD; the exact integer score backend supplies
a fallback decision. Ties are not silently passed. The gate only
certifies the numerical decision relative to fitted coefficients; it
does not guarantee correctness against unseen labels. This is a
new scoped guard, not faster physical entropic hardware.

## NGRE-C6 — matched real-data experiment and limits

Run from root using Python 3.12 with the same dependencies as NRLE plus
SymPy 1.14.0 for the independent exact normal-equation baseline.
The existing NRLE result certificate blob 81c58b6d20e86abd9ba30ab75997efb7d8d0fd18
is pinned and checked, with all original dataset and split SHA-256 values,
fit-only ranked features and cut thresholds reproduced. Identical
fit+dev records and held-out test indices, with identical 4/8 binary
features. No raw-data feature advantage, no tuning on test. The
model family differs from NRLE's selected-cut conditional estimator;
accuracy comparison is task-level, not proof of faster identical
algorithms. The exact conventional solver uses the same feature family
and normal equations with a separate nullspace correction. NumPy
int64 statistics are exact within these small record counts; float
lstsq is an approximate comparator. No clinical use.

- [Coupled exact certificate](NGRE_COUPLED_CERTIFICATE.json)
- [Real-data exact certificate](NGRE_REAL_CERTIFICATE.json)
- [Local timing record](NGRE_REAL_BENCHMARK_LOCAL.json)

    python -B -m applications.recognition_unified.ngre_coupled_replay --check
    python -OB -m applications.recognition_unified.ngre_coupled_replay --check
    python -B -m applications.recognition_unified.ngre_real_data --check
    # optional observational speed replay; use --benchmark separately

The exact data certificate compares all unrounded held-out scores
to independent exact conventional coefficients, original NRLE accuracy,
merged vs separately acquired moments, complete normal equation and
actual training objective. The grade of the solver is restricted to
these declared finite positive rational tasks. The next branch target
would be an adaptive higher-information source, sparse coupled
operators and a routing criterion between NRLE and NGRE, with genuine
new held-out data and exact-vs-approximate speed and memory comparisons.

### Results: 1 January 2027

54,720 exact coupled checks passed (normal and optimized) plus the
unchanged v0.1 certificate; 2,694 real rows and 5,078 exact held-out
class score comparisons. The 681 held-out examples are the same ones
as NRLE; the following counts are not independent multi-seed estimates.

| Dataset | NRLE v0.1 | NGRE v0.2 / exact conventional | Rank / feature support | Union ledger / symmetric Gram+cross slots |
|---|---:|---:|---:|---:|
| Iris | 33/39 | 33/39 | 11/16 | 64/184 |
| Wine | 41/45 | 43/45 | 37/42 | 323/1029 |
| Breast cancer | 133/143 | 133/143 | 35/42 | 281/987 |
| Digits | 234/454 | 334/454 | 42/42 | 617/1323 |
| Total | 441/681 | 543/681 | | |

The accuracy improvement is +102 correct on the locked split. The
conventional least-squares method using precisely the same features
and objective agrees on every exact coefficient and score. All four
approximate NumPy least-squares models also made identical top-1
predictions on these particular test rows. The full-feature NRLE
reference baselines (e.g. Digits 440/454 logistic/forest/MLP) remain
stronger on Digits; the coarse binary-feature loss is not removed.

| Dataset | NGRE exact equilibrium goal incl. stats and loss (ms) | SymPy conventional exact solve, given stats (ms) | Direct fraction scores query (ms) | NGRE warm integer exact scores (ms) | Dense conventional integer scores (ms) |
|---|---:|---:|---:|---:|---:|
| Iris | 3.58 | 26.42 | 6.29 | .162 | .196 |
| Wine | 60.45 | 159.93 | 22.51 | .408 | 1.564 |
| Breast cancer | 44.68 | 103.85 | 54.26 | 1.950 | 3.110 |
| Digits | 63.40 | 54.08 | 442.12 | 15.934 | 27.423 |

These are observational local three-repeat medians. NGRE exact
equilibrium is faster on three source-bound cases, slower on Digits.
Moment ingestion is slower than NumPy exact int64 Gram acquisition
in these small batch tasks. NumPy approximate fit/inference is much
faster than the exact paths. A specialized conventional sparse
integer readout can use the same compression and may tie NGRE.
Compiled score timing is warm; the benchmark separately records
compile and cold time. Slot counts count exact scalar fields, not
physical bytes; cache, code, metadata and integer bit lengths are not
included. They compare sufficient normal statistics, not NRLE's
smaller but different estimator.

At scale 256, the multiclass margin gate passes 38/39 Iris, 45/45
Wine, 143/143 breast cancer and 417/454 Digits (643/681) with zero
false passes *relative to the fitted exact argmax*. Its remaining
38 HOLDs use exact fallback. At scale 1024, 675/681 pass.
No accuracy credit is taken by discarding HOLDs. On Digits, guarded
labels are slower than direct integer label scoring in this run;
the gate is an optional certificate, not an automatic acceleration.
