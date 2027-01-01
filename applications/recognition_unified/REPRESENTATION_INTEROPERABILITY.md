# Recognition representation interoperability and preservation (RIP v0.1)

Monty · 1 January 2027 · RIP-1–7 · recognition representation branch.

Pinned parent: [411caf3](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/commit/411caf33e3308a0f507dc8557b5e1be320af892b). This is an additive adapter layer, **not another computational mind, another foundational axiom, a new physical metric, or a new learning algorithm**. The source carrier, units, coordinate order, source identity, sampling cadence, and authorized query are declarations of each application, not conclusions inferred by this layer.

## Design audit: one recognition core, several optional representations

| Existing mathematical / execution component | Reuse here |
|---|---|
| [URE exact decoder and rank](engine.py) | Row-space sufficiency and checked transfer coefficients; no second elimination algorithm |
| [URE sparse integer executor](fast.py) | Exact normalized integer-vector compilation and readout |
| [MR-05/MR-06 typed/guarded composition](typed.py) | Closure under future operations; tested with the actual existing typed graph and finite guarded quotient |
| [Demand-driven closure](DEMAND_NONLINEAR.md), [compositional circuits](compositional.py) | Scope of demanded output / nonlinear downstream operations; no claim to solve arbitrary nonlinear identity |
| [NRLE v0.7](ADAPTIVE_RECOGNITION_CAPACITY.md) | Unchanged learning and adaptive acquisition; use a certified task interface before its frozen route/return calculations, not an additional learner |
| [Representation-relevant spectral engine](../recognition_spectral/engine.py) | Exact scalar contract; Walsh coordinates in this extension are finite rational views, not a replacement of the spectral engine |

No need for seven serial layers. A single typed source schema feeds zero or more **parallel, optional views**, and a task chooses a sufficient view, a compatible join, or the original source. The compiled transfer produces the same exact URE integer-vector format. For a fixed nonlinear function of certified feature values, exact feature transfer preserves its result automatically. A model whose routing depends on omitted features is NOT certified by that argument. No change to the existing NRLE or guarded solver is required; this release exercises the shared URE, not a claim of end-to-end NRLE model improvement.

    declared source / identity / units / time / query
                          |
          optional sufficient view(s) / compatible join
                          |
                 checked exact transfer
                          |
          existing URE sparse integer query execution
                          |
          domain readout or existing deterministic consumer

## RIP-1 — Exact task sufficiency (arbitrary representations)

Let X be a declared set of admissible source records (no topology, metric,
probability or linearity required), r:X→R a representation and
q:X→Y the complete **declared** task readout (possibly a joint output
or a nonlinear function). Define the fibre relation

    x ~r x' iff r(x)=r(x').

Then there exists a unique readout d:r(X)→Y with q=d∘r **iff**

    ~r ⊆ ~q.

Necessity: equal r values give equal d outputs. Sufficiency: define d(r(x))=q(x);
the inclusion makes this definition independent of the representative.
Every element of r(X) has a source representative, proving uniqueness
on that image. Outside the image no exact readout is supplied by this
theorem. In particular, if two source records have equal representation
but differing required task outputs, no learner or execution speed
can remove that structural blindness without additional information.

For a family of tasks use q=(q1,...,qk). A downstream map H on the
certified output preserves factorization: H∘q=(H∘d)∘r.
This includes a fixed classifier **only if** all its required features
are preserved; no assertion about discovering H, training accuracy or
generalization follows. The task's fibres are the coarsest sufficient
partition of X, since every sufficient representation refines them.

## RIP-2 — Mutual equivalence, complementary views, and minimality

Two representations r,s have mutually recoverable values on their
actual images iff ~r=~s. Necessity follows twice from RIP-1; sufficiency
gives maps in both directions and their compositions fix the images
because they fix every represented source. Both can be sufficient for
a task without being mutually equivalent as full representations:
retaining extra information is allowed. Each admits the same
task-minimal quotient ~q, rather than necessarily the same raw record.

For a shared source record, r∨s:x↦(r(x),s(x)) has fibre
~r∩~s. Hence it is sufficient for q exactly when that intersection
is contained in ~q. This proves the precise complementarity test;
two views can be individually blind but jointly sufficient. A raw
join of records from distinct sources or epochs is not this product.
The implementation requires the same declared source schema and record
key, verifies joint image consistency, and rejects conflicting values.
A caller can still lie about physical provenance or the record key;
a compatible algebraic image does not authenticate the measurements.
Use the trusted compiler and typed API; manually forged Python objects
are not authenticated proof artefacts or a security boundary.

