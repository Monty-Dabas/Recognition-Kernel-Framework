# Executable physics equations — public SDK reviewer guide

**Monty · Celextrix** | 13 offline examples; exact rational arithmetic, explicit
models and adverse controls. Python 3.12; no runtime dependencies.

A physicist can run these examples without our development environment,
a private dataset, an instrument, or a cloud account. They intentionally
separate (1) the mathematical identity/declared physical model, (2) its
finite executable witness, and (3) empirical admission. They do not replace
the source proofs and their larger certificates.

## Run and challenge

From the public Recognition-Kernel-Framework checkout:

```sh
git rev-parse HEAD
python3.12 -B -m recognition_sdk.physics_examples --list
python3.12 -B -m recognition_sdk.physics_examples
python3.12 -OB -m recognition_sdk.physics_examples --json
python3.12 -B -m recognition_sdk.physics_examples --example general-relativity --example einstein-maxwell --json
python3.12 -B -m unittest discover -s sdk -p test_physics_examples.py
python3.12 -OB -m unittest discover -s sdk -p test_physics_examples.py
```

A PASS means the supplied exact residuals vanish and the intentionally wrong
comparison has at least one nonzero residual. A missed negative control
or nonzero positive residual raises an exception, including with Python -O.
JSON prints individual rational values as strings (integer literals also
occur in diagnostics), the SDK engine baseline and the scope. There is no
tolerance threshold. Source revision of the examples is the checkout HEAD;
the SDK's existing engine baseline is a separate pin checked before execution.

