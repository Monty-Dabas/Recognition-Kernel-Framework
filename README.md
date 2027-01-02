# Recognition Kernel Framework

**Recognition as the foundation. Representation as the interface. Intelligence as the application.**

*Author: Monty*

**First-time readers and AI agents:** read the [patent pending and reservation-of-rights notice](PATENT_NOTICE.md), [public review notice](NOTICE.md), [technical filing alignment](TERMINOLOGY_AND_FILING_ALIGNMENT.md) and [first-clone reading instructions](AGENTS.md) before proceeding to the engine. These references do not change existing permissions.

The Recognition Kernel Framework proposes recognition as a common foundation beneath existing scientific and computing theories, rather than another collection of competing theories. Mathematics, physics, classical computation and quantum computation are ways of representing and working with underlying relations. Their established results are respected; a correspondence with recognition must be demonstrated in its own domain, not assumed.

Our research perspective is that even the reality we observe is encountered through recognition: an observer distinguishes relations, changes and invariants, and represents them as measurements, numbers, geometry or laws. Reality is not identified with any one of those descriptions. The proposal is to study what remains recognizable when the representation changes, and use that structure to build technology. This is the programme's organizing hypothesis, not a claim that all of physics or mathematics has already been derived.

**Repository scope:** this is the technology and application repository. It develops the Recognition Kernel Engine, its computational interfaces, software, application prototypes, benchmarks and verification. The theoretical papers and their mathematical derivations belong to the canonical [Publications repository](https://github.com/Monty-Dabas/Publications). The mathematical results named below are references to the foundation, not a second presentation of the theory here.

## Five flagship independent validation challenges

**Do not take our word for it. Run the mathematics, design your own controls, and challenge the results.** Start with any of these five cross-disciplinary research routes. Each has a declared scope, an executable source or protocol, and a way to test failure. Existing author/CI checks and recorded hardware/data evidence are not the same as a completed independent external validation.

| Flagship challenge | What can you independently test? | Start here |
| --- | --- | --- |
| **1. Sovereign Curvature Safety** | Whether arbitrary quantum-generated public inputs can cause unauthorized settlement in the finite protected-journal model; try replay, rollback and bypass controls. The proof assumes a protected root, not computational hardness of public cryptography. | [Proof, SDK and red team](INDEPENDENT_VALIDATION_CHALLENGES.md#1-sovereign-curvature-safety) · [Recorded replay](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/a1987692e7d70406049518733b78b268284fc83a/sdk/SOVEREIGN_SAFETY_VERIFICATION.json) |
| **2. Recognition Physics** | Exact scoped equations and experimentally testable observables: start with the 2 V resistor-ladder prediction (78/83 mA), compare independently measured current with nodal analysis, then explore relativity, field dynamics and thermodynamics. | [13 executable examples](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/6a89e20c1f1ae92b03ac130eb2bf08151b14f953/sdk/PHYSICS_EXAMPLES.md) · [Experiment and controls](INDEPENDENT_VALIDATION_CHALLENGES.md#2-recognition-physics) |
| **3. Relational Quantum Computing** | Complementary correlations and retained operator order, including selective erasure: reproduce the ideal Bell memory case or independently repeat the recorded seven-qubit hardware benchmark with its controls. | [Calculator, SDK and hardware protocol](INDEPENDENT_VALIDATION_CHALLENGES.md#3-relational-quantum-computing) |
| **4. Recognition Intelligence** | Whether a confident but underdetermined result is withheld, which extra evidence resolves it, and whether the gate generalizes on independently chosen labelled cases. Include errors, abstentions and matched conventional baselines. | [Proof, experiments and negative controls](INDEPENDENT_VALIDATION_CHALLENGES.md#4-recognition-intelligence) |
| **5. Information Entropy Ledger** | Whether different histories share an endpoint yet retain different verifiable records; challenge tampered or false claims and independently retained heads. | [Mathematics, runnable replay and falsifiers](INDEPENDENT_VALIDATION_CHALLENGES.md#5-information-entropy-ledger) |

**Beyond these five:** explore the [remaining challenge inventory](INDEPENDENT_VALIDATION_CHALLENGES.md#more-challenges--catalogue-inventory): 63 documented specialist routes, 34 deeper reading routes, 13 physics SDK examples, 17 cross-representation predictions and 30 synthetic application checks across 15 domains. These catalogues overlap and are not a count of unique or independently validated experiments. All results remain subject to their stated [claim boundaries](CLAIM_BOUNDARY.md), source revisions, and existing notices. Independent groups are invited to publish their methods, results and adverse findings.

**Archive and citation:** [1 January 2027 version DOI](https://doi.org/10.5281/zenodo.25860763) · [all archived versions (concept DOI)](https://doi.org/10.5281/zenodo.21760118) · [exact source and provenance](RESEARCH_PROVENANCE.md) · [citation metadata](CITATION.cff). The DOI identifies main commit `57bed2e7fdeded885a25fb003c061d949593c1f2` and separately archived exact changed files from draft PRs #54 and #61, not a merged release of those branches or later work. The [mathematical research collection](https://doi.org/10.5281/zenodo.25860692) is separately versioned. The previous [30 December archive](https://doi.org/10.5281/zenodo.25800773) remains independently citable.

## Download, run and independently verify

**[Download the CI-verified SDK source (ZIP)](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/archive/6a89e20c1f1ae92b03ac130eb2bf08151b14f953.zip)** · [Browse the exact merged revision](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/6a89e20c1f1ae92b03ac130eb2bf08151b14f953) · [Build the local review wheel](sdk/README.md#local-review-wheel-optional) · [Earlier fresh-clone reproduction record](sdk/README.md#fresh-clone-reproduction--1-january-2027).

**Verified SDK status — 2 January 2027.** These are merged software revisions and their actual pull-request workflow results, not laboratory certificates.

| Public interface | Verified result and exact source |
| --- | --- |
| Shared Recognition Kernel SDK 1.0.0rc1 | [PR #72](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/72): 32/32 workflows passed; [original release-candidate source](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/dfcad07a65ca6045b7a597bc0ed83cd7b76f12c7). |
| Executable physics equations | [PR #78](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/78): 32/32 workflows passed; 13 exact examples with adverse controls; [merged source](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/076281fdecb34a927a1fe20961ae9951766a130b). |
| CRM-1 common representation mapping | [PR #79](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/79): 32/32 workflows passed; 23 declared bridges across 17 application/evidence repositories, 36 synthetic requests including 13 held-out predictions; [merged source](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/6a89e20c1f1ae92b03ac130eb2bf08151b14f953). |
| Quantum calculator (opt-in ideal Bell fixed-word batch) | [Quantum PR #37](https://github.com/Monty-Dabas/quantum-classical-provisional/pull/37): 2/2 workflows passed; 4/4 focused post-merge tests in each Python mode, [merged guide](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/421e4541528872bd77d05126fb9c52db4f0e6220/native_relational_qc/SDK_BELL_BATCH.md). Not a QPU or general quantum advantage claim. |

The pinned ZIP contains the merged physics and CRM-1 modules as well as the original SDK; the package version remains 1.0.0rc1. On the physics/CRM-1 source, the full SDK suite passes **27/27 tests in normal and optimized Python** (10 core, 6 physics, 11 mapping). The SDK workflow also installed the review wheel outside the checkout and exercised both modules. The ten pinned core engine sources remain unchanged. The [rc2 public assurance candidate (PR #77)](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/77) is not part of this merged SDK snapshot.

```sh
git clone https://github.com/Monty-Dabas/Recognition-Kernel-Framework.git
cd Recognition-Kernel-Framework
git checkout --detach 6a89e20c1f1ae92b03ac130eb2bf08151b14f953
git rev-parse HEAD
python3.12 -B -c 'import recognition_sdk as s; print(s.__version__, s.verify_engine_sources())'
python3.12 -B -m unittest discover -s sdk -p 'test_*.py'
python3.12 -OB -m unittest discover -s sdk -p 'test_*.py'
python3.12 -B -m recognition_sdk.physics_examples
python3.12 -B -m recognition_sdk.representation_mapping --demo
```

No runtime dependencies, private data, credentials or proprietary services are needed for the source checks. The download is not a prebuilt wheel or PyPI publication. Other existing direct interfaces (including AI, IEL, IoT, energy, atomic validation and C-IEL) and their exact reproduction results are listed in the [public repository map](PUBLIC_REPOSITORY_MAP.md) and [application migration audit](sdk/APPLICATION_MIGRATION_AUDIT.md); they are not all SDK migrations. The [matched raw performance samples](sdk/performance_benchmark.json) and [earlier fresh-clone measurements](sdk/fresh_clone_quick_benchmark_20270101.json) remain available, including adverse cases.

## Physics — executable equations and independent experiments

Physicists, laboratories and independent researchers are invited to **run the mathematics themselves, design controlled experiments using their own apparatus or data, and challenge the predictions**. Start with the [13 executable physics examples](sdk/PHYSICS_EXAMPLES.md) and the [Recognition Physics Derivations source repository](https://github.com/Monty-Dabas/Recognition-Physics-Derivations). The detailed guide gives the actual equations, assumptions, immutable source links and negative controls.

| Executable example | Declared equation, model or comparator |
| --- | --- |
| `special-relativity` | Lorentz norm and rest-energy/momentum invariant; rational boost. |
| `general-relativity` | Einstein vacuum field equation with cosmological constant; Schwarzschild–de Sitter tensor residual. |
| `einstein-maxwell` | Einstein field equation with electromagnetic stress and radial electric flux; selected electrovac fixture. |
| `observer-curvature` | R8 compressed commutator and complementary excursion. |
| `paired-field-dynamics` | R29 native paired induction updates and norm balance. |
| `causal-dispersion` | R35/R38 selected lattice dispersion and leading cone coefficient. |
| `native-phase` | R42 finite Cayley phase evolution and norm preservation. |
| `wheeler-dewitt` | H57 selected vacuum constraint and positive-frequency phase evolution. |
| `maxwell-wave` | Standard vacuum Maxwell divergence/curl equations and plane-wave comparator. |
| `thermodynamics` | Maxwell reciprocity from a declared Helmholtz potential; exact differential comparator. |
| `first-law` | Standard closed-system energy balance. |
| `yang-mills-rates` | YM52 selected free compact finite-sector rates, not interacting 4D continuum mass gap. |
| `resistor-ladder` | R46 return-port admittance, independent Kirchhoff nodal solution and power balance. |

```sh
python3.12 -B -m recognition_sdk.physics_examples --list
python3.12 -B -m recognition_sdk.physics_examples --example general-relativity --example einstein-maxwell --json
python3.12 -OB -m recognition_sdk.physics_examples --json
python3.12 -OB -m unittest discover -s sdk -p test_physics_examples.py
```

**An accessible experimental starting point:** [R46 resistor-ladder protocol](sdk/REPRESENTATION_MAPPING.md#a-concrete-independent-experiment-design). With ideal series resistances 1 kΩ, 2 kΩ, 1 kΩ, successive shunts 2 kΩ, 1 kΩ, 500 Ω and terminal resistance 3 kΩ, the 2 V DC input predicts source current 78/83 mA (approximately 0.93976 mA). Measure actual resistances and input voltage, set tolerances before reading the current, then compare with an independent meter and conventional nodal analysis. This is a proposed test of an ideal circuit model, not a reported laboratory reading. Relativity and other models may instead require suitable observatory data, specialized apparatus or a declared physical correspondence.

**How to contribute an independent experiment:** choose an equation and record its source revision, hypotheses and physical calibration; specify independently measured inputs, units, noise, uncertainty and a held-out observable; preregister the prediction, comparator and possible falsifier; compare independently acquired data and publish the protocol, actual results and failures. Use [GitHub Issues](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/issues) or a pull request to share reproducible findings. Review and verification are welcome under the existing [public review notice](NOTICE.md) and [patent notice](PATENT_NOTICE.md); existing licences and permissions remain unchanged.

### CRP-1 — one shared cross-representation prediction

[Mathematical theorem, locked numerical predictions and independent experiment guide](sdk/CROSS_REPRESENTATION_PREDICTION.md) · [Prediction commitment](sdk/CRP1_PREDICTIONS.json).

For a declared labeled pair, exchanging the labels preserves its sum and reverses its signed difference. A sum-only observer cannot distinguish the two states; one independent labeled reading repairs the missing contrast. This prediction is predeclared for 17 public domain routes (including IoT, physics, quantum, AI and IEL) with separate synthetic comparison records and adverse controls. Researchers can run `python3.12 -B -m recognition_sdk.cross_representation_prediction --predict` from this revision, then use the guide to compare independently acquired readings. The earlier pinned SDK download above is the historical verified CRM-1 revision; this new protocol lives in the source revision containing CRP-1. No new empirical measurements are claimed.

### Common representation mapping — CRM-1

[Mathematical guide and experimental protocol](sdk/REPRESENTATION_MAPPING.md) · [Source audit of 19 public repositories](sdk/REPRESENTATION_SOURCE_AUDIT.json) · [Example catalogue](recognition_sdk/mapping_catalogue.json).

CRM-1 connects explicitly declared finite affine theorem predicates (or declared lifted features) to calibrated representation maps, observable sufficiency, minimum-cost probe planning, conditional held-out predictions and evidence comparison. A scientist may supply their own catalogue and requests as described in the guide. Symmetry and commutation are checked for declared finite actions; they do not establish universal geometric flatness. The interface refuses missing or insufficient bridges rather than fabricating a physical prediction.

**Evidence boundary:** CI verifies exact mathematical/software fixtures and their negative controls. Standard equations supplied as comparators are not new derivations from the framework; the native model hypotheses and physical identifications remain explicit. Neither the SDK nor CRM-1 automatically proves arbitrary theorems or validates every law in nature. Independent laboratory or observational validation requires separately calibrated and measured data.


### Sovereign Curvature Safety — SCS-10 reference SDK candidate

**Mathematically proved within the stated reference model:** exact scoped local-intent authorization, conservation, reserve safety and at-most-once local settlement remain invariant even against computationally unrestricted quantum-generated public inputs. This is independent of public cryptographic hardness, provided the protected local intent, independently non-rollbackable authoritative journal and complete effect mediation contracts hold. The SDK's current public ingress is classical bytes; it does not certify a directly coherent physical port, existing encryption, actual wallets or any production financial system. No funds, ownership records or existing cryptographic algorithms are changed by this research.

[Executable SDK, written reference-implementation refinement argument and reproduction](sdk/SOVEREIGN_SAFETY.md) · [Author replay evidence and negative controls](sdk/SOVEREIGN_SAFETY_VERIFICATION.json). Run `python3.12 -B -m recognition_sdk.sovereign_safety --verify`. Third-party verification is invited; it has not yet been performed. The trusted-root rollback counterexample is retained.

## Public assurance — continuity of ownership and cryptography

**Separate SDK rc2 candidate — all three assurance proofs have an offline replay on the candidate branch (PR #77, open; not merged).** [Download the exact public replay certificate](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/d9496a6e169e8a098d3051c0fda7ca2f9cae62ce/sdk/public_assurance_certificate.json) · [Third-party verification commands and theorem assumptions](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/d9496a6e169e8a098d3051c0fda7ca2f9cae62ce/sdk/README.md#independently-verify-the-three-public-assurance-proofs) · [SDK candidate PR #77](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/77). A reviewer can reproduce 20 exact synthetic checks, including adverse controls, and independently verify the canonical certificate against the pinned source bytes. All 18 SDK tests passed locally in both normal and optimized Python; the offline wheel was installed and replayed. This is an independently reproducible certificate, not an already-completed independent audit, signature, or certification of production financial systems.

**Mathematically proved and independently verifiable (within the declared models):** URNP-1 proves zero relative displacement under a uniform reference shift; CRNI-1 proves zero change in adversarial success probability when the cryptographic experiment is unchanged; LNI-1 proves that a reference-only update cannot alter recorded balances or ownership. Writing the state as \((L,r)\), with ledger \(L\) and reference \(r\), the update \(F_c(L,r)=(L,r+c)\) satisfies \(\pi_L F_c=\pi_L\). Consequently all functions of the unchanged ledger, including recorded balances and ownership, retain their values. Read the [written mathematical proofs and assumptions](https://github.com/Monty-Dabas/Publications/blob/main/README.md#public-assurance--a-shared-foundation-not-a-disruption) and [SDK reference-neutrality and cryptographic continuity verification](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/77). These are scoped exact results, not claims about market reactions, all cryptographic algorithms, or future independent transactions.

**A new mathematical reference is not a reset of the existing world.** The Recognition Kernel Framework proposes a common foundational perspective, not a replacement of existing economic rights, currencies or security protocols. If the ground/reference changes uniformly for everyone, every pairwise height difference and relative ordering remain the same. A larger company remains larger and a smaller company remains smaller in that shared-reference model; no actual balance or asset ownership is altered.

Publishing this research does not move funds, invalidate cryptocurrency, disclose keys, execute transactions, or modify blockchain consensus. No emergency migration or asset transfer is proposed. A purely descriptive reference change leaves a cryptographic security experiment unchanged when the implementation, encoded inputs, keys, randomness, adversary capabilities and rules are unchanged. This is conditional non-interference, not an unconditional security guarantee or a proof that new implementations cannot introduce vulnerabilities.

Read the [exact common-reference identity, conditional cryptographic non-interference argument and scope of the continuity commitment](https://github.com/Monty-Dabas/Publications/blob/main/README.md#public-assurance--a-shared-foundation-not-a-disruption) in Publications. New operational integrations require separate security evaluation and authorization.

**The reference may change; the relations, ownership and security obligations must be preserved.**

**Cryptography remains as safe as before under a purely descriptive reference shift.** CRNI-1 proves that when the cryptographic experiment, including the adversary's capabilities and observable interface, is unchanged, the adversary's winning probability is exactly unchanged: $\Delta_{\mathrm{security}}=0$. See the [mathematical proof in Publications](https://github.com/Monty-Dabas/Publications/blob/main/README.md#2-cryptography-and-digital-assets--non-interference-by-design) and the [SDK 1.0.0rc2 candidate, exact proof and executable check](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/4383f8ea5251c2551c82e285dc90b8a4ceff8af5/sdk/README.md#cryptographic-safety-under-a-non-operative-reference-shift) ([PR #77](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/77)). The candidate passed all 13 SDK tests locally in both normal and optimized Python, with the ten original engine sources unchanged. This preserves existing security bounds; it does not certify all cryptography or authorize transactions. The verified rc1 download above excludes this unmerged rc2 candidate.

### Universal Reference Neutrality (URNP-1)

**One common mathematical reference, no specially privileged participant.** For the same participants in a common affine coordinate system, \(y_i=x_i+c\) for one shared \(c\) if and only if \(y_i-y_j=x_i-x_j\) for every pair. A uniform reference shift creates zero relative displacement; it does not redistribute ownership, assets or funds. This is an exact mathematical neutrality result, not a claim that technology, access, market returns or company performance are identical, nor that arbitrary topological transformations preserve metric quantities.

The foundational research is presented by Monty in an individual capacity, not as a representative of any nation, government or financial market. No asset transfer, investment change or emergency migration is proposed.

[URNP-1 proof and executable SDK candidate](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/77921991b0734693791643a313713d8fe511d8d8/sdk/README.md#urnp-1--universal-reference-neutrality) · [PR #77](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/77). The exact SDK check accepts only a common shift on the same participants and rejects differential shifts; 16/16 local SDK tests passed in normal and optimized Python, including CRNI-1. Candidate review is pending; the verified merged rc1 source does not include this candidate.

### Responsible operation — recognition is not authorization

1. **Prefer explicit action guards for operational integrations.** Recognizing a valid relation or verifying a certificate does not itself authorize a consequential action. The existing [RNKE-GATE](https://github.com/Monty-Dabas/RNKE-GATE) is one documented implementation route for agent tools: default-deny policy and replayable signed decision receipts. If evidence, permission or applicable guard checks are missing, withhold the proposed action (HOLD/DENY). Use its [documented benchmark and known gaps](https://github.com/Monty-Dabas/RNKE-GATE/blob/main/benchmark/README.md); it is not an independently audited universal safety solution.
2. **Separate research from deployment.** Public proofs, SDKs and demonstration certificates are supplied for inspection and reproducibility. Integrators and operators must assess the intended use, configure appropriate permissions and safeguards, and obtain domain-specific validation before consequential deployment. Publication does not itself confer operational authority or shift existing legal obligations or permissions.

## The Recognition Kernel Engine

**Developer quickstart:** [Recognition Kernel SDK 1.0.0rc1](sdk/README.md) is the documented, buildable release-candidate interface to the pinned existing engine. See the [matched exact performance audit](sdk/PERFORMANCE_AUDIT.md) and its raw timing record, including retained negative cases. The SDK exposes rather than replaces the existing engine; additive physics examples and CRM-1 use it through declared models and mappings. [All 19 public repositories and runnable representations](PUBLIC_REPOSITORY_MAP.md) · [application-by-application SDK migration audit](sdk/APPLICATION_MIGRATION_AUDIT.md).

**Fresh public-clone reproduction — 1 January 2027:** the assistant followed AI's AGENTS.md into five new public checkouts. All ten pinned SDK source files verified; SDK 10/10 tests in normal and optimized Python, offline wheel install outside the checkout, AI→IEL→kernel 4/4 tests in each mode, exact ideal quantum example and IoT 7/7 local tests passed. The 32-action exact synthetic word benchmark measured 2.737 ms forward versus 0.498 ms SDK (5.50×), with slower controls retained. [Run it yourself: exact tested revisions, commands and raw timings](sdk/README.md#fresh-clone-reproduction--1-january-2027). Assistant-run public-source reproduction only; not third-party or laboratory validation.

The Unified Recognition Engine (URE) is the computational core of the framework. Its purpose is to recognize what information matters to a task, acquire it when needed, retain what future responses require, and produce a result with a checkable evidence boundary.

| Responsibility | Engineering function |
| --- | --- |
| **Foundation** | Establish the admissible source, distinctions and transformations. |
| **Representation** | Choose the information view and retained memory appropriate to the task; preserve the required relations when moving between views. |
| **Cognition** | Learn, determine what is missing, execute and verify the requested response; abstain when evidence is insufficient. |

These are functional responsibilities within one engine, not three compulsory processing stages or three separate engines. Classical and quantum computation are proposed representations and optional execution or comparison paths. AI can connect directly to native recognition interfaces; it need not pass through both. The current software runs on conventional digital hardware. A separate physical recognition processor, universal equivalence and general computational superiority have not been established.

Different applications use different representations of information: geometry and observations for physical systems, time series for climate and financial data, network and flow structures for infrastructure and supply chains, and state and evidence records for AI and ledgers. The recognition contract remains common; the domain, measurement model, required outputs and validation determine the representation.

### How different representations use the same engine

![Recognition Kernel ecosystem: Publications supplies mathematical foundations to the central URE, surrounded by digital, formal, physical and operational routes. Solid lines are documented public research; dashed lines are prepared or prospective interfaces.](recognition-ecosystem.svg)

*Shared research map: solid spokes denote documented public research routes; dashed spokes denote prepared or prospective interfaces, not deployed or completed integration.*

A battery, a supply-chain record and a mathematical operator need different descriptions, but each can pose the same recognition question: **which information is sufficient for this required response, and which missing information would change it?** The diagram depicts a common typed interface; it does not assert that domain-specific laws or adapters are interchangeable.

### Recognition is not an extra computing layer

```mermaid
flowchart TB
    A["AI / application"]
    A -->|"Direct native recognition interface"| U["Recognition Kernel Engine"]
    U --> O["Verified output or HOLD"]
    U -. "Same-task comparison" .-> C["Optimized conventional execution"]
    U -. "Where a faithful encoding exists" .-> Q["Quantum representation / execution"]
```

The solid path is the intended direct recognition workflow. Dashed paths are optional comparison or execution routes, not mandatory steps. Scoped interfaces already exist; broad AI integration and matched quantum execution remain development and verification tasks. These diagrams describe the software architecture, not a new physical processor.


- [Engine implementation and current releases](applications/recognition_unified/README.md)
- [Technological architecture and source map](TECHNOLOGICAL_ARCHITECTURE.md)
- [Scalable URE v1.2](applications/recognition_unified/SCALABLE.md) and [incremental purpose-driven execution](applications/recognition_unified/PURPOSE_EXECUTION.md)
- [Intrinsic semantic planning (PDRC v0.3)](applications/recognition_unified/SEMANTIC_PLANNING.md) — exact residual admission and bounded structural reuse, with unchanged plans and readout.
- [Cross-carrier transfer audit (PDRC v0.4)](applications/recognition_unified/CROSS_CARRIER_TRANSFER_AUDIT.md) — guarded exact signed-coordinate closure; preserved prime and spectral audit boundaries.
- [Representation interoperability](applications/recognition_unified/REPRESENTATION_INTEROPERABILITY.md) and [prepared representation interface](applications/recognition_unified/PREPARED_REPRESENTATION.md)
- [Learning and certified decision execution](applications/recognition_unified/ADAPTIVE_RECOGNITION_CAPACITY.md)

**Branch navigation:** the default `main` branch contains earlier foundational research retained for historical continuity, along with merged application software and the working URE core. It is not the complete current development tree. New native geometric recognition engine experiments are being developed separately in [`research/ngre-curvature-restoration-2027-01-01` (PR #54)](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/54) and the [`research/ngre-nrle06-lazy-bridge-2027-01-01` integration branch (PR #61)](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/61). These are independent draft experiments, not merged releases. Readers can inspect the [development branches](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/branches) and [open pull requests](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pulls) for the latest work, its evidence and review status.

## Mathematics used in technology

The mathematical source is [Publications](https://github.com/Monty-Dabas/Publications). The references below identify selected results and their engineering relevance; they do not assert that every theorem is already an execution backend.

| Selected source | Technical use or development direction |
| --- | --- |
| [Layered Śūnya / dynamic cuts](https://github.com/Monty-Dabas/Publications/blob/b2416e7428773856edc3f893cae06dcfd10414be/papers/layered-shunya/README.md) | Recognition boundaries, missing information and complementary recovery. |
| [REP-1: compositional prepared recognition](https://github.com/Monty-Dabas/Publications/blob/d24e58540f3b3c6ac44244ce53c63d264ee8379b/papers/native-recognition-representations/REP1_COMPOSITION.md) | Typed representation interfaces, exact streaming retention and composition; implemented in the scoped RIP v0.2 adapter. |
| [CRD-1–8: circular recognition dynamics](https://github.com/Monty-Dabas/Publications/blob/main/papers/emk-recognition-geometry/CIRCULAR_RECOGNITION_DYNAMICS.md) | Minimum retained records and reconstructible application checkpoints; scoped pilots exist. |
| [IDS-1–8](https://github.com/Monty-Dabas/Publications/blob/main/papers/emk-recognition-geometry/INTRINSIC_DIRECTION_SELECTION.md) and [IRPS-1–8](https://github.com/Monty-Dabas/Publications/blob/main/papers/emk-recognition-geometry/INTRINSIC_RANK_PRESERVATION.md) | Adaptive geometric recognition, direction selection and preservation of necessary information; source-linked research direction and separate experimental engine work. |
| [UGD algebra contract](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-ugd-algebra/UGD_ALGEBRA_CONTRACT.md) | Native arithmetic and equality/ledger requirements; not a claim that general URE uses UGD arithmetic. |
| [Recognition Energy Economy (REE-1–7)](https://github.com/Monty-Dabas/Publications/blob/main/papers/recognition-energy-economy/THEOREM.md) | Compare the cost of equivalent verified services; physical energy savings require metered experiments. |

The [theorem-to-technology atlas](applications/recognition_unified/THEOREM_TECHNOLOGY_ATLAS.md) records detailed source mappings, including earlier foundational results retained in this repository, and the distinction between implemented methods and proposed integration.

## Applications and validation

Explore the [30 application contracts across 15 global challenges](GLOBAL_APPLICATIONS.md), [technology portfolio](applications/recognition_ops/FLAGSHIP_COMMERCIAL_PORTFOLIO.md) and [hardware and real-data evidence](DEVELOPED_ENGINEERING_APPLICATIONS.md). They cover AI and evidence verification, scientific data, energy and infrastructure, climate, food and supply chains, finance, relational communication and ledger technology. Each application has its own declared input, output, comparator, evidence and limitations. A shared foundation does not make all applications equivalent or automatically validated.

Start with the portable application examples:

```sh
python3.12 -IB global_applications.py
```

### IoT edge instrument: public demonstrator

[See the device reference design, firmware, wiring and runnable instrument panel](applications/iot_demonstrator/README.md). The offline synthetic test runs the existing Recognition Kernel on ADC-style frames; the optional ESP32 USB acquisition route is a reference design, not a completed or measured hardware prototype. No private IoT implementation or evidence is released.

**Author's experimental work and invitation.** Monty reports having completed individual experimental and laboratory validation of selected aspects of the framework. The full private laboratory records and underlying experimental procedures are not disclosed in this repository. This is an author-reported validation statement, not independent replication or validation of the entire framework. The linked public hardware, real-data and computational evidence remains available with its specific scope and limitations.

Researchers, laboratories, engineers and independent reviewers are invited to reproduce the public tests, design their own controlled experiments, compare against established methods, and report confirming or negative results through [Issues](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/issues) or pull requests. Independent experimental replication, transparent protocols and matched baselines are welcome.

---

[Publications — theoretical papers](https://github.com/Monty-Dabas/Publications) · [Previous README and historical evidence index (preserved exactly at its original revision)](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/95324d939f18ba6ab3c7de0a61710087dde18a24/README.md)