For the finite **unrestricted rational linear** specialization X=Q^n,
r(x)=Sx, q(x)=Tx,

    ker(S) ⊆ ker(T)
       iff row(T) ⊆ row(S)
       iff there exists D such that T=DS.

Proof: a row t annihilating ker S descends to the image of S. The
induced map on this subspace is linear (S and t are linear); extend
it to the ambient measurement space by extending a basis.
Its row d satisfies t=dS. Conversely DS immediately annihilates ker S.
Thus the existing URE exact decoder suffices. On a restricted subset
of Q^n the row criterion is sufficient, but it need not be necessary
(e.g. finite source constraints can make an otherwise blind task
constant). The general fibre theorem remains the correct criterion.

For any sufficient linear S, rank(S)≥rank(T). Select independent
rows of T to attain rank(T) with no additional linear memory coordinates.
The all-zero task has rank 0; the implementation uses one zero
coordinate to keep the nonempty schema interface. This is a rank
statement, not a universal bit complexity or speed claim. A
conventional task-output statistic attains the same bound.

### Image correctness and exact acceptance

For redundant S the URE decoder supplies a consistency projection
K with KS=S, K²=K and rank(K)=rank(S); all three identities are
explicitly checked along with DS=T. Indeed im(S)⊆im(K) by KS=S,
and equality follows from the rank equality. Then Ky=y iff
y∈im(S), since K is a projection. An image-consistent observation
is sufficient to apply D to any compatible rational source.
If K=I all coordinate vectors are admissible algebraically and no
online consistency check is needed. This does NOT verify external
authenticity or constraints beyond the declared unrestricted space.

## RIP-3 — Exact compositional preservation and action closure

Let A:X→X' be a declared operation. Given representations r on X
and s on X', the operation descends to a unique exact transition
on r(X) with output in s(X') iff

    r(x)=r(x') implies s(A(x))=s(A(x')).

This is RIP-1 applied to q=s∘A. For a partial operation, additionally
require its enabledness to be constant on each r-fibre; otherwise no
deterministic represented transition can preserve when it is defined.
For every legal sequence of operations with compatible endpoints,
compose their induced transitions. Induction on sequence length
gives exactly the representation of each true source prefix, hence
all declared terminal or prefix tasks. Equal outputs *now* alone
do not imply this property for the future.

For linear operations A and representations S,T at successive nodes,
the condition is row(TA)⊆row(S), and the checked decoder D satisfies
TA=DS. For multiple actions, the earlier typed recognition graph
computes the closure of demanded output rows under backward pullback.
We reuse it, including a negative test: reading x0 alone is sufficient
now, but swapping x0 and x1 makes x1 necessary for future recognition.
The earlier exact typed closure recovers rank two rather than asserting
that the one-coordinate view is universally sufficient. A finite
guarded quotient also distinguishes equal immediate outputs when an
action is enabled only in one state. A nonlinear task x0*x1 is not
preserved by x0+x1: (0,2) and (1,1) collide. Squaring the sum, by
contrast, factors exactly.

For composable linear views with maps S and B, use the direct view
BS. Replacing S→T by D and T→U by E gives EDS=ET=U, so transfer
through intermediate representations equals direct transfer
on the source image, not necessarily on arbitrary fabricated
off-image coordinates. The code checks schema endpoints, not just
dimension. Source tags and axis units are explicit; arbitrary
cross-unit coefficients are refused (no inferred conversions).
The implementation intentionally limits source width to 32 and
target width to 64; an intermediate view with more than 32 coordinates
must be read via its original-source decoder rather than used as
a new matrix source in compose(). Large data use independent
declared windows/blocks with named source identities, not a dense
whole-world matrix.

## RIP-4 — Relational, geometric, temporal and network interoperability

A relational view retains the named coordinate vector (identity).
Geometric is an **oriented relative coordinate** view:
anchor x0 plus xj−x0 (or differences alone). It is not Euclidean
distance, a learned embedding, a physical curvature definition or
a claim about observer geometry. The anchored version is invertible:
xj=x0+(xj−x0); without the anchor every common translation is invisible.

Temporal is x0 plus successive ordered differences xj−x(j−1),
or differences alone. Telescoping reconstructs every xj in the
anchored version; unanchored data retain changes and lose level.
No missing timestamp is silently treated as an adjacent observation
for regular cadence. Ordered event/archive-row sequences have no
implied equal physical time step.

