# RSE v0.2 — Exact modular alias recognition and absolute-scale gates

Author: Monty · 31 December 2026 · additive finite engineering contract.

Motivated by the modular alias energy of the pinned [SHDO draft,
PR #462](https://github.com/Monty-Dabas/Publications/blob/cba04d895fff1a9899842be532e9bde4afa71901/papers/shunya-distinguished-observer/THEOREM.md)
and the relative/absolute scale obstruction of [SHCP draft,
PR #464](https://github.com/Monty-Dabas/Publications/blob/00d3be523681f29de93843e3e22a3523815c6ce5/papers/shunya-coherent-prime-phase/THEOREM.md).
The finite results below independently follow from Fourier orthogonality,
polynomial division, graph incidence algebra and rational arithmetic.
No prime asymptotic hypothesis, external zero-free theorem, foundational
change, or RH implication is required here.

## Contract

A known finite support I of distinct integer indices carries arbitrary
signed rational coefficients v_i. These may be weighted residuals from
RSE v0.1, but the new module receives the coefficients directly.
For integer m>=1 let A_r(m)=sum_{i in I: i=r mod m} v_i. Only occupied
residue keys need to be stored (including their zero values). The support
and moduli, not just the nonzero coefficients observed after cancellation,
must be declared. Source chronology remains separately retained.

### RSE-G1 — Exact alias energy without evaluating trigonometric samples

For S(z)=sum v_i z^i and the m-th roots of unity,

    E_m = (1/m) sum_{j=0}^{m-1} |S(exp(2 pi i j/m))|²
        = sum_r A_r(m)²
        = sum_i v_i² + 2 sum_{i<j, m | (i-j)} v_i v_j.

Proof: expand the squared absolute value and sum the finite geometric
progressions. All differences not divisible by m vanish. Thus sums in
rational bins give the exact mean squared Fourier energy; no approximation
of roots is used. Collisions are signed: folded energy can be larger or
smaller than the unfurled coefficient energy. If k_m occupied residues
exist, |S(1)|² <= k_m E_m by Cauchy–Schwarz; a more general unit-grid
sample has the same bound. A smaller grid is not necessarily more
accurate. The matched conventional residue histogram computes the same
energy and ties this exact method.

### RSE-G2 — Two-grid rank and the forest criterion

For moduli m,n, define a bipartite multigraph G. The left vertices are the
occupied residues modulo m, right modulo n. Index i is a distinct edge
from (0,i mod m) to (1,i mod n). Parallel edges are allowed. The stacked
residue-sum operator T has one +1 on both endpoints in each column.
Multiplying right rows by -1 gives the oriented incidence matrix B.

Let V be the number of occupied vertices, C the number of connected
components, I the edge set. The left nullspace of B consists exactly of
vectors constant on each component: on every edge the two coordinates
must be equal; along a path this extends to all vertices. Thus

    rank(T) = V-C,
    nullity(T) = |I|-V+C.

A component with v vertices has at least v-1 edges, with equality iff
it is a tree (a parallel pair is a cycle). Therefore T is injective iff
the multigraph is a forest (including the empty forest). In a cycle, put
alternating +1,-1 around its even edges and zero elsewhere: all observed
residue sums are zero but the source is nonzero. Parallel edges give
the two-edge instance. This proves that zero grid energy is a valid
pointwise-zero certificate only under an injective observation contract.
Nonzero grid energy always witnesses a nonzero nominal source.

### RSE-G3 — Exact minimum additive memory and linear inverse

Every component satisfies sum(left residues)=sum(right residues).
Omit one chosen vertex per component and reconstruct its value by
this identity. All the resulting V-C channels are sufficient for all
two-grid sums. Since the rank is V-C, fewer additive Q-linear channels
cannot recover the same observations for arbitrary rational source
vectors: rank-nullity forces a difference invisible to the encoding
but not to T. This asserts minimum channel count, not minimum bytes.
Support, moduli, omitted-root contract and serialization are metadata.

When G is a forest, a leaf contains precisely the remaining value of
its unique edge. Remove that edge, subtract the value from its other
endpoint, repeat. Induction gives exact recovery of all original
coefficients. All component balances are checked. No cycle inverse
is attempted. For a fixed support graph, folding, encoding/decoding and
leaf traversal take O(|I|+V) arithmetic/graph operations; deterministic
sorting during compilation costs O(V log V) comparisons. Rational bit
growth and actual input/metadata costs remain separate. A conventional
oriented-incidence spanning-forest solver ties the algorithm. The
independent dense elimination comparator costs more general matrix work
but is not an optimized graph solver.

### RSE-G4 — Exact inverse energy bound on a forest

Deleting edge e splits its tree into vertex sets U and W. Write signed
charges b_v=A_v for left vertices and b_v=-A_v on right vertices.
Summing the incidence equations over U cancels all internal edges,
leaving +v_e or -v_e. Also sum_U b_v=-sum_W b_v. Hence

    |v_e|² <= min(|U|,|W|) (E_m+E_n),
    sum_e v_e² <= K(G) (E_m+E_n),
    K(G)=sum_e min(|U_e|,|W_e|).

The implementation accumulates subtree sizes during leaf elimination,
which yields K(G) without constructing every cut. This is a sufficient
absolute squared-energy bound, not an optimal condition number.
No finite inverse bound holds on cyclic support for arbitrary
coefficients: scale a nonzero null vector by an arbitrarily large integer.

### RSE-G5 — Consecutive interval exact rank and adaptive grid menu

For N consecutive indices (shift to 0,...,N-1 without changing rank),
T(v)=0 iff polynomial f(x)=sum v_i x^i is divisible by x^m-1 and x^n-1:
the residue sums are the remainder coefficients on division.
The gcd is x^gcd(m,n)-1 by Euclidean exponent subtraction; their monic
LCM has degree D=m+n-gcd(m,n). The common kernel polynomials of degree
< N are multiples of that LCM and have dimension max(0,N-D). Thus

    rank(T)=min(N,m+n-gcd(m,n)).

Grids 2 and 3 have rank 4 on five indices. The exact blind sequence
(-1,-1,0,1,1) has polynomial (x+1)(x³-1). Grids 3 and 4 have rank 6
on six indices, and the forest inverse recovers every coefficient.
For nonconsecutive support, use the actual graph, not the interval formula.
The adaptive planner exhaustively considers a caller-declared finite menu
of distinct moduli, maximizes rank, then minimizes occupied vertices
and the stated deterministic tie breakers. No global minimum over all
possible moduli or hardware/runtime optimality is claimed.

### RSE-G6 — Absolute-scale admission is independent of relative suppression

For A=sum_i v_i and M=sum_i |v_i|, report |A|/M when M>0, and zero if M=0.
The absolute DC tolerance tau is passed only if |A|<=tau; the relative
ratio is diagnostic. Two sequences can have identical normalized
cancellation with radically different absolute residuals. The exact
control uses |A|/M=10^-6 in both cases, yet |A|=10^-6 versus 1000, against
tau=10^-3. This is a finite analogue of the scale gap, not an RH model.
A passed DC tolerance says nothing about pointwise zero (use G2) or
frequencies outside a declared query. Measurement uncertainty and
discard error from v0.1 must be propagated before applying any physical
acceptance threshold; this module's current admission is nominal exact data only.

## Execution

From the repository root:

    python -m applications.recognition_spectral.grid_replay --verify
    python -O -m applications.recognition_spectral.grid_replay --verify
    python -m applications.recognition_spectral.grid_cli applications/recognition_spectral/grid_example.json

The [certificate](GRID_CERTIFICATE.json) contains 23,517 explicit checks,
640 graph configurations against independent dense rational elimination,
1,911 interval-rank comparisons and all 729 ternary six-index vectors.
It checks rank, exact observation reconstruction, signed energy and the
inverse bound. Negative controls include an actual cycle/blind polynomial,
parallel edges, inconsistent totals, non-exact input, positive/negative
collision energy, relative-versus-absolute threshold failure, and dense
full-rank data. Sparse trillion-scale indices are handled without allocating
a lattice of that width. A seven-bin six-index forest needs six additive
channels after omitting one component total, with metadata excluded.
Direct pointwise storage also needs six; no compression below the source.

## Applications

AI law candidates: complete declared residual support can use an injective
grid pair as an exact zero gate, without confusing a blind Fourier query or
small relative score with proof. Pointwise independent held-out validation
remains necessary for generalization. Energy: stage-index or calibrated
sensor residuals, independent reference and uncertainty, absolute-scale
admission rather than normalized harmonic alone. Ledger/Relational
Internet: optional signed numeric telemetry aggregation/recovery only;
not a substitute for ordered authenticated event history, cryptographic
verification, permissions or consensus. No hardware joules, field
superiority or production savings asserted.
