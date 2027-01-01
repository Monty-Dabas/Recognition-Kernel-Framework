# NGRE v0.1 — Native geometric restoration experiment

**Monty · 1 January 2027.** Separate experiment; neither a replacement of
URE/NRLE nor a claim of a physical exponential-decay law. Frozen control:
[Recognition Kernel Framework main at f2c0367](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/f2c0367f730f6d565221785ff246fbfcf67922b8)
(which includes NRLE v0.1). URE v1.1 exact full-state Session is the applicable
coupled-row control; URE v1.2 row-monomial specialization cannot execute
general two-coordinate coupled rows. No existing proofs/definitions changed.

## 1. Source chain, not a phenomenological decay constant

- [TET-T1–6, source 9a06216](https://github.com/Monty-Dabas/Publications/blob/9a0621637b2cc12fb57eb6fd36e56daef8cf5f34/papers/native-tvsp-exponential-transport/THEOREM.md):
  the actual TVSP response tower supplies ordered exponential transport,
  and the pulled-back layer derivative is the next layer evaluated on the
  transported tangent. The fundamental invariant is U^T H(t) U=H(0).
  This is lossless transport, **not contraction**.
- [TPR-T2/T4/T5a, 29 December](https://github.com/Monty-Dabas/Publications/blob/784b42de999ead88e5b6a60c2f001ad4890a25f7/papers/layered-shunya/prime-gamma-flux/TWO_PATH_ANALYTIC_RECOGNITION.md):
  actual arithmetic exponential change and exact two-path projection ledger.
  The latter has strong convergence but an explicit obstruction to a
  uniform strict contraction. Do not import RH, a rate or a physical clock.
- [RC-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-einstein/RESTORATION.md):
  two matched isometric routes U,V define W=V^* U and D=2I-W-W^(-1).
  Coherent repetition preserves D-size. Its declared symmetric affine
  pooling rule M=(I+W)/2, acting only on the probe, yields
  M^*M=I-D/4 and geometric restoration on positive D sectors.
- [IDS-1/2](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-recognition-geometry/INTRINSIC_DIRECTION_SELECTION.md):
  the signed complementary response E selects the graph reflection J;
  relative to parity K the rotation W=JK is the Cayley transform of the
  skew graph generator. A sign is not recoverable from even curvature alone.
- [CRD-1/2](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-recognition-geometry/CIRCULAR_RECOGNITION_DYNAMICS.md),
  [MR-04](../../theorum/morphic_recognition/04_future_complete_linear_recognition.md):
  distinguish point return from full operator/word recognition, and retain
  every future-relevant distinction. Full residue, signed slope and
  selected count remain observable.
- [EG-v5](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/entropy-gates/THEOREM.md)
  is the newer 28 December five-check successor to v4.
  [UGD-A0](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-ugd-algebra/UGD_ALGEBRA_CONTRACT.md)
  excludes reassociation in the strict numeral representation.

The role exchange TVSP → VTSP is the research motivation. A bare exchange
of two labels is an involution and not by itself physical curvature,
contraction, or a relation between quantities of different types. The
actual source-derived example below replaces an untyped permutation with a
signed, oriented comparison. It does NOT prove that every dynamic cut
is this comparison, or that nature selects the RC-1 pool after a TV swap.

## 2. NGRE-1: exact twist and derived exponential restoration

On the admitted rank-two positive pairing, use equal-length orthogonal
coordinates and the existing EMK R=[[0,-1],[1,0]], R²=-I, K=diag(1,-1).
For rational marked signed IDS slope t, its graph rotation and RC-1 pool are

    W=(I+tR)(I-tR)^(-1)
      =[(1-t²)I+2tR]/(1+t²),
    M=(I+W)/2=(I+tR)/(1+t²).

Writing W=JK for the graph reflection J, the active difference W-I is
nonzero iff t!=0; W is exactly orthogonal. Thus D=(I-W)^*(I-W)
=4t²/(1+t²) I and M^*M=I/(1+t²)=qI. Both formulas follow by multiplication
using R²=-I and R^*=-R, not a fitted decay constant. Consequently

    r_n=M^n r_0,
    ||r_n||²=q^n||r_0||²,  q=1/(1+t²),
    M^n=q^(n/2) exp(n arctan(t) R).

The last identity is the ordinary rotation formula and the exact inherited
pool: the decay rate per *comparison* for the norm is log(1+t²)/2.
The implementation requires no logarithm or trigonometric evaluation.
If t=0, M=I and there is no decay. If t!=0 and r_0!=0 then every finite
r_n is nonzero because M is invertible. Exact limit recognition is zero
on this active plane; zero at finite tolerance is NOT exact zero.
A passive direct-sum sector with t=0 is fixed; on a full carrier its
values must not be discarded. The maps W,J and D themselves never relax.
This is a restoration law for a declared pooled record, not a new physical
law for intrinsic curvature or the Lambda tower.

## 3. NGRE-2: actual TET source at the pre-cut base

Take the unchanged TET source H(s,v)=[[2+mu v,1+mu s],[1+mu s,5]],
at s=v=0 and |mu|<=5. Compute C=H0^(-1)H_s, B=H0^(-1)H_v. From TET-T5,

    F_sv=-[C,B]/4=(mu²/324) [[5,25],[-10,-5]].

In H0 pairing, e=(1,0), f=(-1/3,2/3) are orthogonal, both squared
length 2. Direct multiplication gives F_sv e=-(5 mu²/108)f.
Choosing this actual ordered curvature operator as the marked response T
in IDS-1 selects t=-5 mu²/108; the reversed comparison order selects -t.
This choice of target response is the experiment (not a proof that the
compass selects it autonomously). The rotation is signed, and reversing
order changes it without changing q. At mu=1, t=-5/108 and q=11664/11689;
at mu=0 the source is flat and no contraction is obtained. No continuous
trajectory or higher-layer closure is inferred from finite source jets.
The TET source curve and orientation are not silently replaced with
an arbitrary four-slot chart change.

## 4. NGRE-3: exact compiled jump and target preservation

For t=p/b in lowest terms, b>0, represent R by the formal Gaussian
unit i. M is multiplication by b(b+ip)/(b²+p²).
Compute (b+ip)^n with binary powering in integer pairs, multiply by
b^n/(b²+p²)^n, and apply to the input pair. Induction on the return count
proves equality with each repeated URE full-state M action, for all inputs.
No intermediate record is claimed (its complete trace would cost at least
n outputs). The final-state task takes O(log n) pair multiplications
instead of n, **not O(log n) bit time**: exact denominators and numerators
can grow linearly in n bits. Conventional Gaussian powering uses precisely
the same algebra, as the strongest matched baseline illustrates.
The signature retains signed t and n, since D alone cannot distinguish
opposite rotations. Omitting the original record cannot recover arbitrary
future targets after taking the limit. This is consistent with MR-04.

## 5. NGRE-4: strict UGD event ledger and EG-v5 readout

For a specifically declared repeated same-scale mark (phase exponent 0,
seam +1, K=4), starting at the neutral digit, the UGD carry formula outputs

    n=0 : digit seam=0, ledger=0
    n>0 : digit seam=1, ledger=n-1.

Proof by induction with the actual carry rule: addition of the same
positive seam contributes exactly one ledger overflow after the first mark.
This is strict stored equality, including the scale, phase and ledger,
not merely charge equality. The count marks pooling events, not the angle,
vector, history of arbitrary signs or source winding. Mixed carries remain
order-sensitive; the existing A0 (-1,+1,+1) counterexample is replayed.
A closed ordinary event counter performs the same task; no claim of
general faster UGD arithmetic or new associative carrier.

Actual EG-v5 model code and UGD source are byte-preserved snapshots with
Git blob pins in ngre_sources/PINS.json. They are not redefined. For
the EG-v5 example, the robust score threshold 997/800, error budget 1/32
and required margin 1/8 are the source's values. In this pilot the first
coordinate of r_n is the only score perturbation; this is a declared
computational error interface, not a calibrated physical detector.

With e the supplied error limit, ||r_n||²=q^n||r_0||² is monotonically
nonincreasing. Doubling a search bracket and binary searching its interior
returns the *least* n within the budget for which the norm <= e.
If e=0 and r0!=0, or t=0 and the initial norm exceeds e, HOLD is mandatory.
If no bracket succeeds before the declared step cap, HOLD. This certificate
does not claim the least actual signed score crossing; it is the least
norm-certified crossing. Since |r_n[0]|<=||r_n||, the EG-v5 corner inequalities
give the required margin for every allowed input pair. The actual score
and residual are returned, along with n, strict UGD ledger and the original
EG-v5 model digest. Original EG-v5 fixed-sector marks must match; the UGD
event count is a separate record, not a sector change. Non-PASS gate
models, invalid drives or insufficient margins give HOLD.

## 6. Evidence, baseline and next gate

Run from root (Python 3.12):

    python3.12 -B -m applications.recognition_unified.ngre_replay --check
    python3.12 -OB -m applications.recognition_unified.ngre_replay --check
    python3.12 -B -m applications.recognition_unified.ngre_benchmark

The deterministic exact certificate is NGRE_CERTIFICATE.json.
The benchmark NGRE_BENCHMARK_LOCAL.json is a recorded local synthetic
measurement; seven repeats, separate compile time, traced Python peak
allocation, same full final exact residue, same gate output and strict
UGD ledger where applicable. No timing-based CI acceptance. Strong
conventional comparisons include direct integer recurrence, optimized
Gaussian integer power, closed counter, and optimized exact bracket-search
gate. Compare actual output contracts, not different decision/trace tasks.

Negative controls include coherent isometry with no decay, zero slope,
finite-time exact nonzero, reversed order hidden by even curvature,
bare swap, strict UGD nonassociativity and broken carry, wrong sector,
Gram mismatch, decoder/defect leakage, insufficient margin, invalid rail,
and insufficient restoration budget.

**Next integration choice:** develop a direct sum or sparse coupled source
block compiler with independently certified signed modes; ensure the
actual computational task is preserved before using this return as a
solver. Use mature URE/RCE/NRLE as the controls on the same real-data tasks,
including no-compression or near-zero slope adversarial cases. The
general TVSP-to-VTSP typed cut map, source-selected restoring policy,
general UGD arithmetic, physical restoration and universal speedup remain
open. Do not merge this experimental work solely because its synthetic
replay passes.

### 1 January local results

20,204 exact comparisons/checks passed under Python 3.12.16, normal and
optimized mode. Final-state medians in ms (compile separate):

| Returns | Existing URE v1.1 | Direct integer steps | NGRE jump | Optimized conventional power |
|---:|---:|---:|---:|---:|
| 1 | .016213 | .002678 | .007064 | .002732 |
| 32 | .108669 | .008622 | .009663 | .005779 |
| 256 | 2.029254 | .072301 | .023055 | .017927 |
| 1,024 | 27.299204 | .589415 | .104735 | .096123 |
| 4,096 | 787.480579 | 6.550195 | 1.125636 | 1.068792 |

The largest NGRE test is approximately 700x faster than general URE
step-by-step and 5.82x faster than direct integer steps. The optimized
conventional batch power is slightly faster, and all exact methods agree.
One-step and small cases do not support a general NGRE speed advantage.
The actual TET-source slope -5/108, 256-return end-state, agrees exactly,
and gives .074827 ms NGRE versus .068995 ms conventional power.
At 4,096 returns NGRE uses 23,064 traced peak Python bytes versus 24,640
for step-by-step URE; optimized power uses 27,020. Exact final denominator
size is 19,022 bits. This demonstrates why logarithmic operation count
must not be confused with constant-size state.

For a separate 955-return gate task (slope 1/10), the fully checked same
output takes 362.329216 ms conventional sequential, 2.906368 ms NGRE and
2.898402 ms optimized conventional. Strict UGD closed carry construction
takes .000863 ms versus 4.080385 ms strict sequential source replay for
4,096 identical positive event marks; a matched ordinary closed count
takes .000280 ms. The performance gain comes from mathematical compression
and fast powering, not from proven faster general UGD or entropic hardware.
The two approaches should coexist until cross-domain matched benchmarks
demonstrate when to select each.