For a declared directed graph of potential coordinates, write the
oriented difference rows as incidence transpose Bᵀ and include
any measured anchor rows. If two x give identical edge differences,
their difference is constant along each undirected connected
component, by path telescoping. Conversely every component-constant
shift is invisible. Anchoring at least one vertex in each component
eliminates exactly that ambiguity; cycles are redundant consistency
constraints, not extra independent coordinates. This derives the
necessary and sufficient anchor test, including isolated vertices
when represented by anchors. Reversing direction changes sign and
must not be discarded. These three structured coordinate representations
are special cases of the same URE view, not three independent engines.
For the actual eight-coordinate ring, nine coordinates (one anchor
plus eight differences) have rank eight. An inconsistent cyclic
measurement is rejected.

## RIP-5 — Flow and spectral preservation / blindness

For directed edge coordinates f∈Q^m of a declared network,
use Bf: the signed incoming-minus-outgoing vertex sums. Each edge
column contains −1 at its declared source and +1 at its target.
Then the total of vertex sums is identically zero (an algebraic
identity, not a physical conservation law). The left nullspace is
component-constant since uᵀB=0 iff u is equal at both ends of every
edge. Hence rank B=|V|−c for c connected components, and the dimension
of the invisible edge space is m−|V|+c. A circulation on a directed
cycle changes actual edge quantities without changing Bf; divergence
alone cannot recover edge-specific costs or inventories. Certified
downstream flow readouts must factor through B, and different units
must not be aggregated. Parallel edges remain distinct source axes.

For n=2^k the exact spectral adapter has Walsh-Hadamard rows

    H[i,j]=(-1)^popcount(i AND j),   i,j=0,...,n−1.

For i≠j, choose a bit where their binary words differ; pairing
columns that differ in that bit cancels the row inner product.
Equal rows have inner product n. Thus H Hᵀ=nI and, since H is symmetric,
x=(1/n)H(Hx). All full coefficients retain the exact rational state;
a selected set is sufficient precisely when the target rows lie
in the span of those selected rows. DC alone preserves sum but
not location/order or generally any individual coordinate. Power-only
or magnitude-only data are not full spectral coordinates. For
example x and −x have identical magnitudes but opposite nonzero
linear outputs. Walsh coordinates here are an exact algebraic basis,
not conventional physical frequency, quantum amplitude or an
assertion of new spectral physics.

## RIP-6 — Uncertainty representation and exact robust readout

Let the source uncertainty be the explicitly declared Cartesian
product of intervals xj∈[lj,uj]. For a linear readout t·x,

    lower = sum_j min(tj*lj,tj*uj)
    upper = sum_j max(tj*lj,tj*uj).

Each term can attain its own extremum independently in that set,
hence both bounds are sharp; no probabilistic independence or
statistical error model is required. For a threshold t0 and
predicate readout≥t0, PASS iff lower≥t0; FAIL iff upper<t0;
otherwise HOLD. Sharpness shows that the remaining case contains
both true and false completions. Equality belongs to PASS only
when the lower bound reaches the threshold.

For composition compute the pulled-back query on the **original
source box**, not on independently propagated transformed marginal
intervals. Example: one source x∈[0,1] maps to (x,x). Each marginal
is [0,1], but the difference is exactly zero. Treating marginals as
independent incorrectly yields [−1,1]. The source-box method is
exact for the declared linear query, not arbitrary correlated
uncertainty. If the original admissible set is smaller than the
box, these bounds remain safe but can be nonsharp. Distinct queries'
interval extrema need not be simultaneously attainable. No calibrated
confidence intervals, quantum state uncertainty, quantum hardware,
commuting measurement model or native UGD/EMK curvature postulate
is inferred. A quantum representation is deliberately deferred:
the observed data in this release do not justify treating a classical
uncertainty box as a quantum state.

## RIP-7 — Reproducible application evidence

Five archived datasets, separate source coordinates, exact decimal
arithmetic. The [source manifest](representation_sources.json) pins
absolute repository commit, source Git blob SHA and a SHA-256 of the
canonical selected UTF-8 line slice (BOM stripped, LF and final LF).
The runner verifies raw Git blob SHA on a fresh download and the
selected SHA even for a local cache. Raw datasets are **not republished**
in this repository. Retrospective slices are not a representative
sample of all possible operating environments. In particular, the
local replay used authorized public pinned source slices, not a claim
that the original archive has remained unchanged at its unpinned URL.

