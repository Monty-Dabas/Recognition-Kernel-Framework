# Autonomous recognition geometry

**ARG-1–8 · 30 December 2026**

[Exact calculator](autonomous_geometry.py) · [Replay](verify_arg.py) · [Finite record](ARG_CERTIFICATE.json) · [Adaptive geometry](ADAPTIVE_EMK_GEOMETRY.md) · [Tensor calculus](../05-emk-vector-tensor/RECOGNITION_DEPENDENT_TENSORS.md)

**Can the present cut determine how it will change?** For the EMK generators, the old actions and one cross block determine every reachable word. For a positive response with only its first residue recorded, there can be both a terminating and an indefinitely growing continuation. We give an exact test, count the missing readings and solve a separate optimization problem. A single continuation can retain half of the sharp possible leading squared residue at **every** future depth. No continuation can guarantee a larger fraction on a nonzero active part.

## What is given and what is being predicted?

Start on the full declared λ operator family. At each label retain the source, its allowed operations, the finite marked cut $P$ with range $V$, the complementary channel $Q=1-P$, the positive pairing of the admitted linear sector, tensor types and ordered history. The output is indexed by the same labels. We use orthogonal cuts and bounded letters, as in [AEG-1–5](ADAPTIVE_EMK_GEOMETRY.md). We work over the reals for dimension counts. Depth counts ordered operations. No independent clock, spatial metric, force or source selection rule enters.

The reference data are the compressed letters $Y_i=PT_i|_V$ and the **joint** residue

$$
E_i=QT_i|_V,\qquad \Gamma_{ij}=E_i^*E_j .
$$

The question is inverse. Compare all sources obeying the specified relations and giving those data. A next action is **forced** if all these sources agree on the enlarged bank up to an isometry fixing $V$. Full autonomy here means such agreement on the closed span of all reachable words. It ignores a reducing summand never reached by any word. It does not predict which letter an external protocol will request. Unlike [MR-04](../../theorum/morphic_recognition/04_future_complete_linear_recognition.md), the action on the discarded space is not supplied.

The two sectors below keep their different original hypotheses. The first uses the [T48](../../theorum/48_emk_algebra_cut_graded_curvature_theorem.md) real EMK table and its adjoints. The second uses the positive contraction condition of [DEG-2](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/04-emk-connection/DYNAMIC_RECOGNITION_GEOMETRY.md) in the [URC-4](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/00-recognition-residue/UNIVERSAL_RECOGNITION_CALCULUS.md) positive sector. We give the entire completion class for that inequality, including its boundary. Any further source restrictions remain in force when applying the result. In particular finite extremizers are comparison sources, outside the infinite-support IRH protocol. Gram realization, Schur complements and the contraction bounds are ordinary linear algebra. No literature priority is claimed.

## ARG-1. How the EMK multiplication table closes the evolution

Suppose the listed letters together with $I$ span a unital algebra with known products $T_iT_j=c_{ij}^0 I+\sum_k c_{ij}^kT_k$, and their adjoints are known in that span. On genuine data the single AEG update $V\oplus W$, $W=\sum_i E_iV$, is already reducing. Every next block is forced. With $Z_i$ the compression of $T_i$ to $W$,

$$
\boxed{Z_i E_j=\sum_k c_{ij}^k E_k-E_iY_j .}
$$

**Proof.** Every word reduces to a linear combination of the listed operators and the identity. Their images of $V$ span $V\oplus W$, which is therefore invariant for the letters and their adjoints. The joint Gram realizes all $E_i$ together up to a single isometry by quotienting their direct-sum domain by its null space. Subtract $QT_iY_j$ from $QT_iT_j|_V$ to get the displayed prescription. Its arguments span $W$, and genuine data respect every dependence. The upper right blocks come from the adjoints. This proves uniqueness and gives the action on each newly recognized direction. Conversely the retained actions and joint residue at the next step follow by compression and subtraction. The same argument works when the lawfully derived table is redundant.

For T48 use $R^2=-I$, $K^2=I$, $RK=-KR$, $R^*=-R$, $K^*=K$. Every word reduces to $\pm I,\pm R,\pm K,\pm RK$. Write $r=Y_R$, $k=Y_K$. Even if only $R,K$ were named, the missing compression is

$$
\boxed{c=Y_{RK}=rk-\Gamma_{RK}},\qquad \Gamma_{RK}=E_R^*E_K .
$$

