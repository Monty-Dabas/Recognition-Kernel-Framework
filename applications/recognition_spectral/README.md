# Recognition Spectral Engine (RSE v0.1)

**31 December — [Recognition Spectral Engine v0.4: MP Gold spectral edge](EDGE.md).** Same-projection exact rational threshold bound with retained/complement coupling, explicit HOLD and externally validated tail boundary. 4,374 matched full-matrix PSD verdict comparisons; no matrix-free, speed, physical energy or RH claim.


**Additional module:** [RSE v0.3 — collision-rescaled information guard](INFORMATION_GUARD.md).

**Latest modular-grid upgrade:** [RSE v0.2 — modular alias recognition, exact forest inverse and absolute-scale gates](MODULAR_GRIDS.md). The v0.1 implementation and certificate below are retained unchanged.

Author: Monty · 31 December 2026 · executable finite contract (Python 3.12; standard library).

Recognize a change against a declared background, inspect its circular-frequency
components, and carry an exact error bound with every answer. The input may be
a sensor sequence, a proposed AI law's residuals, or an ordered numerical event
series. Not a detector of arbitrary unknown anomalies, and not a replacement for
an FFT library (or a proof of any infinite spectral conjecture).

## Quick start

From the repository root:

    python -m applications.recognition_spectral.cli applications/recognition_spectral/example.json
    python -m applications.recognition_spectral.replay --verify
    python -O -m applications.recognition_spectral.replay --verify

Input integers or exact decimal/rational strings, not JSON floats; indices and
center are integers. Each radius bounds the difference of recorded measurement
and declared background from its true value. Repeated indices are additive
records, not repeated measurements to average. Source records must be retained
by the caller. The discard budget is nominal, not a budget for unknown input
error. Phases must have rational Cartesian coordinates on the unit circle.
The four quarter-turn DFT phases are exact. Other rational phases need not be
ordinary DFT bins. The CLI returns evaluated values plus the bank's exact
channel count; it does not store a portable decode matrix on disk.

## Exact results

