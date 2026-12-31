# RSE v0.3 — Collision-rescaled finite information guard

Author: Monty · 31 December 2026 · standalone exact rational diagnostic.

Motivation: the [SHAI draft, PR #465](https://github.com/Monty-Dabas/Publications/blob/dd64ed3b9cd7294833c58693283a0816c59d88fb/papers/shunya-absolute-information/THEOREM.md)
isolates a collision-rescaled distinguished mode and fixed Poisson-smoothed
information scale. The following finite proofs are independent of its
infinite prime-source bounds, zero-free estimates or RH gate.

## Input contract

Distinct declared labels j carry nonnegative rational masses w_j and
rational complex unit phases u_j. M=sum w_j>0, D=sum w_j².
Set p_j=w_j/M, W_m=sum_j w_j u_j^m, h_m=W_m/M.
Label collision C=D/M² and wrapped collision C_w=sum_phase
(sum_{j at that phase}p_j)² must remain separate. D is fixed by
the declared label convention; splitting labels can change D while
leaving the same circular measure. Do not change labels to tune a score.

### RSE-I1 — Exact rational all-harmonic weighted energy

Choose rational 0<r<1 and s=r². Then

    Q = sum_{m>=1} s^m |W_m|²
      = sum_{i,j} w_i w_j (s c_ij - s²)/(1-2s c_ij+s²),

where c_ij=Re(u_i conjugate(u_j)) is rational.
Proof: expand |W_m|², interchange a finite pair sum with the absolutely
convergent geometric series; Re[s z/(1-s z)] has the stated quotient
for |z|=1. Its denominator is at least (1-s)²>0.
The result Q is nonnegative despite signed pair terms.
Grouping identical phases preserves every W_m and Q exactly, but
must preserve the separate label diagonal D.

Truncating at m=N gives exact partial sum Q_N with
0<=Q-Q_N<=M² s^(N+1)/(1-s), by |W_m|<=M.
Both the grouped rational pair formula and independent iterative harmonic
sum have been checked. Pair work O(K²), for K distinct positive phase
classes, versus O(K N) for a truncated direct sequence, excluding
rational bit complexity. Either method may be preferable. Conventional
identical-phase grouping and geometric sums tie this result.

### RSE-I2 — Certified smoothed Shannon interval, without floating logarithms

For the positive phase probability measure convolved with the Poisson
kernel K_r(theta)=(1-r²)/(1-2r cos(theta)+r²), the resulting density f
relative to normalized uniform measure lies between
l=(1-r)/(1+r)>0 and u=1/l. It has mean one. The Fourier
coefficients of f are h_m r^|m|; summing the absolutely convergent
geometric series and orthogonality gives

    integral (f-1)² = 2 Q/M².

For x in [l,u], integrate the second derivative 1/x of
x log x-x+1 twice from 1 to x. Its bounds (x-1)²/(2u)
and (x-1)²/(2l) integrate to

    Q/(u M²) <= I=integral f log f <= Q/(l M²).

Multiplying by M²/D gives the exact rational interval

    Q/(u D) <= A=I/C <= Q/(l D).

For a declared tolerance T>=0 on A only, PASS if the upper bound
is <=T, FAIL if the lower bound is >T, HOLD otherwise. This
is a mathematical interval gate on a specified finite positive measure,
not a classification calibration, measured physical entropy,
statistical significance or operational release decision.
The distinguished first-mode ratio R=|W_1|²/D is also exact,
and R=|h_1|²/C; no inference from small ordinary normalized harmonic
alone is valid without its label collision scale.

## Exact controls

[Certificate](INFORMATION_CERTIFICATE.json): 5,776 checks, 80 positive
quarter-turn mass patterns, three smoothing factors, four truncation orders,
non-quarter rational phase tests, exact one-phase geometric series,
malformed cases. Uniform four-phase atoms have zero first harmonic but
nonzero higher-mode variance. Two versus 2,000 separately declared
labels on the same two phase classes have exactly identical normalized phase
measure, normalized first moment squared 1/250000 and ordinary Shannon
interval, but a factor 1,000 difference in the collision-scaled score.
At tolerance 1 the first measure PASSes and the second FAILs under their
different label conventions. This is a scope/scale control, not a permissible
way to change labels within a real monitoring contract.

    python -m applications.recognition_spectral.information_replay --verify
    python -O -m applications.recognition_spectral.information_replay --verify

Application: fixed-label sensor or model residual phase telemetry,
declaring amplitude, label identity, phase and absolute score threshold
before evaluation. A small normalized statistic need not certify the
collision-scaled quantity. Negative signals can be represented by a
declared phase reversal only if it preserves the intended observation
semantics; this module does not silently convert signed values to masses.
Real measurement uncertainty, error propagation, task labels, matched
hardware benchmarks and threshold calibration remain necessary.
No hardware energy, deployment or RH claim.