Insert $P+Q$ and use the skew adjoint. From these three compressions one gets all joint entries of the full table by $\Gamma_{ij}=Y_{T_i^*T_j}-Y_i^*Y_j$, with $Y_I=I$. Thus the $R,K$ list stops growing after at most **two** updates. The $R,K,RK$ list needs at most **one**. The old correction for the bracket $[R,K]$ is $2c-[r,k]$, in agreement with AEG-3. A frame term common to both brackets cancels. The cut-loop coefficient $[K,R]$ in T48 has the opposite order.

## ARG-2. Exact EMK admission and the cost of a discarded cross term

Test a finite marked record against all positive real representations of that same table, allowing multiplicity. Require $r^*=-r$, $k^*=k$, $c^*=c$. The separate residue squares must be $I-r^*r,I-k^*k$ if supplied. The remaining necessary and sufficient condition and the reachable dimension are

$$
\mathcal H=\tfrac12
\begin{pmatrix}I-c&k-r\\k+r&I+c\end{pmatrix}\succeq0,
\qquad
\dim V_\infty=2\operatorname{rank}\mathcal H .
$$

**Proof.** The involution $RK$ is self-adjoint. The isometry $K$ exchanges its minus and plus eigenspaces, so identify both with one space $D$ via $K$. In this order $K(u,v)=(v,u)$ and $R(u,v)=(-v,u)$. Write the old inclusion as $x\mapsto(Ux,V'x)$. Then $\mathcal H=[U\ V']^*[U\ V']$. Conversely factor the positive matrix by its Gram quotient to obtain $U,V'$ with joint range spanning $D$. The two diagonal blocks sum to $I$, so the stacked inclusion is an isometry. Compressing the two displayed actions and their product gives $r,k,c$, hence the specified cross term. The projections $(I\pm RK)/2$ separate the components, and $K$ swaps them. Thus both copies of the joint span are reached. Gram uniqueness applied to the two maps gives one common isometry intertwining the actions. If the carrier is preassigned, its multiplicity must accommodate this dimension.

At $r=k=0$ and $\dim V=1$, both individual residue squares are one. Each $-1\le c\le1$ is possible. The first coordinate axis and second coordinate axis of the T48 block give $c=-1,+1$, respectively. They give opposite ordered returns with identical individual losses. At $c=0$ the dimension is four and the two increments are $2,1$, so the two-step bound is sharp. For $n=\dim V$, the same $r=k=0$ admits every symmetric $-I\prec c\prec I$. Exactly $n(n+1)/2$ independent scalar **linear** readings suffice in the worst case to replace the missing cross block, since its skew part is known from $rk$. Fewer leave a nonzero symmetric kernel direction and hence two nearby admissible records around zero. On a prescribed single T48 copy the multiplicity restriction can lower this cost.

## ARG-3. The precise ambiguity of a positive response

Take just $0\preceq X=X^*\preceq I$. Put $Y=PX|_V$, $E=QX|_V$, $\Gamma=E^*E$, $W=\operatorname{ran}E$, and $D=Y(I-Y)$. All inverses marked $\dagger$ act on the support and vanish on the kernel. Use the order of self-adjoint forms. There is a completion exactly when

$$
0\preceq Y\preceq I,\qquad 0\preceq\Gamma\preceq D .
$$

Given these data, $E:V\to W$ is onto in its minimal Gram realization. All possible next diagonals $Z$ on $W$ form the closed operator interval

$$
L=EY^\dagger E^*,\quad U=I_W-E(I-Y)^\dagger E^*,\quad
L\preceq Z\preceq U,\qquad B=U-L=I_W-ED^\dagger E^* .
$$

**Proof.** The old block of $X-X^2$ gives $D-\Gamma\succeq0$. Consequently $E$ kills both endpoint eigenspaces of $Y$. On the remaining space complete squares in the two forms of the enlarged bank $\left(\begin{smallmatrix}Y&E^*\\E&Z\end{smallmatrix}\right)$ and its complement. These yield exactly $Z-L\succeq0$ and $U-Z\succeq0$. There $Y^{-1}+(I-Y)^{-1}=D^{-1}$. The inequality $\Gamma\preceq D$ makes $ED^{\dagger/2}$ contractive, so $B\succeq0$. Every point of the interval is realized by the indicated finite bank. A zero $W$ gives a closed old bank.

Work entirely in old coordinates by putting

$$
\ell=\Gamma Y^\dagger\Gamma,\quad b=E^*BE=\Gamma-\Gamma D^\dagger\Gamma,
\quad M=E^*ZE,\quad C_0=Y^3+Y\Gamma+\Gamma Y .
$$

Then $PX^3|_V=C_0+M$ and $\ell\preceq M\preceq\ell+b$. Indeed block multiplication gives the cube. Conversely any such $M$ kills $\ker E$ and therefore descends uniquely to $Z$ by surjectivity. All cubic uncertainty lies in $\operatorname{ran} b$. In particular $b=0$ forces the next action, even if the new space itself is nonzero. A strict positive bank and strict complement on the enlarged space give $B\succ0$ whenever $W\ne0$.

## ARG-4. Exact transfer of the next residue

On $V\oplus W\oplus T$ the full operator has the form

$$
X=\begin{pmatrix}Y&E^*&0\\E&Z&F^*\\0&F&H\end{pmatrix},
\qquad A=Z-L,\quad a=M-\ell .
$$

Here $F$ is the next outgoing map. At fixed $Z$, the exact range of the twice outgoing Gram $N=(FE)^*(FE)$, allowing enough tail dimensions, is

$$
\boxed{0\preceq N\preceq C=a-a b^\dagger a
=\tfrac14 b-(a-b/2)b^\dagger(a-b/2)\preceq\tfrac14 b .}
$$

Every such $N$ can be realized with exactly $\operatorname{rank}N$ new tail dimensions. Thus $C$ gives the maximum possible next increment by rank. The unique diagonal attaining the largest *available* upper bound $b/4$ has $Z=(L+U)/2$. This is an optimization statement. The data alone do not select the midpoint when $b\ne0$.

**Proof.** Eliminate the old block as in ARG-3. The remaining two forms are

$$
\begin{pmatrix}A&F^*\\F&H\end{pmatrix}\succeq0,\qquad
\begin{pmatrix}B-A&-F^*\\-F&I-H\end{pmatrix}\succeq0 .
$$

Both leading blocks kill $\ker B$, hence so does $F$ by positivity. Restrict to $S=\operatorname{ran} B$ and conjugate both forms by $\operatorname{diag}(B^{-1/2},I_T)$ there. The conditions are precisely

$$
0\preceq X'=\begin{pmatrix}K&G^*\\G&H\end{pmatrix}\preceq I,\qquad
K=B^{-1/2}AB^{-1/2},\qquad G=F B^{-1/2}.
$$

This is a reversible reduction of **all** tails. By ARG-3 the exact condition is $0\preceq G^*G\preceq K(I-K)$. Hence $F^*F\preceq A-AB^\dagger A$. Set $J=B^{1/2}E:V\to S$. It is onto, $J^*J=b$, $J^*KJ=a$, $J b^\dagger J^*=I_S$. Pulling back by $J$ gives the first inequality, with equality of feasible sets since every dominated form descends through $J$. A Gram factor of that descended form realizes $G$ with minimal tail dimension, and ARG-3 supplies $H$. Completing the square on the support gives the second equality and its unique maximizer. The zero support has no tail coupling.

A directly measurable alternative once the cube is known is the **fourth** block. Put $Y_2=Y^2+\Gamma$. Then

$$
PX^4|_V=
Y_2^2+Y\Gamma Y+YM+MY+M\Gamma^\dagger M+N .
$$

Indeed the three rows of $X^2|_V$ are $Y_2,EY+ZE,FE$, and $E\Gamma^\dagger E^*=I_W$. Thus $N$ can be read by subtraction after the cubic. Feeding an uncorrected fourth moment into the test for $N$ would use a different observable.

## ARG-5. Minimum extra information and the stopping test

With only $Y,\Gamma$ given set $\Delta=b/4$. If a separate measurement supplies $N$ with $0\preceq N\preceq b/4$, put $\Delta=b/4-N$ instead. In both cases the exact minimum number of additional real linear scalar readings of $PX^3|_V$ needed in the worst case is

$$
\boxed{d(d+1)/2,\qquad d=\operatorname{rank}\Delta .}
$$

**Proof.** Write $S_0=M-\ell-b/2$. With $N$ given, ARG-4 is equivalent to $S_0 b^\dagger S_0\preceq\Delta$ on $\operatorname{ran}b$, with $S_0$ zero on $\ker b$. For the converse this inequality implies $-b/2\preceq S_0\preceq b/2$ by conjugating by $b^{-1/2}$ on its support and squaring the normalized symmetric operator. With $N$ unspecified take $N=0$, which can always be realized. In either case $S_0$ vanishes on $\ker\Delta$ and every sufficiently small symmetric perturbation on $\operatorname{ran}\Delta$ is feasible. Fewer linear readings leave a nonzero direction invisible at the center. This also holds for adaptive linear queries by following the center's sequence of answers and intersecting their kernels.

For sufficiency choose indices $I$ of independent columns of $\Delta$. Put $J_\Delta=\Delta_{II}^{-1}\Delta_{I,:}$. Read the upper triangle of the cubic on $I$ and subtract the known center $C_0+\ell+b/2$. Then $S_0=J_\Delta^*(S_0)_{II}J_\Delta$ since the two forms have the requisite kernel inclusion. This includes the empty case. The reading count concerns exact linear queries on the old space, without a claim about experimental cost.

**All future words.** With just $Y,\Gamma$, full autonomy holds exactly for $b=0$. Then $B=0$, the diagonal is forced and $F=0$. With the cubic also fixed, full autonomy holds exactly for $C=0$. In the latter case the diagonal is already known and ARG-4 forces $F=0$. In either failure case a finite continuation with $F=0$ exists, and ARG-7 below constructs one with new directions at every subsequent depth. Under a separately specified finite carrier the second witness requires sufficient room. On a strict infinite-support source, stopping is excluded by that extra source information. Uniqueness of one diagonal alone need not imply closure.

For example $Y=1/2$, $E=1/4$ give $L=1/8$, $U=7/8$. The strict diagonals $1/3,2/3$ have the same first Gram and give cubic readings $5/24,11/48$. The midpoint has $C=3/256$. The fourth moment there ranges from $41/256$ to $11/64$. At $E=1/2$ instead, the next layer is real but the only diagonal is $1/2$ and the next residue vanishes.

## ARG-6. A sharp law at any finite depth

For a single positive response set $V_j=\sum_{i=0}^j X^i V$, $P_j=\operatorname{proj}_{V_j}$ and

$$
H_n=\big((I-P_{n-1})X^n|_V\big)^*\big((I-P_{n-1})X^n|_V\big),\qquad n\ge1 .
$$

These measure exactly the first missing returns of AEG-4, with $H_1=\Gamma$ and $H_2=N$. Each row gives the **attainable largest matrix** in the order of positive forms for a separately chosen depth. The comparison class allows any tail dimension.

| Fixed data | Depth | Largest $H_n$ |
| --- | --- | --- |
| $Y$ | $n\ge1$ | $16^{1-n}D$ |
| $Y,\Gamma$ | $n\ge2$ | $16^{2-n}b/4$ |
| $Y,\Gamma,PX^3|_V$ | $n\ge2$ | $16^{2-n}C$ |

**Proof.** The reduction in ARG-4 has a useful exact transport law. For $n\ge2$,

$$
H_n=J^*H'_{n-1}J,\qquad J=B^{1/2}E ,
$$

where the primed leading Gram uses $X'$ and starting space $S$. Indeed $\operatorname{ran}F=\operatorname{ran}G$, and after the first addition the successive tail spans are generated by $F,HF,H^2F,\ldots$. This follows inductively by applying $X$ and subtracting the old rows. For $X'$ the same spans are generated starting with $G$. Modulo the earlier spans, the sole leading tail term is $H^{n-2}FE=H^{n-2}GJ$. Taking its orthogonal residual proves the identity, including a vanishing span.

Start the first row at $H_1\preceq D$, attainable by taking $\Gamma=D$. For the induction use the first row at depth $n-1$ on $X'$. Pull it back to get the last row since $J^*K(I-K)J=C$. Every realizing primed tail lifts by ARG-4. Maximizing over the diagonal gives the middle row by $K=I_S/2$. Finally

$$
b=D/4-(\Gamma-D/2)D^\dagger(\Gamma-D/2)\preceq D/4 ,
$$

with equality at $\Gamma=D/2$. This proves the first row at depth $n$, including attainability by finite recursion. Zero supports are simply omitted. All constants follow from the two completed squares.

**Incompatibility of consecutive optima.** At the last active step of any maximizing construction the outgoing Gram equals $D$ for that normalized step. In fact attainment of a nonzero full matrix maximum forces this saturation, by equality in the induction and surjectivity of every $J$. Then $b=0$ at that last step and ARG-5 stops the next increment. Thus a separate maximum at depth $n$ gives $H_{n+1}=0$. A strategy maximizing the next step cannot keep maximizing forever.

## ARG-7. One continuation for every depth

Fix any one row of ARG-6 with a nonzero numerator. Let $U_n$ denote its bound. Among all compatible continuations define the largest simultaneous fraction as the supremum of $t$ for which one continuation satisfies $H_n\succeq t U_n$ at **every** depth of that row. Then

$$
\boxed{t_{\rm best}=1/2 .}
$$

The optimum is attained. It specifies the reachable action uniquely up to an isometry fixing the marked bank. The criterion asks for uniform relative retention of the leading **squared** residue. Choosing that objective is a mathematical question, not a postulate about nature.

**Proof for a fixed compression.** Repeat the reversible reduction. Denote successive compressed data by $Y_j,\Gamma_j,D_j,b_j,J_j$ with $Y_0=Y$, $Y_{j+1}=K_j$ and $D_j=Y_j(I-Y_j)$. For an old vector $x$ with $\langle x,Dx\rangle>0$ set $x_0=x$, $x_{j+1}=J_j x_j$. Define

$$
p_j=16^j\langle x_j,D_jx_j\rangle,\qquad
q_j=\frac{\langle x_j,\Gamma_j x_j\rangle}{\langle x_j,D_jx_j\rangle}.
$$

A zero denominator makes every later leading reading zero in this direction. Otherwise $0\le q_j\le1$, and $16^j\langle x,H_{j+1}x\rangle=p_j q_j$ by transport. Since $D_{j+1}\preceq I/4$ and $J_j^*J_j=b_j$,

$$
p_{j+1}\le4\cdot16^j\langle x_j,b_jx_j\rangle
\le 4 q_j(1-q_j)p_j\le p_j .
$$

The middle inequality is Cauchy–Schwarz on $D_j^{1/2}x_j,D_j^{\dagger/2}\Gamma_j x_j$. If $p_jq_j\ge t p_0$ at every step with $t>1/2$, then $q_j\ge t$ and $p_j$ decreases at least geometrically with factor $4t(1-t)<1$. This contradicts the lower bound. Even at $t=1/2$, any drop $p_k<p_0$ would force every later $q_j\ge p_0/(2p_k)>1/2$, giving the same contradiction. Thus equality of all $p_j$ is necessary.

For every starting vector this forces $q_j=1/2$ and $D_{j+1}=I/4$ on each successive image. The $J_j$ are onto their new support, so polarization gives $\Gamma_j=D_j/2$ and $Y_{j+1}=I/2$ throughout. Vectors in the kernel of $D_j$ contribute nothing. Conversely those choices give equality $H_n=16^{1-n}D/2$ for every $n$. They leave no free finite block on the reachable part since Gram realizations agree by a marked isometry and each next diagonal is fixed. Equivalently extend the isometry on reachable word vectors by preserving all pairings and taking closure.

**Existence with infinitely many layers.** On the active part choose $E_0=(D/2)^{1/2}$ onto $\operatorname{ran}D$. Then $B_0=I/2$ there, $Z_0=(I-Y)/2+I/4$ restricted to that part, and the subsequent off-diagonals in the original matrix are $I/4$ with all later diagonals $I/2$. Indeed the normalized successor has compression $I/2$ and outgoing Gram $I/8$, and undoing one normalization multiplies the coupling by $1/\sqrt2$. These blocks define a bounded symmetric operator on the orthogonal sum. Every finite principal truncation is a positive contraction by finitely many inverse reductions ending at the compressed diagonal. The inequalities extend from finite-support vectors by density. All support copies are reached. This proves existence without an infinite-dimensional assumption on the given source.

**The other rows.** For a fixed cube apply the fixed-compression result to $K$ and pull back by the surjection $J$. This preserves both the factor and uniqueness. With only $Y,\Gamma$, the midpoint gives $C=b/4$. Any other $K$ has some vector with $\langle v,K(I-K)v\rangle<\|v\|^2/4$. Lift it through $J$. A half guarantee against the middle row would require strictly more than half against the fixed-compression bound in that vector, or positive growth on a zero direction. Both are impossible by the one-vector proof. Hence the midpoint is necessary and sufficient together with the optimal primed tail. If the numerator of a row vanishes, all its corresponding readings are zero and a fraction has no identifying meaning.

## ARG-8. A balanced pair, a choice of objective and a checkable prediction

Use the [RDT-4–6](../05-emk-vector-tensor/RECOGNITION_DEPENDENT_TENSORS.md) example. The balanced vector and dual pair gives $k_2=3/2048$, $k_3=0$. In the underlying **one-slot** bank $Y$ the diagonal entries are $1/2$, the off-diagonal is $1/8$, and $\Gamma=\beta_2 e_2e_2^*$ with $\beta_2=1/64$ and $e_2$ the second old basis vector. Apply the contraction bounds to that factor. The signed sum of slots need not itself be positive.

The last diagonal entries of $Y^{-1}$ and $(I-Y)^{-1}$ are both $32/15$. Therefore $L=1/30$, $U=29/30$, $B=14/15$ and the sole nonzero entry of $b$ is $7/480$. RDT permits every strict $\alpha_2$ between these endpoints. By ARG-4 the next squared coupling satisfies

$$
\beta_3 \le \frac{(\alpha_2-1/30)(29/30-\alpha_2)}{14/15} .
$$

Indeed $N=\beta_2\beta_3 e_2 e_2^*$, so divide the scalar bound by $\beta_2$. Three questions about the **same** record have different answers.

| Question | Answer |
| --- | --- |
| Which diagonal generated the two balanced readings? | Undetermined. One additional independent cubic entry suffices. |
| What is the largest possible $\beta_3$ in the closed comparison class? | $7/30$ at $\alpha_2=1/2$. Attainment forces $\beta_4=0$. |
| Which continuation maximizes the uniform fraction in ARG-7? | $\alpha_2=1/2$, $\beta_3=7/60$, then all further diagonals $1/2$ and squared couplings $1/16$. |

This separates identification of an actual source from design of an optimal continuation. The value $1/2$ here follows from two complementary positivity constraints and the stated optimization. It does not identify a physical constant or create a law selecting this objective. Neither this choice nor the EMK table singles out one common physical trajectory for arbitrary sources.

## Specialization, checks and falsifiers

At the distinguished zero label evaluate all admitted maps, cuts, marked histories and pairings together. Products, adjoints in the supplied pairing, compressions and finite word forms commute with this evaluation by substitution. Take quotients, support inverses, ranks and optimal completions on the evaluated fibre. Equivalently on each fixed-rank chart evaluate the surviving Gram factors and inverse formulas there. For $\Gamma_s=s^2\Gamma$ a pivot can disappear at zero. Continuing its generic inverse is invalid. Each finite optimal word calculation commutes with fibrewise evaluation by the recursion. No continuity of a basis across a rank drop, interchange with an infinite limit or compatibility with extra inter-label equations is asserted.

The [calculator](autonomous_geometry.py) accepts JSON on standard input in an orthonormal old frame. Use integers or quoted fractions. The hidden operator uses the unnormalized AEG Gram quotient. Matrix bounds use old coordinates. The probe indices are zero-based and specify the readings required before supplying the cubic. With a separate `next_gram`, `cubic_min` and `cubic_max` still describe the original interval before that observation. The joint test uses the tighter quadratic inequality of ARG-5.

```sh
cd calculus/04-emk-connection
echo '{"mode":"emk","r":[[0]],"k":[[0]],"cross":[[0]]}' | python3.12 -IB autonomous_geometry.py
echo '{"mode":"contraction","y":[["1/2"]],"gram":[["1/16"]],"cubic":[["7/32"]]}' | python3.12 -IB autonomous_geometry.py
echo '{"mode":"horizon","y":[["1/2"]],"gram":[["1/16"]],"depth":3}' | python3.12 -IB autonomous_geometry.py
python3.12 -IB verify_arg.py --check
python3.12 -IB -O verify_arg.py --check
```

A compatible record with two distinct marked EMK word returns, a positive contraction exceeding the stated fourth-moment interval, or an all-depth guarantee strictly above half on a nonzero active direction would contradict the corresponding result. The [certificate](ARG_CERTIFICATE.json) checks finite rational examples, including invalid inputs and direct word returns. The proofs carry the general and infinite statements. The checks supply no experimental validation or formal proof-assistant verification.
