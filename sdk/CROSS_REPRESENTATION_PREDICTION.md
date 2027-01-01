# CRP-1 — Common Recognition Prediction: exchange, blindness and repair

**Monty · 2 January 2027.** A prospective common mathematical challenge,
built on the existing Recognition Kernel SDK and CRM-1 observation principle.
The proof is elementary linear algebra and minimax reasoning, not a claim
of literature-wide novelty or a new universal physical law.

## The mathematical result (before numerical comparisons)

Let X be a finite real vector space, J a linear involution (J²=I), and define
P+ = (I+J)/2, P− = (I−J)/2. These are complementary idempotents:
P±²=P±, P+P−=0, P++P−=I. For an observation map M with MJ=M and
a scalar target T with TJ=−T, one has M P−=0 and T P+=0.

**CRP-1.** For any admissible pair z,Jz, Mz=MJz while T(Jz)=−Tz.
If Tz≠0, no function of Mz alone can recover both targets. For any scalar
estimate q on the common observation, the triangle inequality gives

$$
  2|Tz| = |(q+Tz)-(q-Tz)| \le |q+Tz|+|q-Tz|;
  \qquad \max(|q-Tz|,|q+Tz|)\ge |Tz|.
$$

The bound is sharp at q=0. For randomized estimators with the same
output distribution conditional on the common observation, taking expectations
gives the same lower bound on worst-case expected absolute error. It is a
two-state lower bound, not an average-case performance claim. Acquiring any
additional observation rows H with ker([M;H]) contained in ker(T) repairs
the unrestricted linear recognition task exactly. The minimal number of
unrestricted extra scalar rows is rank([M;T])−rank(M) (each row raises
rank by at most one; adjoining a basis extension attains the bound).
A physically available sensor catalogue can require more rows or have no repair.

**Common two-coordinate instance.** z=(a,b), J exchanges the labels, M=(1,1),
T=(−1,1). With S=a+b, D=b−a, the pair predicts S'=S, D'=−D, and sharp
sum-only minimax absolute error |D|. One independent labeled second reading
b suffices: D=2b−S. The existing typed compiler must refuse M→T and admit
[S,b]→T with coefficients (−1,2). The source is unrestricted for the rank
statement, and the paired preparations must actually be admissible for the
domain experiment. No assumption of universal geometric flatness, common
dynamics, exchange symmetry of nature, or shared units between domains.

## Predictions locked before synthetic comparison

The [preparation design](../recognition_sdk/cross_representation_design.json)
contains 17 new protocols (one source-qualified public implementation/evidence
repo each), each with one explicit pair, preparation map, common within-pair
unit, tolerance, and acquisition instructions. The source pins are prior
domain navigation; **they do not prove or certify these new experiment designs**.
The [prediction file](CRP1_PREDICTIONS.json) contains no observed data. It was
generated before the separate synthetic comparator, with SHA-256 content
commitment:

```text
a91a5be28363de397a2261fec224d43af9b7ec0d15e37c7bb20fe14fc573dd1a
```

