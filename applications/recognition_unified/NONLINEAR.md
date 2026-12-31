# URE nonlinear recognition adapter 0.1 — NSB1 and NSB2
Monty · 31 December 2026. Additive experimental module under URE. The existing URE v1.0–1.2 code, spectral gates and prior evidence are unchanged. This separate **prediction/diagnostic** interface does not authorize actions or certify physical stability.

## What mathematics supplies the engine

Pinned sources, Publications revision `1aacf3c4ad54dba79ca6676dc6df02095e906ad7`:
[NSB1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/nonlinear-spectral-blindness/NSB1_NONLINEAR_SPECTRAL_BLINDNESS.md),
[NSB2](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/nonlinear-spectral-blindness/NSB2_NONLINEAR_RESPONSE_CLOSURE.md),
[source audit](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/nonlinear-spectral-blindness/SOURCE_AUDIT.md).
Combine the marked nonlinear response with the finite-observable closure of [MR-04](../../theorum/morphic_recognition/04_future_complete_linear_recognition.md) and target repair principle of [SR-04](../../theorum/stratified_recognition/04_physical_observer_minimum_sensor_repair.md).

| Source | Engine capability | Scope and potential product |
|---|---|---|
| NSB1 T1/T2 | Coefficient markers and formal fixed-point jet responses | Declared polynomial models, exact ordered-loop differentiation; AI model checking, controller diagnostics. Spectrum-only observations cannot identify nonlinear coefficients. |
| NSB1 T3 | Exact quartic oscillator energy and parameter from calibrated derivatives | Nonlinear sensing/identification proof-of-concept. Singular observation refuses; noisy real measurement needs a separate uncertainty budget. |
| NSB1 T4 + NSB2 T4 | Two-dimensional local response-curvature reconstruction | Calibrated material, battery and electromagnetic constitutive analysis; not a field experiment. Two-component vector probe and both eigenvalue gradients required. |
| NSB1 T6 | Finite-depth refusal policy | No general neighborhood, stability or smooth-germ claim from finitely many local coefficients. |
| MR-04 + NSB1 | Exact polynomial future-output memory | Generic declared polynomial dynamics; only if exact finite span closes within budgets. |
| SR-04 + NSB1 | Minimum weighted polynomial-feature repair | Trusted feature catalogue and **linear decoder**; not optimal arbitrary nonlinear sensing. |
| NSB2 T2/T3 | Potential-preserving transformation / Hessian integrability checks | Next module: derivative-commutation, composition and bias calibration. Open-set identity cannot be inferred from finite samples. |
| NSB2 T4, n>=3 | Marked mixed cubic responses | Next module: recover missing binomial(n,3) components with calibrated frame; not a count for curvature-only sensing. |

### 1. Exact nonlinear memory theorem (engineering specialization)

Let F_a be each declared rational polynomial action on R^n, E_i the polynomial output functions, and P act by P_a f=f composed with F_a. Let W be the linear span of E_i composed with every finite allowed action word, including the empty word. W may have infinite dimension. For a degree cap D, polynomials of degree at most D form a finite linear space of dimension binomial(n+D,D).

The compiler starts with independent target polynomials. For each added basis function b, it substitutes every declared F_a into b using exact rational arithmetic; it appends the result only if linearly independent. It does **not** truncate high-degree terms. Degree/product/term/rank budget overflow raises HOLD by exception. This is conservative: even an intermediate overflow that would cancel may refuse.

If the queue closes, every P_a b belongs to span(B), where B is the final basis. Conversely every appended member is in W by construction. Induction on word length gives W=span(B). For each output and substituted basis function the compiler computes an exact sparse linear decoder. Hence with z=B(x), the update is z'=M_a z=B(F_a(x)), and E(x)=D z. The result is exact on every rational state (the identities hold on R^n) and for every finite declared word, **not merely a sampled finite horizon**. Compilation does not guarantee eventual success on all models: x->x² with output x has unbounded polynomial degree.

Minimality: any k-feature encoding with linear reads and linear updates must express every word output as a linear combination of its k feature functions. Thus k>=dim W, and B attains equality. Constants are counted as features; affine decoders or nonlinear decoders may need fewer. Monomials are linearly independent as polynomials; we do not apply a linear-kernel argument to arbitrary nonlinear encoders on the monomial manifold. This is the finite invariant-observable (Koopman/Carleman) connection to existing theory, not a literature novelty claim.

