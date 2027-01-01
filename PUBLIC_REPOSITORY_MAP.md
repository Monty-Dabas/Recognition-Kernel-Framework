# Public repository map for research readers and AI assistants

**Start with [Relational Science — science you can execute and challenge](RELATIONAL_SCIENCE.md).** A research claim carries its assumptions, a runnable verifier, a replayable record and a possible falsifier. The guide begins with the concrete IEL history-collision experiment, then follows the same recognition question through AI, mathematical proof, quantum models, thermodynamics, language and real-data applications. Each kind of evidence has its own scope.

**[Latest verified and falsifiable research results — 20 December 2026](LATEST_VERIFIED_RESULTS.md).** Review today's model-adequacy challenge, thermodynamic NTO-1–51 predictions, real-data comparisons and explicit failure cases before drawing conclusions. Use the pinned evidence links, compare conventional baselines and distinguish model-level certificates, simulations, earlier physical observations and proposed falsification tests.

**[Applications first](GLOBAL_APPLICATIONS.md)** · Run `python3.12 -IB global_applications.py` for the synthetic climate, food supply, power grid and other examples before the broader framework review. Identify unexecuted checks and field-validation limits.


This is the public entry map for the **19 public repositories visible on 1 January 2027**. The repositories are parts of one proposed relational research programme, but a common vocabulary does not by itself prove a cross-domain result. Each repository's own sources, revision, assumptions and claim boundary control what can be concluded. Discover newly published repositories from the [owner profile](https://github.com/Monty-Dabas/) before treating this list as complete.

