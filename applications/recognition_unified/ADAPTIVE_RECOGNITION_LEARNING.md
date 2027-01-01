# NRLE v0.2 — Adaptive Nonlinear Recognition Learning Closure (ANRLC-1–5)

Monty · 1 January 2027 · exact finite supervised learning.
Continuation of [NRLE v0.1](NATIVE_RECOGNITION_LEARNING.md), PR #53,
main revision `f2c0367f730f6d565221785ff246fbfcf67922b8`. Prior source and
certificates remain unchanged. No new foundational postulates or assumptions
about the data-generating distribution; all statements specify their finite
input/output contracts. This is not a proof of general intelligence, physical
EMK curvature, RH or P vs NP.

## Source integration (what is actually used)

* [NSB1/NSB2 nonlinear adapter](NONLINEAR.md) and its pinned Publications
  [NSB1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/nonlinear-spectral-blindness/NSB1_NONLINEAR_SPECTRAL_BLINDNESS.md):
  compressed readings alone need not determine nonlinear responses. Here the
  precise finite counterpart is a kernel/orthogonal-projection defect in a
  defined empirical response pairing, including a Walsh/XOR blind-mode fixture.
  No claim that NSB1's analytic coefficients or physical spectral invariants
  are measured in these datasets.
* [AEG-1 adaptive EMK](../../calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md):
  least exact orthogonal residual extension. Here refining one cut inserts one
  empirical contrast direction, with an exact squared defect. The pairing below
  is supplied by observed records, not an asserted spacetime metric.
* [IMC](../../calculus/04-emk-connection/INTRINSIC_MEMORY_CALCULUS.md) and
  [NRLE-2/3](NATIVE_RECOGNITION_LEARNING.md): same visible memory may conceal
  distinct future responses; exact minimal linear retained state for a frozen
  tree and additive future updates. No use of IMC's doubled positive-contraction
  dynamics, physical energy or IRH asymptotic assumptions.
* [CRF](../../calculus/04-emk-connection/COMPLEMENTARY_RECOGNITION_RETURNS.md),
  [ANR-3](ADAPTIVE_RETURN.md) and [adaptive nonlinear URE](ADAPTIVE_NONLINEAR.md):
  retain/certify the complementary branch of a cut rather than assume its
  absence. Here the return is the exact class-vector split of a finite
  multiset; not a proof of an isometric first-return recurrence or an energy law.

Standard connections: empirical conditional expectation, partition refinement,
weighted ANOVA/Gini impurity decrease, Boolean cut conjunctions, decision
trees and randomized-tree ensembles. No priority claim over those methods.

## Contract and notation

Let H be a finite nonempty multiset of labeled records (x,y), y in a declared
alphabet of C>=2 classes. A declared finite binary observable menu b(x) has m
components (possibly nonlinear). The **atoms** are nonempty observed equivalence
classes of identical complete menu bits. A tree of successive binary cuts,
including conjunctions of menu bits, induces an observed partition P coarser
than the atom partition A. All branches used for training have positive mass.
Let n_U be number of records in cell U, h_U the vector of class counts, and
p_U=h_U/n_U its empirical class-response vector. Let Y=e_y be the one-hot
response on each individual record.

We use the positive counting pairing on real functions on individual record
indices, summing their dot products. For cell-constant vector responses,
P_P is orthogonal projection (replace every row by the cell mean). There is no
assumption of IID, stationarity, smoothness, label purity or independence.
Historical records (or independently authenticated sufficient statistics)
must actually be available for a new cut; stored old parent counts do not
supply missing measurements. Distinguish empirical projection from NRLE's
+1-smoothed leaf prediction; closure below concerns the unsmoothed empirical
response and its squared-loss objective, not exact equality of smoothed
probabilities across different cell masses.

## ANRLC-1. Finite nonlinear spectral blindness and exact response defect

Define explained response norm

    S(P) = sum_U ||h_U||²/n_U

and unresolved recognition defect

    D(P;A) = S(A)-S(P) >= 0.

**Proof.** P_P Y has value p_U on U; squared norm is sum n_U||p_U||².
The projection ranges are nested V_P subset V_A, so P_P P_A=P_P and
P_A-P_P is an orthogonal projection onto V_A intersect V_P-perp.
Consequently D=||(P_A-P_P)Y||². Equivalently, expanding within each leaf,

    D = sum_U sum_{A_i subset U} n_i ||p_i-p_U||².

