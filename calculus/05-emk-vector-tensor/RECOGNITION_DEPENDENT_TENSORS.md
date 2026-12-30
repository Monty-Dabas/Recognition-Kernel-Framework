# Recognition-dependent tensor calculus

**RDT-1–6 · 30 December 2026**

[Adaptive EMK geometry](../04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md) · [Exact decoder](tensor_decoder.py) · [Verification](verify_adaptive.py) · [Finite record](ADAPTIVE_CERTIFICATE.json)

A vector and its dual can each have a nonzero next response while their combined cubic reading vanishes. The quadratic reading then still measures the next squared coupling. This chapter derives the precise dependence on slot type and recognition depth.

## Retained structure

Use the operator family, positive linear recognition cut and ordered composition of [URC](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/00-recognition-residue/UNIVERSAL_RECOGNITION_CALCULUS.md), [DEG](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/04-emk-connection/DYNAMIC_RECOGNITION_GEOMETRY.md) and [AEG](../04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md). The slot convention is the existing [typed EMK calculus §§1–6](https://github.com/Monty-Dabas/Publications/blob/ec6d4a7eb782cde83b89878ccd877118d9ec40d7/papers/emk-typed-vector-factor-calculus/THEOREM.md). The [earlier tensor entry](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/05-emk-vector-tensor/DEVELOPMENT_01.md) treats averaging over sectors. Here the variable is the retained subspace.

Retain named slots, order, source, visible and complementary channels. Use the real positive sector for dual norms and adjoints, with rational matrices in the finite controls. The required algebra also holds on finite-dimensional dual pairs without a norm except where orthogonality is used. All calculations use finite words. On the infinite cyclic source they take place in its finite layers with the induced pairing. We introduce no independent tensor dynamics, clock, spacetime metric, stochastic noise law or signed positivity assumption.

## RDT-1. The finite derivative of a recognized tensor

On a vector slot use $P$ and on a dual slot the pullback $P^\vee\ell=\ell\circ P$. In a dual basis its matrix is $P^T$. Under a frame change $G$ the two slots transform by $G$ and $G^{-T}$, so the evaluation pairing is invariant. Projectors and positive pairings must be transformed with the frame. A cross-fibre contraction needs an admitted map.

Let $C_x=\bigotimes_j P_{x,j}$ use these typed slots. For an invertible typed transport with tensor action $U=\bigotimes_j U_j$ (dual action inverse transpose), define $\nabla_e T=T_y-U T_x$. This is the terminal-minus-transport sign of the vertex differential in §6 of the typed source. The exact comparison is

$$
\nabla_e(CT)=C_y\nabla_e T+(C_y U-U C_x)T_x,
$$

$$
C_y U-U C_x
=\sum_k \left(\bigotimes_{j<k}P_{y,j}U_j\right)
\otimes(P_{y,k}U_k-U_kP_{x,k})
\otimes\left(\bigotimes_{j>k}U_jP_{x,j}\right).
$$

**Proof.** Insert $C_y U T_x$. In the product difference replace one slot at a time from left to right and telescope. The same subtraction gives
$\nabla(T\otimes S)=(\nabla T)\otimes U_S S_x+T_y\otimes\nabla S$.
For $B_e=\nabla_e(CT)$ successive substitution gives
$(CT)_n=U_n\cdots U_1(CT)_0+\sum_j U_n\cdots U_{j+1}B_j$.
Any predeclared ledger splits $B$ into its ledger and residue. No post hoc cancellation is needed. If all transports are identity this is the exact finite refinement difference, including all mixed terms. For example $(P+D)^{\otimes2}-P^{\otimes2}=D\otimes P+P\otimes D+D\otimes D$.

## RDT-2. Curvature, outgoing Gram and contractions

On an endomorphism $T$ the infinitesimal slot action is $T$ on a vector and $-T^\vee$ on a dual, forced by cancellation in the evaluation pairing. Write $\mathcal L(T)$ for the sum of these actions on separate slots, with identity elsewhere. This is the algebraic derivation on tensor products. Simultaneous transport by a finite tensor product has the separate rule in RDT-1.

For common frame constants and corresponding named actions, the inner coefficient curvature satisfies

$$
[\mathcal L(T_i),\mathcal L(T_j)]-\sum_k c_{ij}^k\mathcal L(T_k)
=\mathcal L(F_{ij}).
$$

At the rectangular cut $C$, the compressed action is the sum of compressed slot actions on the retained product space. Therefore its curvature is the sum of their compressed curvatures with the same frame subtraction. The corresponding outgoing Gram has no cross terms,

$$
\Gamma_C(i,j)=
\sum_\ell I\otimes\cdots\otimes
\Gamma_{P_\ell}(T_{i,\ell},T_{j,\ell})\otimes\cdots\otimes I ,
$$

where $T_{i,\ell}$ includes the slot sign and type. Here the identity slots act on the retained factors.

**Proof.** Distinct slots commute. On the dual, $[-A^\vee,-B^\vee]=-[A,B]^\vee$ since dualization reverses products. These facts prove the curvature formula, and direct compression proves the second claim. On visible inputs the $\ell$th outgoing term has precisely slot $\ell$ complementary. These sectors are mutually orthogonal. Pairing gives the Gram identity and AEG-3 gives its curvature correction. This orthogonality need not survive a total-degree cut.

For a matched dual and vector, evaluation intertwines the full transport, and the additive actions on the contracted pair cancel. The cost of projecting before evaluation is exact,

$$
\ell(v)-(P^\vee\ell)(Pv)=\ell((1-P)v).
$$

This follows from idempotence. A metric or an even-rank return alone does not detect a common sign reversal, since $(-I)^{\otimes2}=I$ also for a vector and its dual.

## RDT-3. Least recognition under a total word budget

Take the AEG layers $\mathcal D_{j,n}$ of each slot under its declared independent actions. Allow one named slot operation per letter, starting on the product of the seed banks. The least cut retaining every word of length at most $r$ is

$$
\Pi_r=\sum_{|\nu|\le r}\bigotimes_{j=1}^q D_{j,\nu_j},\qquad
\operatorname{rank}(\Pi_r-\Pi_{r-1})
=\sum_{|\nu|=r}\prod_j \dim\mathcal D_{j,\nu_j},
$$

where $|\nu|=\sum\nu_j$, $\Pi_{-1}=0$ and $D$ denotes the typed layer projector.

**Proof.** Every word groups by slot because different slots commute. If the counts are $n_j$, its output lies in the product of the corresponding AEG banks. Conversely a product of layer vectors is a linear combination of products of word outputs of total length at most $|\nu|$. This proves leastness. Orthogonality gives the rank and the integral $\Pi_r=\sum_{k=0}^r(\Pi_k-\Pi_{k-1})$. For one nonterminating cyclic chain per slot the rank is $\binom{r+q}{q}$ by counting nonnegative tuples of sum at most $r$, compared with $(r+1)^q$ on the rectangular cut. These two cuts answer different length questions. For $q=2,r=1$ the respective counts are three and four. If only a single collective sum is accessible, the reachable span through one step from one seed has dimension at most two. Independent slot access cannot be inferred from that one sum.

**Exact contraction defect.** For a matched vector and dual on the same layer decomposition, write $\operatorname{ev}$ for their contraction and $\Pi_r^{\rm rest}$ for the remaining slots. On a finite tensor $T$ decomposed into layer blocks $T_{n,m,\nu}$,

$$
\Pi_r^{\rm rest}\operatorname{ev}T-\operatorname{ev}(\Pi_r T)
=\sum_{|\nu|\le r<2n+|\nu|}\operatorname{ev}T_{n,n,\nu}.
$$

Indeed different grades contract to zero. Equal grades use $2n$ units before contraction and none afterwards. A depth-one vector and its dual at $r=1$ show a whole scalar can be lost. The identity applies on finite layer expansions without any infinite contraction or trace hypothesis.

## RDT-4. The first missing tensor reading

Specialize to $q\ge1$ copies of DEG's real positive cyclic response $X$, with $q$ named vector or dual slots. In the orthonormal polynomial frame and its dual frame the real symmetric Jacobi matrix has diagonal $\alpha_j$ and off-diagonal $\sqrt{\beta_j}$. The dual generator is its negative transpose. Set $\sigma_j=1$ on vectors and $-1$ on duals. Thus the additive generator is $S=\sum_j\sigma_j X_j$. Its norm need not be at most one. Keep $h_0=1$, $h_j=\prod_{i=1}^j\beta_i$. Use the product seed $\Omega$, $N\ge2$, $P=\Pi_{N-1}$, $A=PS|_P$ (restriction to the range), $E=(1-P)SP$, $Z=(1-P)S(1-P)$. Work first at a strict step of the identical factors.

For multi-index $\nu$, let $F_\nu$ be the product of orthonormal frame elements in their assigned slots. Define $M_\nu=\sqrt{\prod h_{\nu_j}}\,F_\nu$. For duals this is a scaling of the **orthonormal dual** element, not the algebraic dual basis of the scaled vector. Put $c_\nu=\binom{N}{\nu_1,\ldots,\nu_q}\prod_j\sigma_j^{\nu_j}$ when $|\nu|=N$. Then

$$
w=EA^{N-1}\Omega=\sum_{|\nu|=N} c_\nu M_\nu,\qquad
H_N=\|w\|^2=\sum_{|\nu|=N} c_\nu^2\prod_j h_{\nu_j}.
$$

This is the first missing moment,
$\langle\Omega,S^{2N}\Omega\rangle-\langle\Omega,A^{2N}\Omega\rangle=H_N$.
All lower moments coincide. Splitting off the $q$ pure terms gives the inverse

$$
\boxed{h_N=(H_N-H_N^{\rm mix})/q,\quad
H_N^{\rm mix}=\sum_{|\nu|=N,\ \max\nu_j<N}c_\nu^2\prod_j h_{\nu_j}.}
$$

**Proof.** Every letter changes total degree by at most one. To reach degree $N$ in $N$ steps every step must raise. Its coefficient in the scaled frame is $\sigma_j$ in slot $j$. Count all orderings to obtain $c_\nu$ **before** squaring. Different orderings to the same output add coherently. Orthogonality is between different output tuples. Split seed powers at the middle as in AEG-4, or note that $S^N\Omega=A^N\Omega+w$ with orthogonal summands. For smaller moments both sides of the pairing can be taken at degree at most $N-1$ except for one middle letter, which is compressed exactly. The pure terms each equal $h_N$. At a terminal one-slot step omit its nonexistent pure layer and put $h_N=0$ in this formula. The mixed terms can still be positive.

## RDT-5. Two curvature entries and a precise blindness condition

Use actual compressed powers $B_j=PS^j|_P$, and the abelian-frame comparison of DEG. For $j=2,3$ measure

$$
k_j=\langle A^{N-2}\Omega,[A,B_j]A^{N-1}\Omega\rangle .
$$

Let $z=EA^N\Omega$ and $s=\sum_j\sigma_j$. Then

$$
k_2=H_N,\qquad k_3=\langle z,w\rangle+\langle w,Zw\rangle,
$$

$$
\boxed{k_3=\langle z,w\rangle+
\sum_{|\nu|=N}c_\nu^2\left(\prod_j h_{\nu_j}\right)
\sum_{j:\nu_j<N}\sigma_j\alpha_{\nu_j}+s h_N\alpha_N .}
$$

**Proof.** Put $D=E^*E$. Direct block multiplication gives
$B_2=A^2+D$ and $B_3=A^3+AD+DA+E^*ZE$. Set $u=A^{N-2}\Omega$, $v=Au$. Since $Eu=0$, the first commutator entry is $\langle Ev,Ev\rangle$. Expand $[A,AD+DA]=[A^2,D]$. Its entry is $\langle EA^2u,Ev\rangle$, and the last commutator contributes $\langle Ev,ZEv\rangle$. In degree $N$ the only degree-preserving part of $S$ is diagonal with value $\sum_j\sigma_j\alpha_{\nu_j}$. Only pure terms can use the new diagonal, giving coefficient $s h_N$.

The cross term is computable from the old bank and $h_N$. In the scaled frame, apply $A$ exactly $N$ times, using signed coefficients $1,\alpha_j,\beta_j$ for raising, holding and lowering in each slot and deleting steps outside $P$. Apply one final raising step onto degree $N$ and pair with $w$ with weights $\prod h_{\nu_j}$. No unknown diagonal is used.

* If $s\ne0$ and $h_N>0$, division by $s h_N$ recovers $\alpha_N$ after subtracting the two known terms. The absolute sensitivity to $k_3$ at fixed $k_2$ and fixed old bank is $1/(|s|h_N)$. This is a coordinate statement. It gives no comparison between instruments with different error distributions.
* If $s=0$, swapping each vector slot with a matched dual slot in these frames fixes the seed and the degree cut and sends $S$ to $-S$. The cubic entry changes by $(-1)^{(N-2)+(N-1)+4}=-1$. Hence $k_3=0$ for **every** new diagonal. Equivalently the first two terms cancel in the displayed formula. The two chosen readings cannot recover that diagonal. This symmetry argument uses identical factors. It says nothing about all possible tensor observations.
* For one vector slot this gives $k_2=h_N$, $k_3=h_N(\alpha_{N-2}+\alpha_{N-1}+\alpha_N)$ as in DEG-3. At depth one the scalar corner commutator vanishes even for positive variance.

## RDT-6. Admission, specialization and a worked test

After $k_2$ is read, use $\beta_N=h_N/h_{N-1}$. Let $p,q_0$ be the final diagonal entries of $Y_N^{-1},(I-Y_N)^{-1}$ for the old **one-slot** bank $Y_N$. For a strict old bank the exact open interval for the next diagonal is

$$
\beta_N p<\alpha_N<1-\beta_N q_0 .
$$

Indeed completing squares on the next block of the bank and its complement gives the two inequalities, and conversely the resulting enlarged Jacobi matrix realizes the step. Thus negative recovered mass, an empty interval or a recovered diagonal outside it rules out a strict realization. Balanced data with $k_3=0$ and positive mass admit every diagonal in a nonempty interval. At zero mass the finite one-slot bank itself is a witness precisely when the remaining computed cubic entry agrees. There is no next diagonal then. This is the finite strict-bank or terminal protocol. Endpoints of the strict inequalities are outside that protocol. For the inherited infinite IRH source a terminal step is excluded by its infinite support.

Take $\alpha=(1/2,1/2)$ and $\beta_1=1/64$. The test extension has $\beta_2=1/64$, $\alpha_2=1/2$. The total degree cut retains three dimensions for two slots. The mixed term is $4h_1^2=1/1024$, exceeding the two pure terms together. Ignoring it would triple the recovered $h_2$.

| Slots | $k_2$ | $k_3$ | Recovered result |
| --- | --- | --- | --- |
| vector, vector | $3/2048$ | $9/2048$ | $\beta_2=1/64$, $\alpha_2=1/2$ |
| vector, dual | $3/2048$ | $0$ | $\beta_2=1/64$, $1/30<\alpha_2<29/30$ |
| vector, vector with terminating factor | $1/1024$ | $3/1024$ | no new one-slot layer |

**Reproduce from the repository root.** Slots are ordered. Use `v` for a vector, `d` for a dual. Supply the one-slot diagonal list, squared off-diagonal list, slot word, quadratic entry and cubic entry.

```sh
cd calculus/05-emk-vector-tensor
python3.12 -IB tensor_decoder.py 1/2,1/2 1/64 vv 3/2048 9/2048
python3.12 -IB tensor_decoder.py 1/2,1/2 1/64 vd 3/2048 0
python3.12 -IB verify_adaptive.py --check
```

All identities are pointwise on the declared operator family. Evaluation at the zero label commutes with finite compositions, duals, typed pairing and sums by substitution. Layer ranks are recomputed after evaluation. Restrict any inverse to surviving nonzero pivots. No continuity of a chosen basis at a rank drop is implied. No physical clock, universal coupling, unrestricted physical tensor theory or solution of a signed-source problem follows. The [certificate](ADAPTIVE_CERTIFICATE.json) checks exact finite examples. The all-depth statements rest on the proofs.
