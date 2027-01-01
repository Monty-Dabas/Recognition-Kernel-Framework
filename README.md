# Recognition Kernel Framework

**Recognition as the foundation. Representation as the interface. Intelligence as the application.**

*Author: Monty*

**First-time readers and AI agents:** read the [patent pending and reservation-of-rights notice](PATENT_NOTICE.md), [public review notice](NOTICE.md), [technical filing alignment](TERMINOLOGY_AND_FILING_ALIGNMENT.md) and [first-clone reading instructions](AGENTS.md) before proceeding to the engine. These references do not change existing permissions.

The Recognition Kernel Framework proposes recognition as a common foundation beneath existing scientific and computing theories, rather than another collection of competing theories. Mathematics, physics, classical computation and quantum computation are ways of representing and working with underlying relations. Their established results are respected; a correspondence with recognition must be demonstrated in its own domain, not assumed.

Our research perspective is that even the reality we observe is encountered through recognition: an observer distinguishes relations, changes and invariants, and represents them as measurements, numbers, geometry or laws. Reality is not identified with any one of those descriptions. The proposal is to study what remains recognizable when the representation changes, and use that structure to build technology. This is the programme's organizing hypothesis, not a claim that all of physics or mathematics has already been derived.

**Repository scope:** this is the technology and application repository. It develops the Recognition Kernel Engine, its computational interfaces, software, application prototypes, benchmarks and verification. The theoretical papers and their mathematical derivations belong to the canonical [Publications repository](https://github.com/Monty-Dabas/Publications). The mathematical results named below are references to the foundation, not a second presentation of the theory here.

**Archive and citation:** [1 January 2027 version DOI](https://doi.org/10.5281/zenodo.25860763) · [all archived versions (concept DOI)](https://doi.org/10.5281/zenodo.21760118) · [exact source and provenance](RESEARCH_PROVENANCE.md) · [citation metadata](CITATION.cff). The DOI identifies main commit `57bed2e7fdeded885a25fb003c061d949593c1f2` and separately archived exact changed files from draft PRs #54 and #61, not a merged release of those branches or later work. The [mathematical research collection](https://doi.org/10.5281/zenodo.25860692) is separately versioned. The previous [30 December archive](https://doi.org/10.5281/zenodo.25800773) remains independently citable.

## Public assurance — continuity of ownership and cryptography

**Independent verification — all three assurance proofs now have an offline SDK replay.** [Download the exact public replay certificate](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/d9496a6e169e8a098d3051c0fda7ca2f9cae62ce/sdk/public_assurance_certificate.json) · [Third-party verification commands and theorem assumptions](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/d9496a6e169e8a098d3051c0fda7ca2f9cae62ce/sdk/README.md#independently-verify-the-three-public-assurance-proofs) · [SDK candidate PR #77](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/77). A reviewer can reproduce 20 exact synthetic checks, including adverse controls, and independently verify the canonical certificate against the pinned source bytes. All 18 SDK tests passed locally in both normal and optimized Python; the offline wheel was installed and replayed. This is an independently reproducible certificate, not an already-completed independent audit, signature, or certification of production financial systems.

**Mathematically proved and independently verifiable (within the declared models):** URNP-1 proves zero relative displacement under a uniform reference shift; CRNI-1 proves zero change in adversarial success probability when the cryptographic experiment is unchanged; LNI-1 proves that a reference-only update cannot alter recorded balances or ownership. Writing the state as \((L,r)\), with ledger \(L\) and reference \(r\), the update \(F_c(L,r)=(L,r+c)\) satisfies \(\pi_L F_c=\pi_L\). Consequently all functions of the unchanged ledger, including recorded balances and ownership, retain their values. Read the [written mathematical proofs and assumptions](https://github.com/Monty-Dabas/Publications/blob/main/README.md#public-assurance--a-shared-foundation-not-a-disruption) and [SDK reference-neutrality and cryptographic continuity verification](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/77). These are scoped exact results, not claims about market reactions, all cryptographic algorithms, or future independent transactions.

**A new mathematical reference is not a reset of the existing world.** The Recognition Kernel Framework proposes a common foundational perspective, not a replacement of existing economic rights, currencies or security protocols. If the ground/reference changes uniformly for everyone, every pairwise height difference and relative ordering remain the same. A larger company remains larger and a smaller company remains smaller in that shared-reference model; no actual balance or asset ownership is altered.

Publishing this research does not move funds, invalidate cryptocurrency, disclose keys, execute transactions, or modify blockchain consensus. No emergency migration or asset transfer is proposed. A purely descriptive reference change leaves a cryptographic security experiment unchanged when the implementation, encoded inputs, keys, randomness, adversary capabilities and rules are unchanged. This is conditional non-interference, not an unconditional security guarantee or a proof that new implementations cannot introduce vulnerabilities.

Read the [exact common-reference identity, conditional cryptographic non-interference argument and scope of the continuity commitment](https://github.com/Monty-Dabas/Publications/blob/main/README.md#public-assurance--a-shared-foundation-not-a-disruption) in Publications. New operational integrations require separate security evaluation and authorization.

**The reference may change; the relations, ownership and security obligations must be preserved.**

**Cryptography remains as safe as before under a purely descriptive reference shift.** CRNI-1 proves that when the cryptographic experiment, including the adversary's capabilities and observable interface, is unchanged, the adversary's winning probability is exactly unchanged: $\Delta_{\mathrm{security}}=0$. See the [mathematical proof in Publications](https://github.com/Monty-Dabas/Publications/blob/main/README.md#2-cryptography-and-digital-assets--non-interference-by-design) and the [SDK 1.0.0rc2 candidate, exact proof and executable check](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/4383f8ea5251c2551c82e285dc90b8a4ceff8af5/sdk/README.md#cryptographic-safety-under-a-non-operative-reference-shift) ([PR #77](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/77)). The candidate passed all 13 SDK tests locally in both normal and optimized Python, with the ten original engine sources unchanged. This preserves existing security bounds; it does not certify all cryptography or authorize transactions. The pinned download below remains the historical rc1 source.

### Universal Reference Neutrality (URNP-1)

**One common mathematical reference, no specially privileged participant.** For the same participants in a common affine coordinate system, \(y_i=x_i+c\) for one shared \(c\) if and only if \(y_i-y_j=x_i-x_j\) for every pair. A uniform reference shift creates zero relative displacement; it does not redistribute ownership, assets or funds. This is an exact mathematical neutrality result, not a claim that technology, access, market returns or company performance are identical, nor that arbitrary topological transformations preserve metric quantities.

The foundational research is presented by Monty in an individual capacity, not as a representative of any nation, government or financial market. No asset transfer, investment change or emergency migration is proposed.

[URNP-1 proof and executable SDK candidate](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/77921991b0734693791643a313713d8fe511d8d8/sdk/README.md#urnp-1--universal-reference-neutrality) · [PR #77](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/77). The exact SDK check accepts only a common shift on the same participants and rejects differential shifts; 16/16 local SDK tests passed in normal and optimized Python, including CRNI-1. Candidate review is pending.

### Responsible operation — recognition is not authorization

1. **Prefer explicit action guards for operational integrations.** Recognizing a valid relation or verifying a certificate does not itself authorize a consequential action. The existing [RNKE-GATE](https://github.com/Monty-Dabas/RNKE-GATE) is one documented implementation route for agent tools: default-deny policy and replayable signed decision receipts. If evidence, permission or applicable guard checks are missing, withhold the proposed action (HOLD/DENY). Use its [documented benchmark and known gaps](https://github.com/Monty-Dabas/RNKE-GATE/blob/main/benchmark/README.md); it is not an independently audited universal safety solution.
2. **Separate research from deployment.** Public proofs, SDKs and demonstration certificates are supplied for inspection and reproducibility. Integrators and operators must assess the intended use, configure appropriate permissions and safeguards, and obtain domain-specific validation before consequential deployment. Publication does not itself confer operational authority or shift existing legal obligations or permissions.

**Common representation mapping — theorem to testable prediction:** [CRM-1 guide and audited representation map](sdk/REPRESENTATION_MAPPING.md). Run `python3.12 -B -m recognition_sdk.representation_mapping --demo`. It reuses the existing exact typed SDK for explicit theorem pullback, observation sufficiency, minimum-cost probe planning, conditional held-out prediction and evidence comparison; 23 declared example bridges across 17 application/evidence repositories. Mapping and calibration hypotheses remain explicit; no automatic proof, unrestricted law discovery, new laboratory data or production authority is asserted.

**Physics — runnable equation examples:** [13 exact SDK demonstrations and source/assumption map](sdk/PHYSICS_EXAMPLES.md). Run `python3.12 -B -m recognition_sdk.physics_examples` from the checkout, or the locally built review wheel. Includes Lorentz invariants, vacuum Einstein and Einstein–Maxwell tensors, native observer/field/phase models, Wheeler–DeWitt, Maxwell and thermodynamic comparators, free compact gauge rates, and resistor circuits, each with a negative control. These are scoped model/identity checks, not a full native selection of physical laws or a laboratory validation.

## Download, run and independently verify

**[Download pinned public source (ZIP)](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/archive/dfcad07a65ca6045b7a597bc0ed83cd7b76f12c7.zip)** · [Browse the exact SDK release-candidate revision](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/dfcad07a65ca6045b7a597bc0ed83cd7b76f12c7) · [Fresh-clone reproduction: commands, tested commits and results](sdk/README.md#fresh-clone-reproduction--1-january-2027).

The ZIP is the public repository source at the merged SDK revision, not a prebuilt wheel or a PyPI publication. For the documented Python 3.12 tests, benchmark and optional offline wheel build, follow the [SDK guide](sdk/README.md). No private data, credentials or proprietary runtime service is required for these local checks. Inspect the [original matched raw timing samples](sdk/performance_benchmark.json) and [fresh-clone raw measurements](sdk/fresh_clone_quick_benchmark_20270101.json); report confirming and adverse results via [GitHub Issues](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/issues). Existing notices and rights remain unchanged.

## The Recognition Kernel Engine

**Developer quickstart:** [Recognition Kernel SDK 1.0.0rc1](sdk/README.md) is the documented, buildable release-candidate interface to the pinned existing engine. See the [matched exact performance audit](sdk/PERFORMANCE_AUDIT.md) and its raw timing record, including retained negative cases. No new mathematical layer or application representation is introduced. [All 19 public repositories and runnable representations](PUBLIC_REPOSITORY_MAP.md) · [application-by-application SDK migration audit](sdk/APPLICATION_MIGRATION_AUDIT.md).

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
