# Intrinsic memory-dependent calculus from complementary returns

**IMC-1–9 · 30 December 2026**

[First returns](COMPLEMENTARY_RECOGNITION_RETURNS.md) · [Exact calculator](intrinsic_memory.py) · [Replay](verify_imc.py) · [Finite certificate](IMC_CERTIFICATE.json)

Two preparations can have the same visible present and different visible futures. How much must the cut retain to tell them apart? Which visible modes communicate only through excursions outside the cut? Can the full operation remain reversible when the observer cannot undo a step?

On the absolute IRH polynomial bank of dimension $N$, we obtain three answers. For the span of coherent preparations through $p\ge1$ turns, exactly $N+p-1$ extra linear coordinates suffice for the entire future. Every pair of distinct first-return eigenmodes couples at the second return through a common rank-one correction. Repeatedly discarding the complement suppresses every visible mode, whereas the undisturbed source returns arbitrarily close to its initial marked action. The distinction is operational.

## Source and domain

Start with the full declared λ operator family. At each label retain the source, marked finite space $V$, both channels, ordered word, tensor type and supplied positive pairing of [CRF-1–2](COMPLEMENTARY_RECOGNITION_RETURNS.md). Use its positive contraction $X$ on $\mathcal H$, isometry $i:V\to\mathcal H$, $Y=i^*Xi$, and

$$
C=2X-I,\quad S=2\sqrt{X(I-X)},\quad
W=\begin{pmatrix}C&-S\\S&C\end{pmatrix},\quad
Jv=(iv,0),\quad Q=I-JJ^* .
$$

Here $Q$ is the **doubled** complement called $Q_*$ in CRF. The acquired orthogonal split gives four corners as in [T24 §§4–5](../../theorum/24_clock_free_recognition_seam_cut_calculus.md),

$$
W=\begin{pmatrix} A&B\\ L&T\end{pmatrix}
\quad\text{on }JV\oplus Q(\mathcal H\oplus\mathcal H),\qquad
A=J^*WJ=2Y-I,\quad B=J^*W|_Q,\quad L=QWJ,\quad T=QW|_Q .
$$

Restriction to $Q$ means restriction to its range. The hidden coordinate is a projection of the given operator state. There is no postulated storage device, delay distribution, external drive, force or time parameter. Indices count compositions. Work over the reals or their complexification with adjoints. Linear memory counts are ranks over the chosen field.

The counting question follows [MR-02 §6](../../theorum/morphic_recognition/02_path_blindness_minimal_memory_repair.md) and [MR-04 §5](../../theorum/morphic_recognition/04_future_complete_linear_recognition.md). We specify the preparation span separately and prove the rank statements below. A fixed single trajectory, an observer storing every raw sample and an arbitrary nonlinear encoding have different costs. Block elimination, discrete convolution, Hankel realization and return sums are established mathematical tools. The results here connect the CRF data to a specified prediction and interaction problem. No priority claim is made.

## IMC-1. Difference, integral and the memory kernel

Write $x_n=J^*W^n u$, $h_n=QW^n u$ for any source state $u$. The two corner equations imply

$$
h_n=T^n h_0+\sum_{j=0}^{n-1}T^{n-1-j}Lx_j,\qquad
x_{n+1}=Ax_n+\sum_{j=0}^{n-1}BT^{n-1-j}Lx_j+BT^nh_0 .
$$

**Proof.** Iterate $h_{n+1}=Lx_n+Th_n$ and substitute into $x_{n+1}=Ax_n+Bh_n$. By CRF-2 the coefficients are exactly $F_1=A$, $F_{k+2}=BT^kL$ for $k\ge0$. The term $BT^n h_0$ is determined by the actual initial state. It vanishes for $u=Jv$. The first past contribution is $F_2=4(\Gamma-\Sigma)$ in CRF-1 notation. Its vanishing alone does not exclude a later contribution.

For a finite sequence or a formal sequence define the difference and integral by

$$
(\mathcal D_F x)_n=x_n-\sum_{k=1}^n F_k x_{n-k},\qquad
(\mathcal I_R b)_n=\sum_{j=0}^n R_{n-j} b_j,\qquad R_n=J^*W^nJ .
$$

Then $\mathcal D_F\mathcal I_R=\mathcal I_R\mathcal D_F=I$. For a source orbit the difference equals $x_0$ at zero and $BT^{n-1}h_0$ for $n\ge1$. For any compatible endomorphisms $G_n$,

