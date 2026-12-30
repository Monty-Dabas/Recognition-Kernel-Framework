# Adaptive EMK geometry from the missing response

**AEG-1–6 · 30 December 2026**

[Tensor calculus](../05-emk-vector-tensor/RECOGNITION_DEPENDENT_TENSORS.md) · [Adaptive cut implementation](adaptive_emk.py) · [Exact verifier](../05-emk-vector-tensor/verify_adaptive.py) · [Certificate](../05-emk-vector-tensor/ADAPTIVE_CERTIFICATE.json)

How many directions must a recognition cut add if it has to retain everything it already knows and account for every declared next response? The answer can be zero, one or many. The positive joint defect fixes this number and its realization inside the source. Two consecutive orders of extra word data determine the expanded geometry up to an isometry. This extends the one-direction cyclic reconstruction in DEG.

## Inputs and scope

Use the full declared λ family, with the source, complementary channels, retained cut, pairing, ordered words and comparison target kept at each label. Work pointwise in the positive linear sector of [URC-1–4](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/00-recognition-residue/UNIVERSAL_RECOGNITION_CALCULUS.md) and the coefficient comparison of [DEG-1–6](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/04-emk-connection/DYNAMIC_RECOGNITION_GEOMETRY.md). In particular the initial cut $P_0$ is orthogonal of finite rank, and $T_i$ are a declared finite list of bounded endomorphisms of one admitted positive fibre. All tensor products below are on finite retained spaces or arise by finite action on their algebraic tensors. Degree counts ordered operations. It supplies no clock, spatial metric or law of activation.

AEG-1 and the defect formulas work for an arbitrary list. Wherever two-sided words are used, take the adjoint hull of the list in its supplied pairing, retaining the label involution $T_{i^\star}=T_i^*$. This is a defined comparison target. For self-adjoint sources such as DEG's $X$ it adds nothing. If only forward words are available, the two-sided inverse requires the indicated extra readings. No equality of forward and adjoint data is presumed. The finite Krylov construction, Gram factorization and spectral variational principle used below are standard. The statements connect them to the specific EMK cut, curvature and inverse.

## AEG-1. The least adaptive update

Write $V_r=\operatorname{ran}P_r$, $Q_r=1-P_r$ and use the row operator
$E_r:(u_i)\mapsto\sum_i Q_r T_i u_i$ on $\bigoplus_i V_r$. Set

$$
\Gamma_r=E_r^*E_r,\qquad
D_{r+1}=\operatorname{proj}_{\operatorname{ran}E_r},\qquad
P_{r+1}=P_r+D_{r+1},\qquad D_0=P_0 .
$$

Then $P_{r+1}$ is the unique least retained linear cut containing every $T_iV_r$. Its increase in rank is $\operatorname{rank}\Gamma_r$. Moreover

$$
V_r=\operatorname{span}\{T_w V_0: |w|\le r\},\qquad
\mathcal D_r=\operatorname{ran}D_r=V_r\ominus V_{r-1}
$$

with $V_{-1}=0$. Thus the cut is also least for **all** ordered words through depth $r$. One zero increment implies all later increments vanish for the same list.

**Proof.** Subtract $P_rT_i u$ from $T_i u$. Every adequate extension contains the residual. Conversely adding their span suffices because it is orthogonal to $V_r$. The range is finite dimensional, and $\ker E_r=\ker\Gamma_r$. Induction using $V_{r+1}=V_r+\sum_i T_i V_r$ proves the word formula and the stopping test. This is URC-4 iterated with its input domain updated. It does not assert closure under unlisted operations or under a nonlinear partition algebra.

On the support of $\Gamma_r$, the map $\Gamma_r^{1/2}z\mapsto E_r z$ is a well-defined surjective isometry to $\mathcal D_{r+1}$ by equality of inner products. Hence the Gram gives the abstract increment, while its location in the original fibre needs the residual map. Under matched isometries the entire recursion conjugates, by induction. An invertible remix of the generators preserves the generated spaces at each step. It need not preserve numerical eigenvalues of the Gram.

**Exact implementation.** Run `python3.12 -IB calculus/04-emk-connection/adaptive_emk.py` from the repository root. For the exchange example in AEG-3 it reports one retained axis plus two new axes, then three retained axes and zero new axes. The `adaptive_layers(seed, responses, metric)` iterator uses independent seed columns and a positive rational metric. Its Gram is expressed in the current unnormalized column basis. Rank is basis invariant. For the spectral budget use an orthonormal basis or the generalized eigenproblem with the induced domain metric.

