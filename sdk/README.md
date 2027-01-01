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

## Rights and scope

See the repository's [Patent Notice](../PATENT_NOTICE.md), [Public Review Notice](../NOTICE.md)
and [Governance](../GOVERNANCE.md). Those notices and existing rights remain
unchanged and accompany the local wheel. Patent-pending language applies only
to the applicable pending filings; no patent scope, grant or additional patent
licence is asserted by the SDK. Do not redistribute or publish a wheel merely
because a local review build is possible.