$$
\boxed{(\mathcal D_F(Gx))_n-G_n(\mathcal D_Fx)_n
=\sum_{k=1}^n(G_nF_k-F_kG_{n-k})x_{n-k}.}
$$

**Proof.** On each finite prefix the difference is block lower triangular with identity diagonal. CRF-2 gives $\mathcal I_R\mathcal D_F=I$ by convolution, hence the other inverse as well. Expanding the two differences gives the product rule in the displayed order. Every coefficient uses a finite sum. No assumption that different matrix returns commute is required. A constant channel projection detects precisely the off-diagonal kernel blocks in this rule.

## IMC-2. How much memory does a present cut need?

For integers $p,f\ge1$ take the actual linear preparation span and target

$$
\mathcal X_p=\sum_{j=0}^p W^j JV,\qquad
u\longmapsto (J^*W u,\ldots,J^*W^f u).
$$

Keep $J^*u$ as an explicit present coordinate. The least number of **extra linear scalars** on $\mathcal X_p$ needed to determine the target is

$$
\boxed{m_{f,p}=\operatorname{rank}D_{f,p}
=\operatorname{rank}\mathsf H_{f,p},\quad
D_{f,p}=[R_{a+b+2}-R_{a+1}R_{b+1}],\quad
\mathsf H_{f,p}=[F_{a+b+2}].}
$$

Here $0\le a<f$, $0\le b<p$. Both matrices use returns only through $p+f$. The square block $D_{1,1}=F_2$ is the first special case.

**Proof.** The kernel of the present on $\mathcal X_p$ is exactly the range of the row of maps $U_b=QW^{b+1}J$, since $JV$ already lies in the span. Its future readings are $J^*W^{a+1}U_b$, the stated blocks of $D$. Any supplement must separate this response image, so its rank is at least $\operatorname{rank}D$. Choose a basis of rows of $D$. The corresponding functionals of the present **source state** $u$ are the chosen rows of $J^*W^{a+1}Qu$. These, together with $R_{a+1}J^*u$, recover all target rows. These are linear coordinates on the current hidden part, with no future observations required as input. Accessibility to an instrument is a separate issue.

For the second equality write $\mathcal C_p=[L,TL,\ldots,T^{p-1}L]$ and let $\mathcal O_f$ have rows $BT^a$. Then $\mathsf H_{f,p}=\mathcal O_f\mathcal C_p$. Iterating IMC-1 gives $U_b=\sum_{j=0}^b T^j L R_{b-j}$ and $J^*W^{a+1}|_Q=\sum_{i=0}^a R_{a-i}BT^i$. Thus

$$
D_{a,b}=\sum_{i=0}^a\sum_{j=0}^b R_{a-i}F_{i+j+2}R_{b-j}.
$$

The two triangular factors have identity diagonal. This proves the rank identity even in the presence of dependent preparations.

**Witness.** A nonzero column indexed by $(b,v)$ yields the indistinguishable present pair $W^{b+1}Jv$ and $JR_{b+1}v$ with distinct futures. Conversely a zero matrix means that the present alone works for this pair of horizons. The prepared span permits linear combinations of marked word outputs. Observing only one fixed initial state does not supply all these inputs.

## IMC-3. The minimum running state and one exact delay

Put $\mathcal R_{\rm alg}=\operatorname{span}\{T^j LV:j\ge0\}$ and $\mathcal N=\{h\in\mathcal R_{\rm alg}:BT^j h=0\ \forall j\ge0\}$. Since $\mathcal N$ is $T$-invariant and $B$ kills it, the corner equations descend to the visible coordinate and the class $[h]\in\mathcal R_{\rm alg}/\mathcal N$. The minimum additional linear state size for all marked word spans and all futures is

$$
m=\sup_{f,p}m_{f,p}=\dim(\mathcal R_{\rm alg}/\mathcal N)
$$

where an unbounded count means no finite linear state suffices. Indeed the infinite column map $h\mapsto (BT^a h)_{a\ge0}$ has exactly this kernel. Any finite independent family of its output sequences stays independent on some finite prefix, by stabilization of descending kernels on their finite coefficient space. Its members come from some common finite $p$. This gives the supremum, while IMC-2 gives the lower bound for any realization with the present retained. On a finite quotient the descended update is an attaining recursion. The first-return sequence alone determines that minimal recursion up to a change of hidden coordinates by shifting the output sequences and inserting the columns $(F_{a+2}v)_a$.

