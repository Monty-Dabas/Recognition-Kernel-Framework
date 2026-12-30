# WPT-02J — joint passive recognition of sufficient comparisons

30 December 2026. Additive specialization of the [adaptive EMK joint defect](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md), [recognition-dependent tensor comparison](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/05-emk-vector-tensor/RECOGNITION_DEPENDENT_TENSORS.md), and existing WPT-02/02A source. No altered propagation law, source carrier, old data or certificate. The effective linear contrast is computed before asking for the remaining source coordinates. This is a finite passive model, not an operating wireless-power controller.

## Exact proof

The existing WPT-02 admitted carrier is H=[[x,a+ib],[a−ib,y]], 0≤H≤I. With exactly calibrated diagonals the blind pair v=(a,b) satisfies ||v||²≤R²=min(xy,(1−x)(1−y)). Every available pilot bounds one coordinate to a closed rational interval; an unobserved coordinate is bounded by [-1,1], which contains the entire passive disk. Let B be their rectangle. The compatible source set is C=B∩{v:||v||²≤R²}. Inconsistency is detected by the squared norm of the componentwise projection of zero onto B.

For command coefficient rows c_j from the existing source model, j is nondegrading relative to k precisely when (c_j−c_k)·v≥0 for all v∈C. To decide this exactly, put c=c_j−c_k. If the minimum box corner of c·v is nonnegative, there is no adverse point. Otherwise the box contains a strictly negative point. If the nearest point of B to zero already has c·v<0, it is a compatible adverse point. In the remaining case the constrained closest point in B∩{c·v≤0} lies on c·v=0: a purported strict interior minimizer distinct from the box minimum could be moved towards the box minimum while still feasible, reducing squared norm. Parameterize the line by t(-c_y,c_x), intersect its coordinate intervals, and clamp zero in the resulting rational t interval. The minimum squared norm m² is therefore rational. If m²<R², convex combination of the minimizer with a strictly negative box corner produces an adverse compatible point. If m²>R² none is compatible. If m²=R², the strict convexity of squared norm gives a unique minimum on the convex clipped rectangle, lying at c·v=0, so there is no strictly adverse point. This gives a complete contrast decision including tangent and zero-defect cases. It requires the declared stationary, passive source and exact diagonal; there is no analogous guarantee for stale calibration.

An exact codebook optimum is determined iff a command dominates every other feasible command. If none can be certified at zero or one pilots, acquire the missing quadrature pilot. After both pilots, choose the best estimated command among those proven no worse than fixed. Fixed is always eligible. The old two-pilot gate only switches when estimated margin exceeds 2epsilon; it is necessarily eligible under the new rule because each signed combined difference has error ≤2epsilon. Whenever the old gate switches its chosen maximum is also the new estimated maximum (same tie ordering); when the old gate stays fixed, the new choice is provably no worse. The zero/one-pilot optimum is also never worse. Thus no regression in modeled received fraction or maximum two-pilot budget compared with 02A under the stated source assumptions. Overhead-adjusted per-case physical energy is not asserted.

Matched conventional convex feasibility independently clips the box by the half-plane and minimizes squared norm by enumerating all corner/line intersections and projections on vertex-pair segments, plus the origin if inside. The closest point lies inside the polygon (zero) or on its boundary; all edges occur among the segments. The same strict/tangent criterion determines feasibility. This comparator uses exactly the same inputs, passive set, opportunity budget and objective, so it must tie. A weaker rectangle-only contrast policy is also recorded separately.

## Exact synthetic replay

Same 433 old rational carriers and 35,073 bounded-noise cases. Only the relevant first/quadrature noise pair is recomputed, with exact multiplicity for the two unused pilot noise coordinates. New separate fine-margin/edge lattice: x,y in {0,1/8,1/2,7/8,1}, a,b in {-2,-1,0,1,2}/64 admitted only by the original positivity constraints (241 carriers; 19,521 weighted bounded-noise cases). This is a constructed stress fixture, not independent held-out field data.

| Metric | WPT-02A frozen cases | Joint frozen cases | WPT-02A fine-margin | Joint fine-margin |
|---|---:|---:|---:|---:|
| Oracle-optimal | 34,587/35,073 | 35,073/35,073 | 12,960/19,521 | 15,390/19,521 |
| Maximum regret | 1/16 | 0 | 1/16 | 3/64 |
| Mean modeled received fraction | 0.6411662818 | 0.6420323326 | 0.5137448133 | 0.5188018672 |
| Mean pilots | 1.9846035412 | 1.9846035412 | 1.9336099585 | 1.867219917 |
| Budgeted useful fraction | 0.5626523956 | 0.5634123943 | 0.4522572913 | 0.4585936157 |
| Worse than fixed | 0 | 0 | 0 | 0 |

The last fraction increases by approximately 0.135% relative on the frozen noisy lattice and 1.401% on the constructed edge/fine-margin lattice with the existing illustrative budget. Zero observations suffice in 1,296 weighted fine-margin cases because calibrated passivity forces a zero blind pair. On frozen noisy cases the rectangle-only conventional contrast criterion already ties; on the fine-margin cases it achieves the same received fractions but counts the legacy first pilot at zero defect. The fully matched conventional convex controller ties **all 55,027 cases**, including 433 noiseless cases. No unique superiority over conventional convex optimization is demonstrated. The older WPT-03 real-data and WPT-04 simulation evidence remain unchanged and are not revalidated by this extension.

Replay from this directory with Python 3.12:

    python -B adaptive_joint.py --check
    python -OB adaptive_joint.py --check

[Exact Python implementation](adaptive_joint.py) and [certificate](adaptive_joint_certificate.json), which binds the two frozen certificate hashes. Includes inconsistent source, passive tangent and unobserved-contrast negative controls. No transmission distance, actual power, actual energy efficiency, external hardware or field safety outcome measured.