All weights n_i are positive. Thus D=0 iff all observed atom rates equal
their parent-leaf rates. If D>0, an atom with p_i!=p_U is an explicit nonlinear
blindness witness; the old read cannot identify its distinct empirical
response. QED.

Single candidate blindness is weaker than full closure. On the equally
weighted two-bit cube, y=x1 XOR x2, both singleton cuts have equal class rates
on their two sides yet the degree-2 Walsh response (-1)^y=(-1)^(x1+x2)
is perfectly nonconstant. The constant projection explains norm 2 and the
full atom projection explains norm 4, so D=2. The XOR cut has exact gain 2.
This is a finite signed-mode counterexample, not an identification of the
actual NSB1 physical spectrum. Conversely if two observations have identical
full menu bits and opposite labels, D can be zero while classification error
remains: no refinement within that menu can separate them.

## ANRLC-2. Adaptive EMK residual extension and exact gain

Split a positive leaf U into two positive children L,R. The single scalar
contrast on records in U

    v = 1_L - (n_L/n_U) 1_U

is orthogonal to all old cell indicators, with squared norm n_L*n_R/n_U>0.
The new cell-indicator subspace is V_P direct-sum span(v), since each
child indicator is a combination of v and 1_U. Thus the joint residual
Gram rank increment is one, which is the least possible extension retaining
the old partition and both child indicators. All vector-response corrections
arise by projecting each class onto this one new direction.

The squared norm of the new response correction is exactly

    G(U,L,R) = ||h_L||²/n_L + ||h_R||²/n_R - ||h_U||²/n_U
             = (n_L*n_R/n_U) ||p_L-p_R||².

**Proof.** Substitute h_U=h_L+h_R and n_U=n_L+n_R; expansion yields the
weighted contrast norm. Alternatively <Y,v>=n_L(p_L-p_U) and divide its
squared vector norm by ||v||². Since P_A contains the new indicator,
D(P_new;A)=D(P;A)-G. The empirical unaugmented Brier objective
sum ||Y-p_{cell}||²=|H|-S(P) therefore decreases by precisely G.
This proves the greedy largest-G selection is optimal for **one** admissible
split in the declared tested menu, not a globally optimal tree or a
guaranteed unseen-risk improvement. Ties use stable candidate index. QED.

On real data the implementation computes a histogram of one child for each
candidate, uses complementary return for the other, and compares exact
rational G. Candidate values are integers; matrix products count 0/1
indicators with signed int64 accumulator, and the declared row cap 2^31-1
bounds every histogram coordinate. Products and ratios for scores use Python
unbounded integer/Fraction operations. It is a histogram tree with a finite
adaptive EMK interpretation, not a distinct hardware operation.

## ANRLC-3. Intrinsic learning memory and complementary returns

For a fixed tree with l nonempty admissible leaf regions and arbitrary class
histories, the l*C leaf count coordinates are exactly sufficient for every
leaf's NRLE probability query and all subsequent provided labeled records.
They are minimum among rational-linear encodings of class histograms that
must answer every such future query; the nonlinear route is fixed metadata.

**Proof.** Each leaf query has p_j=(h_j+1)/(n+C). NRLE-2's one-extra-record
test identifies n+C and h uniquely: if two current probabilities agree and
the same class k is added in that leaf, the future probability increases by
(1-p_k)/(n+C+1). Since p_k<1, agreement forces equal n and then h.
Distinct admissible leaves have disjoint supports and class coordinates
have disjoint labels, so the leaf-class indicator row map has rank l*C.
The rank-nullity integer-difference argument of NRLE-2 proves the lower
bound. Add new labeled records to precisely the routed leaf coordinate;
merging two independent multiset batches adds corresponding vectors.
Nonlinear splitting paths do not alter this proof. QED.

One binary refinement needs exactly C additional unconstrained
rational-linear count coordinates: h_U and a **supplied true** h_L recover
h_R=h_U-h_L. The old rank l*C increases to (l+1)*C and retaining only h_U
fails: histories containing one record of either label on each side, with
labels swapped, have identical parent counts and distinct children.
This is the IMC/complementary-return obstruction and constructive repair.
It does not permit reconstructing erased raw training records from memory.
The executable return checks dimensions, nonnegativity and conservation;
truth of the supplied historical branch count requires source replay or
other authenticated evidence, not merely agreement with the parent total.

