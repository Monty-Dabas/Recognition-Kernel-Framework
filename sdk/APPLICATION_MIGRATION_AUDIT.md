# Application SDK migration audit — 1 January 2027

**Merge disposition — 1 January 2027 (after this audit):** [Quantum PR #37](https://github.com/Monty-Dabas/quantum-classical-provisional/pull/37) passed both the dedicated SDK fixed-word Bell batch and full Quantum Native Bridge Pro CI workflows and merged at [`421e4541528872bd77d05126fb9c52db4f0e6220`](https://github.com/Monty-Dabas/quantum-classical-provisional/tree/421e4541528872bd77d05126fb9c52db4f0e6220). Post-merge focused replay on the actual merged public checkout passed 4/4 tests in normal and optimized Python against the fresh canonical SDK checkout. The [opt-in batch and refusal/fallback contract](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/421e4541528872bd77d05126fb9c52db4f0e6220/native_relational_qc/SDK_BELL_BATCH.md) is now in master; single/short paths, AI/IEL direct interfaces and the original audit measurements remain unchanged. The pre-merge wording below is retained as the historical record.

Monty. Stable-interface SDK release candidate 1.0.0rc1 was merged at
`dfcad07a65ca6045b7a597bc0ed83cd7b76f12c7` following 32 successful
GitHub workflows ([SDK PR #72](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/72)).
The ten original canonical engine source bytes are unchanged. This is a
measured application admission decision, not a new theorem, certificate,
representation, or blanket optimization.

| Target | Current pinned source | Admission |
| --- | --- | --- |
| AI | [evidence planning](https://github.com/Monty-Dabas/Artificial-intelligence/blob/ab3b8292091f36ac4d145e35366d50d9ffdde15a/ai_trust_enablement/evidence_planning.py) | **KEEP existing** |
| IEL | [adaptive evidence](https://github.com/Monty-Dabas/IEL-Information-Entropy-Ledger/blob/7fea6042d904d4dd34b25fae0672cb633c47b740/covariant/adaptive_evidence.py) | **KEEP existing** |
| Quantum calculator | [existing ideal Bell](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/358636aacf890845ed991e21bc1bd4917180b0c3/native_relational_qc/adaptive_bell_memory.py) | **ADMIT scoped SDK batch in PR #37; single/short routes unchanged** |

The AI/IEL current checkouts' relevant source and fixture bytes (5 AI and
13 IEL files), 14 quantum source/interface files and the two merged SDK
facade/manifest files were compared to the exact repository blobs before
the local runs. The existing in-process source validators and original
release-gate manifests remained in use. No private code or data tested.

## AI and IEL: exact tie in results, no demonstrated performance gain

The SDK's `Network`, `compile_purpose`, `Encoded` and `make_view` are actual
aliases of the present canonical functions/classes, not a faster replacement
planner. The existing public applications already use the guarded planner.
There is no fixed future world-action word in this evidence-selection task.
Do not adapt the SDK fixed-word method to it just because both use
recognition.

The benchmark invokes actual `covariant.adaptive_evidence.plan` on 37
synthetic contracts: ten existing registry cases, three selected grid/AI
catalogs (including blind), and 24 seeded rational catalogs. The candidate
uses the SDK exports after existing source verification and two extra SDK
source-byte checks. The AI full `recommend` comparison includes its child
process, snapshot copies, old typed release gate, original receipt binding
and actual IEL catalog planning on five requests (grid, missing, blind,
already released and conflicted source). Only a temporary IEL test copy
switches the loader; it has its own exact planner pin in the benchmark
process. The actual AI and IEL repository source files, authority boundaries,
and previously pinned manifests are not modified.

Five interleaved complete equal-output measurements, milliseconds:

| Full workload | Current direct | SDK alias candidate | Outcome |
| --- | ---: | ---: | --- |
| IEL, 37 plans | 48.946 | 51.763 | No gain |
| AI, 5 requests including child gate and planner | 1,115.130 | 1,131.499 | No demonstrated gain; timing spread |

Whole output equality includes source receipt heads, selected probes,
witnesses, status, release flags and planning diagnostics. Normal and
optimized execution also yield the same exact output digest:
AI `bba75df6222a590f38b7390b5f02c24b48e876cb21dd6f54d7f08e41d661a00e`;
IEL `9e01e87f080e046e8602502fb131c956b2b31c16835a3824fe39eb44d1242ba7`.
Three optimized timing samples show no gain either; raw [normal](planning_migration_benchmark.json)
and [optimized](planning_migration_benchmark_optimized.json) measurements
are both retained. No LLM inference/training, overall model accuracy,
Internet service, physical sensor, or ledger throughput claim. Since no
speed improvement is established, neither repository is migrated.

Reproduce using the exact pinned checkouts and all existing operator source
files, no network download or modification to those checkouts:

```sh
python3.12 -B -m sdk.planning_migration_audit --ai /path/to/ai --iel /path/to/iel --rkf . --out planning-local.json
PYTHONOPTIMIZE=1 python3.12 -OB -m sdk.planning_migration_audit --ai /path/to/ai --iel /path/to/iel --rkf . --repeats 3 --out planning-opt-local.json
```

## Quantum calculator: restricted repeat-word migration

[Quantum PR #37](https://github.com/Monty-Dabas/quantum-classical-provisional/pull/37)
contains the actual additive SDK integration, independent native exact
checks and two benchmark runs at head
`8c3ab8cd0687bf96bd9ac8ff09748cc22168abdc`.
See [complete audit and raw measurements](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/8c3ab8cd0687bf96bd9ac8ff09748cc22168abdc/native_relational_qc/SDK_BELL_BATCH.md).
The PR remains separate from the existing production single-query path
until review and CI. No blanket migration of NRQC backends.

All three arms execute the same actual ideal expectation requests for each
preparation and return the complete same legacy record: old per-record
interface, strong precompiled forward batch, and SDK fixed-word batch.
Confirming run, five interleaved samples, full setup + readout:

| Ideal Bell workload | Existing single interface | Precompiled forward batch | SDK fixed-word |
| --- | ---: | ---: | ---: |
| 1 record, 1 H/S action | 3.318 ms | 3.920 ms | 4.549 ms (refuse migration) |
| 24 records, 3 actions | 116.262 ms | 43.925 ms | 43.677 ms (tie; no SDK route) |
| 24 records, 32 actions | 301.248 ms | 67.943 ms | 54.354 ms |
| 48 records, 64 actions | 477.974 ms | 104.232 ms | 92.831 ms |

For 48 records, 288 exact native stabilizer expectation requests were
performed in each arm. Most of the 5.15x legacy-vs-SDK gain is shared
compile/plan reuse. The SDK fixed-word path is separately 1.12x faster
(10.9% lower time) versus the already-precompiled forward arm. Initial
independent series also favored the SDK on both admitted long workloads,
and the short case lost. All reports and independent native final
expectations match; normal/optimized focused tests pass four test methods.
No QPU, shot-count, physical-resource or generalized quantum advantage.
The optional SDK route uses the same all-future probe bank, new actual
acquisition for every record, and exact guarded fixed-word readout only
for the declared two-column H/S batch class; old path for other cases.

**Decision:** adopt only the scoped measured quantum SDK path; AI/IEL
remain on their existing engine interfaces. Preserve the rejected candidate
code as this offline audit, not production. This is consistent with the
[SDK performance audit](PERFORMANCE_AUDIT.md); no new engine edits and no
new certification. The repository's [patent notice](../PATENT_NOTICE.md)
and existing rights/permissions remain unchanged.
