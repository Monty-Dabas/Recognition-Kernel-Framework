# Global application upgrade II: exact adaptive evidence acquisition

30 December 2026. Additive offline planner for the existing 30 Recognition
Operations contracts across 15 domains. The original evaluator, policy, service,
database, forecasts, evidence, receipts and previous tests remain unchanged.

## Mathematical transfer

The [adaptive EMK recognition completion](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md),
[complementary memory](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/04-emk-connection/INTRINSIC_MEMORY_CALCULUS.md),
[GPIC-P10 return preservation](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/b165432c6c7538d0b63e7942828372588d555a9b/02-relational-response/NATIVE_DIRECTIONAL_RETURN_PRESERVATION.md)
and [IEL adaptive evidence](https://github.com/Monty-Dabas/IEL-Information-Entropy-Ledger/blob/c8eeb86bef3bc694617f63fdf70eca21a29811f9/covariant/DEC30_APPLICATION_UPGRADES.md)
motivate recognizing only distinctions required by a target. Here the
recognition sector is a **finite explicitly supplied scenario population**, not
a linear carrier or a physical return operator. No physical result is presumed
to hold in a new domain.

Let S be a nonempty finite set of complete candidate records, stored policy and
trusted state snapshots. The unchanged evaluator assigns a target f(s), either
its status or its complete result object. A declared probe p has possible
readings p(s) and positive integer acquisition cost c(p).

* **Exact blindness:** a bank B determines f iff every pair with unequal
  targets is separated by at least one probe in B. Indeed equal signatures
  form equivalence classes. A deterministic decoder exists precisely when f
  is constant on each class. If not, an indistinguishable pair witnesses failure.
* **Minimum fixed evidence:** the cross-target pairs form a finite universe;
  each probe covers the pairs it separates. The least cost complete cover is
  exactly the minimum cost fixed bank. The implementation enumerates all
  subsets and compares with a signature-grouping oracle in tests.
* **Adaptive recognition:** on a current sector U and unqueried bank B, stop
  at cost zero iff f is constant on U. Otherwise, a first probe p partitions U
  into nonempty fibres U_v. Its worst cost is c(p) + max_v V(U_v,B without p).
  Taking the minimum over splitting probes gives V(U,B). Induct on |B|: every
  successful decision tree has some first splitting query, and each child must
  solve its own smaller residual problem. Conversely the minimizing children
  construct an attaining tree. A nonsplitting probe cannot help because its
  outcome is known on U and its cost is positive. The adaptive optimum cannot
  exceed the fixed optimum: query the fixed bank in any order and stop early
  when possible. This is ordinary exact finite decision-tree optimization in
  recognition language, not a claim of superiority over a matched optimizer.
* **Retained discrimination:** a final status may be constant across a sector
  while complete receipts differ. Therefore action-level recognition is not
  permission to discard evidence or overwrite historical outcomes. If two
  snapshots share a current field but differ in retained history and target,
  current-field probes alone cannot determine the target. The duplicate-ID
  fixture exercises that history collision directly. No database compression
  or new physical memory law is inferred.

## Replay on the actual existing evaluator

`phase2_planner.plan` takes at most 64 scenarios and 12 hypothetical probes.
The existing contract evaluator is called on every supplied scenario; malformed
records fail closed. Predictions, probe possibilities, costs and scenario
completeness must be provided by a trusted operator. There is no API endpoint,
automatic acquisition, release path or evidence write. Hypothetical readings
are neither real observations nor supplied to the evaluator as actual values.
A result of zero cost means constant target within the given scenario set only,
not that an incomplete real record is acceptable. Real actions still require
the original gate and source authentication.

The certificate reuses every original synthetic sample and evaluates one
explicit alternative per contract, preserving the original fixtures.
All 30 status and 30 full-receipt cases have two target classes and one
distinguishing unit-cost probe; an intentionally irrelevant reference probe
creates a blind witness in every case when used alone. Compare 60 declared
unit acquisitions for acquire-all versus 30 for the minimum planner (a
deliberately simple synthetic bank, not a field saving). The exact fixed-bank
oracle agrees for every case. An eight-scenario synthetic multiplexer uses
the real sum reconciliation operator and gives fixed cost 3, adaptive worst
cost 2; the weighted control gives 7 versus 6. A status-only tie with distinct
receipts, invalid catalog, bad input and no-release controls are exercised.
The independent tree walk verifies each predicted leaf and cost.

Run from the repository root:

    python -B -m unittest applications.recognition_ops.test_contracts applications.recognition_ops.test_phase2_planner
    python -OB -m unittest applications.recognition_ops.test_contracts applications.recognition_ops.test_phase2_planner
    python -B -m applications.recognition_ops.test_phase2_planner

[Exact replay output](PHASE2_CERTIFICATE.json).

## Domain-specific adoption gates

All 30 existing contracts are covered by this offline compatibility layer.
Use the existing [global development backlog](GLOBAL_DEVELOPMENT.md) for
domain sources and matched field baselines. Prioritize battery, thermodynamics,
atomic and materials response with actual calibrated, frozen datasets; then
cryptography, IoT, assurance-ledger, biotech and ATHENA with their own trusted
interfaces. None of those separate repositories is changed by this adapter.
The planner does not improve forecasts, replace cryptographic checks, select
medical interventions or control infrastructure. A field pilot must establish
scenario coverage, acquisition costs, timestamps, uncertainty, safety and
independent labels before measuring benefit. Matched conventional decision
trees can attain the same exact optimum; no general speed or predictive
advantage is claimed.
