# Physics Symmetry Experiment SDK — public reviewer cartridge

**Monty · Recognition Kernel Framework** | Source add-on to SDK 1.0.0rc1
| Python 3.12 | No runtime dependencies or instrument/network connections.

**Bring your own measurement. Try to break the declared symmetry.**
Choose a protocol, generate its input template, substitute your own calibrated
observations and their uncertainty bounds, and obtain a signed residue,
enclosure and individual PASS / HOLD / FAIL decisions through the existing
Recognition Kernel SDK. Code uses the pinned canonical engine; there is no
second recognition engine or new mathematical proof in this cartridge.

Forty runnable comparison protocols include 34 invariance/covariance/
reciprocity protocols plus six explicitly labelled conservation/balance
companions. Each has a constructed positive case and an intentionally broken
negative case. None is presented as fresh experimental evidence.

## Run in a public checkout

From the repository root of the revision containing this add-on:

```sh
python3.12 --version
python3.12 -B -c 'import recognition_sdk as s; print(s.verify_engine_sources())'
python3.12 -B -m sdk.physics_experiments list
python3.12 -B -m sdk.physics_experiments demo --compact
python3.12 -B -m sdk.physics_experiments describe voltage-polarity
python3.12 -B -m sdk.physics_experiments template voltage-polarity > voltage.json
python3.12 -B -m sdk.physics_experiments check voltage.json
python3.12 -B -m sdk.physics_experiments template voltage-polarity --negative > negative.json
python3.12 -B -m sdk.physics_experiments check negative.json  # intentionally exits 3
python3.12 -B -m unittest sdk.physics_experiments.test_experiments -v
python3.12 -OB -m unittest sdk.physics_experiments.test_experiments -v
```

The new cartridge is source-only; the existing wheel builder and version have
not been changed. No pip package, new hardware qualification or proprietary
implementation is implied. Existing [notices](../../PATENT_NOTICE.md),
[review permissions](../../NOTICE.md), [governance](../../GOVERNANCE.md) and
[claim boundary](../../CLAIM_BOUNDARY.md) remain unchanged. Patent-pending
assertions are limited to applicable pending applications.

## Ten first experiments

For each, use `describe ID` for the precise domain and formulae, and
`template ID` to get the editable JSON. Begin with simulation or archived,
calibrated data. If carrying out physical measurements, use appropriate
laboratory procedures, qualified supervision and rated isolated low-energy
equipment; the SDK issues no instructions to actuate equipment.

| Experiment ID | What to observe in the positive fixture | Negative control |
| --- | --- | --- |
| voltage-offset | 5 V−2 V = 12 V−9 V = 3 V | One reference reading 8 V instead of 9 V |
| voltage-polarity | +3 V becomes −3 V | −2 V after terminal exchange |
| current-reversal | +2 V / +10 mA; −2 V / −10 mA (enter A) | −5 mA instead of −10 mA |
| circuit-reciprocity | 220 Ω in each transfer direction | Reverse 235 Ω |
| tvsp-maxwell-reciprocity | Cross derivatives +2 and −2 K/m³ | Wrong sign |
| elastic-reciprocity | Equal 1,000,000 Pa cross stiffness | Unequal reverse derivative |
| fourier-time-shift | Complex coefficient follows declared phase rotation; magnitude retained | Conjugate/wrong-signed result with same magnitude |
| em-duality | (E,cB)=(3,4) → (4,−3) V/m | Wrong sign with retained pair norm |
| quantum-phase-gate | (3/5,4/5) → (3/5,4i/5) | Wrong phase with same norm |
| lorentz-boost | β=3/5, γ=5/4, (ct,x)=(5,0) m → (25/4,−15/4) m | Opposite x sign preserves interval but fails declared boost |

## All 40 available comparison protocols

