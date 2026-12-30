# Complementary recognition and first returns

**CRF-1–8 · 30 December 2026**

[Calculator](return_memory.py) · [Rational replay](verify_crf.py) · [Finite certificate](CRF_CERTIFICATE.json) · [ARG-1–8](AUTONOMOUS_RECOGNITION_GEOMETRY.md)

**Does preserving both channels force the half found in ARG-7?** Conservation alone allows a whole range. There is an exact additional test using the existing ordered returns. At fixed visible compression, the ARG half at every depth is equivalent to **zero delayed first returns**. In the absolute IRH channel every unit of the outgoing squared norm eventually returns under the first-return protocol. The fraction of the ARG depth bound reached by that channel tends to zero. These conclusions concern three different measurements, all defined below.

## Carrier and sources

Start on the full declared λ operator family. At each label keep the source, ordered histories, both cut channels, marked input, tensor types and admitted positive pairing. Take the positive contraction sector $0\preceq X=X^*\preceq I$, the finite marked isometry $i:V\to\mathcal H$, $P=ii^*$, $Q=I-P$, $Y=i^*Xi$ of [ARG-3–7](AUTONOMOUS_RECOGNITION_GEOMETRY.md). Use the real pairing, or complexify it for unit-circle calculations. The distinction between the order of a word, the number of returns and a physical clock is retained throughout.