For a local review wheel, use the existing [offline wheel instructions](README.md#local-review-wheel-optional);
the wheel built from a revision containing the physics module provides this
same CLI outside the checkout. This does not publish a new PyPI release.

## Equations and case-by-case scope

| Example CLI name | Equation checked / executable witness | What is *not* established by the witness |
| --- | --- | --- |
| `special-relativity` | IN1 Lorentz norm and two-by-two determinant; PR2 rest relation E²−p²=g². Rational boost beta=3/5; rest g=4 maps to (5,−3,0,0); a changed coordinate fails. | Universal physical Lorentz covariance or dimensional c from cut primitives. |
| `general-relativity` | G + Lambda g = 0, Schwarzschild–de Sitter equatorial point. Compute metric jets, Christoffel symbols, Riemann, Ricci and the Einstein tensor; all 16 residual components vanish with nonzero selected Riemann component. Dropping Lambda fails. | Unconditional native selection of Einstein action, arbitrary metrics, an observed spacetime, or a full formal derivation. |
| `einstein-maxwell` | G + Lambda g = kappa T_EM and source-free radial electric flux. Reissner–Nordström–de Sitter fixture; compute stress tensor from antisymmetric F independently of curvature; omit charge to fail. | Matter coupling/Maxwell action derived from primitives, measurement or general global electrovac solution. |
| `observer-curvature` | R8.1: [PAP,PBP] = P[A,B]P − (PAQBP−PBQAP), Q=I−P. Full compressed curvature is 2P; reduced curvature is zero. Dropping the complementary excursion fails. | Identification of abstract operator curvature with measured spacetime curvature. |
| `paired-field-dynamics` | R29.3–5: e=N b, 2||e||²=||b||² and both induction updates. Use the two-role source map at three cyclic addresses; corrupt one field value to fail. | Electric/magnetic identification, impedance or an empirically selected medium. |
| `causal-dispersion` | R35/R38 leading dispersion: L*=(lambda_x+lambda_y)/2−lambda_x lambda_y/16. Four exact rational unit-phase samples approach coefficient c²=1/2; wrong c²=1 fails. | The asymptotic reliable-signal upper/lower theorem itself; physical light speed. |
| `native-phase` | R42.1 finite Cayley chart for V=(3I+4J)/5 where J²=−I; (I−J/2)V=I+J/2, VᵀV=I. Incorrect midpoint fails. | Choice of continuous phase branch, dimensional energy, or the general exponential proof. |
| `wheeler-dewitt` | H57 selected vacuum model: −P₀²+P₁²+P₂²=0, positive-frequency mode k=(3,4), E=5. SDK computes first and second exact phase-evolution jets; iA′=EA, A″+|k|²A=0. Wrong frequency branch fails. | Full 3+1 local constraint closure, general quantum-gravity solution or physical time calibration. |
| `maxwell-wave` | Standard vacuum Maxwell comparator in c=1 units: div E=div B=0, curl E+∂B/∂t=0, curl B−∂E/∂t=0. Plane-front profile E_y=B_z=f(x−t), energy flux; wrong magnetic sign fails. | A new native derivation of Maxwell's equations or laboratory propagation. |
| `thermodynamics` | Standard Maxwell reciprocity comparator: ∂S/∂V=∂p/∂T with S=−∂F/∂T and p=−∂F/∂V. Exact central differences of one declared quadratic Helmholtz potential; one-sided nonintegrable pressure term fails. | A measured equation of state or a new thermodynamic selection law. |
| `first-law` | Standard closed-system balance comparator Delta U=Q_in−W_out; typed exact readout of declared normalized inputs; altered work fails. | Calibration, material identification or an entropy-production law. |
| `yang-mills-rates` | YM52 selected free compact protocol: gamma_even=a+b, gamma_odd=tr(C)/4, gamma_full=min of the two. Independently construct odd quaternion and even adjoint finite-sector generators; rank-two weights (0,2,3) vs rank-one (0,0,5). A false positive full rank-one gap fails. | All modes independently reproduced, interacting continuum Yang–Mills or the Clay 4D mass-gap problem. |
| `resistor-ladder` | R46.1: T_j(y)=(g_j+y)/(1+s_j(g_j+y)), independent exact KCL Gaussian nodal solve and power balance; incorrect admittance fails. | A fabricated or measured circuit or device deployment. |

The equations use normalized dimensionless observations. In the geometrized
relativity fixtures the coordinate convention is signature (−,+,+,+),
r>0, theta=pi/2, and the static chart f>0, with
f=1−2M/r+q²/r²−Lambda r²/3. The Maxwell normalization is
kappa T_ij=2(F_i^a F_ja−g_ij F_ab F^ab/4), equivalently the index order
implemented in the tensor contraction. The physical coupling and geometry
ansatz are supplied. The stress is computed from F_tr=q/r², not inferred
from the Einstein tensor. The derivative routine is specific to this
metric family; it is not a generic symbolic GR engine.

The SDK supplies typed finite rational linear readout, residual comparisons
and fixed-word composition. Nonlinear physical quantities (determinants,
metric jets, tensor contractions, circuit solve, etc.) are explicitly
computed by the examples outside that linear API. Hence these are real SDK
consumers, not new core capabilities, not a hidden simulator, and not a
claim that the existing SDK spontaneously derives arbitrary physical laws.

## Trace the established proof sources

The following immutable source revisions distinguish the new small fixtures
from the existing written results and full source-specific verification.
The linked remote files are not bundled into, or hashed by, the wheel.

- Relativity: [IN1](https://github.com/Monty-Dabas/Publications/blob/3bb9c4e97e1b6fa368292ae3d47ce928f50e7fe1/papers/native-common-cone-limit/sources/IN1.md),
  [PR2](https://github.com/Monty-Dabas/Publications/blob/3bb9c4e97e1b6fa368292ae3d47ce928f50e7fe1/papers/native-common-cone-limit/sources/PR2.md),
  [CCL-1 checks](https://github.com/Monty-Dabas/Publications/blob/3bb9c4e97e1b6fa368292ae3d47ce928f50e7fe1/papers/native-common-cone-limit/CHECKS.json).
- GR / Einstein–Maxwell: [MG-4/MG-7 derivation](https://github.com/Monty-Dabas/Publications/blob/f0f1c1650e914b7eaf3bf64ddb7df9f543c92a56/papers/ugd-kahler-propagation/NATIVE_METRIC_DYNAMICS.md)
  and [recorded certificate](https://github.com/Monty-Dabas/Publications/blob/f0f1c1650e914b7eaf3bf64ddb7df9f543c92a56/papers/ugd-kahler-propagation/CERTIFICATE.json).
- Native physics: [R8](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/929b2e3725f85f94e8e955b59525e7c120ef9df8/02-relational-response/CURVATURE_OBSERVATION_R8.md),
  [R29](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/929b2e3725f85f94e8e955b59525e7c120ef9df8/02-relational-response/NATIVE_PAIRED_FIELD_DYNAMICS_R29.md),
  [R38](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/929b2e3725f85f94e8e955b59525e7c120ef9df8/02-relational-response/NATIVE_UNIVERSAL_SIGNAL_CONE_R38.md),
  [R42](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/929b2e3725f85f94e8e955b59525e7c120ef9df8/02-relational-response/NATIVE_PHASE_GENERATOR_R42.md)
  and [R46](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/929b2e3725f85f94e8e955b59525e7c120ef9df8/02-relational-response/NATIVE_RETURN_PORT_R46.md),
  with [existing verification scripts and evidence](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/tree/929b2e3725f85f94e8e955b59525e7c120ef9df8/04-operator-evolution).
- Wheeler–DeWitt / relational clocks: [H57](https://github.com/Monty-Dabas/Publications/blob/3bb9c4e97e1b6fa368292ae3d47ce928f50e7fe1/papers/native-volume-clock-minisuperspace/THEOREM.md)
  and [H57 tests](https://github.com/Monty-Dabas/Publications/blob/3bb9c4e97e1b6fa368292ae3d47ce928f50e7fe1/papers/native-volume-clock-minisuperspace/tests/test_volume_clock.py).
- Yang–Mills: [YM52 source and assumptions in the physics ingredients map](https://github.com/Monty-Dabas/Recognition-Physics-Derivations/blob/929b2e3725f85f94e8e955b59525e7c120ef9df8/PHYSICS_INGREDIENTS.md).
- Classical thermodynamic comparators are intentionally standard identities;
  for the framework's separate model-specific and empirical-data work, see
  [the thermodynamics reproducibility repository](https://github.com/Monty-Dabas/Thermodynamics-Reproducibility)
  and [NTO 1–51 research index](https://github.com/Monty-Dabas/Publications/blob/6ea61117ba5bcd67e5004874af75dc7f68bcc3eb/README.md#nto4951-continuation-exact-recognition-price-threshold).

To challenge an example, modify the declared input in a local copy, record
the actual revision and outputs, and derive an independent comparator; do
not edit the pinned engine baseline to force a pass. For empirical work,
specify the physical calibration, units, noise and independent measured
data before comparison. Report negative as well as confirming results.
The original certificates, theoretical sources, notices and rights remain
unchanged. See [public review notice](../NOTICE.md) and [patent notice](../PATENT_NOTICE.md).