| Domain | Experiment ID | Type | Comparison |
|---|---|---|---|
| Atomic physics | `atomic-rotational-degeneracy` | invariance | Rotationally degenerate spectral transition comparison |
| Electrical | `charge-balance` | balance-companion | Charge conservation enclosing a system |
| Electrical | `charge-flux-reciprocity` | reciprocity | Conservative charge–flux mixed derivatives |
| Electrical | `circuit-reciprocity` | reciprocity | Two-port transresistance reciprocity |
| Electrical | `current-balance` | balance-companion | Kirchhoff current continuity |
| Electrical | `current-reversal` | covariance | Current reversal / odd linear response |
| Electrical | `lc-energy` | balance-companion | Ideal LC energy exchange |
| Electrical | `power-reversal` | invariance | Electrical power under joint voltage/current sign reversal |
| Electrical | `voltage-offset` | invariance | Voltage difference under common offset |
| Electrical | `voltage-polarity` | covariance | Voltage polarity under terminal exchange |
| Electromagnetism | `em-duality` | covariance | Vacuum EM quarter-turn duality |
| Fluid dynamics | `pressure-offset` | invariance | Pressure differences under a common offset |
| Fluid dynamics | `stokes-reciprocity` | reciprocity | Creeping-flow reciprocal response |
| General relativity interface | `local-relativistic-frame` | covariance | Local orthonormal tangent-frame Lorentz comparison |
| General relativity interface | `stationary-redshift` | invariance | Stationary-spacetime photon Killing-frequency relation |
| Materials | `cubic-material-axis` | invariance | Cubic material axis-equivalent elastic response |
| Materials | `elastic-reciprocity` | reciprocity | Elastic tangent cross-stiffness |
| Mechanics | `angular-momentum` | balance-companion | Angular momentum balance |
| Mechanics | `galilean-boost` | invariance | Relative velocity under Galilean boost |
| Mechanics | `mechanical-time-reversal` | covariance | Time reversal of a mechanical state |
| Mechanics | `momentum-balance` | balance-companion | Momentum conservation along one axis |
| Mechanics | `planar-rotation` | covariance | Euclidean planar rotation |
| Mechanics | `reflection` | covariance | Planar parity reflection across y-axis |
| Mechanics | `spatial-translation` | invariance | Separation under common translation |
| Optics | `optical-rotation` | covariance | Ideal linear-polarization quarter turn |
| Quantum | `quantum-global-phase` | invariance | Global phase invariance of basis probabilities |
| Quantum | `quantum-phase-gate` | covariance | Unitary S phase gate on one qubit |
| Special relativity | `length-contraction` | covariance | Inertial length contraction |
| Special relativity | `lorentz-boost` | covariance | Lorentz boost and invariant interval |
| Special relativity | `proper-time` | covariance | Inertial clock time dilation / proper interval |
| Special relativity | `relativistic-doppler` | covariance | Longitudinal relativistic Doppler |
| Special relativity | `relativistic-light-cone` | invariance | Null displacement under Lorentz boost |
| Special relativity | `spacetime-translation` | invariance | Spacetime displacement under origin shift |
| Thermodynamics | `onsager-casimir` | reciprocity | Onsager–Casimir reversal of time-odd bias |
| Thermodynamics | `thermal-cycle` | balance-companion | Closed-cycle first-law balance |
| Thermodynamics | `thermal-reciprocity` | reciprocity | Onsager cross-response equality |
| Thermodynamics | `tvsp-maxwell-reciprocity` | reciprocity | TVSP Maxwell mixed-response symmetry |
| Waves and signals | `acoustic-reciprocity` | reciprocity | Acoustic two-port complex transfer |
| Waves and signals | `fourier-time-shift` | covariance | Complex Fourier coefficient under a time shift |
| Waves and signals | `rf-reciprocity` | reciprocity | Complex RF two-port reciprocity |

## Relativity is explicitly included

- Lorentz boosts, interval invariance, spacetime origin translation, proper
  time / time dilation, length contraction, longitudinal Doppler and null cone.
