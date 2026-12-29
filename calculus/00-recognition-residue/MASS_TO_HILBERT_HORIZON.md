# MH-1–6 — An actual infinite-dimensional mass-to-Hilbert representation horizon

29 December 2026 (IST). Exact written continuation of [Representation Horizon RHT-1–8](REPRESENTATION_HORIZON.md) and the existing [N07–N08 mass completion and resolvent](../../operator_foundation/theory/02_COMPLETION_AND_MEMORY.md). This is a bridge for a specific already defined infinite native operator algebra. It is not a general assertion that every native operator has a Hilbert representation, every conventional operator belongs to the native mass algebra, or that the mass norm is a C*-norm. No physical time, probability, new source-distribution hypothesis or individual conjecture is used.

## MH-1 — Scalar and carrier comparison

Use N07's inherited Archimedean completed radial ordered field R_Sigma and C_Sigma=R_Sigma+iota R_Sigma, iota²=-1, with dagger central scalar conjugation. Use its specified absolute-value completion. The rational cut map a↦sup{r rational:r<a} embeds the Archimedean ordered field in ordinary R: density of rational brackets, monotonicity, and rational addition/multiplication brackets prove the order-preserving field identities. The image contains Q, and the absolute-value completion implies it is all R, since every real is the limit of rationals and these rationals are Cauchy in the native absolute value. Thus the admitted coordinate comparison extends to C_Sigma→C by iota↦i and preserves dagger. This does not assume a conventional Hilbert space as the native primitive.

Write z for the compared complex coordinate. N07's scalar gauge is D(z)=|Re z|+|Im z|, so

    |z| ≤ D(z) ≤ sqrt(2)|z|.

The inequalities follow respectively from the triangle inequality and (|a|+|b|)²≤2(a²+b²). Consequently the actual N07 carrier

    K_1={k=(k_ij):sum_ij D(k_ij)<infinity},
    A_Sigma=C_Sigma 1 direct-sum K_1

is absolutely summable in ordinary complex entry modulus as well. Its native norm and operations remain those of N07; we only choose a conventional representation target.

Let H=ell²(I) over the conventional complex scalar coordinate, where I is the same countably infinite face set in N07. For the canonical basis, E_ij x=<e_j,x>e_i (inner product linear in x). It has operator norm 1. Define the bridge

    B(a,k)=a I_H + sum_ij k_ij E_ij.

The series converges absolutely in bounded-operator norm, since sum |k_ij|<infinity. Every finite partial sum of the kernel is finite rank, and its norm limit K is compact (compact here means the operator-norm closure of finite-rank operators, equivalently the usual compact ideal on this Hilbert carrier). Hence B(A_Sigma)⊆C I_H+K(H). Its restriction on finite-support vectors is the actual N07 matrix action; absolute completion also agrees on the native ell¹ vector carrier, which embeds continuously into ell². No invented operator weights are used.

## MH-2 — Faithful algebra and dagger correspondence

For finite-support kernels, matrix composition and reversal are exactly their native products and dagger. For general kernels, truncate the absolutely summable entries to finite sets. The N07 submultiplicative norm makes each product converge in native mass norm. The bridge estimate

    ||B(a,k)||_op ≤ |a|+sum_ij |k_ij| ≤ D(a)+M(k)

allows passing the identities to the operator-norm limits; multiplication and operator adjoint are continuous there. Thus

    B(xy)=B(x)B(y),  B(x†)=B(x)*,  B(1)=I_H.

The bridge is injective: if B(a,k)=0, off-diagonal entries of k are zero and k_ii=-a for every i. I is infinite; unless a=0 these diagonal entries are not absolutely summable. Hence a=0 and k=0. This is an actual faithful bounded conventional representation of the N07 mass-algebra carrier, no positivity selection or state-specific observation required. It uses the particular absolute-summability construction, not every abstract dagger algebra. The usual Hilbert structure is a property of the selected conventional representation.

## MH-3 — Exact difference between native and conventional completion

Finite-coordinate matrix units are in the image. Every rank-one operator |u><v| on H is the operator-norm limit of finite-coordinate rank-one operators: approximate u,v by finite-support u_n,v_n, and use the bound

    || |u><v| - |u_n><v_n| || ≤ ||u-u_n||||v|| + ||u_n||||v-v_n||.

Finite-rank operators are finite sums of rank-one operators. By the definition of K(H) as their norm closure, finite matrices are norm dense in K(H).

The unitized compact algebra C I_H+K(H) is closed. Proof: along an infinite orthonormal sequence e_n, every finite-rank F satisfies F e_n→0, as each of its finitely many coordinate functionals has square-summable coefficients; operator-norm approximation gives K e_n→0 for every compact K. Hence

    ||a I_H+K|| ≥ |a|.

