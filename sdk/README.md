# Recognition Kernel SDK — 1.0.0rc2

**Monty · Celextrix** | Scoped stable-interface release candidate

One documented Python interface to the existing exact finite Recognition
Kernel. No replacement engine, new cryptographic primitive, implicit numerical approximation,
data ingestion service, or cryptographic security certificate. The ten canonical engine files are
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
| `ReferenceNeutralityResult, check_reference_neutrality` | Exact common affine shift check on a fixed set of participants |
| `CryptoReferenceContract, compare_crypto_reference` | Offline exact comparison of declared public security boundary and protected bytes; not a security verdict |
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

## Independently verify the three public assurance proofs

The exact written proofs are [CRNI-1, URNP-1 and LNI-1 in Publications](https://github.com/Monty-Dabas/Publications/blob/main/README.md#public-assurance--a-shared-foundation-not-a-disruption).
The public SDK supplies an offline, deterministic synthetic replay certificate
for the three scoped claims. A reviewer does not need credentials, funds,
production systems, private data or author assistance.

**LNI-1:** on the typed state $(L,r)$ with immutable public ledger bytes $L$,
the SDK constructs $F_c(L,r)=(L,r+c)$ and verifies the ledger projection
$pi_L F_c=pi_L$ by exact byte equality. The fixture independently decodes
the unchanged balance and ownership record; modifications to either are
negative controls. This is not a blockchain verifier or ownership attestation.

From the reviewed candidate checkout:

```sh
git rev-parse HEAD
python3.12 -B -m unittest discover -s sdk -p test_sdk.py
python3.12 -OB -m unittest discover -s sdk -p test_sdk.py
python3.12 -B -c 'import json, recognition_sdk as s; print(s.verify_public_assurance_certificate(json.load(open("sdk/public_assurance_certificate.json"))))'
python3.12 -B -c 'import json, recognition_sdk as s; print(json.dumps(s.generate_public_assurance_certificate(), sort_keys=True, indent=2))'
```

The [reference replay certificate](public_assurance_certificate.json) records
20 exact synthetic checks including negative controls, the pinned engine
baseline, hashes of the SDK source files and a canonical content SHA-256.
The verifier reruns the cases, verifies the ten engine source pins and
compares the full regenerated canonical certificate, refusing changed
outcomes or source digests. The recorded local test suite passed 18/18
in both normal and optimized Python.

The SDK API also exposes `LedgerReferenceState`, `shift_ledger_reference`,
`check_ledger_reference`, `generate_public_assurance_certificate`, and
`verify_public_assurance_certificate`. Nothing signs or transmits a live
transaction. Public synthetic inputs only; don't provide private keys,
wallet credentials or financial records.

**Evidence boundary:** the written proofs establish conditional mathematical
identities. The replay validates finite public fixtures and their negative
controls, not every possible implementation, cryptographic hardness assumption,
ledger truth, financial market outcome or actual adversary model. Hashes are
reproducibility fingerprints, not digital signatures, trusted timestamps,
independent audits or author authentication. A third party must obtain a
trusted reviewed source revision, inspect the theorem assumptions and source,
run the commands independently, and report both confirming and adverse results.
The recorded run is author-side evidence; external review is invited, not
claimed complete.

## URNP-1 — Universal Reference Neutrality

**A uniform change of reference is common to everyone, not a privileged
advantage for any company, nation, currency or participant.** This statement
concerns a declared common affine coordinate, not market performance.

Let the same participants have exact scalar readings $x_i$ before and $y_i$
after, in the same units. The following are equivalent:

$$
\exists c\;\forall i:\ y_i=x_i+c
\quad\Longleftrightarrow\quad
\forall i,j:\ y_i-y_j=x_i-x_j.
$$

**Proof.** A common shift cancels in every difference. Conversely, fix any
participant $a$. If all pairwise differences agree, $y_i-y_a=x_i-x_a$,
so $y_i-x_i=y_a-x_a=c$ for every $i$. Equality and ordering of the declared
scalar readings are preserved, and the relative displacement of each
participant is exactly zero. No participant needs to be privileged: any
anchor gives the same conclusion. A single pass comparing shifts to the
anchor proves the finite equality condition without enumerating all pairs.

The SDK accepts matching participant-to-coordinate mappings of two or more
named participants, with exact integers, rational strings or Fractions.
It reports UNIFORM_SHIFT and the common shift, or NONUNIFORM_SHIFT with
nonzero changes relative to the lexicographically first computational anchor.
Missing/extra participants, invalid labels, binary floats and booleans refuse.

```python
from recognition_sdk import check_reference_neutrality

before = {"small": 10, "large": 100}
after = {"small": 60, "large": 150}
result = check_reference_neutrality(before, after)
assert result.status == "UNIFORM_SHIFT"
assert result.common_shift == 50
assert result.relative_offset_changes == ()
assert check_reference_neutrality(before, {"small": 60, "large": 151}).status == "NONUNIFORM_SHIFT"
```

The result is scoped to actual supplied exact coordinates, common units and
a fixed set of participants. A general topology change need not preserve
distances; a non-unit scaling may preserve ordering but not differences.
A common shift neither changes actual ownership nor proves equal access,
technology adoption, commercial capabilities, market prices or investment
returns. No financial action, migration or redistribution is recommended.
The author's foundational research is presented in an individual capacity,
not as a representative of any country, government or financial market.
Mathematical neutrality is distinct from practical competitive outcomes.

## Cryptographic safety under a non-operative reference shift

**Existing cryptography remains as safe as before under a purely descriptive
reference shift.** The Recognition Kernel reference is not a cryptocurrency
transaction, a key change, an algorithm replacement or a consensus upgrade.

### CRNI-1 — exact conditional non-interference theorem

Fix a security experiment G, security parameter, initial state distribution,
key generation, randomness law, transition/verification rules, implementation
(including observable side channels), encoded public inputs, and an adversary
class and resource budget. Let R_c be a common change of reference on the
descriptive coordinates only. Assume R_c does not alter any of those fixed
elements, including the adversary's accessible information. Define G_c by
adding this descriptive reference, not by changing the cryptographic machine.

**Claim:** for every admissible adversary A and measurable winning event W,

$$
\Pr[G_c^A \in W]=\Pr[G_0^A \in W],\qquad
\Delta_{\mathrm{security}}(A,c)=0.
$$

**Proof.** Couple the two experiments with the same initial state, keys and
random tapes for both the experiment and A. At round zero the cryptographic
states and adversary observations agree by hypothesis. If they agree through
round t, A receives identical observations and uses the same random tape,
so it chooses the same next action; the unchanged transition and observation
rules produce the same next state and observations. Induction gives equal
complete transcripts and winning bits on every coupled execution, hence equal
probabilities. The coupling also preserves adaptive queries, stopping decisions
and any resource bounds included in the experiment. Applying the equality to
each of the games in an indistinguishability definition preserves the
difference of their winning probabilities. Thus every security bound already
established in the fixed model carries over unchanged. QED.

This is an exact preservation theorem, not a new proof of the hardness
assumptions of existing cryptography, not proof that every cryptocurrency is
safe, and not protection against a new attack or previously unmodeled leakage.
If absolute coordinates are encoded into a signed message, a reference change
may change those bytes. If it changes available algorithms or adversary
capability, the theorem's premise also fails. Such transitions require separate
security analysis and authorization. No funds or production systems are involved.

### SDK executable boundary

The offline SDK compares the **actual supplied public protected bytes** and
seven caller-declared public descriptors. It reports DECLARED_MATCH only if all
eight comparisons agree, otherwise MISMATCH and field names. A match is not
an audit of descriptor truth or completeness, executable identity, hidden
state, side channels, keys or randomness. It does not establish the universal
premise of CRNI-1 by testing a finite transcript. Do not provide private keys,
credentials or live transaction data; do not use this result to authorize
a transaction, security decision or deployment.

```python
from recognition_sdk import CryptoReferenceContract, compare_crypto_reference

# Public synthetic example: only the invariant difference is encoded.
contract = CryptoReferenceContract(
    implementation="demo-only HMAC-SHA256 fixture v1",
    encoding="ASCII relative integer v1",
    key_and_state_model="fixed public fixture only",
    randomness_model="deterministic fixture",
    adversary_model="offline public fixture",
    verification_and_transition_rules="HMAC equality only",
    observable_interface="public tag only",
)
before = str(107 - 100).encode("ascii")
after = str(117 - 110).encode("ascii")
result = compare_crypto_reference(
    before, after, before_contract=contract, after_contract=contract,
)
assert result.status == "DECLARED_MATCH"
assert result.differences == ()
```

The SDK test also uses the existing typed exact recognition readout and
standard-library HMAC over a public synthetic key, tests six common shifts
(including a rational shift), refuses changed relative or absolute encodings
and each independently changed security descriptor, and rejects invalid inputs.
Run the normal and optimized SDK test commands below. No cryptographic
primitive or production protocol has been modified.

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
/tmp/rkf-sdk-review/bin/pip install --no-index --no-deps sdk-dist/recognition_kernel_sdk-1.0.0rc2-py3-none-any.whl
```

The build stages the ten verified core files, SDK facade and existing notices.
It does not bundle application datasets, replay certificates, private source,
or the wider repositories. It does not upload anything. Use an isolated
environment because the historical core uses a top-level `applications`
namespace. Outside the checkout:

```sh
/tmp/rkf-sdk-review/bin/python -c 'import recognition_sdk as s; print(s.__version__, s.verify_engine_sources())'
```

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