| Domain / source | Shared eight-observation windows | Domain-specific task |
|---|---:|---|
| Environment — [UCI Beijing PM2.5](https://archive.ics.uci.edu/dataset/381/beijing%2Bpm2%2B5%2Bdata), selected hours late 2013–Mar 2014 | 1,917 | 1,801 exact complete 24-hour sample means, no health classification |
| Climate — [NASA GISTEMP v4](https://data.giss.nasa.gov/gistemp/), [pinned public mirror](https://github.com/datasets/global-temp/blob/e118ad7d69eab3da132388a391ea2846c7150028/data/monthly.csv), 1980–2024 | 533 | 529 exact 12-month equal-month means of global anomalies relative to 1951–1980; not a climate system model |
| Energy — [Open Power System Data](https://open-power-system-data.org/), [German daily archive](https://github.com/jenfly/opsd/blob/e62374961f90a1accced6d2bbca5afe7f9e05045/opsd_germany_daily.csv), Dec 2014–2017 | 1,090 | 1,097 exact consumption−wind−solar readouts; not grid dispatch or actual power balance |
| Financial market — [Cboe VIX historical data](https://www.cboe.com/tradable_products/vix/vix_historical_data/), 2018–2024 archive-row slice | 1,444 | 1,451 exact OHLC range/change readouts; not a trading signal |
| Supply chain — [USAID SCMS shipment and pricing archive catalogue](https://data.amerigeoss.org/dataset/supply-chain-shipment-pricing-data), [pinned mirror](https://github.com/aniyant/shipment-pricing-prediction-dataset/blob/ca1e4916a3e0a6bd4ef9738eadd54431e7f6e210/SCMS_Delivery_History_Dataset.csv), first 749 line items | 742 | 63 exact signed vendor/destination totals over 749 line items, from reported line-item values; no inference of shipping-specific costs, lead times, or total inventory |

GISTEMP citation: GISTEMP Team, 2026: GISS Surface Temperature Analysis,
version 4. NASA Goddard Institute for Space Studies. Accessed
1 January 2027 via pinned mirror; see [Lenssen et al. (2024),
doi:10.1029/2023JD040179](https://doi.org/10.1029/2023JD040179).
Supply chain catalogue explicitly cautions against conclusions about
product/country-specific costs and lead times. We do only exact
reported-value aggregation on a fixed archive-line slice. Sequence
ordering uses recorded delivery date and line ID, not regularly
sampled demand. Multiple lines may belong to one shipment. There is
no supply-chain forecast claim from this incomplete slice.

The common task is (last observation, sum of eight, last−first,
sum of last four). All four rows are independent. Across the five
sources, **5,726** windows each match direct readout in all six
implemented compiled views (relational, geometric, temporal, anchored
network, full spectral, task-minimal): **34,356** matched window/view
pairs. In addition each actual window is transferred through the
chain geometric → temporal → network → spectral → relational,
matching the original rational vector. The combined task-minimal
view has rank/coordinates four instead of eight, but the conventional
direct task vector is just as small. The redundant network view has
nine coordinates and rank eight; it is not memory compression.

Uncertainty checks put deliberately specified symmetric intervals on
the first and last observation (radius 1 ug/m3, 0.1 °C anomaly, 1 GWh/day,
0.1 VIX points, 1 declared USD respectively). The other six are fixed.
The delta≥0 gate is verified against all four endpoint combinations
for every window. These are hypothetical tolerance scenarios,
not measured instrument uncertainty or probabilistic confidence.
A HOLD is intentional when both signs are possible.

### Matched conventional baselines

For the same four exact outputs, measure URE direct sparse integer
query, specialized direct Python integer sums, and conventional
NumPy matrix multiplication with exact integer dtype (int64 only
after an explicit bound on every inner product, arbitrary precision
object fallback otherwise). They have the identical input integer
vectors, output type, record key and normalization. Common source
download/parsing and preprocessing are excluded. All six views
are compiled once, time the encode and transfer separately, and
check dependent-coordinate consistency. Domain-specific controls
use direct rational arithmetic or conventional dictionary group-by
for identical outputs; timings include adapter construction on
that domain batch. Three local timing repetitions, median; exact
certificates are deterministic, timings are observational.

| Domain | Best direct (ms) | Task-minimal encode + verified readout (ms) | Full spectral encode + verified readout (ms) | Domain-specific direct → adapter (ms) |
|---|---:|---:|---:|---:|
| Environment | 5.13 | 17.24 | 27.34 | 21.48 → 149.98 |
| Climate | 1.35 | 5.04 | 8.25 | 3.91 → 22.41 |
| Energy | 3.41 | 11.93 | 18.91 | 2.17 → 23.54 |
| Financial Market | 4.06 | 14.09 | 21.50 | 2.28 → 17.64 |
| Supply Chain | 2.22 | 6.90 | 11.20 | 0.88 → 21.04 |

Shared table excludes separately reported representation compilation from encode+readout; direct minimum includes URE compile where applicable. Thus even the relatively favorable cached adapter timings do not beat direct processing of raw inputs. Domain-specific includes compilation.

The adapters are slower on these workloads than simply computing the
declared task from local raw coordinates. Do not insert an extra
representation where the source and task already match. They are useful
when a source already supplies a different representation, when a
sufficient smaller view can be retained without the full raw record,
or when interfacing independently defined queries, not as a universal
speedup. Reduced coordinates do not imply a measured byte/energy
advantage (integer bit lengths and metadata matter). No native
round-trip is forced for a direct application.

### Chronological forecast control (not a new predictor)

For the four ordered numerical archives, one-observation-ahead
rolling forecast uses complete eight-lag windows; the first 70% of
eligible target cases are development, the final 30% holdout.
At each holdout case only already observed lags are used (later
holdout cases have access to earlier observed holdout values).
Fitting uses only development; any archive revisions and publication
lags are not modelled, so this is retrospective, not live validation.
A conventional centered exact rational AR(8) ridge fit with intercept
uses the training feature Gram matrix plus a fixed 1% mean-diagonal
ridge penalty; this is a benchmark parameter, not a foundational
assumption. The normal equations are checked exactly. The learned
linear row is passed through the full spectral view via the same
verified transfer; the intercept is a declared constant. It produces
the exact same forecast as direct ridge on each held-out point.
Compare ordinary persistence, mean-of-eight and linear drift without
changing training, targets or metric. Financial data are consecutive
archive rows, not an assertion of intraday intervals.

| Domain | Development / holdout | Persistence MAE | Mean-8 MAE | Drift MAE | Direct ridge = spectral ridge MAE |
|---|---:|---:|---:|---:|---:|
| Environment | 1336 / 573 | 11.38918 | 28.89092 | 12.94690 | 11.84362 |
| Climate | 372 / 160 | 0.09463 | 0.10593 | 0.10264 | 0.09638 |
| Energy | 762 / 327 | 101.95036 | 118.25026 | 104.17304 | 42.05395 |
| Financial Market | 1010 / 433 | 0.76531 | 1.19073 | 0.85480 | 0.85336 |

MAE units are the declared domain source units, so values are not aggregated across domains. All 1,493 holdout forecasts match the direct ridge model exactly.

Representation equivalence preserves the predictor's accuracy,
including its failures. Ridge improves the energy proxy relative to
these baselines; simple persistence wins on the other three relative
to ridge in this slice. No novel prediction accuracy, operational
climate forecast, health or trading recommendation, safety claim,
or performance advantage over a stronger fitted model results.

## Reproduction and review boundary

    python -m applications.recognition_unified.representation_replay --cache .representation-data
    python -O -m applications.recognition_unified.representation_replay --cache .representation-data

[Adapter](representation.py) · [Replay](representation_replay.py) ·
[Exact certificate](representation_certificate.json) ·
[Matched local benchmarks](representation_benchmark.json) ·
[Source pins](representation_sources.json).

The 5,650 explicit finite algebra checks and witness mechanisms are recorded
in the deterministic certificate: independent two-dimensional
determinant/rank oracle, nullspace collision witnesses, all tested
composition sequences, complementary join and conflict controls,
image inconsistency, graph anchor/circulation obstructions, exact
spectral cuts, minimal task storage, guarded future recognition and
uncertainty corners. Verify in normal and optimized Python so
assertion stripping is not a proof bypass. Finite enumeration is
not the proof of the general theorems; RIP-1–6 give those proofs on
their explicitly declared domains. The replay is not a formal proof
assistant, independently reviewed publication, or deployment audit.

### Implementation review

Reviewed the exact decoder reuse, independent DS= T and consistency
image identities, coordinate-order and unit mismatches, dependent graph
cycle and incompatible joins, rank-zero and restricted-subset limitations,
the selected-source SHA checks, the common normalized integer output
of all baseline implementations, the int64 overflow guard, rolling
chronological split/fit isolation, and the application claim boundaries.
Normal Python 3.12 and optimized replay passed locally. This is the
implementation author's review; it does not substitute for independent
scientific peer review. Raw-source download verification is exercised
in clean hosted CI rather than claimed from the staged local cache.
