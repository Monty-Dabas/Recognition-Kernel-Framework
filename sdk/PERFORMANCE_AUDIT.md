# SDK performance audit — 1 January 2027

Monty · engineering audit, not a theorem or certificate. Canonical baseline
`cf0b368ff476c187e0c45db598b3f78c9ce4ad05` (post-IoT); all ten core source bytes
match the earlier shared-engine pin `836b3e3b48605492ac3c52ea80b1e18ba8af4a9b`.
The SDK does not edit the existing engine, application adapters, or prior
proof/verification packets.

## Acceptance gates

1. Scope the candidate to a declared carrier and input/target contract.
2. Require equal **complete exact outputs**, including units, order and
   record identity. Independently evaluate forward words and compare general
   pullbacks. Refuse blindness, wrong units, malformed values, inconsistent
   dependent observations, undeclared actions and unknown words.
3. Compare against already compiled forward and precompiled transfer baselines,
   not just a slow recompiling caller. Include compile/setup and one-record
   cases, as well as warm batch. Preserve adverse measurements.
4. Deploy only a scoped optimization with positive measured evidence; no
   workload-independent runtime or memory promise. Timing does not decide CI.

## Source audit: preserve, do not rebrand old breakthroughs

| Original pinned source | Applicability and decision |
| --- | --- |
| [SE49, observer innovation and convergence](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/38ca2487e40c7c73abae45b7bc9b26f9d8c1d92a/papers/rkf_completed_weil_endpoint/development/SE49_OBSERVER_INNOVATION_AND_CONVERGENCE.md), [SE48 positive pencil](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/38ca2487e40c7c73abae45b7bc9b26f9d8c1d92a/papers/rkf_completed_weil_endpoint/development/SE48_DIAGONAL_SPECTRAL_PENCIL.md) | **HOLD for generic SDK.** Two positive Schur innovations establish admissibility for nested actual positive forms. The finite source-specific analytic bound is on Re w > 1; the all-order sign/convergence implication has hypotheses, not merely small successive residuals. No such positive pencil, infinite tail or error margin is supplied for arbitrary exact SDK maps. Keep the existing spectral implementation and threshold fallback, do not terminate exact row closure on matching moments. |
| [Recognition-complete finite-to-infinite cut theorem](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/38ca2487e40c7c73abae45b7bc9b26f9d8c1d92a/theorum/28_recognition_complete_finite_to_infinite_cut_theorem.md) | **HOLD.** Common transported carrier, recognition/memory Cauchy bounds, actual faithful limit and uniform reference floor are essential. Low finite rank or apparent analytic continuity alone does not certify a hidden complement. |
| [POC-1 prime-observation closure](https://github.com/Parveen117/Publications/blob/9f09936e57c3516cf1f8782d8ee64815b27a8d2f/papers/native-prime-observation-closure/THEOREM.md) | **NOT ADOPTED.** Three prime-content readings give an exact rational centre under the stated metric. Good determinant primes matter. The existing three-prime modular rank pilot certifies only with explicit minor bounds/fallback; all three primes may collide on an adversarial integer. Previous matched planner measurements were 1.96–5.60x slower. Preserve pilot and its failure cases, not production acceleration. No verified historical quantum three-prime implementation was located in the reviewed source. |
| [Adaptive Bell memory](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/5da38f11394fc2bae0f677d6fea1604e259bde41/native_relational_qc/ADAPTIVE_BELL_MEMORY.md) | **KEEP existing admitted optimization.** Guarded coordinate future closure uses declared signed-permutation actions. 511 seed-bank controls in prior audit. Re-measured compiler against current general path below; no new quantum hardware or tomography claim. |
| [Factored observation execution](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/5da38f11394fc2bae0f677d6fea1604e259bde41/native_relational_qc/FACTORED.md), [Clifford frame](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/5da38f11394fc2bae0f677d6fea1604e259bde41/native_relational_qc/CLIFFORD_FRAME.md) | **ADMIT scoped fixed-word readout.** Pull back only the requested exact target through a fixed ordered word, using signed row permutation only when exact structural guard passes; otherwise canonical typed composition. A fixed query is not arbitrary future-response closure or full-state reconstruction. |
| [Integer contraction](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/5da38f11394fc2bae0f677d6fea1604e259bde41/native_relational_qc/INTEGER_CONTRACTION.md) | **KEEP principle, HOLD packed contraction.** Existing RKF uses common-denominator integer kernel arithmetic. NRQC packing is for exact contraction over a four-component dyadic radical field, with coefficient/carry bounds. No corresponding dense radical contraction bottleneck in these SDK workloads; do not transplant it blindly. |
| [Lambda reconciliation](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/5da38f11394fc2bae0f677d6fea1604e259bde41/rta/LAMBDA_RECONCILE.md) | **PRESERVE.** Sparse mismatch syndrome model with bounded error count and digest; no arbitrary rank inference or network throughput comparison here. |

Read the existing [cross-carrier audit](../applications/recognition_unified/CROSS_CARRIER_TRANSFER_AUDIT.md)
and its [raw earlier timing](../applications/recognition_unified/transfer_audit_benchmark.json).
The unchanged predecessor replays were not regenerated. The public engine's
30 global application examples, 30 reversals and 30 missing-input refusals
were replayed once on the available application baseline; digest
`76b9913291e2743a9daf37241830673d8f43be2b6d90e03dbc9eea35ca1207e5`.
These are synthetic, not field evidence.

## New scoped implementation choices

**Identity source.** For a typed source with exactly I rows, every supplied
coordinate vector is in the image. The existing target encoder is precisely
the required transfer, and there are no dependent consistency rows. Require
matching original carrier schemas and explicit units; all nonidentity source
views use the unmodified general transfer. Do not confuse an approximately
identity matrix or an invertible nonidentity matrix with this exact guard.

**Fixed word.** For declared typed actions in execution order
A1,...,Ak, the requested output is O Ak ... A1 x. Pull back rows from O in reverse
word order. If every action is a signed permutation, e_i A = s_i e_j means
the destination coordinate of row r is s_i r_i at column j. This is exact
row transport, not a new linear solver. Multi-term, zero, scaled or duplicate
column cases fail the guard and use the existing general typed composition.
The output target schema remains the same. Factor through the supplied source
view using the existing exact transfer or (only when admitted) identity encoder.
The user must explicitly request this fixed word and recompile for a new one.
No loss of hidden complementary information is claimed: that information is
not part of this fixed target. Blind targets refuse. General all-future
recognition remains available as before.

Ten focused test methods pass in Python 3.12 normal and optimized modes:
48 seeded signed/general word cases compared to canonical composition; rational
noncommuting word order, partial-source visible/blind cases, dependent-record
refusal, exact mixed-unit transfer, zero rows, source-pin verification and
malformed cases. Not a new certificate.

## Local performance: complete setup plus requested output

Raw [guarded run](performance_benchmark.json): five interleaved repetitions,
warmup, identical exact results checked per call, CPython 3.12; separate
Python traced-allocation peak per warm arm. All ledgered timing data retained.
No new physical device, hardware measurement or independent peer review.

| Workload | Matched existing baseline | SDK guarded | Local ratio |
| --- | ---: | ---: | ---: |
| 8 coordinates; 24 records; transfer recompiled per record | 112.187 ms | 1.080 ms | 103.9x |
| 8 coordinates; 24 records; already compiled transfer | 0.262 ms | 0.313 ms | 1.19x slower (SDK validation wrapper) |
| 8 coordinates; 1 signed action; 64 records | 1.051 ms | 1.017 ms | 1.03x; near tie |
| 8 coordinates; 24 signed actions; 64 records | 7.667 ms | 0.962 ms | 7.97x |
| 16 coordinates; 32 signed actions; 256 records | 71.179 ms | 5.624 ms | 12.66x |
| 6 coordinates; 12 mixed rational actions; 64 records | 4.164 ms | 1.818 ms | 2.29x |
| 6 coordinates; 12 mixed rational actions; **one** record | 0.176 ms | 1.143 ms | 6.49x slower; use forward for this one-off |

For the word benchmarks the existing baseline already compiles action kernels
once, executes the full word, and reads only the same target. The second
matched arm (compile and evolve the existing minimal all-future Purpose) took
75.438 ms on the 16-coordinate, 256-record case. On the latter, the **general**
fixed-word pullback (without guards) took 47.669 ms including setup; the SDK
guarded case took 5.624 ms. Warm and cold-one times for all arms remain in the
raw data. This is a finite exact repeated-query optimization; conventional
code can implement the same algebraic pullback and compile reuse. Do not
interpret it as a universal comparison to optimized mathematical software.

The original [pre-guard measurement](preoptimization_benchmark.json) is kept
as a separate historical sample from the initial generic pullback prototype:
the 8d/24-action/64-record case took 8.764 ms versus 8.154 ms full forward.
The final same-run general-pullback control is reproducible from the new
benchmark script; the initial prototype record reflects its prior workload
sizes (notably 64 rather than 256 for the 16-coordinate case) and timing
conditions. Do not compare those as paired wall-clock measurements.

**Already admitted coordinate fast path (compile only):** 8-coordinate signed
case 10.651 → 0.228 ms (46.7x); 16-coordinate 113.912 → 0.540 ms (211x).
6-coordinate mixed rational fallback 6.977 → 6.413 ms (timing noise, no claimed
gain). Same complete compiled Purpose in each comparison. These are remeasured
existing backend gains, not new SDK speedups.

**Memory:** 16-coordinate/32-action/256-record warm batch traced allocations
about 50 KiB for both guarded and full-forward arms; outputs are retained in
both. No measured RAM advantage, RSS saving, asymptotic guarantee, physical
energy saving or QPU speedup asserted.

**Disposition:** adopt the identity guard and explicitly requested fixed-word
readout in SDK release candidate only, because exactness/refusals and declared
batch costs pass. Keep direct forward for short/one-off or a different word.
SDK wrapper carries type/unit checks; do not claim speed beyond the measured
matched workload. No spectral shortcut and no production prime pilot;
existing canonical engines and their pins remain unchanged.

Reproduce with `python3.12 -B -m sdk.benchmark --out local.json`.
`--quick --repeats 3` is a correctness smoke workload, not a timing gate.