| Proposed route | S (both runs) | D before exchange | D after exchange | Interpretation |
| --- | ---: | ---: | ---: | --- |
| IoT | 2200 counts | 200 | −200 | ADC sample order; existing instrument replay |
| Physics: two 1 kΩ branches | 4 mA | 2 mA | −2 mA | 1 V / 3 V drive exchange, ideal calibrated ohmic law |
| Quantum calculator | 1 | 1 | −1 | Ideal site-occupation expectation of basis preparations |
| AI evidence | 1 bit | 1 | −1 | Two labeled binary evidence slots; not LLM accuracy |
| IEL | 10 test counts | 4 | −4 | Tagged test record quantities |
| Thermodynamics | 40 J | 20 J | −20 J | Two separate 10 J/K systems; 1 K / 3 K increments |
| Quantum archive | 2/5 | 1/5 | −1/5 | Matched loss-summary labels |
| Energy / CALCE | 1 | 1/2 | −1/2 | Stage-share summary labels |
| Atomic, materials, biotech, crypto, red-team, seam, ECL, RNKE-GATE, Equilibria | 7 (each route's own unit) | 3 | −3 | Distinct scoped labeled-feature or software protocols in the design |

The last nine use deliberately shared synthetic numbers, not measurements
or evidence that the original domain implements this precise protocol.
An archive-label exchange verifies information retention, not physical
exchangeability of samples, reversal of time, or a new mechanism. Physical
models specify a realizable controlled intervention and can fail because
of preparation, measurement, calibration, noise or model inadequacy.

## Run first, then acquire a separate result

From the public central SDK checkout, Python 3.12, no runtime dependencies:

```sh
python3.12 -B -m recognition_sdk.cross_representation_prediction --predict > prediction.json
# Retain the file and sha256 independently before collecting observations.
# For a software-only replay, generate an independent-of-prediction comparator:
python3.12 -B -m recognition_sdk.cross_representation_prediction --synthetic-observations prediction.json > synthetic.json
python3.12 -B -m recognition_sdk.cross_representation_prediction --compare prediction.json synthetic.json
python3.12 -OB -m unittest discover -s sdk -p test_cross_representation_prediction.py
```

For a real experiment, do **not** use synthetic.json as measured evidence.
Copy the [separate record format](CRP1_SYNTHETIC_OBSERVATIONS.json) and
replace records with newly acquired, explicitly labeled measurements. Supply
only completed routes; omitted routes report NEED_EVIDENCE. Set evidence_kind
to independently-supplied or archived honestly; these labels are not
authenticated. Each run A/B must report three distinctly acquired quantities:
an aggregate, an independently observed signed contrast, and a separately
acquired labeled b for the repair. Use exact rational/decimal strings for
both outer interval endpoints, not binary floats. Record setup, dates,
calibration, uncertainties, raw data and independent commitment externally.
The module rejects modified commitments, mixed units, duplicate records
and reversed intervals; it cannot certify that measurements are independent
or that a hash existed at a given time. A separate trusted timestamp,
public preregistration, or custodian can establish timing for a future test.

The comparison tests the initially predicted sum, contrast and second
reading in each run, the unchanged-sum and reversed-contrast relations,
and the held-out contrast against the interval computed using **only**
the new sum and labeled second reading. The measured contrast is not used to
construct the repair prediction. The tolerance is a declared absolute
comparison allowance; interval overlap is inconclusive, containment is
consistent under the supplied error model, and disjointness is a falsifier
candidate. For the exchange residual use twice the per-readout tolerance.
A compatible repair interval is not proof of exact equality or independent
data acquisition. Calibrate tolerance independently *before* committing;
do not tune it to the observed data. If an aggregate itself encodes which
preparation occurred, or there is side information, the sum-only minimax
statement no longer describes the observer.

## Local computational result

The design and prediction file were fixed before running the separate
software comparator. It computes ideal ohmic currents, basis-state
populations, constant heat-capacity energies, and labeled feature sums/
contrasts from preparation values, without reading predicted outputs.
17/17 synthetic routes and 170/170 comparison checks are consistent.
The adverse control leaves the contrast unchanged after exchange in each
route; all 17 yield FALSIFIER_CANDIDATE. The existing IoT Instrument is
also called directly with two different ADC frame orders and returns
exact opposite adjacent differences. The remaining digital/archived
routes are illustrative scalar fixtures, not invocations of every
application's native program or new empirical measurements. The
same six test methods also exercise the sharp bound against a finite
independent grid, omitted/uncertain readings, digest mutation and units.
They pass in ordinary and optimized Python. The mathematical proof above,
not the finite enumerations, establishes the scoped theorem.

**Invitation:** choose any supported protocol or supply a new explicitly
admissible labeled-pair design. Record the prediction before acquisition
and return the separate results, including failures. The shared recognition
criterion can be tested across representations; this is not a demonstration
that all physical systems implement it or that every repository has
independently reproduced the experiment. Original notices and engine pins
remain unchanged.
