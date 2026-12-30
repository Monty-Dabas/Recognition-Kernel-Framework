# Universal Recognition Calculus on typed cuts

**URC-1–6 · 30 December 2026**

[Calculus](../README.md) · [Dynamic EMK geometry](../04-emk-connection/DYNAMIC_RECOGNITION_GEOMETRY.md) · [Exact controls](../04-emk-connection/verify_urc.py)

A detector can change, its input can change, and a prediction can fail because a previous cut discarded an intermediate state. What data separate those effects? The same finite differential handles all three. Its integral reconstructs the compatible endpoint data with an explicit ambiguity when information has been lost. In the positive sector the discarded part is a Gram matrix. Its rank gives the minimum dimension of a common repair. Its antisymmetric part feeds the [curvature calculation](../04-emk-connection/DYNAMIC_RECOGNITION_GEOMETRY.md).

“Universal” refers to the factorization in URC-1 for the declared algebra. RRC remains the parent logic. This chapter extends [T24](../../theorum/24_clock_free_recognition_seam_cut_calculus.md), [CH-1–4](../01-recognition-seam/CALCULUS_HORIZON.md), [MCC](MULTICUT_COMPOSITION.md) and [MPRC](MEANING_PRESERVING_REPRESENTATION_COST.md). The universal differential construction, block multiplication, linear duality and Gram factorization are standard. The questions here concern their joint use under the retained source and the recovery of the next source readings.

## Carrier and reading

Start with the full declared λ operator family. At each admissible label retain source and event carriers, lifts $Z_x$, arrows $A_e,U_e$ with $Z_y A_e=U_e Z_x$, both cut channels $P_x,Q_x=1-P_x$, the ordered path, and the specified pairing where used. Maps compose right to left. λ labels a family of operator data. Neither the edge index nor the recognition depth supplies a clock.

Use the linear sector over the characteristic-zero cut field, with finite fibres or bounded operators on supplied positive Hilbert fibres. Use a finite diagram with finite fibres for finite-dimensional linear solving. All finite path laws are local to the path. Restrictions to actual sections of a family must respect their declared operations. Projection to a visible block and evaluation at a distinguished label are different operations. The latter is denoted by $\pi_0$ when that label exists.

## URC-1. A single finite differential and its universal property

For a field of endomorphisms $F=(F_x)$ define on $e:x\to y$

$$
d_U F(e)=F_y U_e-U_e F_x.
$$

On a vector $u$ at $x$ and a response $v$ at $y$, the exact comparison is

$$
F_y v-U_e F_x u=F_y(v-U_e u)+(d_U F)(e)u .
$$

A changed reading alone cannot identify which contribution changed. Even with $U=1$, the initial scalar pair $(F_x,u)=(1,1)$ followed by $(F_y,v)=(2,1)$ or $(1,2)$ gives identical endpoint readings. Declaring the comparison transport is essential.

Let $\mathcal A$ be the unital algebra of admitted fields and give edge blocks the bimodule action $(F b G)_e=F_y b_e G_x$. Direct expansion gives

$$
d_U(FG)=(d_U F)G+F(d_U G),\qquad d_U1=0.
$$

For the algebraic tensor product let $\Omega^1=\ker(m:\mathcal A\otimes\mathcal A\to\mathcal A)$ with $m$ multiplication and outer actions. Set $\mathrm d F=F\otimes1-1\otimes F$. Every linear derivation $D$ into any unital bimodule has a unique bimodule factor $\Phi$ with $D=\Phi\mathrm d$.

**Proof.** Set $\Phi(\sum a_i\otimes b_i)=\sum D(a_i)b_i$ on tensors satisfying $\sum a_i b_i=0$. This is well defined by bilinearity. The extra term under left multiplication by $c$ is $D(c)\sum a_i b_i=0$. Right linearity is immediate. Since $D(1)=0$, this sends $\mathrm d F$ to $D(F)$. Uniqueness follows from $\sum a_i\otimes b_i=\sum(\mathrm d a_i)b_i$. Apply to $D=d_U$. No completed tensor norm or universality for arbitrary nonlinear observations is asserted. For a lossy observation, descent of a specified field or residual still requires equality on each observation fibre, including the guards of [URRC](UNIVERSAL_REPRESENTATION_CLOSURE.md).