The finite engineering construction uses the cancellation pattern in
[SHPC](https://github.com/Monty-Dabas/Publications/pull/459),
prime-power separation in [SHOC](https://github.com/Monty-Dabas/Publications/pull/460)
and angular transport in [SHAR](https://github.com/Monty-Dabas/Publications/pull/461)
as research motivation only (these stacked drafts do not settle RH).
The merged [CRD minimum ledger result](https://github.com/Monty-Dabas/Publications/pull/444)
motivates the fixed-observation channel contract. The proofs below use ordinary
finite rational linear algebra and triangle inequalities. They do not assert
that general EMK geometry is Euclidean or consume any new foundation.

**RSE-1. Exact residual grouping.** For integer index i, rational 0 < q <= 1,
integer center c, unit complex phase u with rational components, define
w_i = q^((i-c)^2). This is an exact discrete Gaussian for q < 1 with width
parameter -log(q), and a constant window for q = 1. For recorded triples
(s_j,b_j,r_j), let a_i = sum_{j:i_j=i}(s_j-b_j) and
e_i = sum_{j:i_j=i}r_j. The full nominal transform is

    S(u) = sum_i w_i a_i u^i.

Grouping and subtraction commute with this linear transform, since all records
at i have the same w_i and u^i. The result is exact before pruning. No
signal is cancelled just because its absolute magnitude is small.

**RSE-2. Certified discard.** For omitted set D, the retained transform R
has |S-R| <= sum_{i in D} w_i |a_i|. For any allowed actual errors,
|S_actual-R| <= sum_{i in D} w_i |a_i| + sum_i w_i e_i.
Proof: expand the difference, use |u^i|=1 (including negative i), nonnegative
weights, and triangle inequality. It is a complex disk valid simultaneously
for every unit phase; each Cartesian component is also bounded by its radius.
The input uncertainty cannot be discarded on cancellation. Sort nonnegative
costs w_i |a_i| increasingly; the first m have minimum total cost among all
m-element subsets by exchange. Greedily omit the longest affordable prefix,
maximizing omitted term count for this equal-cost processing model. This
does not optimize bytes or runtime when costs differ.

**RSE-3. Minimum additive spectral memory.** On declared fixed support I,
collect the real and imaginary components of the chosen powers u^i into
a rational matrix A of size 2Q by |I|. The weighted residual vector v is
arbitrary in Q^|I|. Set r = rank_Q A. Row elimination selects r independent
original rows B and exact C with A = CB; thus Bv is sufficient and decodes
every query via C. Conversely if an additive Q-linear encoding M into k
scalar channels permits exact recovery of Av for every v (even by a nonlinear
decoder), ker M is contained in ker A: otherwise equal encoded inputs have
different outputs. Rank-nullity implies k >= rank A. This is a sharp minimum
within the stated additive rational-channel model, excluding pre-shared
support, query and decoder metadata. It is not Shannon entropy, bit length,
minimum storage of the original history, or zero-cost encoding.

The code compiles the bank once and can apply it to many weighted vectors.
The sparse preparation counts O(m + n log n) grouping/sorting operations
for m records and n unique indices (apart from rational weight evaluation);
direct evaluation costs K powers and K coefficient accumulations per
query for K retained indices, with exponentiation by squaring. Compilation
uses O(Q n r) rational arithmetic plus phase evaluations; projection uses
O(r n) and decoding O(Q r). Integer bit growth, weight exponent size,
decoder overhead and the workload determine actual runtime and memory.
For fixed quarter-turn queries, phase-class sums give a conventional matched
rank-four construction; the general elimination engine ties that result.
Full-rank banks may provide no savings.

## Evidence and matched baselines

[Certificate](CERTIFICATE.json): 10,963 exact/diagnostic checks (normal and
optimized Python), including exhaustive finite residual combinations, exact
noise bounds, greedy count optimality, direct row-bank reconstruction, and
malformed-input refusal. Synthetic 64-index series with 3 nonzero changes:
256 direct index-query terms vs 12 retained terms for four quarter-turn
queries, zero discarded error. A conventional sparse residual baseline ties
at 12 terms. A radix-2 FFT on the same dense adjusted series agrees at the
four matched bins to diagnostic floating tolerance; it is not compared via
unmatched operation counts. Twelve repeated complex queries (24 scalar
outputs) need four rational channels on eight sample indices, given the fixed
bank and decoding metadata.

Negative controls: an off-grid component invisible to every selected quarter
turn; all nominal readings cancelled but nonzero uncertainty remains; dense
signal gives no exact sparse advantage; a positive pruning budget can lose a
real component; nonunit phases and floats refused. The engine is not a
certificate of an absent frequency outside the queried set.

## Application and benchmark gates

- AI: evaluate ordered candidate-law residuals and compare with full pointwise
  verification; a zero finite spectrum does not prove a law.
- Energy: inspect recorded stage or timestamp residuals, with a declared
  reference and measurement uncertainty; distinguish a stage-index spectrum
  from a physical Hz spectrum or a claimed fault diagnosis.
- Recognition/Relational Internet: fixed-query spectral summaries are optional
  analytics, not replacements for authenticated ordered receipts or ledger
  consensus. No transaction, signature or release action in this engine.
- Matched physical benchmark: identical input, window, output bins and
  tolerance, preprocessing included, compare exact direct and sparse methods,
  dense FFT on a regular grid, NUFFT or fast Gaussian methods only on appropriate
  matched tasks. Measure end-to-end bytes, wall time, peak RAM, and repeated
  same-hardware joules including encoding, decoding and idle adjustment.
  Vary density, precision, number of bins, support width and error tolerance.
  No hardware joules, field accuracy, break-even or commercial advantage over
  the matched conventional techniques established.
