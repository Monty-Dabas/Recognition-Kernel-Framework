# NRLE v0.4 — Native Curvature-Driven Recognition Learning (NCRL-1–5)

Author: Monty · 1 January 2027. Main continuation of
[NRLE v0.3](JOINT_RECOGNITION_MEMORY.md) at
[5d607e6](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/commit/5d607e6531f3881c0f85d32b105c7dec5afb62d6)
and [NRLE v0.2](ADAPTIVE_RECOGNITION_LEARNING.md). The separate
[NGRE geometric restoration experiment #54](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/54)
remains a draft, pinned for comparison at 3ac5411; not merged or modified.
This addition is a finite, exact supervised learning/recognition adapter;
no new foundational postulate, statistical distribution assumption,
physical TVSP/VTSP selection or RH conclusion.

## Source audit: what was genuinely missing?

| Source at pinned revision | Actual formula or role | NRLE v0.3 gap |
|---|---|---|
| [T48](../../theorum/48_emk_algebra_cut_graded_curvature_theorem.md), [T43](../../theorum/43_bilateral_jet_flow_recognition_capstone_theorem.md) | In the declared cut K, actual cut-loop curvature is F=[G_e,G_o]; T48 explicitly computes -2b(dR+cRK). | IJRM used signed orthogonal rank defect and RC-1 pool, not T48 as a target-driven class-cut score. |
| [EMK Seam Curvature terminology](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/SEAM_CURVATURE.md) | Cut-loop coefficient, corrected connection curvature, selected thermodynamic curvature, memory-relative and distributional seams are distinct. | Do not conflate them or call a Gram norm universal curvature. |
| [Exponential change operator](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/verified/vault-latex/operator_exponential/main.tex), [NJC-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/native-jacobian-cut-certification/THEOREM.md) | X=aR+bK, X²=(b²-a²)I, exact circular/hyperbolic/parabolic exponential identity. | No such certified mixed operator exponential in the NRLE class recognition path. |
| [F00-E native Euler exponential](../../theorems/foundation/F00E_NATIVE_EULER_FROM_IOTA_COMPLEX.md), [weighted native completion](../../operator_foundation/core/weighted_completion.cjs) | Factorial series in the earned completed cut field / typed finite word certificates. | Not absent in the framework; this finite two-coefficient adapter uses scalar rational interval witnesses, not a new scalar completion. |
| [NT-3 selected curvature](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/native-thermodynamic-curvature/THEOREM.md), [TET](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/native-tvsp-exponential-transport/THEOREM.md) | F^H=-[H^-1 d_i H,H^-1 d_j H]/4; ordered observer transport U'=-A U, U^T H U=H(0). | Actual TET-source geometry is separate NGRE work; no physical constitutive field in the classifier. |
| [RC-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-einstein/RESTORATION.md), [IDS-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-recognition-geometry/INTRINSIC_DIRECTION_SELECTION.md) | Signed graph/Cayley comparison, D=(I-W)^T(I-W); declared pool (I+W)/2 may restore active response. | Already specialized in IJRM-2; not the same as [G_e,G_o] or sector sign. |

NCRL fills two actual gaps: (i) cut-loop native curvature supplies the
exact target gain of a supervised partition refinement; (ii) actual
circular, hyperbolic and parabolic generator exponentials perform
signed-pair recognition of probability order. It keeps the prior
high-accuracy tree representation and joint memory unchanged. This
is not an autonomous physical curvature-first classifier, nor a
claim that calling standard Gini learning "curvature" invents a different
statistical objective.

## NCRL-1. Native cut-loop curvature equals a target gain after a declared readout

Use the actual T48 matrices

    I=[[1,0],[0,1]], K=[[0,1],[1,0]], R=[[0,-1],[1,0]],
    RK=[[-1,0],[0,1]].

They obey K²=I, R²=-I, RK=-KR. The cut grading is A→KAK.
The even sector is span(I,K), odd sector span(R,RK).
For a finite supervised leaf of n records divided into positive
children L,R with counts l_j,r_j, n_L=sum l, n_R=sum r, define
the signed target contrast for class j:

    s_j = l_j/n_L - r_j/n_R.

Declare a unit even anchor G_e=K and odd marked response G_o,j=s_j R.
This explicit adapter uses the existing signed contrast (not an
additional physical constitutive hypothesis). By T48,

    F_j=[K,s_j R]=-2s_j RK.

The coefficient f_j=-2s_j retains the signed response; F_j is odd,
and the zero coefficient occurs iff the two child rates agree for
that class. The class vector of signed curvature coefficients is
necessary: replacing it with only its squared length erases directions.

**Theorem.** For every admitted split, the unaugmented empirical
Brier gain of ANRLC-2 is exactly

    G = (n_L n_R/(4 n)) sum_j f_j²
      = sum_j (n_R l_j - n_L r_j)²/(n n_L n_R).

**Proof.** By T48 [K,R]=-2RK and central scalar multiplication,
f_j=-2s_j. ANRLC-2 gives G=(n_L n_R/n)||s||², yielding the first
formula. Clear denominators to get the second. Positive children
ensure denominator >0; G>=0 with equality iff all signed curvature
coefficients vanish. Interchanging sides reverses all f_j, but not
G. This is the actual admitted cut-loop coefficient, not an arbitrary
quantity relabeled curvature. QED.

A maximal-G greedy split is exactly a maximal weighted squared
target-curvature split in this adapter. This neither identifies general
metric curvature with Gini nor guarantees unseen risk improvement.

### NCRL-2. Integer curvature-gate execution and exact equivalence

Multiply f_j by n_L n_R to get the integer coefficient
F_j=-2(n_R l_j-n_L r_j). Compare candidate ratios
A/B=sum F_j²/[4 n n_L n_R] using positive-denominator cross products.
Do not form fractions for each candidate. Only the chosen gain is
normalized. T48's signed curvature gate yields the exact same largest-G
candidate and tie order as the original v0.2 Fraction tree. By induction
over deterministic candidate subsampling and routing, **all** trained
structures, leaf histograms and held-out probabilities agree; no
accuracy or ranking change is allowed in this matched experiment.
Zero gain remains a non-admission, not proof of full-bank closure;
ANRLC's XOR blindness and atom repair remain needed.

Strong conventional comparator independently clears the ordinary
squared histogram objective to the numerator

    n n_R sum l_j² + n n_L sum r_j²
        - n_L n_R sum (l_j+r_j)²

over n n_L n_R. Expansion gives the same ratio; ordinary integer Gini
can attain the same computational improvement. All three fitters
have the same menu, records, candidate selection and thresholds, and
use exact no-overflow int64 histograms (record cap 2^31-1), with
Python unbounded integers for products. The curvature version is
not strict UGD arithmetic or a new logic gate technology. Timing
compares from encoded data onward, excludes shared menu compilation,
and is not a correctness gate.

### NCRL-3. Native circular / hyperbolic / parabolic change

For central rational a,b, use X=aR+bK. The original source proves

    delta=b²-a²; X²=delta I;
    exp(tX)=C_delta(t) I + S_delta(t) X;
    C_delta²-delta S_delta²=1,

where the entire C and S are the even/odd factorial series.
For delta<0, circular; delta>0, hyperbolic; delta=0, parabolic
(nilpotent, including X=0). The two-term identity follows because
R and K anticommute. K, the central cut, and the selected generator
have different roles, as do delta and T48 F. For the mixed generator,
G_e=bK, G_o=aR, F=-2ab RK. Zero F need not imply zero X or zero delta;
opposite signed generators can share delta. A circular nonzero
generator can have zero cut-loop curvature in this grading (pure R).
Hyperbolic growth is possible (pure K along its + eigenline).
Thus neither "curvature zero" nor "exponential" proves restoration.

Certified computation: write z=delta t² and q=|z|. Truncate C and S
through index m (degrees 2m and 2m+1). If
2q <= (2m+3)(2m+4), every absolute ratio after the first omitted term
is <=1/2; so total omitted absolute tails are bounded by

    E_C=2 q^(m+1)/(2m+2)!,
    E_S=2 |t| q^(m+1)/(2m+3)!.

This follows by series absolute convergence and geometric summation.
The operator entries are certified rational intervals obtained
by linear combination of C,S intervals. Nonzero transcendental
exponentials are NOT claimed to be exact rational matrices.
delta=0 or t=0 is evaluated exactly, other inputs beyond the
declared tail/order budget return HOLD, not fabricated precision.
No square root, transcendental or floating point call is needed
for the interval computation. Matrix-series oracle, inverse
identity interval and signed-sector controls are independently
checked. The proof is for finite matrices only.

RC-1/NGRE's symmetric restoring pool is a **different** operator.
A source-specified contraction or damping rule is needed for actual
restoration of an exponential flow. For example on the same two
matrix carrier, adding a declared central term -mu I yields
exp(t(X-mu I))=e^(-mu t) exp(tX), and
d||v||²/dt=2v^T(bK-mu I)v <= -2(mu-|b|)||v||².
Thus mu>|b| gives a strict Euclidean norm bound. This is a
conditional design rule, not a derived universal mu, not executed
in the probability tournament, and not a physical clock.
Positive hyperbolic generator can grow even when F=0, so
blindly applying restoration to all regimes would be wrong.

### NCRL-4. Signed native exponential recognition of class order

For two class probability scores p_i,p_j from a fixed v0.3 model
with C>=2 classes, center them at the declared uniform score:

    u=p_i-1/C,       v=p_j-1/C.
    a=(v-u)/2,       b=(u+v)/2,
    X=[[0,u],[v,0]]=aR+bK,
    delta=uv,        F=-2ab RK=(u²-v²)RK/2.

This defines the learning readout's actual two-channel generator and
T48 curvature. Opposite signed centered scores give the circular
sector, same nonzero sign hyperbolic, a zero centered score parabolic.
This is a representation of centered class evidence, **not** evidence
that physical TVSP switches sectors. The signed orientation u,v
and ordering of classes are retained; delta alone is even under
exchange. For example u=-v≠0 gives delta<0 and F=0 yet has a
nonzero signed read. Hence even curvature alone is blind.

At the fixed dimensionless comparison parameter t=1, the difference
of off-diagonal entries of U=exp X is

    U_01-U_10 = S_delta(1)(u-v).

Because each centered probability belongs to [-1,1],
|delta|<=1. Use NCRL-3 with m=1: S>=1-1/6-1/60=49/60>0.
Thus the signed interval of U_01-U_10 has exactly the sign of
p_i-p_j, except equality gives zero exactly. A deterministic
tournament from the lowest label index and replacement only by
strictly larger value gives the same argmax as the original rational
probabilities. This is an exact, fully realized **operator readout**:
the deployed replay evaluates C,S and the matrix interval for each
pair, obtains the signed contrast and checks the decision. It does
not merely name an ordinary comparison an exponential. This path
is more expensive than direct argmax; its current advantage is
mathematical typed sector/certification evidence, not speed.
Ties use the same label rule; a comparison outside the certified
scope may HOLD, e.g. an inadequate tail budget or a circular
angle outside the no-wrap range. It neither changes the model
probabilities nor claims a novel predictive objective.

### NCRL-5. Combined recognition learning / memory preservation

Train with NCRL-2, then encode the trained routing trees in IJRM-1's
joint support rank memory (all selected count coordinates, no hidden
historical training records needed for the frozen read interface).
Decode and compile exactly as IJRM-5. NCRL-2 guarantees identical
training paths; IJRM guarantees the exact leaf class counts and
compiled probability vectors; NCRL-4 guarantees the same recognized
class, with certified three-sector operator evidence on comparisons.
No new independent linear learned-memory coordinates are required
by the readout because all operator coefficients derive from the
same probabilities. Generated interval matrices and cached inference
data are extra computation/metadata, not free memory. This connects
the existing native algebra, adaptive learning, intrinsic memory
and exponential change without silently replacing earlier models.
New source feature acquisition or actual geometric training flows
still require additional contracts.

## Evidence plan and baseline rules

Locked four real sklearn datasets and exact NRLE v0.2 split (seed
20270101); use the same fit-only menu, fit+dev labels and heldout
rows. Second split of those same datasets with seed 20270107 plus
a fixed binary task on the bundled 442-row diabetes regression
dataset (threshold original longitudinal target >=150, not a
clinical diagnosis or a clinically validated threshold). This is
a new task on a familiar real dataset, not an independent external
replication; no hyperparameter retuning based on its test outcomes.
25 trees as the original NRLE v0.2; held-out labels masked outside
training. Same feature representation and probability outputs for
each three-way comparison: native curvature integer, original
v0.2 Fraction gain, independently cleared conventional integer
gain. All three exact trained trees and their gains must match.
Joint rank state count validation and exact probability comparisons
precede the signed exponential tournament. Accuracy unchanged by
construction; the newer split is a robustness check of arithmetic
equivalence, not a claim of statistical outperformance.

The local benchmark records encoded training and operator-only
tournament (input already compiled probability vectors) vs direct
argmax. Training timing is paired three-repeat medians on locked
tasks; single observational timing on new partition tasks. Same inputs,
outputs and seeds across the three fitters. Floating ML accuracy
from v0.2 remains archived, not rerun as a new proof. No hardware,
RAM, unbounded execution or physical energy claims.

## Recorded results (Python 3.12, local)

15,376 exact algebra checks; 586,742 actual candidate curvature scores per
backend; 225 exact equal tree structures per backend; 1,473 held-out
probability vectors and signed tournament decisions across the locked
and second partitions, including the extra threshold task. All matched.

| Task | Locked correct / n | Second split correct / n |
|---|---:|---:|
| Iris | 36/39 | 33/39 |
| Wine | 45/45 | 41/45 |
| Breast cancer | 135/143 | 137/143 |
| Digits | 434/454 | 430/454 |
| Diabetes longitudinal threshold (nonclinical artificial task) | — | 80/111 |

All 8,905 pair comparisons are certified; 5,825 circular, 3,074
hyperbolic, 6 parabolic, 1,344 ties (ties retain label ordering), no
HOLD in the bounded probability workload. This is sector coverage,
not eight thousand independent predictions. No new predictive
accuracy claim. Digits remains the same 434/454 locked result as
NRLE v0.2/v0.3 and the archived raw/same-menu forest remains 440/454.

| Locked fit, ms | NRLE old Fraction | Native curvature integer | Conventional cleared integer |
|---|---:|---:|---:|
| Iris | 87.44 | 62.15 | 54.82 |
| Wine | 240.83 | 126.71 | 127.41 |
| Breast cancer | 445.58 | 278.69 | 212.81 |
| Digits | 2563.48 | 1989.31 | 1539.84 |

All exact structures, gains and model probabilities match. Native
integer curvature fit was about 1.29× faster than old Fraction on
Digits and 1.90× on Wine in this local run. The stronger conventional
cleared integer fit was faster on three locked cases. Exponential
tournament is deliberately slower: locked Digits 478.28 ms vs
3.27 ms direct argmax on **already computed probabilities**.
This is an actual three-sector certified readout, not a fast replacement
for direct integer argmax. Direct argmax remains the efficient
equivalent route whenever operator evidence is not required.
The separate NGRE remains the experiment studying actual TET source
geometry and restoring policy; no universal speed or source selection
claim follows from this main classifier adapter.

## Replay

[Engine](native_curvature_learning.py) · [Replay](native_curvature_learning_replay.py) ·
[Exact certificate](native_curvature_learning_certificate.json) ·
[Local benchmark](native_curvature_learning_benchmark.json).

```sh
python -m pip install -r applications/recognition_unified/learning_requirements.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python applications/recognition_unified/native_curvature_learning_replay.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -O applications/recognition_unified/native_curvature_learning_replay.py
# Optional observational benchmark rerun, not a frozen correctness assertion:
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python applications/recognition_unified/native_curvature_learning_replay.py --benchmark
```

Exhaustive rational EMK generator grid, mixed cut commutator and grading,
direct independent matrix factorial series, inverse/invariant
enclosures, all class-histogram triples, all 256 Boolean response
masks, all rational centered-score pairs, zero-curvature/nonzero
generator and hyperbolic growth controls, exact nilpotent and budget
HOLD controls. Real frozen outputs are exact rational certificates of
model equivalence, not proof of external label correctness. Normal and
optimized Python explicit verification. The two source identities were
already proved in the framework; this is their scoped use, proof and
execution in the native learning path. No prior source/branch edited.