## AEG-2. What a restricted budget can recover

For each integer $0\le k\le\operatorname{rank}E_r$ consider **all** orthogonal rank-$k$ additions $D\le Q_r$. For the squared response loss in the existing direct-sum pairing,

$$
\min_D\|(1-D)E_r\|_{\rm HS}^2=\sum_{j>k}\lambda_j(\Gamma_r),
$$

where positive eigenvalues are ordered decreasingly. A minimizing addition retains the leading left singular directions of $E_r$. At a tie across the boundary their selected subspace need not be unique.

**Proof.** With $E_r E_r^* u_j=\lambda_j u_j$, captured energy is $\sum_j\lambda_j\|D u_j\|^2$. Each weight belongs to $[0,1]$ and their sum is at most $k$. Moving mass to the larger eigenvalues bounds the sum by the leading $k$ eigenvalues. The span of the corresponding $u_j$ attains it. All such choices must contain the eigenspaces strictly above the cutoff and lie within those at or above it, by the same equality test for $k>0$. Subtract from the full trace.

The budget is a query, and the loss specifies which quantity the formula optimizes. Neither an error tolerance nor a privileged tie-breaking rule follows. For two equally long orthogonal missing vectors one slot leaves the same loss in every direction of their plane. For unequal lengths an arbitrary nonunitary rescaling can change the optimum. The full least update in AEG-1 is independent of this choice of objective.

## AEG-3. Curvature and the part it cannot see