In particular $m=0$ iff all delayed first returns vanish, the conditional half criterion of CRF-3. If $F_2,\ldots,F_{k-1}=0$ and $\operatorname{rank}F_k=r>0$, then $m\ge(k-1)r$. Reverse the block columns of $\mathsf H_{k-1,k-1}$ and restrict each diagonal block to the same invertible $r$-minor of $F_k$. The resulting triangular matrix proves the bound. A scalar cyclic shift of length $k$ attains it with a single first return at $k$. It has a CRF realization by the cosine construction of CRF-5 and at most $k-1$ hidden coordinates in the shift representation.

Conversely infinitely many nonzero delays may use just one state. A single rotation with cosine $0<|a|<1$ gives $F_k=-(1-a^2)a^{k-2}$ for $k\ge2$, hence $m=1$. Kernel duration and minimum state dimension are different quantities.

## IMC-4. When the return budget counts the memory

Assume here the **testable equality** $\sum_{k\ge1} F_k^*F_k=I$ of CRF-7. It is a consequence of a pure point marked distribution and is not required by IMC-1–3. Then

$$
\boxed{m=\sum_{k\ge2}(k-1)\|F_k\|_{\rm HS}^2,\qquad
\sup_f m_{f,p}=\operatorname{rank}[R_{|j-k|}]_{j,k=0}^{p}-\dim V.}
$$

The sum may diverge. Without this equality the weighted sum is always a lower bound on $m$.

**Proof.** Unitarity gives $B^*B=I-T^*T$ and $LL^*=I-TT^*$. Consequently

$$
\mathcal O_f^*\mathcal O_f=I-(T^*)^fT^f,\qquad
\mathcal C_p\mathcal C_p^*=I-T^p(T^*)^p .
$$

The infinite observation and synthesis maps are contractions, first defined by finite coordinates or on finite sequences. Thus every finite Hankel block is contractive, so its squared Hilbert–Schmidt norm is at most its rank. Counting positions with $a+b+2=k$ and increasing both bounds proves the general lower bound.

Under complete return the CRF-2 remainder gives $T^nL\to0$. By density and contractivity, $T^n$ tends strongly to zero on $\mathcal R_+=\overline{\mathcal R_{\rm alg}}$. In the CRF doubling the reflection $Z=\operatorname{diag}(I,-I)$ fixes $J$ and satisfies $ZWZ=W^*$. Hence $ZL=B^*$ and $ZTZ=T^*$ on the complement. It follows that $(T^*)^n$ tends strongly to zero on $\mathcal R_-=Z\mathcal R_+$, the closed span of $(T^*)^jB^*V$. The first telescoping identity now shows $\mathcal R_+\subseteq\mathcal R_-$ because each $\mathcal O_f^*\mathcal O_f h$ lies in $\mathcal R_-$ and converges to $h$ on $\mathcal R_+$. Reflection gives the reverse inclusion.

On this common space the infinite observation map is isometric and the synthesis map is coisometric by the two identities. Their product is therefore a partial isometry of rank $\dim\mathcal R_+$, with every nonzero singular value one in finite rank. Equivalently its sum of squared column norms equals $\dim\mathcal R_+$ by Parseval on an orthonormal basis, also for infinite rank. The blind subspace here is zero. Counting the block entries again proves the weighted equality. For fixed $p$, every direction in $\operatorname{ran}\mathcal C_p$ is eventually observable. The triangular span in IMC-2 identifies this space with $\mathcal X_p\ominus JV$. Its dimension follows from the history Gram in CRF-5.

For example, mix a constant cosine-one mark with weight $1/2$ and the bilateral shift mark with weight $1/2$. Then $R_j=1/2$ for $j\ge1$, $F_k=2^{-k}$ by convolution, and $m=1$. The weighted sum is only $1/9$. A nonrecurrent source can violate the equality without violating the bound.

## IMC-5. Nonlocal interaction through a hidden path

A separation must be specified before interaction has meaning. Let $P_a,P_b$ be distinct spectral projections of the visible $A$, or orthogonal marked sectors reducing $A$. Then $P_b A P_a=0$. Define their delayed interaction at order $k\ge2$ as

$$
\boxed{K_{ba}(k)=P_b F_k P_a=P_b B T^{k-2}L P_a.}
$$

It is the contribution that leaves the whole visible bank and returns first to sector $b$ at order $k$. The kernel is nonlocal in the **ordered history** and connects sectors with no one-step link. No spatial distance, instantaneous signalling or fundamental force is attached to the word “nonlocal”.