## URC-2. Ordered chains and the two signs

Setting $F=P$ gives T24's $P_y U-U P_x=J-C$, with $J=P_yUQ_x$, $C=Q_yUP_x$. On a fixed cut and $U=X$ this is **minus** the ORDC convention $[X,P]$. For a path $p=e_n\cdots e_1$, define the integral of edge data $b$ by

$$
I_p(b)=\sum_{j=1}^n U_n\cdots U_{j+1}\,b_j\, U_{j-1}\cdots U_1 .
$$

Then $I_{qp}=I_q U_p+U_q I_p$ and $I_p(d_U F)=F_{\rm end}U_p-U_pF_{\rm start}$. Partition the sum at the join for the first identity. For the second, adjacent terms cancel in pairs. The same identity gives the ordinary commutator Leibniz rule for $[X,P]$ as a function of $X$ on fixed-cut endomorphisms.

A different chain rule acts on **values**. For $p(z)=\sum c_m z^m$ put

$$
L_p(B,A)[H]=\sum_{m\ge1}c_m\sum_{j=0}^{m-1} B^{m-1-j} H A^j .
$$

Then $d_U p(F)=L_p(F_y,F_x)[d_U F]$ on each edge, and
$L_{p\circ q}(B,A)=L_p(q(B),q(A))\circ L_q(B,A)$. Expand powers for the first formula. For the second, evaluate $p(q(T))$ for the triangular block $T$ with diagonal $B,A$ and upper block $H$. Taking the upper block proves the claim for every $H$, without any commutation between $A,B,H$. Also $d_U(F^{-1})=-F_y^{-1}(d_U F)F_x^{-1}$ when the indicated inverses exist, by the product rule. At a fixed cut $P$, $\delta X=[X,P]$ satisfies $\delta^2 X=PXQ+QXP$ and $\delta^3=\delta$ by the two corner signs. Higher commutators with one fixed projection therefore cannot replace refinement.

## URC-3. Integration, ambiguity and a compatibility test

Take a connected typed graph with invertible transports. Adjoin formal reverse edges for algebraic comparison with $U_{\bar e}=U_e^{-1}$ and $b_{\bar e}=-U_e^{-1} b_e U_e^{-1}$. This grants no reverse physical transition. Fix a root $o$ and a starting value $F_o$. A field integrating $b$ exists in the unrestricted vertex endomorphisms exactly when every based loop satisfies

$$
I_\ell(b)=F_o U_\ell-U_\ell F_o.
$$

It is unique for that initial value and is given by
$F_y=(I_p(b)+U_p F_o)U_p^{-1}$ for any path from $o$ to $y$.

**Proof.** Necessity is URC-2. The concatenation rule gives $I_{\bar p}=-U_p^{-1} I_p U_p^{-1}$. Apply the loop test to $\bar q p$ to obtain equality of the two reconstructed values. Appending an edge then verifies its equation. A spanning tree and one loop per non-tree edge suffice by the same argument. Free initial values differ by the commutant of all root holonomies. A projector-valued primitive must also pass $F_y^2=F_y=F_y^*$ at each vertex and any required family constraints. For a single scalar edge $U=1$, $F_o=0$, $b=2$, there is a field primitive but no cut primitive.

For singular arrows the finite-dimensional answer is exact as well. Use the full vertex endomorphisms and positive trace pairings. There is a primitive iff $\sum_e\operatorname{tr}(W_e^* b_e)=0$ for every compatible edge family $W$ satisfying at each $x$

$$
\sum_{e:\,t(e)=x}W_e U_e^*-\sum_{e:\,s(e)=x}U_e^*W_e=0 .
$$

Here $s,t$ specify the source and terminal vertex. Grouping the trace pairing with $d_U F$ by vertex gives precisely this adjoint equation. The range equals the orthogonal complement of the adjoint kernel in finite dimensions. Ambiguity is the space of intertwining fields $d_U F=0$. On a lone zero arrow any nonzero $b$ fails, even though there are no directed loops. This argument gives no closed-range assertion at infinite depth.