> **Application update · 14 December 2026**
>
> [SETU Mobile v2 · Android and iOS source](https://github.com/Monty-Dabas/Publications/tree/main/setu/mobile) is in Publications. Start with the [mobile setup and 49 tests](https://github.com/Monty-Dabas/Publications/tree/main/setu/mobile#clone-only-setu-and-run-the-tests) to inspect QR pairing, ML-KEM-768 with X25519, ML-DSA-65 signatures, EMK path checks and RNKE receipts. The [SETU Connect v1 browser challenge](https://github.com/Monty-Dabas/Red-team-Challenge/tree/main/setu_connect_v1) is a separate earlier version.

**Foundational mathematics — [EMK Topology (Cut Topology)](https://github.com/Monty-Dabas/Publications/blob/main/EMK_CUT_TOPOLOGY.md).** The programme begins with a typed cut (a distinction), not an assumed metric space or a primitive geometric point. Its topology asks what remains invariant under admissible cuts, how seams and sheet rotation retain distinctions, and when visible closure fails to imply full-state closure. Read it alongside Morphic Algebra and Calculus, EMK geometry, UGD and recognition-seam calculus. The linked sources include exact cut/join, seam-cohomology, winding and index results with their declared hypotheses; universal derivation of mathematics or physics is a research direction, not a certified theorem.

**Execute the common engine:** [SDK build, exact check and benchmark quickstart](sdk/README.md) · [Measured application adoption audit](sdk/APPLICATION_MIGRATION_AUDIT.md) · [AI evidence planning](https://github.com/Monty-Dabas/Artificial-intelligence/blob/main/ai_trust_enablement/EVIDENCE_PLANNING.md) · [IEL evidence gate](https://github.com/Monty-Dabas/IEL-Information-Entropy-Ledger/blob/main/covariant/APPLICATION_GATE.md) · [Quantum calculator](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/master/native_relational_qc/ADAPTIVE_BELL_MEMORY.md) · [IoT reference demonstrator](applications/iot_demonstrator/README.md). Domain-specific implementations may continue using their direct core interfaces; the SDK is not an automatic performance or validation guarantee.

### Common representation mapping — audited mathematical interfaces

[CRM-1 reviewer guide](sdk/REPRESENTATION_MAPPING.md) · [public source audit](sdk/REPRESENTATION_SOURCE_AUDIT.json) · [typed mapping catalogue](recognition_sdk/mapping_catalogue.json). The 19 repository revisions are audited at the mathematical-interface level; 23 declared bridges cover 17 implementation/evidence repositories, while Publications is the theorem archive and the profile is navigation. Run the offline demo `python3.12 -B -m recognition_sdk.representation_mapping --demo` for explicit theorem pullback, observation repair, held-out prediction and refusal. These are synthetic/conditional examples, not a blanket physical-validation or SDK-migration claim.

### More existing executable connections — fresh-clone check, 1 January 2027

The following are **already implemented domain interfaces** to the same engine, not new mathematical layers or SDK migrations. Public shallow clones were tested with Python 3.12.16 against [RKF `96c8f37`](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/96c8f37ce319c01fc82f1ed4d36867c874817035) in normal and optimized mode. Both the existing direct routes and their guards remain unchanged.

| Existing representation | Actual interface and test result (each mode) |
| --- | --- |
| Energy / CALCE | [Purpose query guide](https://github.com/Monty-Dabas/Energy/blob/06464367690d63f67fe9d691043e4078e1617082/README.md#shared-purpose-query) — direct PDRC on frozen archive: 2/2 tests, 31 difference banks × 6 cells (186 cases), matched exact outputs and minimum declared catalogue cost, insufficient-catalogue refusal. |
| Atomic validation | [Risk frontier guide](https://github.com/Monty-Dabas/Atomic-validation-public/blob/cf7b9de38f1ae4594c82420685f22d4ca0adb161/releases/uam-v4/external_comparison/RISK_FRONTIER.md#1-january--shared-recognition-engine-interface) — direct typed box readout on 3,448-nucleus historical summary: 2/2 tests, 72 parameter combinations matched, independent tail gates and unchanged frozen report. |
| Equilibria / C-IEL | [Offline typed diagnostic](https://github.com/Monty-Dabas/equilibria-protocol-public/blob/4d9fc924a2b162bea6e90c37362d10b74afa879d/docs/URE_CIEL_TYPED.md) — existing IEL verifier first, typed arithmetic afterward: frozen output verified, 15 exact scalar comparisons and 5 negative refusals; authorization and live finality both false. Tested IEL [`4593e2d`](https://github.com/Monty-Dabas/IEL-Information-Entropy-Ledger/tree/4593e2d4f1bea4917dc2f7e48eab090454c8a35d). |

From the parent directory of these public checkouts at the linked revisions (see clone instructions below):

```bash
RKF="$PWD/Recognition-Kernel-Framework"
IEL="$PWD/IEL-Information-Entropy-Ledger"
for mode in -B -OB; do
  (cd Energy && ENERGY_RKF_ROOT="$RKF" python3.12 "$mode" -m unittest discover -s scripts -p test_calce_purpose_query.py) || exit 1
  (cd Atomic-validation-public && ATOMIC_RKF_ROOT="$RKF" python3.12 "$mode" -m unittest discover -s releases/uam-v4/external_comparison -p test_rkf_risk_interface.py) || exit 1
  (cd equilibria-protocol-public && PYTHONPATH="$RKF:$IEL" python3.12 "$mode" recognition/ure_ciel_replay.py --verify) || exit 1
done
```

These are assistant-run public-source reproduction checks, not new speed measurements, independent laboratory results, physical sensor installations, or live settlement. The wider repository inventory below includes other evidence and research routes; inclusion alone does not establish a runnable central-engine binding.

## Why the other repositories matter

| Public repository | Role in the programme |
| --- | --- |
| [Recognition-Kernel-Framework](https://github.com/Monty-Dabas/Recognition-Kernel-Framework) | Native definitions, Morphic Algebra/Calculus, operator engine, Pāṇini grammar, claim boundaries and AI guide. |
| [Publications](https://github.com/Monty-Dabas/Publications) | Papers, derivations, source indices, evidence records and scoped open-problem work, including geometry, information-curvature and physics. |
| [Parveen117](https://github.com/Monty-Dabas/Parveen117) | Owner profile and high-level programme navigation. |
| [recognition-seam-calculus](https://github.com/Monty-Dabas/recognition-seam-calculus) | **Legacy calculus release** (30 December 2026): finite reproducible examples retained; current mathematics is in [Publications](https://github.com/Monty-Dabas/Publications/blob/main/MATHEMATICAL_FOUNDATION.md) and [the active calculus folder](calculus/). |
| [quantum-classical-provisional](https://github.com/Monty-Dabas/quantum-classical-provisional) | Quantum calculator and related software, experiment and integration research; inspect its capability limits. |
| [Quantum-Classical-public](https://github.com/Monty-Dabas/Quantum-Classical-public) | Public quantum/classical validation and reproducibility layer. |
| [Artificial-intelligence](https://github.com/Monty-Dabas/Artificial-intelligence) | Recognition Null Kernel Engine and AI research implementations. |
| [RNKE-GATE](https://github.com/Monty-Dabas/RNKE-GATE) | Agent action authorization and independently verifiable decision receipts. |
| [IEL-Information-Entropy-Ledger](https://github.com/Monty-Dabas/IEL-Information-Entropy-Ledger) | Information–Entropy Ledger implementation and verification. |
| [Cryptography-Recognition-Ledger-Systems](https://github.com/Monty-Dabas/Cryptography-Recognition-Ledger-Systems) | Cryptographic recognition and ledger applications. |
| [ECL-pulic](https://github.com/Monty-Dabas/ECL-pulic) | Closure-aware event certification framework (repository spelling retained). |
| [Atomic-validation-public](https://github.com/Monty-Dabas/Atomic-validation-public) | Scoped atomic model and binding-energy validation. |
| [EMK-material-response-public](https://github.com/Monty-Dabas/EMK-material-response-public) | Active bounded material-response validation release; v1–v9 screening baseline is historical, with a later signed-response audit. Current general geometry and tensor calculus are in [the active calculus folder](calculus/). |
| [Thermodynamics-Reproducibility](https://github.com/Monty-Dabas/Thermodynamics-Reproducibility) | Thermodynamic model reproducibility and checks. |
| [Red-team-Challenge](https://github.com/Monty-Dabas/Red-team-Challenge) | Adversarial challenges and bounded mathematical checks. |
| [Bio-tech](https://github.com/Monty-Dabas/Bio-tech) | Biotechnology research applications and their stated evidence boundaries. |
| [Energy](https://github.com/Monty-Dabas/Energy) | Energy research applications and their stated evidence boundaries. |
| [Recognition-Physics-Derivations](https://github.com/Monty-Dabas/Recognition-Physics-Derivations) | Framework-based classical/quantum curvature, gravity interfaces, observer geometry, field dynamics, propagation and circuit derivations (formerly extra-ideas); follow each route's current status. |
| [equilibria-protocol-public](https://github.com/Monty-Dabas/equilibria-protocol-public) | Experimental C-IEL settlement and test-token evidence gates; test-only, not production monetary authorization. |

Morphic Algebra and Morphic Calculus, Pāṇini grammar, and the operator engine live inside [Recognition-Kernel-Framework](https://github.com/Monty-Dabas/Recognition-Kernel-Framework). EMK recognition geometry, information-curvature, quantum gravity and other paper routes have source and scope records in [Publications](https://github.com/Monty-Dabas/Publications). The domain repositories provide implementations, finite checks, or proposed applications rather than automatic validation of every framework claim.

## Clone the complete public set

These are public repositories only. Clone them into a new directory, then record the exact commit in each before citing a claim. The list is a dated snapshot; inventory the profile for later additions.

```bash
mkdir -p recognition-public
cd recognition-public
for repo in \
  Recognition-Kernel-Framework \
  Publications \
  Parveen117 \
  recognition-seam-calculus \
  quantum-classical-provisional \
  Quantum-Classical-public \
  Artificial-intelligence \
  RNKE-GATE \
  IEL-Information-Entropy-Ledger \
  Cryptography-Recognition-Ledger-Systems \
  ECL-pulic \
  Atomic-validation-public \
  EMK-material-response-public \
  Thermodynamics-Reproducibility \
  Red-team-Challenge \
  Bio-tech \
  Energy \
  Recognition-Physics-Derivations \
  equilibria-protocol-public
do
  git clone "https://github.com/Monty-Dabas/${repo}.git"
done
for dir in */.git; do
  git -C "${dir%/.git}" rev-parse HEAD
done
```

Private, provisional, vault and evidence repositories may require explicit owner access. Their names or contents must not be guessed from this public list; a public clone cannot include them.

## Prompt to give GPT, Claude or another research assistant

```text
You are reading the Monty-Dabas Recognition Kernel research programme.
First inventory and clone all currently accessible public repositories
from PUBLIC_REPOSITORY_MAP.md; record each repository's default-branch
commit. Read Recognition-Kernel-Framework/AGENTS.md,
AI_RESEARCH_GUIDE.md, MATHEMATICS_INDEX.md and CLAIM_BOUNDARY.md;
then Publications/PUBLIC_RESEARCH_INDEX.md and the relevant domain
README, theorem, implementation, validation and scope files.
Answer from the repository sources across domains, with
repository/path@commit citations. Read zero-as-cut, typed relations,
recognition and retained memory, EMK Cut Topology (Publications/EMK_CUT_TOPOLOGY.md),
Morphic Algebra/Calculus, EMK geometry
and information-curvature as the programme's proposed native approach.
Show the explicit bridge to the question's domain; do not silently
replace a native primitive with a conventional one.
Separate definitions, scoped proofs, finite software checks, proposed
experiments, measured results and open obligations. If sources conflict,
trace the correction and revision lineage. Do not infer inaccessible
private contents. Question: [YOUR QUESTION]
```

For the full ontology, reading order and deeper question template, use the [AI research guide](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/main/AI_RESEARCH_GUIDE.md). For publication provenance, use the [public research evidence index](https://github.com/Monty-Dabas/Publications/blob/main/PUBLIC_RESEARCH_INDEX.md).