**Proof and tests.** IMC-1 gives the block and its contribution from the earlier input. Since $ZWZ=W^*$ and $ZJ=J$, reversing a first-visit word shows $F_k^*=F_k$. Therefore $K_{ab}(k)=K_{ba}(k)^*$. For a two-part split $P_a+P_b=I$, all such blocks vanish exactly when $P_a$ commutes with every $R_n$. The product rule of IMC-1 and the triangular recurrence of CRF-2 prove both directions, and the first cross order in $R$ and $F$ agrees. Equivalently the closed spans of $W^j JP_aV$ and $W^j JP_bV$, over all signed integers $j$, are orthogonal reducing sectors. Indeed their cross inner products are the mixed compressed words of order $j-k$, including adjoints. With more sectors an unrestricted return can instead pass through a third visible sector. A first-visit block excludes that route. For instance take $A=\operatorname{diag}(-1,0,1)/8$, $F_2$ the three-site nearest-neighbour adjacency divided by eight and $F_3=F_4=0$. In the prefix through four the outer sectors have zero direct first-visit link, yet $R_4$ has outer entry $1/64$ from $F_2^2$. This is admissible by the CRF-5 Gram test. For a direct proof, the spectral norms of $A$ and $F_2$ are at most $1/8$ and $3/16$, respectively. The recurrence bounds $\|R_j\|$ by $1/8,13/64,25/512,181/4096$ for $j=1,2,3,4$. Twice their sum is below one, bounding the norm of the off-diagonal part of the history Gram.

For the isolated transfer from $a$ to $b$ the minimum number of linear coordinates transmitting the first-visit responses of $\sum_{j<p}T^j L P_a v_j$ to the first $f$ output rows $P_b BT^i$ is $\operatorname{rank}[K_{ba}(i+j+2)]_{i<f,j<p}$. Factor this rectangular map through its image for attainment. Every linear factorization must have at least that dimension. This is a channel-specific count. Summing counts for separate pairs can overcount shared directions.

**Arbitrarily late interaction.** Let $C$ be tridiagonal on axes $0,\ldots,\ell$ with $\ell\ge2$, endpoint diagonals $1/4,-1/4$, other diagonals zero and all neighbouring entries $1/4$. The maximum absolute row sum is $1/2$, so $X=(I+C)/2$ is a strict positive contraction. Mark only the endpoints. No power of length below $\ell$ connects them. At $\ell$ the unique shortest path contributes $(1/4)^\ell$ to $C^\ell$. The leading coefficient of $T_\ell$ gives

$$
K_{\ell,0}(\ell)=2^{\ell-1}(1/4)^\ell=2^{-\ell-1}.
$$

The first-order visible matrix is diagonal throughout this family. This example uses a specified nearest-neighbour path for $C$. For a general source the theorem needs no such graph.

## IMC-6. Apparent irreversibility has a precise location

Start in $Jv$ and let $R_n=J^*W^nJ$. Reversing the full word by $W^{-n}$ restores $Jv$. If the observer retains only $R_nv$, embeds it on the first leg and then reverses, the result on the mark is $R_n^*R_n v$. The loss is exactly

$$
I-R_n^*R_n=(QW^nJ)^*(QW^nJ).
$$

This gives three distinct tests.

* Exact reversal by the compressed reverse word holds iff $QW^nJ=0$.
* Recovery of the initial visible vector by **some** linear decoder requires and suffices that $\ker R_n=0$. Otherwise precisely $\dim\ker R_n$ additional linear measurements of the initial vector are necessary and sufficient, by separating that kernel.
* Prediction of all futures from the present over the preparation spans requires $m=0$ by IMC-3. A reversible source may fail this test.

**Proof.** Split the identity between $W^{-n}$ and $W^n$ and use the orthogonal legs. For the decoder test choose a left inverse on the image if injective, or supplement by coordinates on the kernel. For example $C=3/5$ gives an invertible visible turn with compressed reverse product $9/25$. At $C=0$ the entire first reading vanishes but $R_2=-I$, so the coherent signal revives with a sign. This also gives a collision of present readings with distinct futures.

**Two different protocols.** An observer discarding the complement after **each** step obtains $y_n=A^n v$. Its decline is

$$
\|y_n\|^2-\|y_{n+1}\|^2=\|Ly_n\|^2 .
$$

The identity uses the orthogonal split of $WJy_n$. The once-at-the-end reading $R_nv$ need not decline. Their first difference is the earliest nonzero delayed $F_k$, by CRF-2. Repeated erasure is an explicit observation protocol, never an input to the coherent evolution. For $|a|<1$, the geometric source $R_n=a^n$ of CRF-3 has $m=0$ and still decays. Conversely the quarter turn above has memory and revives completely. Thus memory alone does not establish an arrow.