* [URC-4](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/00-recognition-residue/UNIVERSAL_RECOGNITION_CALCULUS.md) and [AEG-1–4](ADAPTIVE_EMK_GEOMETRY.md) retain complementary Gram data and the least adequate word bank. [T24](../../theorum/24_clock_free_recognition_seam_cut_calculus.md) retains the intermediate cut in a composition.
* [Layered Śūnya T1–2](https://github.com/Monty-Dabas/Publications/blob/51ee7f2a8872bec6b13e78c0d500b3acd4a878bf/papers/layered-shunya/THEOREM.md) gives the idempotent completion and oriented return. [SGC-2,3,5](https://github.com/Monty-Dabas/Publications/blob/51ee7f2a8872bec6b13e78c0d500b3acd4a878bf/papers/layered-shunya/GENERATOR_CLOSURE.md) gives its integer powers. Apply the construction on the full source **before** compression. The midpoint of two reflections in T2 has a specified chord cost and is a different question.
* [ORDC-3](https://github.com/Monty-Dabas/Publications/blob/f0a5716d78d15ab781eacee055ed09e8fb12a2a7/papers/observer-response-distinction/THEOREM.md) identifies the two positive terms in the old budget. [IRH-1–2](https://github.com/Monty-Dabas/Publications/blob/c49cc18e168a3de17c3ca28e579a1fd946e0c630/papers/intrinsic-recognition-horizon/THEOREM.md) supplies the actual absolute channel used in CRF-8. These source pins are independent of branch integration.
* [GPIC-P6.1](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/28a104f59ec706f3382b43181393529245aed58f/02-relational-response/NATIVE_COMPLEMENTARY_RESPONSE_SELECTION.md) distinguishes a lossless contrast reflection from invariance of a separate scalar response. Its collective and contrast coordinates are not identified with the two legs here.

The only comparisons below are consequences or tests of the given data. In particular we do not impose a fresh independence axiom, a history-erasure convention, a choice of maximizing source or positivity of a signed form. Unitary first-return identities, positive Toeplitz matrices and Chebyshev polynomials are standard tools. The purpose is to identify what they imply for these marked cuts and ARG bounds.

## CRF-1. A conserved sum and a measurable difference

Define $E=QXi$, $\Gamma=E^*E$, $\Sigma=i^*X(I-X)i$, $D=Y(I-Y)$. On the doubled space use the inherited return and marked first leg

$$
C=2X-I,\quad S=2\sqrt{X(I-X)},\quad
W=\begin{pmatrix}C&-S\\S&C\end{pmatrix},\quad
Jv=(iv,0),\quad \Pi=JJ^*,\quad Q_*=I-\Pi .
$$

Since $C,S$ commute and $C^2+S^2=I$, $W$ is unitary. Its visible returns are $R_m=J^*W^mJ=i^*T_m(C)i$, where $T_0=1,T_1(x)=x,T_{m+1}=2xT_m-T_{m-1}$. Indeed $W+W^*=2\operatorname{diag}(C,C)$ gives this recurrence **before** compressing. Put $A=R_1=2Y-I$. Then

$$
\boxed{D=\Gamma+\Sigma,\qquad R_2-A^2=4(\Gamma-\Sigma).}
$$

**Proof.** Insert $P+Q$ in $i^*X^2i=Y^2+\Gamma$ and expand $T_2(C)=2C^2-I$. More geometrically, $L=Q_*WJ=(2E,Si)$ has $L^*L=4D=I-A^2$. In $J^*WL$ the two legs enter with opposite signs, giving $4\Gamma-4\Sigma$. The sum is fixed even when the difference changes. Thus a zero second defect alone means $\Gamma=D/2$, exactly the first-depth half for the fixed-$Y$ row of ARG-6.

**Counterexample even with an exact complement symmetry.** On a half-infinite chain with seed $e_0$, take every diagonal $1/2$ and every neighbouring entry $1/8$. The norm of the off-diagonal part is at most $1/4$ by the shift and its adjoint. Alternating signs on the axes fix the seed and conjugate $X$ to $I-X$. All layers grow, both channels are retained, and $D=1/4$ but $\Gamma=1/64$. In fact $H_n=(1/64)^n$ since the highest reachable component has only one path. This also gives a strict finite counterexample on any truncation with at least two sites. Even all odd visible returns vanish by symmetry. Exchanging $X$ with $I-X$ preserves $\Gamma$ and $\Sigma$ separately, so it cannot equate them.

## CRF-2. The intrinsic recurrence and its exact energy budget

Resolve each intermediate step into the two retained channels. Set $B_0=J$, $B_m=(Q_*W)^mJ$ and

$$
F_m=J^*W B_{m-1}\quad(m\ge1).
$$

$F_m$ follows a word with no earlier visible visit. $R_m$ retains *all* visits. Thus $F_1=A$, $F_2=R_2-A^2$. Splitting by the first visit gives the ordered recurrence and its triangular inverse

$$
R_0=I,\qquad R_n=\sum_{k=1}^n R_{n-k}F_k,\qquad
F_n=R_n-\sum_{k=1}^{n-1} R_{n-k}F_k .
$$

**Proof.** Substitute $WB_{k-1}=JF_k+B_k$ successively in $W^nJ$. Its last remainder $B_n$ is orthogonal to $J$ for $n>0$. The same split and unitarity give $B_{k-1}^*B_{k-1}=F_k^*F_k+B_k^*B_k$. Consequently

$$
\boxed{4D=\sum_{k=2}^n F_k^*F_k+B_n^*B_n\quad(n\ge1).}
$$

The final term decreases in positive order and has a limit in the finite marked space. The delayed-return total lies between zero and $4D$. This is an integral of squared **first-visit** amplitudes. Summing the unrestricted $R_k^*R_k$ would repeatedly count the same paths. No detector collapse or laboratory time law is inferred.

## CRF-3. A test for the half that uses no optimization

For fixed $Y$, let $P_j$ project onto $\sum_{k=0}^j X^kiV$ and let $H_n$ be the Gram of $(I-P_{n-1})X^ni$. The following statements are equivalent.

1. $F_k=0$ at every $k\ge2$.
2. $R_{m+n}=R_mR_n$ for all nonnegative $m,n$, equivalently $R_n=A^n$.
3. The outgoing channel never contributes to a later visible reading, $J^*W^m L=0$ for all $m\ge0$.
4. The translated maps $W^j L$ have pairwise orthogonal ranges for distinct nonnegative $j$.
5. $H_n=16^{1-n}D/2$ for every $n\ge1$.

Statements 1–4 supply independent ways of testing the continuation in statement 5. None follows from the conserved sum alone.

**Proof of 1–4.** Use the triangular recurrence for 1 and 2. Put $\Delta_m=J^*W^m L=R_{m+1}-R_m A$. This proves 2 iff 3. For $m\ge1$,

$$
L^*W^m L=\Delta_{m-1}-A\Delta_m .
$$

Thus 3 implies 4. Conversely 4 gives $\Delta_m=A^k\Delta_{m+k}$ for every $k$. Any vector on which $A$ is $+1$ or $-1$ has $L v=0$ and $WJv=\pm Jv$. The range of every $\Delta_s$ is orthogonal to these endpoint vectors. On their orthogonal complement the finite self-adjoint $A$ has norm strictly below one. Since $\|\Delta_s\|\le\|L\|$, the identity forces $\Delta_m=0$. This handles singular $D$ without an inverse at an endpoint.

**Proof of 2 implies 5.** Let $U_j=T_j(C)i$. The cosine product identity gives

$$
U_j^* U_n=\tfrac12(R_{n+j}+R_{|n-j|}) .
$$

If $R_s=A^s$, the map $U_n-U_{n-1}A$ is orthogonal to every $U_j$ with $j<n$. Its Gram is $(I-A^2)/2=2D$ by the same identity, including $n=1$. The earlier images span exactly the earlier word bank. The leading coefficient of $T_n(2x-1)$ is $2^{2n-1}$, so $2^{4n-2}H_n=2D$. This derivation of the half uses no variational criterion.

**Existence and converse.** On the interior spectral subspace of $A$ use a bilateral shift $U$ on a doubly infinite sequence of copies of that space. Embed $v$ as $jv$ with coordinates $(I-A^2)^{1/2}A^k v$ for $k\ge0$ and zero otherwise. The geometric sum gives $j^*j=I$ and $j^*U^m j=A^m$ for $m\ge0$. Adjoin endpoint subspaces with $U=\pm I$ there. Then $\widehat X=(2I+U+U^*)/4$ is a positive contraction with compression $Y$. The identity $T_m((U+U^*)/2)=(U^m+U^{-m})/2$ gives statement 2 for this witness. By the preceding calculation it realizes 5. [ARG-7](AUTONOMOUS_RECOGNITION_GEOMETRY.md) proves uniqueness of the reachable action at these exact Grams for fixed $Y$, so every source satisfying 5 has the same polynomial returns. If $D=0$, the marked bank already reduces $X$ at endpoints and all five statements hold trivially.

The fixed-$Y,\Gamma$ and fixed-cubic rows have a different starting point. Apply the test to the normalized successor $X'$ of ARG-4 with its own marked compression $K$. For a fixed cubic the pulled-back half follows exactly by the surjective $J$ of ARG-6 on the active support. With only $Y,\Gamma$ one also needs $K=I/2$ there, as proved in ARG-7. Here $J$ always denotes the first-leg embedding. The original fixed-$Y$ test cannot be applied unchanged to a different row.

## CRF-4. Two independent losses under refinement

The following local identity tests the result using the positive source blocks alone. Use ARG-3–4 with $W_1=\operatorname{ran}E$, $Z$ the compression to $W_1$, $L_0=EY^\dagger E^*$, $B=I_{W_1}-ED^\dagger E^*$. On $\operatorname{ran}B$ set $K=B^{-1/2}(Z-L_0)B^{-1/2}$, $J_1=B^{1/2}E$ and $D'=K(I-K)$. All support inverses vanish on kernels. Then

$$
\boxed{D-16J_1^*D'J_1=
(\Gamma-\Sigma)D^\dagger(\Gamma-\Sigma)
+4J_1^*(2K-I)^2J_1 .}
$$

**Proof.** $J_1^*J_1=\Gamma-\Gamma D^\dagger\Gamma=b$. The first term expands to $D-4b$ by $\Gamma\preceq D$ and CRF-1. The second is $4b-16J_1^*D'J_1$. Both are positive, and the left side vanishes precisely when $F_2=0$ and $K=I/2$ on the new support. This uses surjectivity of $J_1$ and the support of $\Gamma-\Sigma$.

For the iterated ARG reduction let $M_0=I$, $M_{j+1}=J_{j+1}M_j$, where each $J_{j+1}$ is the current $J_1$. Let $\mathcal L_j$ be the displayed sum of squares at step $j$. Multiplying by $16^j M_j^*$ on the left and $M_j$ on the right and summing gives

$$
D_0=16^r M_r^*D_rM_r+\sum_{j=0}^{r-1}16^j M_j^*\mathcal L_jM_j .
$$

Thus exact conservation of **transported** capacity at every step is equivalent to both squares vanishing at every step, since every $M_j$ is onto. By the transport formula of ARG-6, $H_{j+1}=M_j^*\Gamma_j M_j$, this yields CRF-3(5). Conversely ARG-7 gives both equalities for the half continuation. The squared leading coefficients in CRF-3 have successive ratio 16, fixing the scale here. The local conserved sum in CRF-1 permits either loss in this separate refinement equation.

## CRF-5. A sharp finite test and a late failure

For proposed real symmetric $R_0=I,R_1,\ldots,R_m$ there exists a marked positive contraction producing exactly this prefix iff the block matrix

$$
\mathcal T_m=[R_{|a-b|}]_{a,b=0}^m\succeq0 .
$$

**Proof.** This is the Gram of $J,WJ,\ldots,W^mJ$. Conversely take its positive Gram quotient, with column maps $j_0,\ldots,j_m$. Sending $j_k v$ to $j_{k+1}v$ for $k<m$ extends linearly to a well-defined isometry of the first span onto the last by equal Grams. Their orthogonal complements have equal dimension, so extend to a real orthogonal matrix $U$. The compression of $U^k$ to $j_0$ is $R_k$ through $m$. Taking $X=(2I+U+U^*)/4$ as above gives those symmetric readings. This realizes the prefix without specifying later readings.

If $R_k=A^k$ through $m$, write $p=\dim V$ and $d=\operatorname{rank}D$. The least **single-leg** dimension of a positive response realizing the prefix is

$$
\boxed{p+\lfloor m/2\rfloor d.}
$$

Indeed for $1\le n\le\lfloor m/2\rfloor$ the orthogonality calculation of CRF-3 uses only returns through $2n$, so each step adds exactly $d$ directions. Conversely compress the shift witness of CRF-3 to the word bank of order $r=\lfloor m/2\rfloor$. Its powers agree through $2r+1$ by splitting each word around at most one central letter as in AEG-4. This attains the bound. The dimension of the **ordered unitary history** Gram is instead $p+md$, by replacing its columns after the first by $W^jJ-W^{j-1}JA$ for $1\le j\le m$. These are mutually orthogonal with Gram $4D$ and orthogonal to the first column by the prefix identities. The triangular change preserves rank.

For the truncated witness the first deviation is exact, independent of how long one waits before truncating,

$$
R_{2r+2}^{\rm trunc}-A^{2r+2}=-2^{4r+3} H_{r+1}=-4D .
$$

Only the leading term is lost, by the middle split at length $2r+2$. The triangular inverse gives $F_{2r+2}^{\rm trunc}=-4D$ as well. Therefore no finite run of zero delayed returns certifies the infinite identity when $D\ne0$.

## CRF-6. A deadline from a single spectral weight

For a scalar mark write $a=A\in(-1,1)$. Suppose the spectral distribution of $C$ gives a point $c\in[-1,1]$ mass **at least** $p>0$. On the circle use $z=e^{i\arccos c}$ and give each conjugate point mass $w=p/2$ in the interior, or the single endpoint mass $w=p$. Their cosine returns are $pT_j(c)$. Define

$$
K_m=[a^{|j-k|}]_{j,k=0}^m,\qquad
G_m(c)=[T_{|j-k|}(c)]_{j,k=0}^m .
$$

The exact test for this weight to be compatible with $R_j=a^j$ through $m$ is $K_m-pG_m(c)\succeq0$. Necessity follows by removing that mass. If $p<1$ normalize the remainder by $1-p$ and apply CRF-5, then take the weighted direct sum with the atom. If $p=1$ a positive remainder with zero diagonal is zero, and the atom itself suffices.

There is also a closed, possibly conservative deadline. A match requires

$$
w\left(1+m\,\frac{1-2ac+a^2}{1-a^2}\right)\le1 .
$$

**Proof.** The circle moment matrix dominates $w vv^*$ with $v_j=z^j$. The triangular transform $u\mapsto(u_0,u_1-au_0,\ldots,u_m-au_{m-1})$ diagonalizes $K_m$ by congruence to $\operatorname{diag}(1,1-a^2,\ldots,1-a^2)$. Applying it to the rank-one inequality gives exactly the displayed condition. Thus a nonzero delayed return occurs no later than

$$
1+\left\lfloor\frac{(1-w)(1-a^2)}{w(1-2ac+a^2)}\right\rfloor .
$$

For a compatible first reading the deadline is at least two. No lower bound on an actual spectral weight is invented to turn this into a numerical prediction. The exact matrix test can fail earlier because it retains the conjugate pair jointly.

## CRF-7. Pure point sources return the entire complementary budget

Suppose the marked unitary $W$ has a pure point distribution on the finite input, so $R_n=\sum_s z_s^n M_s$, $|z_s|=1$, $M_s\succeq0$, $\sum_s M_s=I$, with at most countably many terms. Then

$$
\boxed{\sum_{k\ge1}F_k^*F_k=I,\qquad
       \sum_{k\ge2}F_k^*F_k=4D,\qquad B_n^*B_n\longrightarrow0 .}
$$

**Proof.** For $|u|<1$ set $R(u)=\sum_{n\ge0}R_nu^n$, $F(u)=\sum_{n\ge1}F_nu^n$. The contractions in CRF-2 ensure absolute convergence. The ordered recurrence gives $R(I-F)=I$. By finite marked dimension $I-F=R^{-1}$. Also

$$
R+R^*-I=\sum_s\frac{1-|u|^2}{|1-u z_s|^2}M_s=:P(u)\succeq0 .
$$

This follows by summing the geometric series for each point. Hence $\operatorname{Re}R\succeq I/2$, $\|R^{-1}\|\le2$, and

$$
0\preceq I-F^*F=R^{-*}P(u)R^{-1}\preceq I .
$$

For $u=r e^{it}$ use normalized angular measure. Split off a finite set of points so the remaining sum of traces is below $\epsilon$. The integrated trace from that tail is at most $4\epsilon$, since each Poisson factor integrates to one by its geometric series. For the finite set the trace contribution is bounded by $\dim V$ and tends to zero except at finitely many angles. Bounded convergence and then $\epsilon\downarrow0$ give zero integrated trace defect in the radial limit. Orthogonality of the exponentials gives the integrated $F^*F$ as $\sum r^{2k} F_k^*F_k$. These positive partial weights increase to the full sum, bounded by $I$ by CRF-2. Its trace reaches $\dim V$, so the sum equals $I$. Subtract the first term $A^2$ and use CRF-2.

Thus an atomic mark with $D\ne0$ has the largest possible total delayed budget. The ARG half continuation has zero delayed budget. The proof allows infinitely many returns and provides no universal finite stopping time.

## CRF-8. The actual absolute recognition horizon

Use exactly [IRH-1–2](https://github.com/Monty-Dabas/Publications/blob/c49cc18e168a3de17c3ca28e579a1fd946e0c630/papers/intrinsic-recognition-horizon/THEOREM.md). For fixed $\eta>0$ the normalized absolute weights are positive, countable and sum to one. On these nodes

$$
x_\mu=\left|\frac{\eta-\mu}{\eta+\mu}\right|^2
=1-\frac{4\eta\operatorname{Re}\mu}{|\eta+\mu|^2},\qquad X=M^*M .
$$

There are infinitely many interior readings with $x_\mu\to1$ outside finite sets. Use the constant normalized mark $e=1$. Then $0<Y=\langle e,Xe\rangle<1$ and $D>0$. Each doubled node is a rotation with cosine $2x_\mu-1$. Its two conjugate spectral points carry equal first-leg weights, with coincident endpoints combined. CRF-7 applies directly and CRF-6 applies to any one known positive weight. Thus the actual absolute source **cannot** be the all-depth half continuation.

There is a sharper separation for its leading residues. Every $H_n=h_n$ is strictly positive by infinite support, yet

$$
\boxed{\lim_{n\to\infty}\frac{h_n}{16^{1-n}D}=0 .}
$$

**Proof.** $I-X$ is compact since its diagonal tends to zero outside finite sets. The orthonormal polynomial vectors $f_j$ of ORDC-3 satisfy $\|(I-X)f_j\|\to0$ by approximation with finite diagonal truncations and Bessel's inequality. Thus $\sqrt{\beta_j}=|\langle f_j,Xf_{j-1}\rangle|\to0$ since consecutive vectors are orthogonal. The ratio of consecutive displayed fractions is $16\beta_j$ by $h_j=\beta_j h_{j-1}$. It is eventually below any chosen positive constant, proving the limit. At label one the stronger limit $\log(h_n/(16^{1-n}D))/(n\log n)\to-4$ also follows from the separately pinned [ARD-2](https://github.com/Monty-Dabas/Publications/blob/9fa2680addd3da3c0cc0202b99919f8830a9b9f0/papers/layered-shunya/absolute-recognition-depth/THEOREM.md) since the normalization adds only $O(n)$ to the logarithm. That rate is unnecessary for either conclusion above.

The source therefore has unlimited rank growth, a vanishing relative leading response and complete eventual first-return energy in the stated protocol. These coexist. No signed positivity, zero-location conclusion, universal physical feedback rule or observed experimental recurrence follows.

## Specialization and reproduction

At a distinguished zero label evaluate all input maps, cuts, ordered source data and pairings together. The return polynomials, first-visit recurrence and each finite budget commute with evaluation by substitution. The positive square root specializes by uniqueness of the positive root on each evaluated fibre. Recompute Gram ranks, support inverses and endpoint multiplicities there. If $Y$ reaches an endpoint, its zero budget contributes no strict fraction or atom deadline. The infinite statements apply pointwise where their stated hypotheses survive. No limit through a moving source or generic-rank inverse is taken.

From the repository root run the following with Python 3.12. Matrices are in an orthonormal marked frame, with integers or quoted rational entries. The first example has $R_1=R_2=R_3=0$ and $R_4=-1$. It spends the whole unit budget at the fourth step, even though its first layer has the half balance. The second tests one prescribed mass against a proposed geometric prefix. A value of true for `geometric_prefix` covers only the entered orders. Entry $n$ of `half_by_depth`, counting from one, tests the squared leading residue at depth $n$.

```sh
cd calculus/04-emk-connection
echo '{"mode":"returns","returns":[[[1]],[[0]],[[0]],[[0]],[[-1]]]}' | python3.12 -IB return_memory.py
echo '{"mode":"atom","a":0,"c":0,"mass":"1/2","order":4}' | python3.12 -IB return_memory.py
python3.12 -IB verify_crf.py --check
python3.12 -IB -O verify_crf.py --check
```

A compatible positive prefix with negative remaining first-return budget, a truncation with the wrong first missing coefficient, or a positive atomic mark with strictly incomplete eventual return would falsify the corresponding claims. The [finite certificate](CRF_CERTIFICATE.json) checks synthetic rational instances, including noncommuting matrix returns. The infinite and source-specific conclusions use the proofs and cited input theorems. No numerical sampling of actual modes or independent experimental validation is claimed.
