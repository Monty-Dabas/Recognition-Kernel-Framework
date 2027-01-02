# Recognition Kernel SDK — 1.0.0rc1

**Monty · Celextrix** | Scoped stable-interface release candidate

One documented Python interface to the existing exact finite Recognition
Kernel. No replacement engine, new theorem, implicit numerical approximation,
data ingestion service, or new certificate. The ten canonical engine files are
byte-pinned in `recognition_sdk/engine_sources.json`; their prior evidence and
application integrations are unchanged. The SDK is a source-review release
candidate, not a published PyPI release or a commitment to support arbitrary
internal APIs. Python 3.12 is the tested interpreter.

## Quickstart: compile once, read actual observations

From a checkout of this revision, no runtime dependencies:

```python
from recognition_sdk import Axis, Schema, identity_view, make_view, compile_readout
from recognition_sdk import verify_engine_sources

print(verify_engine_sources())  # exact local source-byte check, not authentication
schema = Schema("instrument", (Axis("reference", "mV"), Axis("observed", "mV")))
source = identity_view(schema)
target = make_view(schema, "difference", (Axis("difference", "mV"),), ((-1, 1),))
readout = compile_readout(source, target)

r = readout.read("record-001", ("100.2", "102.5"), units=("mV", "mV"))
print(r.value.fractions())  # (Fraction(23, 10),)
```

The input vector is the supplied representation's **observed** coordinates, not
unmeasured hidden carrier values. Any exact integer, decimal/rational string or
`Fraction` accepted by the core is valid; booleans and binary floats refuse.
Units must match exactly. A target blind to supplied observations refuses at
compile time. Dependent and inconsistent observations refuse at read time.
Record labels, exact arithmetic and image consistency are not independent
authentication, physical truth or actuation authority.

A fully typed identity source has no dependent consistency constraints. The SDK
compiles the existing target encoder directly only after an exact identity-row
test; all other sources keep the existing general decoder/consistency gates.

## Experimental RKL language (RKL-0/1/2)

RKL is an optional declarative front end to the existing SDK, not a second engine.
It compiles bounded rational linear readouts and sign-flip invariants. No Python
evaluation, implicit unit conversion, learning or network sharing is performed.

```python
from recognition_sdk.rkl import compile_rkl
program = compile_rkl("""axis a V
axis b V
target observed V 0 1
flip a
invariant observed
""")
print(program.verify("record-1", (3, 7)))
print(program.structural_invariant)  # (True,)
```

For a target row A and diagonal sign matrix S, the exact residue is
A(S-I)x. RKL compiles this row once and evaluates it directly instead of
subtracting two readouts. A zero defect row proves invariance for all rational
inputs in the declared carrier; a zero observed residue alone does not.
The observation values must still pass the SDK's exact input checks.
This is a scoped algebraic optimization, not a measured latency claim.

```sh
python3.12 -B -m unittest discover -s sdk -p test_rkl.py
python3.12 -OB -m unittest discover -s sdk -p test_rkl.py
```

## Supported API contract

| Entry point | Existing role |
| --- | --- |
| `Axis, Schema, View, make_view, identity_view` | Explicit typed, finite rational carrier and observations |
| `compile_encoder, compile_transfer, join, compose` | Existing encode, exact transfer, same-record consistency and composition |
| `compile_readout(...).read(..., units=...)` | Reusable, checked observation readout; equivalent exact output |
| `compile_prepared` | Existing finite reachable/all-future state through declared input and updates |
| `Recipe, Network, Unavailable, compile_purpose` | Existing finite purpose, actual callback and cost planning |
| `box_read, bound_gate` | Existing sharp rectangular bounds and PASS/HOLD/FAIL threshold contract |
| `Sample, prepare_spectral, compile_spectral_bank` | Existing exact finite spectral preparation and independent bank |
| `compile_word_readout` | Opt-in exact pullback for a fixed declared future action word, scoped below |
| `verify_engine_sources` | Compare the ten original public engine files to the bundled SHA-256 manifest |

The SDK exports the existing core objects, not renamed mathematical variants.
The legacy import paths remain usable. The listed entry points, exact-value
semantics, typed units, record preservation and refusal behavior are the
proposed v1 surface; internals, timings and arbitrary manual construction of
compiled objects are not part of this compatibility promise. Core limits
(including at most 32 source coordinates for a View) remain in force. Source
and compiled objects are trusted in-process Python objects, not safe
deserialization formats for untrusted declarations. Resource limits beyond the
core and SDK caps remain the caller's responsibility.

## Fixed future word — optional repeated-query fast path