For the inner EMK coefficient convention of [EMK-C1](https://github.com/Monty-Dabas/Publications/blob/51ee7f2a8872bec6b13e78c0d500b3acd4a878bf/papers/emk-ugd-algebra/CONNECTION_CALCULUS.md), keep the frame subtraction in both the full and compressed brackets. Put $Y_i=P_rT_i|_{V_r}$ and $F^r_{ij}=[Y_i,Y_j]-\sum_\ell c_{ij}^{\ell}Y_\ell$. The full coefficient $F_{ij}$ uses $T$ in place of $Y$. In the adjoint hull,

$$
P_r F_{ij}|_{V_r}-F^r_{ij}
=\Gamma_r(i^\star,j)-\Gamma_r(j^\star,i)
=P_r F^{r+1}_{ij}|_{V_r}-F^r_{ij}.
$$

**Proof.** Insert $P_r+Q_r$ between the two factors. The omitted term $P_rT_iQ_rT_jP_r$ is $E_{i^\star}^*E_j$ with $E_j=Q_rT_j|_{V_r}$. Since $Q_rT_jV_r\subset\mathcal D_{r+1}$, replacing $Q_r$ by $D_{r+1}$ gives the same term. The frame contributions cancel on the old domain. This proves the refinement equation for coefficient curvature, including non-self-adjoint EMK generators.

For a partial addition $D$, put $R_i=(1-D)E_i$. The remaining error has norm at most
$\|R_{i^\star}\|\|R_j\|+\|R_{j^\star}\|\|R_i\|$ by the same expansion. Its vanishing cannot certify full repair. For example, use one visible vector $e_0$ and two real symmetric responses exchanging $e_0$ with $e_1$ and $e_2$ respectively, zero elsewhere. The two cross blocks vanish but the joint Gram is $I_2$. On the native T48 block, $R,K$ send the first axis to the same second axis. The joint rank is one while the frame-corrected $F^P_{12}=2P$ for $[R,K]=2RK$. Thus the rank also need not equal the number of labels.

## AEG-4. The first invisible words

Use the adjoint hull and write $T_{iw}=T_iT_w$. Each $T_i$ connects only equal or adjacent layers. Indeed $T_i\mathcal D_j\subset V_{j+1}$. Pairing with $V_{j-2}$ gives zero because $T_i^*V_{j-2}\subset V_{j-1}$. At fixed depth $r$ let $Y_w$ be the ordered product of the compressed letters and $J_0:V_0\to V_r$ the inclusion.

Every seed-to-seed matrix element agrees with the compressed word through length $2r+1$. At length $2r+2$, put $W_w=T_w|_{V_0}$ and $B_w=Y_w J_0$ for words of length $r+1$. Concatenate these maps horizontally into $W,B$. The first omitted order is exactly the joint tensor

$$
G=W^*W-B^*B=L^*L,\qquad L=(1-P_r)W,\qquad
\operatorname{rank}G=\dim\mathcal D_{r+1}.
$$

Here the seed is a whole space. The block $W_u^*W_v$ is the seed reading of the adjoint word followed algebraically by the forward word, with $T_v$ applied first.

**Proof.** A path leaving the bank and returning needs at least $r+1$ up steps and $r+1$ down steps. Equivalently split a shorter word between the two sides of the pairing, with at most $r$ letters on either side and at most one central letter. Its side vectors lie in $V_r$ unchanged. Through length $r+1$ only the final operation can leave the bank, so $P_r W=B$. Orthogonality gives the displayed difference. The projected words span $\mathcal D_{r+1}$ by AEG-1. If all first defects vanish, the span is zero and this entire fixed-list hierarchy stops. One scalar cancellation on one word has no such implication.

For a forward-only illustration, let $T$ map $e_0$ to $e_1$, $e_1$ to $e_2$ and $e_2$ to $e_0$. The forward cut at $r=1$ loses the length-three return. The adjoint-hull cut already contains $e_2$ there. Thus the hypotheses behind the doubled visibility length matter.

## AEG-5. Recovering a whole next layer from two orders

Suppose the old bank, marked seed inclusion and all seed blocks $W^*W$ and $W^*T_iW$ are given. They use the next two orders, $2r+2$ and $2r+3$. On genuine source data they recover the enlarged compressed letters **up to a common isometry fixing the old bank**. The two orders refer to tensors of readings, generally many scalars.

1. Give $\mathcal L=(\bigoplus_{|w|=r+1}V_0)/\ker G$ the pairing $\langle [u],[v]\rangle=\langle u,Gv\rangle$. Write $J$ for the quotient and $J_w$ for each column block.
2. For each letter form $C_i:V_r\to\mathcal L$ on the spanning old word vectors by
   $C_iY_vJ_0=0$ for $|v|<r$, and $C_iY_vJ_0=J_{iv}$ for $|v|=r$.
3. Determine $Z_i$ on $\mathcal L$ by
   $$
   J^*Z_iJ=W^*T_iW-B^*Y_iB-B^*C_{i^\star}^*J-J^*C_i B .
   $$
   Then the next letter has matrix
   $$
   \widehat T_i=
   \begin{pmatrix}Y_i&C_{i^\star}^*\\ C_i&Z_i\end{pmatrix}.
   $$

**Proof.** The isometry $[u]\mapsto Lu$ is well defined by AEG-4 and is onto the added layer. Under it, step 2 is $Q_rT_i|_{V_r}$, so every relation between the spanning vectors is respected. Decompose $W$ into the two rows $B,J$ and expand $W^*T_iW$ to obtain step 3. The right side kills $\ker J$ in both arguments and $J$ is onto, so the descended form uniquely represents $Z_i$. This constructs the isometry and proves uniqueness. At $G=0$ the extra space is zero. There is no hidden block to infer.

For proposed data, positive semidefiniteness, consistency of the spanning relations, two-sided descent and the adjoint identities are necessary. Additional constraints on the source still require their own admission test, for example strict contraction in DEG. Even data alone do not fix the next diagonal. Take $r=0$, seed $e_0$, and the symmetric matrices with first row $(1/2,1/8)$ and last diagonal $1/3$ or $2/3$. They are strict positive contractions by their two principal determinants and those of their complements. Both give $G=1/64$ but their cubic readings differ by $1/192$.

## AEG-6. Consequences on the inherited cyclic source

Take $V_0=\operatorname{span}\{e\}$ and $T=X=M^*M$ on the [IRH absolute channel](https://github.com/Monty-Dabas/Publications/blob/c49cc18e168a3de17c3ca28e579a1fd946e0c630/papers/intrinsic-recognition-horizon/THEOREM.md). Then $V_{N-1}=L_N$ in DEG notation. The only new word is $X^N$, so $G=h_N$ and the next layer has rank one at every finite step by the inherited positive infinite support. AEG-5 reconstructs its diagonal from the next odd moment. [DEG-3](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/04-emk-connection/DYNAMIC_RECOGNITION_GEOMETRY.md) gives the alternative two marked commutator readings at $N\ge2$. The [tensor extension](../05-emk-vector-tensor/RECOGNITION_DEPENDENT_TENSORS.md) below shows precisely when these two scalar comparisons survive a many-slot lift.

**Specialization.** At a distinguished zero label evaluate the admitted operator data, pairings and cuts together. Finite word operations and the displayed identities commute with evaluation by substitution. Compute the image, quotient and spectral multiplicities on that fibre. Taking the continuation of a generic-rank basis through a zero pivot would fail for $E_s=sE$. No uniform spectral gap, unique budget, convergence to a smooth metric, signed positivity or dynamical force is assumed or inferred.