The finite-jet helper instead uses the common fixed point zero, discards degrees above r explicitly and is **not** an exact trajectory decoder. Its degree filtration has diagonal blocks depending only on DF(0) (NSB1 T1). The sparse coefficient bank stores all nonzero model markers, with zeros supplied by the complete declared model. For unrestricted fixed-linear-part jets the smooth recovery count is n[binomial(n+r,r)-n-1] (NSB1 T2). It does not infer coefficients from an uncalibrated black box.

### 2. Acquisition theorem

For installed polynomial features S and target basis B, linear recovery is possible iff span(B) is contained in span(S), by polynomial coefficient equality. The minimum unrestricted extra independent scalar features is dim span(S+B)-dim span(S), attained by extending S with target rows. For up to 12 declared positive-cost offers enumerate every subset and minimize cost, then cardinality, then index order. This is exact catalogue optimization, not an asymptotic advantage. For example a supplied x measurement allows x² via a **nonlinear** decoder, but that is outside this adapter's linear repair contract. No noisy or physically impossible measurement is authenticated by this plan; acquisition from an actual supplied state is separate.

### 3. Calibrated nonlinear response modules
For qdot=p, pdot=-k q³, k>=0, z=q², differentiation gives z'=2qp, z''=2p²-2kz² and E=(z''+3kz²)/4. For z>0, k=(z'²-2zz'')/(4z³); at the regular crossing z=z'=0 and z''>0, k=-z^(6)/(18 z''²). The observed derivatives must originate from the specified model and calibration; denominators state the conditioning boundary. A negative k, singular denominator or inconsistent energy data refuse.

In NSB2 T4's positive simple 2D Hessian model, a nonzero known v and measured vector Hv, together with trace h1+h2, determine the full H in the orthogonal basis v,Rv. The exact determinant must equal h1*h2. In lab coordinates the spectral projectors P_i=(H-h_j I)/(h_i-h_j) satisfy partial_k h_i=tr(P_i partial_k H). Symmetry of the third derivative supplies four unknown components (U_xxx,U_xxy,U_xyy,U_yyy); the four gradient contractions determine them uniquely since in an eigenframe each is a repeated-index component. Solve these identities exactly with no approximate eigenvector rotation. Use NSB1's determinant curvature formula to obtain the local Gaussian response curvature. Tests include the actual same-spectrum flat/curved pair at c=1 and (2,0), with curvature 0 and 1/16; repeated eigenvalues and inconsistent probe refuse. This is conditional local reconstruction, not measured spacetime curvature or neighborhood flatness.

### 4. Performance and verification

The synthetic shear actions x'=a x, y'=y+b x² with other coordinates sign-flipped have two-dimensional future-output span for target y, even at n=64. At n=64, retained rank is 2 vs 64 full state coordinates (96.875% fewer independent features, not bytes). The optimized conventional direct reduced recurrence uses y and x², and on this workload a²=1. It is much faster than general compilation/replay. Full direct simulation is also compared, rather than requiring a huge polynomial lift for the conventional baseline.

See [local timing record](NONLINEAR_BENCHMARK_LOCAL.json). Five interleaved repetitions of 1,000 steps with exact output equality; compilation separated; physical sensing, process RSS, serialization and power not measured. The URE adapter is slower at 8D, faster than full direct at 32D and 64D, and slower than conventional specialized reduced state at all three sizes. Do not advertise general speed or energy advantage. The advantage here is automatic exact identification of sufficient memory across the declared action family.

Frozen [certificate](NONLINEAR_CERTIFICATE.json) binds code and replay bytes by SHA-256; 12,909 finite checks include 11,100 direct nonlinear trajectory outputs, 1,260 formal degree-diagonal controls, 120 loop-marker and actual-loop checks, 388 quartic identities, 20 curvature comparisons and negative controls. Finite checks complement the written proofs. Run:

```sh
python -Bm applications.recognition_unified.nonlinear_replay --verify
python -OBm applications.recognition_unified.nonlinear_replay --verify
python -Bm applications.recognition_unified.nonlinear_benchmark
```

The nonlinear API has explicit degree<=12, variables<=64, sparse-term/product/rank and catalogue budgets. It can refuse on resource overflow and cannot guarantee closure of an arbitrary nonlinear system. The adapter provides predictions and diagnostics only; existing URE linear PASS/FAIL/HOLD contracts are not bypassed or generalized. A future integrated execution gate must establish the actual lifted action bound (and, separately, the physical model and uncertainty). No unrestricted AI, arbitrary nonlinear state recovery, hardware or commercial claim.
