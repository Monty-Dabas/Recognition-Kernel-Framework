# RSE v0.4 — MP Gold same-projection spectral edge

31 December 2026 · finite exact engineering adapter · Monty

Source: [MP Gold 06](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/d566f65cbfaa269d02ad4a04335d3dd5e11dafb9/mp_gold/06_unified_seam_block_krylov.md). It uses the finite positive-pairing sector of the declared cut carrier: one marked source K, seed map, ordered K words, and retained/complementary projections P,Q. This is a rational Euclidean chart, not construction of the full Lambda tower. Zero specialization is ordinary block-Krylov on the same matrix and pairing; the source/mark are retained, not inferred from a Fourier score. v0.1–0.3 remain unchanged. The matrix is a separate explicitly supplied response operator (not automatically manufactured from the RSE phase transform).

## Exact theorem

For a real rational symmetric n-by-n K, write V_m=span{K^j S:0<=j<=m}. Orthogonalizing rational vectors without normalization preserves the span; a rational orthogonal complement is constructed by extending with coordinate vectors. One plateau means all later words remain in the span (K maps it to itself). This says nothing about missing eigenspaces. Orthogonal decomposition gives K in blocks A,B*,B,D. In the orthogonal unnormalized basis v_i, coefficients C_ij=<v_i,Kv_j>/||v_i||². The two diagonal blocks are similar to symmetric matrices by diagonal scaling; their eigenvalues are real, and Gershgorin row sums give upper bounds a,d (choose a largest-magnitude eigenvector coordinate in the coefficient chart). Cross coupling has norm squared <= Frobenius squared b²=sum_{i in Q,j in P} C_ij² ||v_i||²/||v_j||². All refer to the same projection.

For any unit pair x,y in the two blocks, the Rayleigh quotient is at most a||x||²+2b||x||||y||+d||y||². The matrix [[t-a,-b],[-b,t-d]] is positive semidefinite iff t>=a,d and (t-a)(t-d)>=b². Hence these rational inequalities certify max spectrum <=t without a square root. For an empty block use the other bound. If a normalized basis-vector Rayleigh quotient exceeds t, it witnesses failure. Otherwise HOLD; bounds need not decide every instance.

An optional nonnegative tail delta is a **conditional input**, an independently established same-space operator norm error ||K_actual-K||<=delta. Use t-delta for PASS and lower-delta>t for FAIL by the variational inequality. The routine does NOT validate external tail provenance, accept arbitrary infinite carriers, or automatically transfer an envelope to RH. For an infinite zero extension one must additionally include the outside spectrum and validate a global tail. No spectral-index count or physical law is claimed.

## Matched verification

The independent baseline tests tI-K positive semidefinite using exact symmetric Schur pivot elimination: negative diagonal rejects, positive pivot is removed by congruence, and all-zero diagonal is PSD iff all entries are zero (a nonzero off-diagonal makes a negative two-coordinate form). Every PASS/FAIL must agree. HOLD is not counted as success. 4,374 exhaustive finite comparisons, including 2,096 HOLD, plus eight boundary/malformed/hidden-complement controls. The matched baseline gives exact binary truth and can be stronger. The current implementation constructs a dense full complement and is not matrix-free or faster than optimized Lanczos/LOBPCG; benchmark sparse matvec, verified complement bounds, exact bit complexity and total wall energy separately before any performance claim.

Run python -B -m applications.recognition_spectral.edge_replay --verify and the same with -OB. Python 3.12 required. Source hash and results are captured in EDGE_CERTIFICATE.json. No frozen evidence changed.
