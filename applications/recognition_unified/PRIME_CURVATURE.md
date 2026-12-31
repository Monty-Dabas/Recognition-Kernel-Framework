# PRCL-1–5 — Prime Recognition Critical-Line Curvature
**Author: Monty.** Riemann-inspired continuation of [PNP Algebra / PR #42](PNP_ALGEBRA.md), pinned main `01deb65ef6af0414d69f700141b41be67c11c2a1`. This research treats the proposed "recognition before the cut at the curvature level" as an exact, falsifiable mathematical construction. The **P vs NP Millennium problem remains open** in this work.

## 0. Source and distinction from the RH programme

Compare Monty's actual signed prime–Gamma source in [Publications SLCD-1–6 at pinned PR #474 head](https://github.com/Monty-Dabas/Publications/blob/db1690b34c9fe67d3426eb3fc23caa6d3095cde4/papers/shunya-location-uniform-dominance/THEOREM.md) (blob 0454b80300668c89f0db853b8b9d305fb93d9c15). That source uses the true J(s) containing zeta'/zeta, digamma and polar terms, and its actual signed Gaussian-weighted Fourier/Taylor cancellation; its relative coefficient dominance does not exclude all negative points. The present source is a **new finite squarefree Euler/Dirichlet representation of Boolean formulae**, not an identification with J(s), the RH zero measure, a prime–Gamma cancellation proof, or a consequence of RH. No hypothesis of RH, an unproved positive signed source, or new foundational axiom is used.

## PRCL-1 — Exact prime-labelled pre-cut diagonal curvature

Let F be any CNF over n Boolean variables. Write a∈{0,1}^n for an assignment, f(a)∈{0,1} for its satisfaction indicator. Take distinct primes q,p1,…,pn with q≥2; q is an anchor, not a Boolean variable. Define

    N(a)=q ∏_{i=1}^n p_i^{a_i},
    L(a)=log N(a)=log q+∑ a_i log p_i.
    D_F(s)=∑_{a∈{0,1}^n} f(a) N(a)^(-s).

Unique factorization proves a↦N(a) is injective. The finite Dirichlet polynomial D_F is entire; no infinite prime product, analytic continuation, zero-free zone or convergence hypothesis is needed. If all assignments satisfy F then D_F(s)=q^(-s)∏(1+p_i^(-s)), exactly the finite squarefree Euler product. For arbitrary F the same product is filtered by its Boolean projector.

Define the finite diagonal algebra of functions on the assignment cube with entrywise operations; no Hilbert-space primitive is required. Let X_i(a)=a_i be the Boolean coordinate idempotent. For a literal l, let V_l be its falsity projector: V_x=1−X_i, V_¬x=X_i. For a clause C let Q_C=∏_{l∈C}V_l, with the empty product 1. Then

    P_F=∏_{C∈F}(1−Q_C),          L=log(q) I+∑ log(p_i) X_i.

Each product is of commuting idempotent diagonal functions. A clause projector Q_C equals 1 precisely when every literal is false. The product P_F(a) equals f(a), so P_F²=P_F and every diagonal entry is 0 or 1. The description by local factors has size polynomial in the CNF description; the full diagonal has 2^n entries. Define the unnormalized trace τ as sum of diagonal entries. Entrywise exponential gives D_F(s)=τ(P_F exp(−s L)). This identity is constructed **before** solving SAT; it does not assert the trace can be evaluated in polynomial time from the local factors.

Select the user's critical-line parameter s=1/2+it. Set R_F(t)=Re D_F(1/2+it) and define the recognition curvature at t=0:

    K_F=−R_F''(0)=τ(P_F L² exp(−L/2))
       =∑_a f(a) (log N(a))² / sqrt(N(a)).

**Proof.** For each assignment the real summand is f(a) N(a)^(-1/2) cos(t log N(a)). The finite sum is twice differentiable, and twice differentiating at zero proves the displayed formula. All weights are strictly positive because N(a)≥q≥2, and f(a) is nonnegative. Consequently

    F satisfiable ⇔ P_F≠0 ⇔ D_F(1/2)>0 ⇔ K_F>0,
    F unsatisfiable ⇔ D_F(1/2)=K_F=0.

There is no numerical tolerance, no cancellation, and no implication from local nonzero terms without evaluating the global filtered trace. The anchor is necessary for the curvature equivalence in this construction: without q, a formula admitting only the all-false assignment has log N=0 at its unique solution, hence its unanchored curvature is zero. With q it is strictly positive. The proof also holds for any real σ in place of 1/2, replacing weights by N^(-σ); thus choosing the RH critical line alone gives **no special complexity advantage**. The result is a finite algebraic and analytic representation of NP decision, not a proof of P=NP.

### Spectral injectivity before the cut

The frequencies λ_a=log N(a) are pairwise distinct. If two finite weighted spectral sums at σ=1/2 agree identically as functions of t, subtract them and differentiate at zero for orders 0,…,r−1 where r is the number of distinct frequencies in the union. The resulting Vandermonde matrix with entries (−iλ_j)^k has determinant ∏_{i<j}(−iλ_j+iλ_i)≠0. Hence every difference coefficient vanishes. In particular the full phase-resolved Dirichlet representation retains the exact satisfaction function. This is a finite injectivity proof, not a bound on the cost of acquiring spectral data or determining exponentially many coefficients. A single curvature is sufficient for decision because the structure is positive, not because it reconstructs the truth table.

## PRCL-2 — Exact weighted residual moment algebra (RCE + ECC)

For formal corresponding weights w0,w1,…,wn and frequency labels l0,l1,…,ln define a weighted generating function over the satisfying assignments. The anchor is w0, l0. Each monomial has weight W=w0∏_{a_i=1}wi and additive frequency Λ=l0+∑ a_i li. Its second-order moment jet is (W,WΛ,WΛ²). Extend a jet by summing over alternatives.

For two independently composed portions with weights multiplying and frequencies adding, the exact product law is

    (A,B,C) ⊙ (a,b,c) = (Aa, Ba+Ab, Ca+2Bb+Ac).

Proof: expand (Λ+λ)^2=Λ²+2Λλ+λ² and distribute the finite sums. It is associative and commutative because it is the jet of multiplication of the formal exponential generating series through degree two, with actual second derivative as the third coordinate. The zero jet is (0,0,0) and multiplicative identity is (1,0,0). Each variable set true contributes (wi,wi li,wi li²); set false contributes the identity. A free variable contributes the sum of both. Apply the existing independent [RCE proof checker](complexity.py) before constructing the weighted DAG. Each rule has the following weighted analogue:

* false → zero; true → product of free-variable factors on its remaining scope;
* free → free factors of the removed variables times the child;
* unit → multiply by the variable's true factor if forced true, identity if forced false;
* branch → false child plus true-variable jet times true child;
* split → product of children on disjoint scopes.

The same exhaustive partition of assignments used by RCE proves each rule preserves the weighted sum; induction on the proof DAG proves correctness for the original CNF. Adding the anchor jet exactly once yields the final output. Hash-consing the monotone circuit shares exact local computations and preserves coefficients by ECC-1. The three outputs at wi=p_i^(-1/2), li=log p_i (including anchor) are D_F(1/2), the first log moment, and K_F. The exact rational evaluator can evaluate arbitrary rational surrogate inputs for deterministic tests, but does not pretend rational surrogates are actual primes' irrational weights or logs.

The number of arithmetic circuit operations is polynomial in the number/size of the input proof DAG nodes and scopes, since each node uses a bounded number of jet operations per factor/child plus cached free factors. This is a **proof-size-sensitive** result. It is not a polynomial upper bound in CNF input size: the prior RCE-1d all-order residual lower bound and adaptive solver's resource boundaries remain in force. No new assumptions about the complexity of arbitrary SAT are used.

## PRCL-3 — Curvature sign without floating point and certified critical-line values

Every output of the constructed circuit is a polynomial in weights and labels with nonnegative rational coefficients; only addition, multiplication, 0, 1 and positive constants appear. All critical-line weight and log inputs, including the anchor, are strictly positive. On this positive domain the positivity of an addition is the OR of the child positivity bits and the positivity of a multiplication is the AND of its child bits. Induction on the topological order gives an exact Boolean support evaluator; no transcendental arithmetic is required to decide the sign once the monotone DAG is available.

For actual value bounds, use S=2^b, a=floor(sqrt(p S²)) computed by integer square root. Then a/S ≤ sqrt(p) < (a+1)/S; reciprocation gives exact positive lower and upper bounds S/(a+1) ≤ p^(-1/2) ≤ S/a. Write p=2^k r with 1≤r<2. For x∈[1,2] set u=(x−1)/(x+1)∈[0,1/3]. Integrating the geometric series of 2/(1−u²), or differentiating the uniformly convergent series on [0,1/3], gives

    log x=2∑_{j=0}^∞ u^(2j+1)/(2j+1).
    0 ≤ log x−2∑_{j=0}^{M−1} u^(2j+1)/(2j+1)
       ≤ 2 u^(2M+1)/((2M+1)(1−u²)).

Apply this to x=2 and r and add k log 2+log r. All partial sums and bounds are rational. Because every gate of the moment circuit is monotone for nonnegative inputs, evaluating at the vectors of lower and upper endpoints encloses the actual three real moments. The exact sign check does not depend on interval resolution; if the arithmetic bit gate refuses, no numerical result is fabricated. These enclosures are proved analytically and independently replayed by direct truth-table endpoint evaluation, including nested refinement and UNSAT zero control.

## PRCL-4 — Precise P vs NP gate and obstruction to a circular argument

The local prime-labelled projector and its curvature identity are succinct before a global read. But the operation "decide whether this curvature is positive" on arbitrary succinct projector inputs is **exactly SAT** by PRCL-1. In particular a uniform algorithm taking every finite CNF and outputting the Boolean curvature sign in deterministic polynomial bit-time (including construction, representation, trace/cut, and sign read) would solve SAT in polynomial time. Since SAT is NP-complete, that suffices for P=NP. Conversely, if P=NP there is a polynomial-time SAT decision procedure and hence a polynomial-time sign procedure for this restricted family, not necessarily one computing its full weighted value. The NP-completeness reduction is a condition on a new algorithm, not an established P=NP proof.

An especially concrete sufficient route: construct, directly from arbitrary CNF in polynomial time and size, any monotone positive-domain circuit whose curvature output has the correct zero/nonzero semantics. Then Boolean OR/AND evaluation gives polynomial-time SAT. **Our implemented compiler does not meet that gate**: it starts from a verified RCE counting proof, which can take superpolynomial/exponential resources. A small symbolic projector described before the cut does not automatically imply a small positive evaluation circuit. The all-order grid example is a barrier to one complete residual construction, not a lower bound on every possible curvature algorithm. Exact value evaluation, #SAT, and sign decision are distinct tasks. We make no inference from RH to P=NP.

A unique all-true solution has K=(log N_max)^2/sqrt(N_max), where N_max is the product of n+1 distinct primes. This tends to zero very rapidly as n grows (N_max≥(n+2)! for the first n+1 primes, and log² x/sqrt x is decreasing for x>e^4). Thus fixed absolute precision or fixed sign tolerance would fail on some instances; this is not an exponential **bit** lower bound, and support-based sign evaluation avoids that issue. The hard problem is constructing an accessible exact sign representation without first solving SAT. No novel complexity solution is claimed.

## PRCL-5 — RIA/advisory adapter and future research

`describe_projector` constructs the local factors/prime labels without a SAT call and evaluates an individual assignment. `prime_observe` is an optional RIA reasoning endpoint returning exact SAT/UNSAT, checked model count, satisfying signed assignment with its squarefree prime label when one exists, and the prime moment plan. It consumes the existing RCE proof checker and v0.4 Circuit; it does not rerun the quantum calculator, infer an empirical law, or perform an IEL transaction. It is not a replacement for existing RIA source-bound trace/observation modules, and no new external system integration is asserted.

Next mathematical target: **native zero-recognition without enumeration**. Can a native pre-cut EMK/recognition operator compute the nonzero support of the filtered Euler product in polynomial bit-time directly from its local factors, without constructing an all-completions quotient or an existing SAT proof? Derive or refute a concrete factorization/transport bound, not another equivalent reformulation. A polynomial upper bound in a restricted width class is insufficient, and proving a universal lower bound for restricted monotone/ordered carriers alone does not settle P≠NP. This is the remaining open gate.

## Reproduction and benchmarks

Python 3.12, standard library. Exact normal and optimized replay; no Python assert used for correctness.

```sh
python -Bm applications.recognition_unified.prime_curvature_replay --verify
python -OBm applications.recognition_unified.prime_curvature_replay --verify
python -Bm applications.recognition_unified.prime_curvature_replay --benchmark --pairs 7 --repeats 3
```

10,428 finite checks: 256 exhaustive 2-variable CNF subsets, 192 seeded bounded random CNFs, edge cases; direct diagonal projector entries, unique prime labels, formal signed rational moment outputs vs independent enumeration, anchored support, actual critical-line rational enclosures and nested refinement, malformed and tampered proof refusal. [Frozen certificate](prime_curvature_certificate.json). This is not a universal formal-proof assistant validation of a complexity conjecture.

Matched 14-variable structured implication pairs, exact model count 2,187 and identical rational surrogate moment triples; median of three local repeats, compilation, proof verification and acquisition included where indicated.

| Method | ms |
|---|---:|
| Ordered proof compile+verify+moment evaluate | 2.644 |
| Adaptive proof compile+verify+moment evaluate | 2.350 |
| Warm adaptive moment evaluate | 0.280 |
| Direct assignment enumeration | 105.252 |
| Conventional hand-factorized numeric moments | 0.126 |

Ordered has 29 proof nodes/271 arena nodes; adaptive 23 proof nodes/253 arena nodes. Strong conventional factorization wins; the extra exact evidence and representation describe capability, not unique speed. Actual critical-line interval evaluation at 24 bits for square roots and 12 log terms: 5.360 ms, exact positive support certified. [Benchmark JSON](prime_curvature_benchmark.json). This is not measured RH arithmetic, a physical curvature sensor, a quantum speed result or timing guarantee. The code implementation limits prime variables to 31 to use the existing 64-input Circuit, 50,000 arena nodes, RCE proof-node and coefficient/value gates; bounds precision≤128 bits and terms≤64. The theorem for arbitrary finite n is not limited by these implementation budgets. Conservative HOLD propagates and no read after resource denial is claimed.