```python
from recognition_sdk import Axis, Schema, View, identity_view, make_view, compile_word_readout

s = Schema("two-channel", (Axis("left", "count"), Axis("right", "count")))
source = identity_view(s)
swap = View(s, s, ((0, 1), (1, 0)))
target = make_view(s, "left-now", (Axis("left", "count"),), ((1, 0),))
program = compile_word_readout(source, target, {"swap": swap}, ("swap",))
assert program.read("r1", (8, 11), units=("count", "count")).value.fractions() == (11,)
```

The declared word is in execution order and is fixed at compilation. Pull back
the requested target to the initial carrier; do not materialize an unknown
future state. For exactly signed-permutation actions the guarded row operation
retains all signs and scales; a mixed or non-unit-scaled word uses the existing
exact typed composition for the entire word. The final transfer or direct
identity encoder uses the same consistency contract as above. The returned
`Encoded.view` is the **pulled-back** target view on the initial carrier, with
the original target schema and exact future values. Different words require
recompilation; arbitrary future response still requires `compile_purpose` or
`compile_prepared`. No observation-cost advantage, inferred physical dynamics,
quantum advantage or universal speed claim. Consult [the benchmark](PERFORMANCE_AUDIT.md)
for adverse cold/short cases.

## Local review wheel (optional)

```sh
# Preinstall setuptools >=77 and wheel in an isolated build environment.
python3.12 -B sdk/build_sdk.py --dist ./sdk-dist
python3.12 -m venv /tmp/rkf-sdk-review
/tmp/rkf-sdk-review/bin/pip install --no-index --no-deps sdk-dist/recognition_kernel_sdk-1.0.0rc1-py3-none-any.whl
```

The build stages the ten verified core files, SDK facade and existing notices.
It does not bundle application datasets, replay certificates, private source,
or the wider repositories. It does not upload anything. Use an isolated
environment because the historical core uses a top-level `applications`
namespace. Outside the checkout:

```sh
/tmp/rkf-sdk-review/bin/python -c 'import recognition_sdk as s; print(s.__version__, s.verify_engine_sources())'
```

## Common representation mapping: theorem to conditional predictions

[CRM-1 mathematics, source audit and reviewer guide](REPRESENTATION_MAPPING.md)
adds a proof-aware *interface* over the existing typed RIP/URE/PDRC machinery.
A new, explicitly declared finite rational affine predicate over calibrated
features is pulled back through a supplied representation bridge. The engine
plans minimum-cost observations, refuses blind or collapsed mappings, computes
bounded conditional held-out predictions and tests independent readings.
No automatic theorem proof, physical interpretation or empirical validation.

```sh
python3.12 -B -m recognition_sdk.representation_mapping --demo
python3.12 -B -m recognition_sdk.representation_mapping \
  --catalogue recognition_sdk/mapping_catalogue.json \
  --requests recognition_sdk/mapping_demo_requests.json
python3.12 -OB -m unittest discover -s sdk -p test_representation_mapping.py
```

The public map audits 19 repository snapshots, with 23 declared demonstration
bridges spanning 17 implementation/evidence repositories (Publications is
the theorem source and the profile is navigation). The 36 synthetic requests
include 13 held-out inferences, one deliberately blind catalogue, and 22
matching separately specified synthetic comparison records. Actual new measurements
must be supplied independently; general nonlinear feature identification and
new semantic bridges remain research/engineering obligations.

## CRP-1: shared prediction before cross-domain verification

[Written theorem, locked predictions and experimental protocols](CROSS_REPRESENTATION_PREDICTION.md).
The same exchange-collision and repair theorem applies to 17 declared
labeled-pair protocols. Generate a prediction file before independently
acquiring the held-out contrast; use the separate comparison command
to test the result. Includes an explicit synthetic comparator and adverse
controls; no new empirical data or universal physical exchange symmetry.

```sh
python3.12 -B -m recognition_sdk.cross_representation_prediction --predict > prediction.json
python3.12 -B -m recognition_sdk.cross_representation_prediction --synthetic-observations prediction.json > synthetic.json
python3.12 -B -m recognition_sdk.cross_representation_prediction --compare prediction.json synthetic.json
```

## Executable physics examples

The [physics example guide](PHYSICS_EXAMPLES.md) provides 13 exact,
offline demonstrations of the declared equations and their negative controls,
including special relativity, vacuum Einstein and Einstein–Maxwell tensor
equations, observer curvature, Maxwell comparators, native paired fields and
phase evolution, Wheeler–DeWitt, thermodynamics, free compact gauge rates
and resistor networks. The examples use the public SDK readout/word APIs for
exact typed comparisons; nonlinear physical formulas and source hypotheses
remain explicit. No new physical law or empirical validation is claimed.