## URC-4. The integral of lost information and its least repair

On a supplied positive fibre let $P$ be an orthogonal cut of finite rank, $Q=1-P$, $R_P(T)=PTP$ on its range, $E_i=Q T_i P$ for a finite list of bounded responses. Then

$$
\Gamma_P(i,j)=R_P(T_i^*T_j)-R_P(T_i)^*R_P(T_j)=E_i^* E_j .
$$

The full block Gram is positive. Its rank is the **least dimension of additional common linear memory** retaining $P$ and absorbing all $T_i P$. It is also the smallest dimension of a Hilbert space through which all these defect blocks can factor simultaneously as $B_i^*B_j$.

**Proof.** Insert $1=P+Q$ between the responses. The row operator $E:(u_i)\mapsto\sum E_i u_i$ has Gram $E^*E$ and the same kernel. Every adequate extension contains its range, orthogonal to the old cut, and adding that range suffices. Any common factor has rank at least that of the Gram, attained on $\operatorname{ran}E$. The given source embedding determines the location of this space. A Gram alone specifies its abstract realization up to isometry. This is linear adequacy. A partition closed under pointwise multiplication can require further directions as in RCG-1.

For $P=P_0\le P_1\le\cdots\le P_k$, write $D_r=P_{r+1}-P_r$. On the **original** domain the exact integration law is

$$
\Gamma_P(i,j)=\sum_{r<k} P T_i^* D_r T_j P+P\,\Gamma_{P_k}(i,j)\,P .
$$

This follows by splitting $1-P$. Every block summand is positive as a joint Gram. For a positive Hilbert realization with increasing projections, the partial sums converge strongly with remainder through $1-P_\infty$, since the projections converge on the union and its orthogonal complement. With the finite original bank this is norm convergence of the compressed blocks. The remainder vanishes exactly when every $T_i P$ lands in the closed union. A moving input bank has a different budget.

The retained update itself has $P_{r+1}TP_{r+1}-P_rTP_r=D_rTP_r+P_rTD_r+D_rTD_r$. With changing $T$ add $P_{r+1}(T_{r+1}-T_r)P_{r+1}$ to that formula with $T=T_r$. Summing telescopes. On RCG's ordered graph, with $R$ the doubled quarter-turn and $\bar D_r=\operatorname{diag}(D_r,D_r)$, the signed steps $R\bar D_r$ add exactly. Indeed the supports are orthogonal, and the Cayley return on each is $R$, elsewhere identity. The endpoint recovers the cumulative projection. It cannot recover how an intermediate split was ordered.

## URC-5. Three concrete specializations

* **Morphic calculus.** Take scalar fields along a lawful trajectory and $U=1$ for scalar comparison. On a step with $\Delta g\ne0$, the [Morphic manuscript](../../theorum/morphic_calculus/main.tex) gives $D_g f=d_1 f/d_1 g$. Thus the exact product has the right-end value of $f$ multiplying $D_g h$ and the left-end value of $h$ multiplying $D_g f$. The integral $\sum D_g f\,\Delta g=f_n-f_0$ follows on such steps. Flat steps require their separate $\Delta f$ ledger. For $(g_0,g_1)=(2,2)$ and $(f_0,f_1)=(0,1)$ no finite scalar derivative suffices. In a supplied differentiable scalar chart with $g'\ne0$, division of the two ordinary first-order expansions gives $f'/g'$. With $g(t)=t$ this is the ordinary derivative. For a finite-dimensional differentiable frame $U(t+h,t)=1+hB(t)+o(h)$, expansion gives $d_U F/h\to F'+[F,B]$. The chart and differentiability are additional interface conditions.
* **Singularity calculus.** In a common trace frame across a regular cooriented seam, apply the additive difference componentwise to one-sided process forms. It is $d_1\alpha=\alpha_+-\alpha_-$. Under [SC-03](../../theorum/singularity_calculus/03_distributional_seam_curvature.md) with smooth one-sided extensions, differentiating the two pieces against a test form gives the boundary current $dH(\rho)\wedge d_1\alpha$ by integration by parts. Only the tangential trace survives. A normal jump proportional to $d\rho$ gives zero current. Reversal changes both signs. With four genuine traces the second alternating difference is $\alpha_{11}-\alpha_{10}-\alpha_{01}+\alpha_{00}$ in either order. In the first distributional derivative each term differentiates only one Heaviside factor, as in [SC-12](../../theorum/singularity_calculus/12_normal_crossing_no_spurious_double_delta.md). A mixed trace alone creates no product of delta currents.
* **Marked change.** In the positive involution sector $Z^2=1$, a differentiable cut obeys $\dot Z Z+Z\dot Z=0$. Thus $G=\dot Z Z$ and $\dot Z=GZ$ as in SCE-1. For the ordered graph $J(P)=\left(\begin{smallmatrix}1-P&P\\P&P-1\end{smallmatrix}\right)$, a retained step $P\le P+D$ has $J(P+D)J(P)=1-\bar D+R\bar D$ by block multiplication. Its SCE Cayley change is $R\bar D$, proving the step used above. The unlifted reflections instead multiply to $1-2D$ and hit the excluded eigenvalue $-1$ on a nonzero innovation.