A norm-Cauchy sequence a_n I_H+K_n therefore has Cauchy scalars a_n. Subtract their scalar limits: K_n are operator-norm Cauchy and converge in the closed compact ideal. This proves closedness. (An enumeration of the countable I chooses the orthonormal sequence; it is not a clock.)

Consequently

    closure_op B(A_Sigma) = C I_H+K(H).

The inclusion B(A_Sigma)↪C I_H+K(H) is generally strict. For instance, the diagonal operator with entries 1/n under a fixed enumeration is compact by finite-coordinate truncation; it cannot have the form aI+K with K entries summable unless a=0, because its diagonals tend to 0 and a summable diagonal tends to 0. With a=0 its harmonic diagonal is not summable. Thus an explicit conventional complete operator lies outside the native mass-completed algebra, though it is an operator-norm limit of native finite packets.

Nor is the bridge isometric in the native mass norm. The rank-N diagonal projection p_N has M(p_N)=N but ||B(0,p_N)||=1. For p_N/N, the native norm equals 1 while the operator norm is 1/N. There is no continuous inverse of B from its image with operator norm to native mass norm. This is the exact norm-horizon distinction; the N07 C*-failure example is not repaired by pretending the norms are equal.

## MH-4 — The returning two-sided kernel remains native

This gives a stronger analytic bridge than norm density: for any K,L from K_1 and any bounded Hilbert operator T, the sandwich K T L (where K,L denote their represented kernels) has absolutely summable matrix entries.

Write t_mn=<e_m,T e_n>. Then |t_mn|≤||T||. The scalar series for (KTL)_ij is absolutely summable and

    sum_ij |(KTL)_ij|
      ≤ sum_ijmn |k_im| |t_mn| |l_nj|
      ≤ ||T|| (sum_im |k_im|)(sum_nj |l_nj|).

To justify the matrix identity first use finite truncations of K,L, then their operator-norm convergence; the nonnegative absolute sum bounds the tails and hence the entrywise sums. The scalar comparison D≤sqrt(2)|.| makes the resulting kernel native K_1. Thus

    M(KTL) ≤ sqrt(2) ||T|| M(k) M(l).

The result uses the actual N07 mass carrier. It does not assert that one-sided products KT or TL with an arbitrary bounded T retain native entry mass. Two-sided return is the mathematically relevant repair.

## MH-5 — Exact inverse-closedness across the horizon

Let x=(a,k) in A_Sigma, X=B(x)=aI_H+K. Suppose X has a bounded two-sided inverse T on H. Necessarily a≠0: otherwise X is compact; T X would be compact, since finite-rank approximation of X survives multiplication by T, but I_H is not compact. Indeed every finite-rank operator F on infinite-dimensional H has a nonzero unit vector in its kernel, giving ||I_H-F||≥1.

Since X T=T X=I, K commutes with T. The inverse identity is exact:

    T = a^(-1) I_H - a^(-2) K + a^(-2) K T K.

Proof: T=a^(-1)I_H-a^(-1)KT from X T=I, and multiplying the same equation by K gives KT=a^(-1)K-a^(-1)K²T=a^(-1)K-a^(-1)KTK. Substitute. By MH-4, KTK belongs to the represented native summable kernels. The displayed inverse therefore belongs to B(A_Sigma). Injectivity of B then proves that its native preimage is a two-sided inverse of x. Conversely a native inverse is carried to a conventional inverse by MH-2.

This is a constructive algebraic inverse formula (not an algorithm for finding T from scratch): a conventional bounded inverse, whenever established, has its exact native scalar and two-sided-memory decomposition. It introduces no new positivity or contraction assumption.

## MH-6 — Spectral correspondence theorem on the specified infinite carrier

For every native x and compared scalar lambda, apply MH-5 to lambda 1-x. It is invertible in the native mass algebra iff lambda I_H-B(x) is boundedly invertible on H. Hence, under the established scalar identification,

    spectrum_A_Sigma(x) = spectrum_B(H)(B(x)).

At every common resolvent point,

    B((lambda 1-x)^(-1)) = (lambda I_H-B(x))^(-1).

This full spectral-set equality is not a numerical spectral estimate and does not require normality. Its proof is the source-faithful inverse-closedness of the actual N07 algebra, even though the two completions have different norms and the native algebra is a proper dense subalgebra of the conventional unitized compact algebra. The result also reveals the distinction between the spectrum of the full operator and a spectrum after lossy observer compression.

The mathematical lesson is precise: a faithful representation horizon can preserve the entire invertibility/spectral structure while the native and conventional completion topologies differ. No inference to arbitrary bounded operators, unbounded differential Hamiltonians, a general C*-identity in mass norm, physical dynamics, or any conjecture is made.

Existing proofs and certificates are unchanged. Written theorem with exact constructive identities and negative controls; no new executable certificate, independent review, or formalization.