```sh
python3.12 -B -m recognition_sdk.physics_examples --list
python3.12 -B -m recognition_sdk.physics_examples
python3.12 -B -m recognition_sdk.physics_examples --example general-relativity --json
python3.12 -OB -m unittest discover -s sdk -p test_physics_examples.py
```

The optional local review wheel built from this revision includes the
physics example module. A reviewer can run it outside the repository
with no dependencies; its documented illustrative fixtures are distinct
from the original source-specific proof replays and physical experiments.

## Reproduce exact checks and performance

```sh
python3.12 -B -m unittest discover -s sdk -p test_sdk.py
python3.12 -OB -m unittest discover -s sdk -p test_sdk.py
python3.12 -B -m sdk.benchmark --quick --repeats 3
python3.12 -B -m sdk.benchmark --out sdk-benchmark-local.json
```

There is no timing threshold in CI: exact outputs and fallback/refusal controls
are mandatory, wall-clock timings are machine/load dependent. No old evidence
is overwritten. [Performance audit](PERFORMANCE_AUDIT.md) includes positive and
adverse measurements, including the earlier three-prime pilot.

## Fresh-clone reproduction — 1 January 2027

**Result:** an assistant-run external-style reproduction started in a new
temporary directory from the public AI repository's AGENTS.md and followed
the documented links, with no previous local source tree, private files,
credentials, device or service access used for execution. All five shallow
public checkouts were clean after testing. This is a reproducible local
review, not a claim of independent third-party or laboratory validation.

