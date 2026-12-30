# Dynamic EMK geometry of a changing recognition cut

**DEG-1–6 · 30 December 2026**
[Universal Recognition Calculus](../00-recognition-residue/UNIVERSAL_RECOGNITION_CALCULUS.md) · [Exact decoder](recognition_curvature.py) · [Replay](verify_urc.py) · [Certificate](URC_CERTIFICATE.json)

**Question.** Can a finite observer tell what the next refinement will add, without building the whole next bank? For a cyclic positive response, the old bank and two marked entries of EMK Seam Curvature determine the next bank exactly. Both entries require extra source access. The first is the missing moment defect itself. Together they admit a sharp feasibility test.

For example, take a two-level Jacobi bank with diagonal $(1/2,1/2)$ and off-diagonal $1/8$. Suppose the two entries in the **monic** frame are $1/4096$ and $3/8192$. Then the next squared coupling is $1/64$, the new diagonal is $1/2$, and the first missed Chebyshev return is $1/32$. All three can be checked with the command at the end.

## DEG-1. Curvature under a change of retained space

Use the full operator family of [URC](../00-recognition-residue/UNIVERSAL_RECOGNITION_CALCULUS.md). In the inner frame of [EMK-C1, C1–C4](https://github.com/Monty-Dabas/Publications/blob/51ee7f2a8872bec6b13e78c0d500b3acd4a878bf/papers/emk-ugd-algebra/CONNECTION_CALCULUS.md), let $H_i=G_i+A_i$ and $[G_i,G_j]=\sum c_{ij}^k G_k$. The frame constants are fixed scalars. Use the coefficient curvature and the same frame subtraction in the corner,

$$
F_{ij}=[H_i,H_j]-\sum c_{ij}^k H_k,\qquad
F^P_{ij}=[PH_iP,PH_jP]-\sum c_{ij}^k PH_kP.
$$

The second expression is the bracket defect of the compressed coefficients. Its interpretation as a module connection requires a compatible frame on that module. Smooth base derivatives, if present in another model, are outside this algebraic formula. Put $B_{ij}(D)=H_iD H_j-H_j D H_i$. Then for $P\le S$,

$$
PF_{ij}P-F^P_{ij}=P B_{ij}(1-P)P,\qquad
P F^S_{ij}P-F^P_{ij}=P B_{ij}(S-P)P .
$$

**Proof.** Expand, insert the middle projection and subtract. The frame terms agree on the old domain. Summing the second identity integrates exactly along any nested path with the outermost old projections retained. For self-adjoint responses the first correction is $\Gamma_P(i,j)-\Gamma_P(j,i)$ from URC-4. On the original domain all terms transform by simultaneous unitary conjugation of $P,S,H_i$ with frame constants fixed. Hence the law is independent of a matched change of basis. Conjugating the source alone changes the comparison.

**Control on the native frame.** Use [T48](../../theorum/48_emk_algebra_cut_graded_curvature_theorem.md) with $R=\left(\begin{smallmatrix}0&-1\\1&0\end{smallmatrix}\right)$, $K=\left(\begin{smallmatrix}0&1\\1&0\end{smallmatrix}\right)$ and $H=(R,K,RK)$. Then $[R,K]=2RK$ and $F_{12}=0$. At $P=\operatorname{diag}(1,0)$ one gets $F^P_{12}=2P$. The full correction is $-2P$. Even the sign is wrong if one silently equates the correction to the corner curvature. This calculation concerns the EMK-C1 bracket with its frame term. The separate T48 cut-loop coefficient $[G_e,G_o]$ has its own grading.

## DEG-2. A moving two-plane on the IRH source

Use [IRH-1–5](https://github.com/Monty-Dabas/Publications/blob/c49cc18e168a3de17c3ca28e579a1fd946e0c630/papers/intrinsic-recognition-horizon/THEOREM.md) and [ORDC-2–3](https://github.com/Monty-Dabas/Publications/blob/f0a5716d78d15ab781eacee055ed09e8fb12a2a7/papers/observer-response-distinction/THEOREM.md). Their absolute-energy carrier supplies a positive self-adjoint contraction $X=M^*M$, normalized seed $e$, and infinite scalar support in $[0,1]$ with infinitely many interior points. The proofs also work at every strict step of a finite model. This is an acquired pairing. No positivity of a signed source is used.

Write $L_N=\operatorname{span}\{e,Xe,\ldots,X^{N-1}e\}$, $P_N$ its projection, $P_0=0$, and

$$
v_j=(1-P_j)X^j e,\quad h_j=\|v_j\|^2,\quad
f_j=v_j/\sqrt{h_j},\quad \Delta_j=P_{j+1}-P_j.
$$

Set $\alpha_j=\langle f_j,X f_j\rangle$, $\beta_j=h_j/h_{j-1}$ for $j\ge1$, $h_0=1$. Orthogonality and self-adjointness give
$Xf_j=\sqrt{\beta_j}f_{j-1}+\alpha_j f_j+\sqrt{\beta_{j+1}}f_{j+1}$,
omitting the lower term at zero. Indeed all earlier components vanish by transferring $X$ to the lower degree, and comparing monic leading terms determines the upper coefficient. Consequently $Y=P_NXP_N|_{L_N}$ is a Jacobi matrix.

Choose the **abelian** two-direction coefficient comparison with responses $X,X^r$ for $r=2,3$. These are two ordered tests, with zero frame constants. This is the commuting-frame instance of DEG-1, distinct from the three-generator frame in its control. It has zero full bracket. With $B_r=P_N X^r P_N|_{L_N}$ and $D=\Delta_{N-1}$ put $K_{r,N}=[Y,B_r]$. The symbols $B_r$ always mean compressing after the power. Then

$$
B_2=Y^2+\beta_N D,\qquad
B_3=Y^3+\beta_N(YD+DY+\alpha_N D).
$$

**Proof.** Write $X$ in two blocks at $P_N$. The outgoing block is $E=\sqrt{\beta_N}f_N f_{N-1}^*$. The square adds $E^*E$. The cube adds $Y E^*E+E^*E Y+E^*(1-P_N)X(1-P_N)E$. Substitution proves both equalities. This uses the same rank-one boundary as [LDC-T1](https://github.com/Monty-Dabas/Publications/blob/51ee7f2a8872bec6b13e78c0d500b3acd4a878bf/papers/native-layer-depth-compatibility/THEOREM.md).

For $N\ge2$ it follows that

$$
K_{2,N}=\beta_N[Y,D]=-\beta_N[X,P_{N-1}],\qquad
K_{3,N}=Y K_{2,N}+K_{2,N}Y+\alpha_N K_{2,N}.
$$

Here extend finite operators by zero. The minus sign follows since $[X,P_{N-1}]$ sends $f_{N-2}$ to $+\sqrt{\beta_{N-1}}f_{N-1}$. In particular

$$
K_{2,N}^2=-\beta_N^2\beta_{N-1}(\Delta_{N-2}+\Delta_{N-1}),
\qquad P_N K_{r,N+1} P_N=0\quad(r=2,3).
$$

For the second assertion use $K_{2,N+1}=\beta_{N+1}[Y_{N+1},\Delta_N]$ and $K_{3,N+1}=\beta_{N+1}[Y_{N+1}^2+\alpha_{N+1}Y_{N+1},\Delta_N]$. Both terms have an outer $\Delta_N$. Thus a single enrichment removes the previous bracket on the old domain while a new nonzero quadratic bracket appears at the new boundary.

In the ordered last plane put $R_N=-K_{2,N}/(\beta_N\sqrt{\beta_{N-1}})$ and $K$ equal to the swap of its monic-normalized basis. Then $R_N^2=-I$, $K^2=I$, $K R_N=-R_N K$ on that plane by direct action. This realizes the actual T48 EMK block from the normalized ORDC turn with the declared mark. There is no choice of a spacetime metric here.

## DEG-3. Recovering the next two moments by integration

Use the marked scalar readings
$a_N=\langle v_{N-2},K_{2,N}v_{N-1}\rangle$ and
$b_N=\langle v_{N-2},K_{3,N}v_{N-1}\rangle$.
For $N\ge2$,

$$
\boxed{a_N=h_N,\qquad
b_N=h_N(\alpha_{N-2}+\alpha_{N-1}+\alpha_N).}
$$

**Proof.** The upper adjacent entry of $[Y,D]$ is $\sqrt{\beta_{N-1}}$. Multiplying by $\sqrt{h_{N-2}h_{N-1}}\,\beta_N$ gives $h_N$. The corresponding entry of $[Y^2,D]$ multiplies the previous entry by $\alpha_{N-2}+\alpha_{N-1}$ because $Y$ is tridiagonal. The cubic formula follows from DEG-2.

On a strict step the inverse is therefore

$$
\beta_N=a_N/h_{N-1},\qquad
\alpha_N=b_N/a_N-\alpha_{N-2}-\alpha_{N-1}.
$$

Append that diagonal and the positive off-diagonal $\sqrt{\beta_N}$. Repeating from the marked bank $Y_2$ reconstructs the cyclic tridiagonal action through every supplied step. With an infinite genuine record this determines the cyclic response up to seed-preserving unitary equivalence, since matching $f_j$ gives an isometry on the dense polynomial span intertwining the bounded operators. The orthogonal exterior of the cyclic space remains undetermined.

Write $m_k=\langle e,X^k e\rangle$, $\widehat m_k=\langle e,Y^k e\rangle$. The scalar integration law reads

$$
m_{2N}=\widehat m_{2N}+a_N,\qquad
m_{2N+1}=\widehat m_{2N+1}
  +a_N\left(2\sum_{j=0}^{N-1}\alpha_j+\alpha_N\right).
$$

Indeed the first closed walk from index zero reaching $N$ goes straight up and back with weight $\prod_{j=1}^N\beta_j=h_N$. At length $2N+1$ it must add one horizontal step, twice available at each lower index and once at the top. Shorter walks lie in the old bank. For $T_{2N}(2x-1)$ the leading coefficient $2^{4N-1}$ yields the [SGC](https://github.com/Monty-Dabas/Publications/blob/51ee7f2a8872bec6b13e78c0d500b3acd4a878bf/papers/layered-shunya/GENERATOR_CLOSURE.md) return defect $2^{4N-1}a_N$.

All coordinates are dimensionless. This is an exact conversion between **additional** ordered source readings and a two-moment extension. Computing $[Y,Y^r]$ from the old bank would give zero at every depth.

## DEG-4. Exact admission region and cost

Let $0<Y<I$ be an irreducible marked Jacobi bank of size $N\ge2$ with positive subdiagonals. Set $u=f_{N-1}$, $s=\alpha_{N-2}+\alpha_{N-1}$, $p=\langle u,Y^{-1}u\rangle$, $q=\langle u,(I-Y)^{-1}u\rangle$. An ordered pair $(a,b)$ comes from a strict next bank **if and only if**

$$
a>0,\qquad \frac{p}{h_{N-1}}a^2 < b-sa <
a-\frac{q}{h_{N-1}}a^2 .
$$

**Proof.** With $\beta=a/h_{N-1}$ and $\alpha=b/a-s$ the only candidate is

$$
Y_+=\begin{pmatrix}Y&\sqrt\beta\,u\\\sqrt\beta\,u^*&\alpha\end{pmatrix}.
$$

Completing the square in $Y_+$ and $I-Y_+$ gives exactly $\beta p<\alpha<1-\beta q$. Multiplication by $a$ proves the region. Conversely the inequalities make $Y_+$ strict. Taking $X=Y_+$ with seed $f_0$ produces the required record since its positive subdiagonals force cyclicity by induction. No assumption that this finite witness is the actual arithmetic source enters the test. Equality at either edge loses strictness. The interval is nonempty precisely for $0<a<h_{N-1}/(p+q)$. The terminal case $a=b=0$ is realizable by $Y$ itself and carries no new diagonal.

For a strict bank the region has interior. One linear scalar reading of $(a,b)$ cannot determine it, since a nonzero kernel direction gives two nearby admissible pairs. Two suffice. By DEG-3 the same holds for linear readings of the next two moments, an invertible affine change of variables at fixed bank. In particular fixed $a$ admits a continuum of different cubic readings. Every such extension agrees through moment $2N-1$. This is a fixed-bank linear information cost in the sense of [MPRC](../00-recognition-residue/MEANING_PRESERVING_REPRESENTATION_COST.md). It says nothing about the expense of acquiring the two matrix elements.

## DEG-5. What a flat old corner can still miss

At a strict step, just one extra direction $f_N$ suffices to remove the old bracket in DEG-2. If there is a further strict step, the least common linear repair of $X P_N$ and $X^2 P_N$ has dimension **two** beyond $L_N$.

**Proof.** The first outgoing range spans $f_N$. The second lies in the span of $f_N,f_{N+1}$ and has nonzero $f_{N+1}$ coefficient $\sqrt{\beta_N\beta_{N+1}}$ on $f_{N-1}$. Use URC-4. Equivalently the missing old square norm of $X^2 f_{N-1}$ after retaining $L_{N+1}$ is $\beta_N\beta_{N+1}$. Thus cancellation of the antisymmetric term does not certify recovery of the whole Gram.

At $N=1$ all compressed brackets vanish identically even for a source with strictly positive variance. At a terminal finite step $\beta_N=0$ the ratio in DEG-3 is undefined. At small $a_N$ changing $b_N$ by $\epsilon$ at fixed $a_N$ changes $\alpha_N$ by exactly $\epsilon/a_N$ while the pair remains feasible. ORDC gives $0<\beta_N<1/4$ on the IRH source, so $a_N<4^{-N}$. No depth-independent absolute-error inverse follows.

## DEG-6. A test across the full operator family

Evaluate the marked operator data including the seed and pairing before taking the cyclic projections at the designated zero reading. On every strict finite step the monic orthogonalization uses only nonzero pivots. Its recursion, the ordered brackets, the integration laws and the inequalities above therefore commute with this evaluation. On a degenerating family the rank must be retested. At a zero pivot stop before division. The statement selects neither an elapsed time nor a physical force. The $\Gamma$ law applies to a chosen pairing, and JCR's joint phase observable requires its own second label. No inference from an absolute cyclic scalar record to the entire signed source is made.

### Reproduce and use

Run from the repository root with Python 3.12. The first command decodes the example. Input lists carry $\alpha_0,\ldots,\alpha_{N-1}$ and $\beta_1,\ldots,\beta_{N-1}$, followed by the two **monic** entries in the displayed order. The second command checks the frozen finite record. No network or third-party dependency is required.

```sh
cd calculus/04-emk-connection
python3.12 -IB recognition_curvature.py 1/2,1/2 1/64 1/4096 3/8192
python3.12 -B verify_urc.py --check
```

[Exact record](URC_CERTIFICATE.json). The verifier measures the two entries independently by applying powers **before** compression on rational finite examples. It compares the decoder with direct higher moments and includes lost-channel, singular-arrow, frame, rank, orientation, phase and admission controls. The continuous and all-depth statements are written proofs. The examples are synthetic and do not evaluate the actual infinite source.
