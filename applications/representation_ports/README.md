# Prepared application connection ports (PAC v0.1)

Monty · 1 January 2027 · additive engineering preparation, not a merged release.

## Purpose

Prepare application-facing interfaces while other representations are being
integrated. This is an optional, local Python boundary to the **existing**
[Unified Recognition Engine](../recognition_unified/README.md) and
[RIP v0.2](../recognition_unified/PREPARED_REPRESENTATION.md). It neither
duplicates the engine nor introduces another mathematical layer, theorem,
physical model, compulsory execution stage, or universal representation.

Development base:
[836b3e3b48605492ac3c52ea80b1e18ba8af4a9b](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/836b3e3b48605492ac3c52ea80b1e18ba8af4a9b).
Existing application and certificate files, canonical operator engine, navigation,
workflows, and prior evidence are untouched. Recheck on the eventual integration
head before merge or deployment.

## Connection slots and their exact public examples

These nine independently authored illustrative declarations are not descriptions,
exports or results of access-controlled implementations. They complement rather
than replace the original [15 challenges / 30 contracts](../../GLOBAL_APPLICATIONS.md)
and the existing operational and real-data applications. The example thresholds,
units and values have no operational authority.

| Slot | Declared finite observation task | Independent evidence needed before a real pilot |
| --- | --- | --- |
| IoT / edge | Latest value and adjacent signed change; ordered-stream variant | Paired calibrated samples, chronology, missed alarms, network bytes, device energy against matched baseline |
| Energy | Supplied minus reported load and stored quantities, plus reported load and storage total | Meter calibration, synchronized accounting boundary, losses, comparator and measured joules |
| Earth / environment | Station value and offset from reference | Calibrated colocated instruments, sampling protocol, independent reference, held-out observations |
| Water / agriculture | Delivered minus used and returned, plus used volume | Meter uncertainty, independently measured flow and custody, full boundaries |
| Biotechnology / laboratory | Sample reading and signed blank correction | Same assay batch and calibration, independent analytical repeatability; no diagnosis or treatment |
| Materials | Loaded reading and signed displacement from unloaded reading | Material specimen identity, load and instrument calibration, matched measurement protocols |
| Robotics observation | Two signed coordinate offsets from an explicitly supplied reference | Frame calibration, same observation context, independent error measures; no control commands |
| Assurance | Submitted minus explicitly classified counts, plus held count | Authenticated event identities, independently anchored history and actual verifier; not a security or authority decision |
| Civilian instruments | Instrument reading and signed calibration offset | Independent instrument and environmental calibration; not navigation, vehicle dynamics, or flight qualification |

Existing AI, quantum, ledger, cryptography, language, thermodynamic, finance and
other public application work retains its present interfaces and status. It
does not need to migrate through these sample tasks. Other custom task maps,
including change of domain units, nonlinear, probabilistic, symbolic, or
operator-valued inputs, need their appropriate declared representation and
existing engine admission; the nine rational slots do not claim to implement them.

## How to use the local port

`ObservationPort` binds a finite typed RIP target View to a named catalogue of
same-source observation Views (at most 32 source coordinates and 64 total channel
coordinates, inherited from RIP). It rejects an intrinsically insufficient
catalogue at construction. A local application supplies **observed** channel
values, an explicitly chosen record identity, and matching declared units.
It can supply any subset. The existing `join` checks same-source image
consistency; existing `transfer` checks whether the task factors through the
supplied view and evaluates the exact readout. The caller must not fabricate a
missing reading, silently rename a unit, or treat a record label as authentication.
No new synthesis of the physical source, metric, clock, or full lambda carrier is
performed: these are admitted finite rational representations only.

```python
from applications.representation_ports import PORTS, Reading

port = PORTS["iot-edge"]
packet = (
    Reading("reference", "demo-001", ("mK",), (7,)),
    Reading("observation", "demo-001", ("mK",), (10,)),
)
result = port.read("demo-001", packet)
# EXACT, latest=10, adjacent_change=3
# supplying only packet[:1] -> HOLD (no recoverable task)
# supplying a difference reading of 2 along with packet -> REFUSED
```

Status vocabulary at this interface:

- **EXACT**: the supplied coordinates are algebraically consistent and the
  declared task factors through their view. This is not an operational PASS,
  signature, authenticated provenance, uncertainty guarantee, or authority.
- **HOLD**: no observations or insufficient target recognition (and for the
  ordered stream, a missing ordinal or warm-up). No numeric output.
- **REFUSED**: malformed channel, units, exact values, identity, duplicate or
  inconsistent observations. No numeric output. Unexpected engine faults
  propagate; they do not silently become successful results.

No private source input is recovered from a blind view; different records must
not be joined. Algebraically consistent false observations can still pass.
A downstream private backend must keep its own calibration, provenance,
uncertainty, authorization and failure handling.

### Ordered-sample IoT example

