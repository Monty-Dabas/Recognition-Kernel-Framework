# Adaptive Nonlinear Recognition Engine v0.3
**Author: Monty — Demand-Driven Nonlinear Recognition Closure (DNRC-1)**

## Scope and source lineage

This is an additive, exact rational data plane and finite-demand compiler for
declared polynomial models, not an action-admission gate or a physical
stability theorem. v0.1/v0.2 source and frozen certificates are unchanged.
The source base is [PR #40 main](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/b89ca0c46717116a8d4e63d2a9ca1e1a0103b8c9):
[NSB nonlinear](NONLINEAR.md), [AEG/CRF/IMC](ADAPTIVE_NONLINEAR.md),
[MR-05 typed backward bank](TYPED.md), and [URE sparse integer execution](FAST.md).
DNRC-1 is a consequence of the existing exact pullback/linear-span contract
and typed finite seam-memory gluing; neither a new physical axiom nor a
presumption of global polynomial closure is introduced. The task supplies
a finite horizon, complete rational polynomial models, a finite graph of
externally selected legal actions, and outputs. The theorem is conditional
on this same model/linear feature contract. It does not infer a model from
black-box observations or learn state-dependent guards.

## DNRC-1: exact demand closure, minimum rank, and finite renewal boundary

Let node i have state x in K^{n_i}, K=Q or R, a finite list E_i of polynomial
outputs, and each directed edge e:i→j a total polynomial map F_e from
K^{n_i} to K^{n_j}. Define P_e p = p∘F_e. Pullback is linear in p, even
when F_e is nonlinear or rectangular. A legal word w=e_1…e_k gives
F_w=F_{e_k}∘…∘F_{e_1}; its empty word is the identity. Define

    W(i,0) = span(E_i)
    W(i,h) = W(i,h-1) + sum_{e:i→j} P_e W(j,h-1).

**Theorem.** W(i,h) is precisely the span of all demanded output pullbacks
along legal words of length at most h starting at i. It is finite; no
all-word invariant carrier is required. Among encodings of the state into
scalar features admitting a linear read and linear edge updates at the
remaining-horizon layers, dim W(i,h) is a sharp lower bound, achieved by
a basis of W(i,h). For any word of length at most h the decoded outputs
are exactly the direct polynomial outputs, with no Taylor truncation.

**Proof.** At h=0 the only word is empty. Suppose the word-span identity
holds at h-1 at every node. Each word of positive length ≤ h has a unique
first edge e followed by a legal suffix of length ≤ h-1. Conversely every
such concatenation is a legal word. Linearity of P_e makes the sum of
pulled-back suffix spans exactly the span of their concatenated-word
outputs. The empty word is already in W(i,h-1); its inclusion and any
duplicate shorter words do not change the span. Induction proves equality.
Finiteness follows from finitely many finite-length words with finitely
many output polynomials, not a degree or asymptotic closure assumption.

Choose a row basis B(i,h) of W(i,h). Every output in E_i has exact linear
coordinates R(i,h) in B(i,h). For each edge e:i→j with h>0, every row in
P_e B(j,h-1) lies in W(i,h), so has a unique coordinate row in M(e,h).
For z=B(i,h)(x),

    R(i,h) z = E_i(x),
    M(e,h) z = B(j,h-1)(F_e(x)).

Induction on the actual word proves exactness at every prefix, including
the zero-step output. The horizon decreases by one at each advance.
At zero, no further prediction is promised. A new horizon requires
a newly verified/acquired feature bank, not silently reusing expired state.

For minimality, take any encoding C(i,h)(x) of r scalar features,
not necessarily polynomial, which satisfies the stated linear read and
linear edge-update contract for all x and legal words up to h.
Composing its edge matrices and final read yields each demanded pullback
as a linear combination of the original r feature functions. Therefore
W(i,h) is contained in their span as functions on K^{n_i}. Distinct
polynomials over this infinite field are distinct functions, so its
dimension there is the same as its polynomial row rank. Thus r ≥ dim
W(i,h), with equality attained by B. This does not lower-bound arbitrary
nonlinear encodings, physical-state integration, affine readouts with
unaccounted free constants, restricted state subsets, or a different
output/horizon contract. No claim of globally optimal runtime follows.
QED.

### Frontier lemma: demand-driven rather than all-word enumeration

Choose nested bases by inserting only independent rows into the previous
basis. At h≥2, for every e:i→j, the pullbacks of B(j,h-2) already lie
in W(i,h-1), by DNRC-1. Thus only pullbacks of the appended rows
B(j,h-1) \ B(j,h-2) can increase the rank. At h=1 use the entire
B(j,0). The linear sum with W(i,h-1) is unchanged, hence each resulting
basis is exact and minimum. Each decoder still checks every successor
basis row. Memoized pullbacks use the edge label and exact frozen
polynomial, and every layer recurses to strictly smaller h. From requested
starts at H, only their dependency cone (including prefix layers
needed for nested refinement) is compiled. Unrequested branches never
undergo pullback expansion. Input model syntax is still validated.
The bound on number of distinct (node,h) layers is N(H+1); pullback
operations are at most sum over edges of the number of distinct
successor basis rows used in the compiled cone. Polynomial expansion,
elimination and decoder density may still be expensive; there is no
general polynomial-time bound in H or input size.

### Capacity witness: expanding square

For F(x)=x² and E=x, the length-k pullback is x^{2^k}. These monomials
are independent, so infinite all-word closure is impossible, but
rank W(h)=h+1 and max degree=2^h. At H=20 the compiler builds 21 features
with maximal degree 1,048,576, not a dense million-dimensional
monomial table. This is symbolic sparse capacity, not a claim of cheap
evaluation at arbitrary x: bit length can itself grow exponentially.
At H=20, x=-1 is evaluated exactly, and x=2 is refused by the declared
conservative explicit value-power budget. No terms are discarded.
The previous v0.2 refuses this global-closure example.

## SINE-1: sparse integer nonlinear execution (exact conjugacy)

For a rational decoder or transition matrix M, let L be the positive
least common multiple of the denominators of its nonzero rational
entries (L=1 for all-zero/empty), C=LM integral. Represent the rational
vector z uniquely as p/d with d>0 and gcd(d,p_1,…,p_r)=1.
For an empty vector choose d=1. Then

    Mz = Cp/(Ld).

Dividing numerator coordinates and denominator by their common positive
gcd leaves every component unchanged and yields the unique canonical
representation. Existence follows by clearing denominators; uniqueness
follows because the reduced common denominator is the least positive
integer clearing all component denominators. The integer dot products
are added over nonzero entries only. For signed gather rows with L=1,
each result is one selected signed numerator or zero. This proves exact
conjugacy of each compiled kernel. Induction proves composition for any
legal sequence, including switched noncommuting matrices.
Arithmetic operation count is O(nnz(M)+output width) plus gcd reduction
and denominator multiplication; integer bit complexity, acquisition,
Python overhead, and compile cost are separate. LCM/bit growth may
make the integer plane worse for other models.

Consequences for the unchanged v0.2:
* FastAdaptive compiles the existing AEG successor/read rows and uses the
  same missing-layer HOLD, explicit drop, and epoch contract.
* The original minimum catalogue optimizer creates the same repair
  recipe; the integer plane selects the same independent readings and
  executes **all** original consistency rows before decoder rows.
  An integer repair ticket binds the exact bank object, not merely a
  matching value. By conjugacy the accepted rational result equals the
  original; this does not authenticate sensors or timestamps.
* FastMemory compiles the existing IMC arbitrary-hidden and coherent-only
  quotient matrices. It leaves reachable/observable rank, source
  preparation, legal labels, and CRF complementary return identities
  unchanged: every visible sequence of the original quotient is identical.
  v0.2's separate isometry/energy checks remain conditional; DNRC's
  echelon basis is not automatically its orthogonal EMK carrier.
* DNRC uses the same integer kernel on its finite-horizon read/update
  rows. A rank-zero layer has a valid empty bank and zero reads.
  No v0.2 all-future certificate is manufactured from finite DNRC.

The data plane is a trusted in-process prediction API; construct
IntVector via make/from_exact and plans/banks via the compiler/encode
methods. It is not a serialization, authorization or adversarial
object-forgery boundary. Exact rationals (int, Fraction, rational string)
only: no float coercion.

## Reproduction and resource gates

Python 3.12, standard library; exact normal and optimized replay:
```sh
python -Bm applications.recognition_unified.demand_nonlinear_replay --verify
python -OBm applications.recognition_unified.demand_nonlinear_replay --verify
python -Bm applications.recognition_unified.demand_nonlinear_replay --benchmark --steps 64 --repeats 7
```
The frozen JSON records source SHA-256, counts and total (7,656).
It is not a formal proof assistant or universal exhaustive verification:
the written proofs above establish the mathematical claims, and replay
independently checks actual word enumeration/rank, nonlinear direct
physical trajectories, exact rational row equality, integer adaptive
repair/memory, high degrees and negative controls. Both modes use
explicit error checks, not disabled Python assert statements.
The replay's typed example includes rectangular and noncommuting
nonlinear edges. The original v0.1/v0.2 certificates remain frozen.

Implementation gates: H≤32, 64 nodes, 128 edges, 64 variables per node,
512 outputs, layer rank≤512, ≤512 built layers, ≤50,000 cached distinct
pullbacks, degree cap≤2^40, existing sparse term/product budgets
(4096/200000) and conservative explicit polynomial coefficient/value
power bit gate (200000 bits). These are implementation budgets, not
assumptions in the theorem. Span elimination and runtime integer LCM
and coefficients are not globally bounded by the explicit power gate.
Conservative early HOLD can occur even if later cancellation would fit.
No sparse term omission, numerical tolerance or forecast after expiry.
Dense expression growth, general analytic/rational maps, guarded paths,
sensor uncertainty, unknown dynamics and real-world speed/energy remain
outside these certificates.

## Matched benchmarks

One local Python 3.12 run, median of seven repeats, same exact outputs,
initial state, sequence, and acquisition contract within each comparison.
The 64-variable example uses a nonlinear conjugation of a coordinate cycle,
32 lifted features, 64 actions. Matched direct evaluator executes all
physical coordinates; hand-specialized conventional formula exploits
the known cycle directly. End-to-end includes acquisition but excludes
compilation; warm starts with identical acquired bank. Repair times
include binding, consistency and decoding, not catalogue search or
sensor I/O. Timings fluctuate with hardware and system load; no CI timing
pass/fail threshold or commercial speed guarantee. Full machine-readable
snapshot: [demand_nonlinear_benchmark.json](demand_nonlinear_benchmark.json).

| 64-step case | Fraction v0.2 (ms) | Integer v0.3 (ms) | Ratio |
|---|---:|---:|---:|
| End-to-end memory | 6.231 | 1.490 | 4.18× |
| Warm data plane | 5.382 | 0.314 | 17.13× |
| Cached adaptive repair | 0.986 | 0.605 | 1.63× |

Full direct physical update: 40.605 ms; specialized cycle: 0.033 ms.
Integer compile overhead: 0.124 ms (in addition to old adaptive/memory
compile). 1024-coordinate **already compiled** signed sparse rows, 16
steps, equal every read and final full vector: generic Fraction rows
33.743 ms, integer rows 1.586 ms, specialized Fraction tuple 4.513 ms.
This is not a 1024-variable polynomial compiler test. For H=8 expanding
square: same-row generic Fraction 0.142 ms, integer 0.159 ms, direct exact
square 0.008 ms. The latter is substantially faster; DNRC adds capacity,
not universal speed. No empirical real-world or energy claim is made.