- A **local Lorentz comparison at one event** in orthonormal tangent-frame
  components in a curved Lorentzian spacetime, not a claim that the spacetime is
  globally flat or all measurements are made on symmetric planes.
- A conditional stationary-spacetime frequency comparison using independently
  calibrated lapse factors in a static spacetime. It does not independently
  derive or test the Einstein field equations.

A locally flat tangent model and a global symmetry are distinct. Rotation
invariance does not establish flatness, and generic measurements may be
nonlinear, nonlocal, noisy or symmetry-breaking. No dimension-emergence,
universal flatness or new spacetime law is asserted here.

## Submit a measurement record

Generate a template, save a separate copy, and edit it. The observation names
and required units are listed by `describe`. Set:

- `evidence_type` to `synthetic`, `archived_measurement` or `fresh_measurement`;
  these are caller declarations, **not** authenticated data classifications.
- `provenance` source ID/URI, method, applicability and assumptions,
  calibration, and rationale for independently chosen tolerances. Record
  instrument/model versions, units, conditions and excluded data in these
  fields or referenced records. Do not put confidential data in public issues.
- For every observation, provide the value, exact unit token, and
  `abs_bound`: a **hard absolute enclosure** for the input, not automatically
  a standard deviation or confidence interval. Derivative estimation,
  digitization, model calibration and unit conversion must be included.
- For each named check supply an independently selected nonnegative
  tolerance with the displayed unit. A tolerance is a scientific design
  decision, not something to tune after seeing the residual.

Numbers are exact decimal/rational strings or bounded JSON integers. Binary
floats, NaN, missing fields, wrong units, duplicate JSON fields, negative
uncertainties, unestablished positive or subluminal domains are invalid.

The input digest binds the submitted JSON representation (normalized object
key order); it is not a signature, measurement authentication, or an evidence
ledger. Results are offline JSON. Keep the raw source, calibrations and
uncertainty assessment separately. No direct QPU, physical instrument, cloud
service or actuator is used.

| Decision | Meaning |
|---|---|
| PASS | Whole conservative residual interval lies inside the declared tolerance band |
| HOLD | Interval overlaps the acceptance band and also extends outside it |
| FAIL | Interval is wholly outside the band for at least one required check |
| INVALID | Missing/malformed input or an explicitly checked domain precondition not established; no comparison verdict |

A record FAILs if any required check fails; otherwise HOLDs if any is uncertain.
No overall scalar or averaging hides a failed check. A PASS is limited to the
supplied inputs, declared comparison, conditions and tolerance, not proof of a
symmetry law or verification of the research programme. The command exits 0,
2, 3 or 4 for PASS, HOLD, FAIL or INVALID respectively.

## Shared engine, explicit representation boundary

For each declared test the classical/standard comparison relation is written
as a signed sum of explicitly named constant, linear or nonlinear products.
In the preprocessing layer each product is evaluated exactly (rational
inputs), dimension-checked and assigned a conservative interval. The feature
chart is a typed `recognition_sdk.Schema` with homogeneous physical units for
that residue. An identity observation view and the target signed row are
compiled by `compile_readout`; `box_read` encloses the residual on the
rectangular feature box, and `bound_gate` checks both sides of the acceptance
band. Correlated features can make rectangular enclosures wider than the
actual attainable range; no tightness claim is made for the original nonlinear
input set. In the ideal exact case the zero residue is the expected comparison
identity.

This is an explicitly admitted finite **comparison adapter**, not a derivation
of these physical transformations from the full native lambda/compass
carrier. It does not replace source proofs, establish full-carrier lift or
zero-specialization compatibility, or implement a universal
prototype. Individual formulas and source units are exposed in `describe`
and `catalog.py`. Applicability is mostly a stated scientific assumption,
not automatically inferred; some elementary positivity and subluminal
conditions are checked. The six balance companions come from conservation
rather than being mislabeled as group actions.

### Existing public research routes for deeper comparison