Leaf-only storage avoids redundant internal parent counts. This is a minimum
for the specified **single** frozen tree, not the ensemble's jointly minimal
state, not bit/byte optimality, and not a lower bound for a smaller query
interface that asks only a final averaged ensemble decision. An ensemble
may have intersecting/redundant leaf indicators. Split thresholds, tree
metadata, integer widths and compiler scratch space are excluded from scalar
slot counts. Every tree is trained on the same multiset in the pilot.

## ANRLC-4. Demand-driven nonlinear recognition learning closure

Given H and menu A, start from any admitted P. If D>0, by ANRLC-1 take a leaf
U containing an atom A_i with p_i!=p_U. Necessarily 0<n_i<n_U. Split off
A_i using the nonlinear predicate "all menu bits match A_i" (a finite Boolean
conjunction). Its complement within U is nonempty. ANRLC-2 then gives G>0:
if G=0 the two child means agree and both equal p_U, a contradiction.

Every such split increases the number of observed leaves by one, bounded
by the number a of observed atoms. Therefore after at most a-l initial
splits one obtains D=0. Conversely D=0 means no refinement by any predicate
measurable in the full menu can improve the empirical objective, since all
atom means equal the leaf mean and so does every union of atoms. The D
telescoping identity through any sequence is exact. QED.

This proves a finite closure with no distribution assumption; **not** a
polynomial bound in the number of original bits (a can be exponential),
not the minimum number of selected predicates for global closure, not
generalization, and not closure under new future records or new features.
Budgeted greedy local tree growth may stall even though D>0 (XOR); the
explicit atom repair path can certify CLOSED or give HOLD with a specific
atom, its two actual count vectors, and exact positive gain. Its historical
source-read cost is explicit. Replay rejects mismatched leaf history; it
cannot cryptographically authenticate data from a third party.

## ANRLC-5. Frozen-state execution and ensemble matching

For each fixed tree, route the input using its cut path, read the leaf count
and normalize via NRLE-1's +1 smoothing. Every conventional materialized
two-child histogram implementation that evaluates exactly the same menu,
training records and deterministic candidate order produces identical trees
and predictions: induction at each node uses h_L+h_R=h_U, exact score and
tie-break, then the same child subsets. The average of K exact probability
vectors is in the simplex. Equality of every component tree prediction
implies equality of the average, regardless of differing tree structures
across seeds. This is a matched **conventional** model, not a result about
the superiority of recognition over the conventional algorithm; optimized
conventional implementations also use subtraction of parent and child
histograms. K and depth trade memory/compute for accuracy.

One split search at n rows, t sampled cuts and C classes involves
O(n*t*C) dense histogram multiply-adds and O(t*C) additional exact score
arithmetic; complementary return avoids a second dense histogram but its
implementation overhead can dominate. A depth cap d gives at most 2^d
leaves in a tree, also bounded by admitted records. Frozen prediction and
update route in O(d) cut tests after feature encoding; normalization costs
O(C) arithmetic excluding big integers. Ensemble averages K trees. Atom
closure replays rows and scans atoms; no generic speed bound above direct
histogram methods, and no actual RAM or energy measurement.

## Real-data evaluation protocol

Same four scikit-learn bundled real datasets and exact split index/data hashes
as v0.1: Iris 150, Wine 178, Wisconsin diagnostic breast cancer 569, optical
handwritten Digits 1,797. Same test rows, same fit+dev training labels. No
clinical deployment. The menu's lower empirical fifth-quantile thresholds and
up to ten representative feature cuts are selected using fit labels only.
The menu contains threshold comparisons plus all pairwise XORs of the chosen
representatives (different original features). The tree training labels are
explicitly masked outside fit+dev; held-out labels are consulted only to
score predictions. Encoding test features using the frozen menu does not
change thresholds or training. The source class alphabet is declared.

