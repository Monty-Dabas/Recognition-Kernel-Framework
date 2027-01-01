# Threefold Recognition Closure — role audit v0.1

Monty · 1 January 2027 · consolidation and exact finite validation

**Decision:** retain the existing engine and twelve capabilities. Three denotes
three functional responsibilities, not three mandated execution stages, a new
axiom, numerical dimension, fixed neural anatomy, or a fourth wrapper engine.
The audit deliberately does not modify URE, PDRC, RIP, AEG or the separate NGRE
research branches. Pinned RKF parent [5cb1398](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/5cb1398bc452e2fad9db25049190a88c957cf99c).

## 0. Audit and analogy boundary

The [existing architecture](../../TECHNOLOGICAL_ARCHITECTURE.md) enumerates
twelve capabilities, explicitly not mandatory stages. Consolidate their roles:

| Responsibility | Existing sources | Contract |
| --- | --- | --- |
| Foundation | Śūnya/cut, native algebra, lawful transformations, declared carriers | Admitted state, actions and source observations; no assumption classical/quantum universal equivalence |
| Representation | EMK/AEG geometry, spectral views, Λ refinements, IMC and complementary returns, [REP-1](https://github.com/Monty-Dabas/Publications/blob/d24e58540f3b3c6ac44244ce53c63d264ee8379b/papers/native-recognition-representations/REP1_COMPOSITION.md), [RIP](PREPARED_REPRESENTATION.md) | Sufficient, interoperable, future-closed memory; a role, not a requirement to add an EMK metric to every state |
| Cognition | [PDRC](PURPOSE_DRIVEN_RECOGNITION.md), URE, NRLE, RIA, guards | Declared purpose, probe selection, lawful transition choice, readout and response/abstention |
| Cross-cutting services | REE, IEL/C-IEL, relational communication | Costs and evidence, not additional mandatory cognitive layers |

Foundation may describe a conventional model, a native model or a typed
external source; only its stated laws are admitted. The role boundary does
not confer physical meaning on a coordinate or learned classifier.

Scientific motivation, not mathematical premise: recurrent processing can
change visual representation geometry ([study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12404645/));
synaptic plasticity and recurrent network dynamics support memory models
([review](https://pmc.ncbi.nlm.nih.gov/articles/PMC8688181/));
gene regulatory networks have interacting transcriptional controls
([review](https://pmc.ncbi.nlm.nih.gov/articles/PMC2031216/)) and feedback
motifs ([review](https://pmc.ncbi.nlm.nih.gov/articles/PMC5223614/)).
None establishes that nature has exactly three components or uses our
algebra. Brain, cell, DNA and representations are not identified with each
other. A recurrence can be observed even without a curvature or metric
definition. This audit is not a biological mechanism or consciousness model.

## TRC-1 — Purpose-visible feedback commutes with representation

Use existing MR-05 typed graph and REP-1 port assumptions. For each declared
mode i let x_i belong to the finite rational carrier X_i; L_i includes
**all** readouts supplied to the controller, including any guards or policy
inputs already present in the declared model. For edge e:i→j, the
source-side state update is x_j=A_e x_i+B_e u_e. The input u_e is a declared
value, not information created by deterministic computation. Edges, sources,
dimensions and external input ports are fixed by the model.

Define the row space W_i as the span of all L_j A_w for all admitted typed
words from i to j (including the empty word). MR-05 constructs the least
family containing row(L_i) with W_j A_e ⊆ W_i. Let Q_i have independent
rows spanning W_i.

**Proof of closure and controller compatibility.** The empty word gives
L_i=D_i Q_i. Concatenation gives Q_j A_e=K_e Q_i by row factorization.
Therefore, writing z_i=Q_i x_i,

    z_j=K_e z_i+(Q_j B_e) u_e,     y_i=D_i z_i.

The equations commute exactly with the full update. For a deterministic
controller selecting edges and inputs from previous controller state,
declared readouts and the same external history, initialize its state
identically in both computations. Equal current y_i implies equal chosen
e,u_e and next controller state; the commuting equations give equal next
readout. Induct on time to preserve every actual output and choice. The
controller's own state, if any, is not claimed to be eliminated by Q_i.
For a nondeterministic controller only matching choices/external inputs
are covered. This is a typed combination of MR-05 and REP1-T2, not a new
general biological theorem. The replay uses the existing compile_graph
and compile_prepared directly; no new runtime layer.

**Rank minimality scope.** Suppose success is required for all initial
vectors in X_i and every declared word executed with the same admitted
input sequence for two compared states. Every W_i must annihilate the
kernel of the retained linear map S_i: taking the difference of the
full outputs cancels the common additive injections and gives L_j A_w h.
Otherwise x and x+h have the same S_i value but a future output differs.
Thus row(S_i) contains W_i and rank(S_i)≥dim W_i. Q_i achieves equality.
On a restricted reachable carrier use REP-1's reachable restriction;
on policies forbidding some words this all-word lower bound need not be
minimal. No claim about minimum bytes, general nonlinear encoding,
physical energy or all cognitive memory.

## TRC-2 — Unannounced purpose changes require actual information

Let U=row(S) be the old retained bank, W the new required all-future
row space on the same source. An exact transition using new actual
observations H exists for all source vectors iff

    W ⊆ U + row(H).

**Proof.** Necessity follows by choosing h in ker([S;H]) with some
w in W satisfying wh≠0 when the inclusion fails. Sufficiency is the
linear factorization through [S;H]. The minimal *additional independent
linear coordinates* when arbitrary rows may be acquired equals

    dim(U+W)-dim(U).

Indeed any adequate extension must span U+W, giving the lower bound;
extend a basis of U by a basis of the image of W in (U+W)/U to attain
it. This is a consequence of REP1-T1 and the same retained/residual
rank mechanism as AEG-1, not an extra foundational assumption. A real
sensor menu might not allow those rows; PDRC may instead need multiple
reads, refuse or retain a larger bank in advance. No past observation
is retroactively available. If all possible mode switches and world
actions are declared in advance, compile the combined typed graph
(TRC-1); the old bank may then need to be larger from the start.

## TRC-3 — Three roles do not imply dimension three

Synthetic signed regulatory motif, deliberately not a fitted biological
network. On eight signed triples (a,b,c)∈{-1,+1}³ let

    f(a,b,c)=(b,-a,a*c).

Lift the finite state set to its eight-dimensional indicator carrier,
where f is a linear permutation of indicators. The A purpose reads a;
the C purpose reads c. Along repeated f the A reads are a,b,-a,-b
and C reads are c,ac,abc,-bc before repeating. These six distinct signed
Walsh monomials (up to sign) are mutually orthogonal on the eight corners:
the product of two distinct monomials contains at least one odd variable,
whose sum over its two signs vanishes. Each has squared norm 8. Hence
ranks are 2 and 4, and their joint word space has rank 6.

If purposes never switch, MR-05 ranks are (2,4); if A can switch to C
through an identity edge, (6,4); if both switches are admitted, (6,6).
An A-only state cannot be switched into C-only from discarded data:
rank repair adds four independent linear response rows, assuming those
rows are truly acquired. An instantaneous a read even misses the next
a when b differs. The replay independently enumerates complete finite
orbits of eight states, checks rank and 9,608 direct vs compiled feedback
and repair readouts. It uses a causal, output-visible test controller and
both actual and disallowed switches. The proof's rank is over the
unrestricted lifted rational carrier, not minimum memory bits needed on
the eight individual Boolean states. This exact counterexample rejects a
fixed three-dimensional interpretation; it supports three *responsibilities*.

## 4. Actual measured data: two limited tasks

No data is vendored. SHA-256 and immutable Git source refs are in
[threefold_replay.py](threefold_replay.py); raw bytes are validated before
parsing. Neither record establishes causal biological network dynamics.

### EEG eye-state (UCI)

[Source record](https://archive.ics.uci.edu/dataset/264/eeg+eye+state),
DOI 10.24432/C57G7J; [pinned CSV](https://github.com/datasets/eeg-eye-state/blob/36a1a690898eb77eae653e5f6e021b7a8b88d5ba/data/eeg-eye-state.csv)
(blob 851ca44288d0064a103d37726602a298ed69600e).
14 scalp EEG channels, 14,980 chronological rows from a single recording,
not intracranial neuronal connections. Fixed first 8,988 training, last
5,992 test; no shuffle, no fitting to test; test interval has 1,225 closed
labels. Source decimals are rounded to centi-units without clipping.
Learn conventional two-class nearest-centroid linear discriminants
(separate current-level and first-difference features, centroids rounded
to the integer lattice). The classifier is not a new recognition learning
law. The resulting two frozen score rows feed existing RIP prepared
execution; known external samples are injected into a two-sample
register. A single held-out preceding sample from the observed train
segment seeds the first test transition (no future input).

Full register width 28, level-only rank 1, change-only rank 2, joint
rank 3. This is rank of a fixed declared linear recurrent task, not total
memory or brain dimension. We compare **all 11,984 scalar scores exactly**
to direct Python integer formulas and vectorized NumPy int64 with
checked sum bounds. Both score heads use identical thresholds to their
ordinary matched implementation. Level 1,272/5,992 correct (21.23%);
change 3,013/5,992 (50.28%); training-majority 1,225/5,992 (20.44%).
This recording has significant class-distribution shift; none establishes
robust generalized classification. Hindsight test-majority 4,767/5,992
is not a trained forecasting baseline but is an important imbalance
warning. Optional conventional sklearn v1.8 controls on the identical
held-out indices (standardized logistic and histogram gradient boosting,
fixed defaults stated in script, no hyperparameter tuning) are separately
recorded in [threefold_quality.json](threefold_quality.json). These model
scores are not guaranteed invariant across platforms or part of the exact
certificate. This is synchronous eye-state classification, not forecasting
or a clinical diagnostic tool.

### Yeast gene expression (TMixClust teaching/research subset)

[Package documentation](https://bioconductor.org/packages/TMixClust),
[pinned processed source](https://github.com/bioc/TMixClust/blob/755624756fea83dbfc2c9453c8033ba3111df4ec/inst/extdata/yeast_time_series.txt)
(blob 08d7887b3ef269c17b56a0c12aa6f0fbccfbd4b9).
125 named genes, five measured expression times 0,24,48,63,87 minutes,
not equally spaced and not 125 independent organisms. Lexically sorted
genes: first 75 train, last 50 held out. Fit ordinary least squares exactly
(normal equations, no clipping or quantization) using the first four
measurements plus a constant to predict the fifth at 87 minutes. A second
explicit purpose reads 63-minus-0 change. Neither is a claim of inferred
regulatory edges or a stationary time operator.

Fixed terminal full carrier 5, forecast-only rank 1, joint rank 2. Existing
PDRC compiles readout; 100 exact scalar held-out outputs match independent
direct rational OLS and declared change formula; independently fitted
optimized NumPy float64 OLS matches within rtol=atol=1e-10. Forecast
MSE 0.411575 vs naive 63-minute persistence 1.117619 on this small,
gene-disjoint processed dataset. This gain is ordinary regression, not a
recognition-specific predictive advantage. No held-out experimental
replicate, external biological validation, mechanistic inference or
state-trajectory prediction is established.

### Cost, negative evidence and release decision

Local precompiled execution medians (three repeats, machine-specific):
see [threefold_benchmark.json](threefold_benchmark.json). Optimized NumPy
is faster on both measured tasks; the native EEG path is also slower than
direct Python. The yeast exact Fraction control and native path are close;
the float comparator is not an exact arithmetic substitute generally.
Training, compile, acquisition and physical energy were not timed.
Coordinate rank reduction is not a RAM, bytes, throughput or energy result.

This is a **partial validation of the organisational contract** through
the actual engine and measured records. Not confirmation of a natural
three-part law, physical curvature mechanism, general autonomy, EEG
quality or biological intelligence. No redesign is justified by these
results. Keep additional geometric refactor candidates behind evidence:
only add a representation/operator when a failing task supplies a
distinction or transformation that is not expressible by the existing
contract; evaluate it against matched conventional alternatives.

## 5. Replay

    python -B -m applications.recognition_unified.threefold_replay --cache /tmp/rkf-biological
    python -OB -m applications.recognition_unified.threefold_replay --cache /tmp/rkf-biological

The exact verifier uses explicit exceptions, never Python assert. Data
download needs access to the pinned URLs or an identically hashed cache.
No upstream data upload to this repository. Local timings are separate
from [frozen exact certificate](threefold_certificate.json). Optional
quality controls require numpy==2.3.5 and scikit-learn==1.8.0:

    python -B -m applications.recognition_unified.threefold_quality --cache /tmp/rkf-biological

The optional quality file is locally measured evidence, not a CI gate.