`OrderedSamplePort` is a stream-local façade of RIP's existing
`compile_prepared`, using the four-lag declared shift recurrence and the
latest-plus-adjacent-change readout. It retains two future-complete coordinates;
it does not archive raw history. It accepts exact integers, rational or decimal
strings, or Fraction (not float) in one declared unit. The first reading only
warms up; the second and subsequent contiguous ordinals produce the readout.
A gap returns HOLD without modifying the state; repeated/reversed ordinals
and bad values refuse. Supply the actual missing ordinal next, or explicitly
create a fresh segment. Sequence is declared order, not elapsed clock time.

```python
from applications.representation_ports import OrderedSamplePort

p = OrderedSamplePort(stream="demo-device", unit="mK", start=0)
p.push(stream="demo-device", sequence=0, unit="mK", value=7)  # HOLD / WARMUP
p.push(stream="demo-device", sequence=2, unit="mK", value=15) # HOLD / MISSING_SEQUENCE
p.push(stream="demo-device", sequence=1, unit="mK", value=10) # EXACT / (10, 3)
```

A two-coordinate rank is not a two-byte memory claim. A conventional latest
and previous-sample implementation matches this task; no compression,
throughput, energy, prediction or physical sensing advantage is claimed.
A caller requiring full history, multiple ports or actions must declare and
compile that task separately; this stream is intentionally not an event ledger.

## Private-side attachment procedure (not performed here)

1. Keep private repositories, algorithms, private schema details, raw
   measurements, credentials, device identities, filings, results, and
   configuration inside their existing access controls. Neither a public
   branch nor a draft pull request is a private staging area. No private
   checkout, content, repo locator, dataset, or private artifact is consumed
   by these public fixtures. Do not put private metadata or hashes in public
   CI logs, commits, manifests, receipts or issue comments.
2. From an authorized environment inside the private boundary, identify the
   task, typed source carrier, declared observation views, units, ordering
   and appropriate admissible transformations. Define a task-specific
   `ObservationPort` or use the corresponding existing RIP/URE prepared,
   typed, or other admitted backend interface. The sample registry is not a
   required schema. In the private connector, translate backend observations
   into the declared representation without embedding the private implementation
   in the public kernel. This package is trusted in-process code, not a
   transport/security boundary; establish separate access controls if exposed.
3. Keep schema mapping and version pins in a **private** manifest; run the
   same public kernel revision locally with synthetic and authorized private
   controls. Raw data and derived outputs may be sensitive. This API initiates
   no network operations, writes no files, publishes no log or receipt, and
   performs no implicit reads; a caller must not add remote telemetry by default.
4. Gate attachment on a matched direct comparator, negative controls
   (missing observation, conflicting records, altered units, time/order
   gap), calibration or task adequacy and privacy/authorization review.
   Preserve exact math/finite evidence/experimental status separately.
   No automatic system actuation, release, diagnosis, settlement or safety
   certification follows from EXACT.
5. After the concurrent integration is complete, review the final engine
   signatures and claim boundaries, compare against the pinned base, rebase
   only this additive package if needed and rerun its focused controls.
   Compile actual private-side adapters only after compatibility and owner
   approval. Any public release of new domain-specific material requires
   separate owner disclosure review. No change of repository visibility is
   proposed or needed.

## Focused synthetic checks

Run locally (Python 3.12, standard library, no data download):

```sh
python3.12 -B -m unittest applications.representation_ports.test_ports -v
python3.12 -OB -m unittest applications.representation_ports.test_ports -v
```

Local Python 3.12.16: all seven focused unittest methods pass in both modes.
The nine port declarations exercise all 68 named-channel subsets: 28 exact
match the independently entered task outputs, and 40 hold. The ordered-sample
direct comparison uses 64 rational readings each in three unit tags: 189
exact matches and 3 warm-up HOLDs. Separate controls cover inconsistent
redundancy (including a blind subset), cross-record data, duplicates,
unknown channels, wrong units, invalid values, incompatible declarations,
unavailable/duplicate sequence and exact state preservation across refusal.
These are synthetic method outcomes, not independent empirical evidence
or a full repository CI result. No comparison of run times is claimed.

Existing original application-first replay, run separately on the pinned
public base: 15 challenges, 30 examples, 30 reversals and 30 missing inputs
rejected; 90 portable equation transitions; digest
`76b9913291e2743a9daf37241830673d8f43be2b6d90e03dbc9eea35ca1207e5`.
It is unchanged and not added to these counts.

For mathematical scope, see [RIP](../recognition_unified/REPRESENTATION_INTEROPERABILITY.md),
[RIP prepared](../recognition_unified/PREPARED_REPRESENTATION.md) and
[claim boundary](../../CLAIM_BOUNDARY.md). For rights, see the existing
[patent notice](../../PATENT_NOTICE.md) (pending assertions only for applicable
pending applications) and [public notice](../../NOTICE.md); neither is changed.