Fixed hyperparameters for this pilot: K=25 trees; max depth 13, minimum child
size 2; first tree tests all declared menu components, remaining trees
deterministically subsample up to 48 components per node. No bootstrapping,
all trees see fit+dev. Training objective is exact empirical Brier improvement,
prediction +1-smoothed class probabilities. The planned four-atom
repair budget applies to a diagnostic copy of the first tree, *not* the
reported ensemble. Its residual and status are separately reported. Data
partitions and all settings are fixed within the replay; this is one
deterministic split and not a preregistered independent or multi-seed study.
Historical v0.1 test outcomes were already known before designing v0.2;
a genuinely fresh validation set is required for an independent claim.

Matched baselines: (1) independent materialized both-child histogram for the
same trees and exact rational probabilities; (2) scikit-learn decision tree and
random forest on identical encoded menu, training labels and held-out rows,
with the same depth/min-child and number of trees (their split/tie/sampling
and probability rules differ); (3) raw-feature decision tree and v0.1
archived raw-feature logistic/forest/MLP using identical dataset partition,
which are stronger task-level comparisons but not identical representations.
The matched Python timings are single paired observations including tree
training, excluding separately recorded menu compilation. Floating ML
outcomes and latency are observational, not exact correctness assertions.

### Observed held-out accuracy (correct / test)

| Dataset | NRLE 0.1 | Adaptive first tree | NRLE 0.2 ensemble | Matched exact both-child | Same-menu sklearn forest | Archived raw MLP |
|---|---:|---:|---:|---:|---:|---:|
| Iris | 33/39 | 36/39 | 36/39 | 36/39 | 36/39 | 36/39 |
| Wine | 41/45 | 41/45 | 45/45 | 45/45 | 45/45 | 45/45 |
| Breast cancer | 133/143 | 131/143 | 135/143 | 135/143 | 138/143 | 139/143 |
| Digits | 234/454 | 387/454 | 434/454 | 434/454 | 440/454 | 440/454 |

Digits 51.54% -> 95.59%, +200 correct (+44.05 percentage points); best
conventional matched-menu forest is still ahead by 6 cases. All four primary
ensemble results improve over v0.1, at substantially **greater** memory and
compute. The first breast-cancer tree alone is worse than v0.1. The exact
matched conventional trees tie every individual held-out vector and averaged
vector, for 17,706 matches. The v0.2 ensemble retains 37,120 leaf-class
coordinates on Digits vs 73,990 redundant all-node coordinates, but v0.1's
different/less capable menu required only 420. This is not a v0.1 memory saving.
423 nonlinear splits in Digits are actual XOR cuts, not merely a declared
operator catalogue (see frozen exact count). The separate four-atom repair
closes Iris on the supplied training atoms; Wine, breast cancer and Digits
remain HOLD. It does not guarantee improved held-out accuracy.
In the archived paired run, native vs both-child training was approximately 67 vs 56 ms (Iris), 159 vs 168 ms (Wine), 383 vs 348 ms (breast cancer), and 2,949 vs 2,655 ms (Digits). The native Python implementation is slower in three of four; single-run timings are not robust speed evidence.
The XOR obstruction and identical-atom conflicting-label control make the
difference between empirical closure and perfect classification explicit.

## Replay

[Native engine](adaptive_recognition_learning.py) ·
[Replay](adaptive_recognition_learning_replay.py) ·
[Exact certificate](adaptive_recognition_learning_certificate.json) ·
[Observed benchmark](adaptive_recognition_learning_benchmark.json).
Uses the existing pinned [requirements](learning_requirements.txt).

```sh
python -m pip install -r applications/recognition_unified/learning_requirements.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python applications/recognition_unified/adaptive_recognition_learning_replay.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -O applications/recognition_unified/adaptive_recognition_learning_replay.py
# Optional rerun observed timings and conventional baselines without writing:
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python applications/recognition_unified/adaptive_recognition_learning_replay.py --benchmark
```

17,933 exact algebra checks: exhaustive child histogram triples; all 256 Boolean response
masks on a three-bit cube; independent exact tree comparisons; complete
atom closure; additive merge; XOR, conflicting labels, budget HOLD,
inconsistent history and type controls. The CI gate checks exact frozen
replay in both ordinary and optimized Python. Empirical exact replays verify
finite contracts; proofs establish identities, not finite tests alone.
The engine remains an additive NRLE backend; application-wide URE/RIA
learning router, online authenticated history expansion and direct UGD/
entropic execution are not yet integrated. Next: minimum joint ensemble
rank, efficient sparse inference, calibrated held-out abstention and
fresh out-of-domain validation.