## URC-6. Joint phase and zero specialization

Use the [JCR-1–3](https://github.com/Monty-Dabas/Publications/blob/7b83f249e9c6717b93f24c0febd99f2e01f67141/papers/joint-cut-recognition/THEOREM.md) real conjugacy-preserving Hilbert space and its closed even projection $P$. Let $M$ multiply by $z=C_1$, $Y$ multiply by $y=|C_2|^2$, $x=|z|^2$ and $e=1$ be normalized. Conjugate weights agree, $Y$ preserves both sectors, and $(1-P)MP$ multiplies an even function by $i\,\operatorname{Im} z$. The one-response Gram identity (valid for bounded operators even at infinite rank) gives

$$
\Theta=36\langle (1-Y)e,\Gamma_P(M,M)(1-Y)e\rangle
      =36\|(1-P)M(1-Y)e\|^2 .
$$

Indeed $y=|3z+1|^2/|3+z|^2$ implies $9y+xy-9x-1=6(1-y)\operatorname{Re}z$. Substitution gives $36x(1-y)^2-(9y+xy-9x-1)^2$ inside the expectation, exactly JCR's nine-moment polynomial. Thus one weighted outgoing component gives the same scalar if that component is accessible. This uses a joint source alignment. Separate marginals need not supply it. With $d=(1-Y)e$, any nested repair $P\le S$ splits the squared norm into $\|(S-P)Md\|^2+\|(1-S)Md\|^2$. This is a fixed-input Pythagorean identity even for infinite $P$. Neither the expectation nor its vanishing is evaluated here. No signed positivity or RH conclusion follows.

**Compatibility.** All the finite operator formulas above are fibrewise sums, compositions, specified adjoints and admitted inversions. Evaluation at the distinguished operator label commutes with each by substitution, so $\pi_0 C_\lambda=C_0\pi_0$ for those operations with matching inputs. For paths keep the same edge order, for a primitive keep its base value, and for ranks or supports recompute them from the evaluated map. For example a family $E_s=sE$ can lose rank at zero. Rank continuation, divisions at zero, forgetting the joint source, and exchanging a limit with a specialization are outside this assertion. In a continuous family an infinite interchange would require separate estimates. Visible compression has exactly the correction in URC-4.

**Source record.** The local references are read at [RKF #14](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/93e2b6934827b4631c0955089db5e0eff5a3442c/calculus), incorporating #11–13. [SCE-1–3](https://github.com/Monty-Dabas/Publications/blob/e8d02901bf227b20e96e167fe37195ba4b86735d/papers/layered-shunya/shunya-change-equivalence/THEOREM.md) and [RCG-1–5](https://github.com/Monty-Dabas/Publications/blob/c6d441444e28c83c5060cc1a952d15d643199ab4/papers/cut-recognition-generated-change/THEOREM.md) fix the graph and branch convention. [ORDC-2–3](https://github.com/Monty-Dabas/Publications/blob/f0a5716d78d15ab781eacee055ed09e8fb12a2a7/papers/observer-response-distinction/THEOREM.md) fixes the opposite commutator sign. Pins identify the derivations used, independently of merge status.