These links are source navigation, not claims that this new cartridge
executes every linked derivation or repackages existing experimental records.

Pinned [Publications](https://github.com/Monty-Dabas/Publications/tree/0dba845cd57f72d4b8758bbdcb153f9aca7e140d):
[TVSP four conservative conjugate diagrams](https://github.com/Monty-Dabas/Publications/blob/0dba845cd57f72d4b8758bbdcb153f9aca7e140d/papers/native-symmetry-response/NSR2_CONJUGATE_DIAGRAM_PROPERTIES.md),
[response theorems](https://github.com/Monty-Dabas/Publications/blob/0dba845cd57f72d4b8758bbdcb153f9aca7e140d/papers/native-symmetry-response/THEOREMS.md),
[TVSP lambda matrices](https://github.com/Monty-Dabas/Publications/tree/0dba845cd57f72d4b8758bbdcb153f9aca7e140d/papers/native-tvsp-lambda-matrices),
[Nyquist/Onsager](https://github.com/Monty-Dabas/Publications/tree/0dba845cd57f72d4b8758bbdcb153f9aca7e140d/papers/nyquist-onsager-matrix-audit),
[wave propagation](https://github.com/Monty-Dabas/Publications/tree/0dba845cd57f72d4b8758bbdcb153f9aca7e140d/papers/native-layer-wave-propagation),
[Maxwell wave](https://github.com/Monty-Dabas/Publications/tree/0dba845cd57f72d4b8758bbdcb153f9aca7e140d/papers/native-maxwell-thermo-wave),
[common cone limit](https://github.com/Monty-Dabas/Publications/tree/0dba845cd57f72d4b8758bbdcb153f9aca7e140d/papers/native-common-cone-limit),
[EMK–Einstein](https://github.com/Monty-Dabas/Publications/tree/0dba845cd57f72d4b8758bbdcb153f9aca7e140d/papers/emk-einstein),
[compact gauge](https://github.com/Monty-Dabas/Publications/tree/0dba845cd57f72d4b8758bbdcb153f9aca7e140d/papers/native-compact-gauge).

Other pinned public routes:
[DC return-port model](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/929b2e3725f85f94e8e955b59525e7c120ef9df8/02-relational-response/NATIVE_RETURN_PORT_R46.md),
[relational clock](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/929b2e3725f85f94e8e955b59525e7c120ef9df8/02-relational-response/NATIVE_RELATIONAL_CLOCK_R41.md),
[thermodynamic reproduction](https://github.com/Monty-Dabas/Thermodynamics-Reproducibility/tree/b3b105457910b9e682b99f755f7e5e7dc4ec3f16),
[material response](https://github.com/Monty-Dabas/EMK-material-response-public/tree/dc580eb98b48a99be4f28c0d81fada29896ca803),
[atomic](https://github.com/Monty-Dabas/Atomic-validation-public/tree/cf7b9de38f1ae4594c82420685f22d4ca0adb161),
[quantum evidence](https://github.com/Monty-Dabas/Quantum-Classical-public/blob/cfe203f3ccfbfffce44130f7e180a3c8f698809f/evidence/EVIDENCE_INDEX.md).

Future reviewed adapters may add discrete group actions, local gauge
transformations, charge conjugation, CP/CPT, non-Abelian data, spontaneous
symmetry breaking, other crystal classes, diffeomorphism-specific tests,
full-wave propagation, actual Nyquist reconstruction, gravitational-wave
observations, and more. These are coverage targets, not implemented or
verified scientific claims. The source-only examples do not establish
RH, Yang–Mills continuum mass gap, global Navier–Stokes regularity, the
measurement problem, or a new theory of gravity.

**Challenge invitation:** submit reproducible conditions, protocol ID, input
and output, expected baseline, calibration and adverse results. Agreeing
synthetic examples are only a starting point; independent experimental
disagreement is important evidence. Do not post private or identifying data.