| Public checkout | Actual tested HEAD |
| --- | --- |
| [Artificial-intelligence](https://github.com/Monty-Dabas/Artificial-intelligence/tree/be6a2cef3fac716bb4eda9f6605993afa6fb9567) | `be6a2cef3fac716bb4eda9f6605993afa6fb9567` |
| [Recognition-Kernel-Framework](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/3fb745e1a9cef60464ff0702d054dc67a6c0610a) | `3fb745e1a9cef60464ff0702d054dc67a6c0610a` |
| [Publications](https://github.com/Monty-Dabas/Publications/tree/0dba845cd57f72d4b8758bbdcb153f9aca7e140d) | `0dba845cd57f72d4b8758bbdcb153f9aca7e140d` |
| [IEL-Information-Entropy-Ledger](https://github.com/Monty-Dabas/IEL-Information-Entropy-Ledger/tree/4593e2d4f1bea4917dc2f7e48eab090454c8a35d) | `4593e2d4f1bea4917dc2f7e48eab090454c8a35d` |
| [quantum-classical-provisional](https://github.com/Monty-Dabas/quantum-classical-provisional/tree/e963c1ca2a1796e1f0179d5657be0697f0b8cd94) | `e963c1ca2a1796e1f0179d5657be0697f0b8cd94` |

The SDK ran on CPython 3.12.16: **10/10 pinned core source files verified;
10/10 SDK tests in each of normal and optimized modes.** A 32,869-byte local
wheel was built offline with preinstalled build tools, installed with
`--no-index --no-deps` into a fresh virtual environment, and imported outside
the repository. The documented instrument example returned exactly
`Fraction(23, 10)`, while mismatched units and binary float observations
were refused. No package was uploaded or redistributed. The SDK manifest
source revision is independently recorded as
`cf0b368ff476c187e0c45db598b3f78c9ce4ad05`, not the checkout HEAD.

| Public application check | Actual result |
| --- | --- |
| AI repository portable application replay | 15 challenges, 30 examples, 30 reversals, 30 missing inputs refused; 90 transitions |
| AI → IEL → canonical engine | 4/4 tests per normal and optimized Python, including blind/authority/missing checkout controls |
| Quantum calculator direct shared-engine example | ideal Bell `ZZ=1` after `hh`; 3 exact expectation requests; retained rank 3; no QPU |
| IoT reference demonstrator | 7/7 local tests; 12 synthetic frames, 9 exact readouts, retained rank 2; local HTML generated, no hardware |
| Publications | foundation/representation source links inspected; no claim that all proofs were independently replayed |

The [unmodified quick-benchmark JSON](fresh_clone_quick_benchmark_20270101.json)
records 3 samples per arm, matched exact outputs and adverse cases.
For 8 records with a 32-action signed-permutation word, including compilation,
median forward versus SDK fixed-word time was 2.737 ms versus 0.498 ms
(5.50× faster). The mixed-rational 12-action case instead took 0.420 ms
forward versus 0.757 ms fixed-word; precompiled transfer also outperformed
SDK readout in this run (0.147 versus 0.369 ms). These local timings are not
universal performance claims or substitutes for physical evaluation.

### Repeat from public GitHub checkouts

To test only the SDK, clone Recognition-Kernel-Framework and run the SDK
commands above. To repeat the cross-repository route, clone all five below
in a **new directory** (Python 3.12; no runtime SDK dependencies):

```sh
mkdir rkf-fresh-review && cd rkf-fresh-review
for repo in Artificial-intelligence Recognition-Kernel-Framework Publications \
  IEL-Information-Entropy-Ledger quantum-classical-provisional; do
  git clone --depth=1 "https://github.com/Monty-Dabas/${repo}.git"
  git -C "$repo" rev-parse HEAD
done
ROOT="$(pwd)"
```

For the historical run exactly, fetch each listed tested SHA from its own
remote (`git -C <repo> fetch --depth=1 origin <SHA>` followed by
`git -C <repo> checkout --detach FETCH_HEAD`), rather than assuming current
HEAD is identical. Preserve the source-pin checks; do not weaken them for
a later incompatible checkout.

```sh
cd "$ROOT/Recognition-Kernel-Framework"
python3.12 -B -c 'import recognition_sdk as s; print(s.__version__, s.verify_engine_sources())'
python3.12 -B -m unittest discover -s sdk -p test_sdk.py
python3.12 -OB -m unittest discover -s sdk -p test_sdk.py
python3.12 -B -m sdk.benchmark --quick --repeats 3

cd "$ROOT/Artificial-intelligence"
python3.12 -IB global_applications.py
export AI_TRUST_ADAPTIVE_IEL_ROOT="$ROOT/IEL-Information-Entropy-Ledger"
export AI_TRUST_RKF_ROOT="$ROOT/Recognition-Kernel-Framework"
python3.12 -B -m unittest ai_trust_enablement.evidence_planning_suite -v
python3.12 -OB -m unittest ai_trust_enablement.evidence_planning_suite -v

cd "$ROOT/quantum-classical-provisional"
python3.12 -B -m native_relational_qc.adaptive_bell_memory \
  --rkf-checkout "$ROOT/Recognition-Kernel-Framework" --seed ZZ --prepared "" --future hh

cd "$ROOT/Recognition-Kernel-Framework"
python3.12 -B -m unittest applications.iot_demonstrator.test_readout
python3.12 -B -m applications.iot_demonstrator.readout --demo --html "$ROOT/iot-panel.html"
```

Use the local review-wheel instructions above to reproduce packaging; output
the wheel and venv outside the checkout if preserving a clean Git worktree.
Execute offline in an isolated environment without secrets; no live model,
sensor, financial transaction, service or physical actuation is required.
Record actual checkout commits, outputs and refusal controls. A later source
revision or different machine may give a different result; negative results
are welcome.

## Rights and scope

See the repository's [Patent Notice](../PATENT_NOTICE.md), [Public Review Notice](../NOTICE.md)
and [Governance](../GOVERNANCE.md). Those notices and existing rights remain
unchanged and accompany the local wheel. Patent-pending language applies only
to the applicable pending filings; no patent scope, grant or additional patent
licence is asserted by the SDK. Do not redistribute or publish a wheel merely
because a local review build is possible.

## Sovereign Curvature Safety — SCS-10 reference

The optional `recognition_sdk.sovereign_safety` module supplies a scoped
fictional-unit reference journal with exact local-intent authorization,
reserve conservation and at-most-once local settlement. The written
[implementation-refinement proof and quantum-adversary lift](SOVEREIGN_SAFETY.md)
establish these properties under the declared independently protected root and
atomic-append contracts, without any public cryptographic hardness assumption.
This is not unbreakable encryption or certification of deployed financial or
hardware systems. Quantum inputs to this implementation are classical bytes
at the public port; the full direct-coherent hardware boundary is not supplied.

Run `python3.12 -B -m recognition_sdk.sovereign_safety --verify` from source
or the review wheel; run the same command with `-OB` and the source red-team
script as documented in the proof. These are independently reproducible author
checks, not completed independent certification. There are no live assets,
network changes, keys or physical actuation in this module.

## Pāṇinian cognitive SDK

See the [cognitive SDK guide](PANINIAN_COGNITIVE_GUIDE.md) for installation, the standalone example, typed learning interfaces and existing mathematical foundations.
