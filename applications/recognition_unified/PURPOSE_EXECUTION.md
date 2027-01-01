# PDRC v0.2 — Incremental intrinsic recognition execution (IIRE-1–3)

Monty · 1 January 2027 · exact runtime continuation of
[PDRC v0.1](PURPOSE_DRIVEN_RECOGNITION.md) and
[RIP](REPRESENTATION_INTEROPERABILITY.md), parent
[23097db](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/23097dba3cdc85bbb7262e72ac4cdff3f6f3a31d).

**Decision:** improve the existing engine, not redesign its architecture,
add a geometry layer, or create a parallel solver. The previous threefold
audit is reference only. The original PDRC benchmark exposed repeated
exact elimination over all already-materialized rows at every execution
step. This release targets that measured bottleneck. Planning costs,
world actions, typed fact names, all-future purpose rank, read
authorization contracts, exact values and fallback behavior are unchanged.
No new foundational axiom, numerical tolerance, physical energy claim,
or biological assumption is introduced.

## 0. Source audit and scope

- [N01–N06](../../operator_foundation/theory/01_NATIVE_ALGEBRA.md) and
  [MR-05](TYPED.md): admitted typed transformations, exact factorization
  and all-future linear recognition.
- [REP-1](https://github.com/Monty-Dabas/Publications/blob/d24e58540f3b3c6ac44244ce53c63d264ee8379b/papers/native-recognition-representations/REP1_COMPOSITION.md)
  and RIP: compatible representation fibres and exact readout.
- [AEG-1](../../calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md) and
  [IMC](../../calculus/04-emk-connection/INTRINSIC_MEMORY_CALCULUS.md):
  distinguish retained row-space information from incremental independent
  residual directions. AEG's geometric orthogonal increment requires its
  admitted positive pairing; this finite rational **dual row-space**
  calculation requires no new metric. We do not compute a curvature
  quantity unrelated to the bottleneck.
- [NIGR](INCREMENTAL_GRAPH.md): retain valid results on unchanged structure.
  Here the invariant is a fixed source-row relation, not a CNF separator
  or RH graph theorem.

The static source and lawful recipe catalogue are exactly those of
PDRC v0.1: finite rational source, same record, trusted in-process
declarations (no monkey-patching or concurrent mutation), actual
external readings, no eviction/physical action. Named ports remain
distinct even when row spaces coincide. Mathematical image consistency
is not proof of record authenticity. The contribution is this scoped
incremental exact implementation; Gaussian elimination, rank and
memoization are standard, not new foundational mathematics.

## IIRE-1 — Incremental image consistency from intrinsic row memory

Let an already validated stack M of old source rows have actual values y.
For new source rows N with actual values z, choose independent rows S of
M spanning row(M). Extend S by a subset T of rows of N until S∪T is an
independent basis of row([M;N]); call their actual coordinates y_S,z_T.
Let U contain precisely the remaining (dependent) new rows, with values
z_U. Zero rows are permitted. Exact factorization yields

    U = D [S;T].

**Theorem.** There exists a common source vector x with Mx=y and Nx=z
if and only if

    z_U = D [y_S;z_T].

Proof: necessity follows by multiplying the factorization by x.
Conversely, [S;T] has full row rank, so as a map from the unrestricted
rational source it is onto its coordinate space. Choose x solving
[S;T]x=[y_S;z_T]. Every old row is a linear combination of S, and y
was already in image(M); thus Mx=y. The chosen x gives Nx=z on the
independent new rows by construction and on the dependent new rows by
the equation. QED.

Consequently the added independent response count is exactly
rank([M;N])−rank(M). If it is zero there may still be indispensable
**consistency equations** on the new observations. If all new rows
are independent relative to the old, there are no new consistency
equations, but they must still be authentic supplied values. This is
an algebraic version of retained/residual separation, not a physical
curvature or a minimum-bit-memory claim. A source restricted to a
proper nonlinear feasible subset requires its own admission checks;
the present PDRC contract is over the unrestricted rational carrier.

The implementation chooses independent rows by one forward exact
elimination, compiles D once using the existing decoder, and checks
D[S;T]=U independently before admitting the gate. It evaluates only
dependent new coordinates, using exact integer kernels and rational
cross multiplication. Gate keys are the old and new named fact sets
on the fixed network. Only relation structure is retained: **no
record identifiers or observed numeric values are cached**. Public
validate checks all supplied values with M empty. Duplicate facts
already present are compared exactly before any gate. Zero rows,
multirow views, unusual denominators and wrong record/units remain
checked. LRU eviction bounds cached structures to 128; a miss
recompiles rather than trusting stale state.

## IIRE-2 — Lawful computation needs no second image elimination

A compute recipe has prerequisite rows A and output rows B with
checked factorization B=CA (existing PDRC v0.1 compilation).
An already jointly consistent set of facts includes Ax for some
common x. Its computed output equals C(Ax)=Bx for that same x.
Therefore adding those outputs preserves joint image consistency
without new elimination. If an output name was previously present,
its existing value is Bx and must agree with the computed value;
the implementation still performs the exact equality check.
A read recipe has no such derivation guarantee and must pass IIRE-1.

Induction along a declared plan: validate the initial snapshot, apply
IIRE-1 at each actual read and IIRE-2 at each checked computation.
Every retained prefix has a common source, and each read/compute value
and callback order is identical to v0.1. Conversely any v0.1 accepted
prefix satisfies the new delta gate by necessity; any v0.1 impossible
joint image either fails the initial check or the first invalid new
read. No computed relation may manufacture an independent direction.
Wrong identity/view, missing prerequisites, incomplete reads,
changed retained facts and inconsistent data refuse rather than retry.
Explicit Unavailable does not append data. Resolve replans from the
unchanged valid snapshot; successful cost and failure traces are
preserved. This reasoning is about typed image consistency, not
external reader side effects or physical truth.

## IIRE-3 — Integration and bounded work

The existing Network is enhanced in place:

- validate and public apply check arbitrary incoming records; apply
  snapshots the mapping before execution and retains its original
  atomic public contract.
- execute_order executes a declared schedule (usually plan().order)
  with one initial validation, then only the necessary new gates.
- resolve uses the same private checked continuation and preserves
  conditional fallback. On reader unavailability no partial read is
  committed.
- The original plan(), compile_purpose(), recognize_purpose(),
  recipe factorization and sparse integer Kernel are unchanged.

For n≤32 source coordinates and m stacked rows, selecting independent
rows of rank r≤n requires at most O(m n r) rational elimination
operations before factorization; the factorization itself is a
finite compilation cost, not counted as free. The cached online
constraint kernel has width r and d rows for d dependent new
coordinates: at most O(rd) nonzero multiply-add slots, with no
arithmetic check if d=0. A computed prefix requires no new
consistency matrix, while typed checks, copying, duplicate checks
and actual computation have their ordinary costs. These are operation
counts, not uniform bit-complexity claims, nor a byte-capacity bound.
Many changing fact patterns may miss cache and pay compilation
cost; the scope is trusted sequential in-process execution.

## 4. Exact controls and measured performance

The archived v0.1 certificates are unmodified. The separate v0.2
[replay](purpose_execution_replay.py) checks:
- 640 full-image and 640 delta-image outcomes against an independent
  augmented-matrix rank oracle and ordinary full projection, including
  18 perturbed but compatible observations and 302 perturbed refused
  observations. A fresh independent coordinate can change without
  violating a declared record's linear image; authentic source identity
  remains external.
- 33 explicit rejection/record-reuse checks, conditional fallback,
  semantic future readouts, noncanonical rational equality and 256
  eviction patterns (128-entry cap).
- The same 160 pinned archive windows over environment, climate,
  energy, financial market and supply chain as v0.1; 320 task
  executions, 2,720 scalar named facts and 320 external-read calls
  match exactly, including ordered read traces. All 10 frozen
  v0.1 target digests match. The read callbacks in this controlled
  replay draw on the same archived source snapshot, not deployed sensors.

Three matched executors share identical selected plans, typed source
encoders, values and callback traces: v0.1 cold full-projection
execution, conventional cached full-projection execution, and
v0.2 incremental gate execution. Cache baselines are warmed on the
same first window; cold one-record cost is separately recorded.
All three produce exactly the same named data. An ordinary direct
raw arithmetic comparator checks target values but does **not** meet
the named fact/validation/read trace contract.

Local measured median across 10 task-level ratios (three repeats of
32-window batches): approximately 37.5× vs old uncached PDRC,
2.11× vs conventional cached full projection. A cached baseline is
faster on one measured case; direct raw arithmetic is faster on
all ten, and a conventional implementation of the same incremental
algorithm can match v0.2. This is implementation-level improvement,
not superiority of recognition mathematics over conventional arithmetic.
See [timings](purpose_execution_benchmark.json) for cold and warm
measurements, variability and per-task ratios. Scope excludes planner,
encoder construction, physical acquisition, external I/O and energy.

The [exact certificate](purpose_execution_certificate.json)
does not depend on runtimes. Run both:
    
    python -B -m applications.recognition_unified.purpose_execution_replay --cache /tmp/rip-source
    python -OB -m applications.recognition_unified.purpose_execution_replay --cache /tmp/rip-source

The original PDRC and TRC replays remain CI gates. This is deliberately
a focused speed and exactness improvement in the current recognition
engine; an adaptive metric or new nonlinear representation is
appropriate only where a documented capability gap requires it.