In fact $R_{-n}=R_n$ by reflection. Even all these marked returns together cannot distinguish $W$ from $W^{-1}$. The oriented action is retained on the doubled source. This calculus derives a loss under restricted observation and a monotone ledger under repeated erasure. It does not derive a fundamental thermodynamic arrow.

## IMC-7. The actual absolute bank needs exactly $N+p-1$ extra coordinates

Use the unchanged [IRH-1–2 source](https://github.com/Monty-Dabas/Publications/blob/c49cc18e168a3de17c3ca28e579a1fd946e0c630/papers/intrinsic-recognition-horizon/THEOREM.md) and [ORDC-3 recurrence](https://github.com/Monty-Dabas/Publications/blob/f0a5716d78d15ab781eacee055ed09e8fb12a2a7/papers/observer-response-distinction/THEOREM.md) as in CRF-8. $X$ multiplies by $x=|C_\eta(\mu)|^2$ at fixed $\eta>0$ in the inherited absolute pairing. There are countably many positive weights and infinitely many distinct interior values. Mark the entire first-leg bank $V=L_N=\operatorname{span}\{1,x,\ldots,x^{N-1}\}$, $N\ge1$. Every doubled node is a rotation. The marked distribution is pure point also for this larger finite mark. CRF-7 and IMC-4 apply.

For every $p\ge1$,

$$
\boxed{\dim\mathcal X_p=2N+p-1,\qquad \sup_f m_{f,p}=N+p-1 .}
$$

**Proof.** Identify each real pair of legs with one complex number as a real vector space. Then $W$ multiplies by $z=(2x-1)+2i\sqrt{x(1-x)}$, with $x=(2+z+z^{-1})/4$. The letter $i$ in this scalar expression is the imaginary unit. A Laurent polynomial vanishing on the support is identically zero by positivity of the weights and infinitely many distinct points. Thus dimension can be counted before evaluation. The first mark spans the inversion-symmetric Laurent polynomials supported on $[-N+1,N-1]$, by the nonzero outer coefficients of successive powers of $x$.

This span and its multiple by $z$ intersect trivially. Indeed if $u=zv$ with both $u,v$ inversion-symmetric, then $(z-z^{-1})v=0$ identically. Their dimensions sum to $2N$, filling the entire Laurent window $[-N+1,N]$ over the reals. Each next translate extends the right edge by exactly one, attained by $z^p x^{N-1}$. This proves the first equality. The second follows by subtracting the $N$ present coordinates using IMC-4. Complexification of the original two-leg space preserves these ranks. For $p=0$ only the present is needed. The supremum is attained at some finite future horizon for each fixed $p$, without a claim that a chosen short horizon suffices.

**Finite support control.** With five distinct interior cosines, the two-leg space on the cyclic support has dimension ten. In the rational example at $N=4,p=4$ the eleven Laurent exponents span only ten dimensions after evaluation, leaving six extra coordinates. Indeed the five conjugate pairs are ten distinct points and any ten consecutive Laurent powers are independent there by Vandermonde. A finite atom count cannot be ignored when using the formula.

The same calculation gives a qualitative difference between total return and return order,

$$
\sum_{k\ge1}\|F_k\|_{\rm HS}^2=N,\qquad
\sum_{k\ge1} k\,\|F_k\|_{\rm HS}^2=\infty .
$$

The first follows by tracing CRF-7. The second follows from the unbounded minimum in IMC-4. Thus the weights $\|F_k\|_{\rm HS}^2/N$ sum to one and have **infinite mean order**. This statistic uses a uniform average over an orthonormal marked basis. It is neither elapsed time nor a claim of divergence in every individual basis direction.

## IMC-8. One shared residue couples every spectral sector

On the same mark let $Y_N$ be the one-leg compression, $u$ the last orthonormal polynomial vector in $L_N$ and $\beta_N=h_N/h_{N-1}>0$ in ORDC notation, where $h_j$ is the squared monic norm. Multiplication by $x$ raises degree by one, so the outgoing Gram is $\Gamma=\beta_N uu^*$. The real symmetric Jacobi matrix $Y_N$ has strictly positive subdiagonals. For $A=2Y_N-I$ the second delayed return is

$$
\boxed{F_2=A^2-I+8\beta_N uu^*.}
$$

If $v_a,v_b$ are distinct orthonormal eigenmodes of $A$, then

$$
\langle v_b,F_2v_a\rangle=8\beta_N\langle v_b,u\rangle\langle u,v_a\rangle\ne0 .
$$

**Proof.** Insert $\Sigma=D-\Gamma$ into CRF-1 and use $4D=I-A^2$. In an irreducible Jacobi matrix, a zero last component of an eigenvector forces every earlier component to vanish by the last row and backward substitution. An eigenspace of dimension greater than one would contain such a vector. All eigenvalues are therefore simple and all overlaps are nonzero. Every pair is uncoupled at order one and coupled at order two when $N\ge2$. This uses spectral labels selected by $A$ itself, up to sign and order. It makes no assertion about propagation between physical locations.

The exact rank-one statement concerns $F_2-(A^2-I)$. The full $F_2$ may have higher rank. The correction has trace $8\beta_N$ and its normalized projector is $uu^*$. The same direction thus accounts for all off-diagonal pairs at this order even though the future memory count is unbounded. For the two-site bank with both diagonal entries $1/2$, first subdiagonal $1/8$ and next squared coupling $1/64$, the two eigenmodes are the normalized sum and difference. Their order-two mixed magnitude is $1/16$.

## IMC-9. Recovery at arbitrarily late orders

On the absolute bank $0\prec Y_N\prec I$, so $\|A\|<1$ and the repeated-erasure reading tends to zero. In the coherent protocol there are unbounded integers $n_j$ for which

$$
\|W^{n_j}J-J\|\longrightarrow0,\qquad
R_{n_j}\longrightarrow I,\qquad
I-R_{n_j}^*R_{n_j}\longrightarrow0 .
$$

**Proof.** For finitely many spectral phases, partition their product of unit circles into finitely many sets of diameter below a chosen tolerance. Infinitely many nonnegative powers land in one cell. Differences of two such exponents can be arbitrarily large and bring each phase within tolerance of one. For the finite-dimensional mark, take enough atoms to make the omitted sum of traces of their positive spectral weights arbitrarily small. In $\|(W^n-I)J\|_{\rm HS}^2$ these omitted atoms cost at most four times that tail trace. The finite part costs at most the squared tolerance times $N$. Decreasing both bounds proves the claim along an increasing subsequence. Compression gives the remaining conclusions.

The comparison is exact. The input previously erased from the visible description can matter again at late orders. There is no upper bound here on when a near revival will occur. The finite and infinite claims concern the absolute linear source under its existing hypotheses. They neither assume nor establish positivity for a signed source, a physical spacetime interaction, or an external arrow of time.

## Specialization, use and falsification

At a distinguished zero label evaluate the marked operator family, histories, projections, tensor types and pairings together. The two corner equations, finite sums, convolution inverse by finite recursion, products, moment matrices and energy identities commute with evaluation by substitution. Recompute ranks and pivot rows on the evaluated fibre. If eigenvalues coincide, use their full spectral subspaces and retest whether a split survives. The infinite conclusions apply fibre by fibre where recurrence, support and positivity hypotheses hold. No limit or generic inverse is carried through a rank change.

The [calculator](intrinsic_memory.py) accepts the visible prefix $R_0,\ldots,R_{p+f}$, integer or quoted rational entries in an orthonormal frame. It checks CRF admission, reports the two ranks and a same-present witness when possible, gives independent probe rows and the exact decoder on their values, and compares coherent with repeatedly erased readings. Indices inside a marked vector are zero-based. A finite rank is a lower bound on all-depth memory. A finite zero cannot certify vanishing at all orders. For the decoder, subtract the response to the reinserted visible present from the selected output rows, apply the decoder, then add back the known response to the visible present. The decoder reconstructs the target on the declared span. The calculator reports coordinate links only when $A$ is diagonal in the input frame.

```sh
cd calculus/04-emk-connection
echo '{"past":2,"future":2,"returns":[[[1]],[[0]],[[-1]],[[0]],[[1]]]}' | python3.12 -IB intrinsic_memory.py
python3.12 -IB verify_imc.py --check
python3.12 -IB -O verify_imc.py --check
```

A smaller linear supplement on the same complete preparation span, a vanishing second cross block between distinct irreducible bank modes, or a pure point mark with finite weighted order but unbounded memory would refute the corresponding result. [Finite rational checks](IMC_CERTIFICATE.json) cover direct hidden paths, matrix order, minimum decoding, exact interactions and reversals. Infinite-support and all-depth statements use the written proofs. The tests are synthetic and contain no sampled arithmetic modes or field measurements.
