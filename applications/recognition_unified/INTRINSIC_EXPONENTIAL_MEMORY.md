# NRLE v0.6 — Intrinsic Exponential Memory Compression (IEMC-1–6)

Monty · 1 January 2027. Additive continuation of [NRLE v0.5](NATIVE_EXPONENTIAL_LEARNING.md)
at [545d5de](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/commit/545d5de1518845d3db32c5777ba9ebf63c79e2b6).
This work deliberately distinguishes *exact probability memory*, *compact
encoding*, *known-route side information*, and *certified target decisions*.
No new foundational axiom or statistical model. The original cut, curvature,
retention rate, frozen trees, exact probabilities and the separate NGRE
development are not changed.

## Mathematical selection audit: the best source is the one that proves the target

| Existing source, pinned or local at the v0.5 base | Decision for this task |
|---|---|
| [MR-04](../../theorum/morphic_recognition/04_future_complete_linear_recognition.md) | **Primary criterion:** preserve all declared future responses. Its linear dimension lower bound is not a finite bit lower bound; derive the latter on actual discrete words below. |
| [MR-05](../../theorum/morphic_recognition/05_seam_memory_gluing.md), [IMC](../../calculus/04-emk-connection/INTRINSIC_MEMORY_CALCULUS.md), [CRF](../../calculus/04-emk-connection/COMPLEMENTARY_RECOGNITION_RETURNS.md) | **Primary memory discipline:** retain ordered returns and don't replace forgotten complementary effects by zero. A label in multiple routes can be shared exactly. Their specific positive-carrier Hankel ranks are not assumed for supervised affine events. |
| [NJC-1 T5](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/native-jacobian-cut-certification/THEOREM.md), [RC-1](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-einstein/RESTORATION.md), [NECL-2/3](NATIVE_EXPONENTIAL_LEARNING.md) | **Active quantitative engine:** bounded complementary contraction and chronological affine composition. Exact tail mass, not heuristic decay. |
| [Original exponential change operator](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/verified/vault-latex/operator_exponential/main.tex), F00-E, SGC | Reuse v0.5 source identity; **do not** run extra circular/hyperbolic matrix exponentials in memory encoding. Undamped reflection exponentials can grow and stationary marked rotations preserve information. |
| [IRPS](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/emk-recognition-geometry/INTRINSIC_RANK_PRESERVATION.md) | Independent confirmation of the essential distinction: finite signed correction can attenuate while preserving rank. Its skew-Cayley feedback is not the supervised update and is not substituted. |
| [GE4](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/generalized-euler-evolution/GE4_MINIMAL_OBSERVER_MEMORY.md), [GE3](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/generalized-euler-evolution/GE3_RETURNING_MEMORY.md) | Fixed self-adjoint heat moment rank is a different contract. It does not justify a Hankel truncation of the changing labelled stream. |
| [Entropy gates v5](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/entropy-gates/THEOREM.md) | Follow the prove-or-HOLD principle but use the actual simplex mass here, not a physical thermodynamic or voltage gate. |
| [Śūnya uniform capacity gap](https://github.com/Monty-Dabas/Publications/blob/1aacf3c4ad54dba79ca6676dc6df02095e906ad7/papers/shunya-uniform-capacity-gap/THEOREM.md) | Actual prime–Gamma source and fixed-anchor depth are distinct from classifier route memory. Do not transfer the arithmetic bound. |

The finite label rank below uses ordinary exact integer/digit arithmetic;
it is compatible with the admitted arithmetic but not a claim to have replaced
Python with a native UGD execution backend. The mathematical contribution
is the source-specialized exact memory obstruction and sharp shared
uncertainty gate, not invention of positional encoding, lossless compression,
or interval classification.

## IEMC-1. Exact exponential restoration is NOT finite information erasure

Use NECL-3's fixed rational rate r=a/b, 0<a<b, gcd(a,b)=1
(reduce a/b before constructing the integer block). For a word of m
one-hot labels k_0,...,k_(m-1) from a C-class alphabet, C>=2,

    A=a^m, B=b^m,
    w=(b-a) sum_(i=0)^(m-1) a^(m-1-i)b^i e_(k_i),
    p_out=(A p_in+w)/B.

**Theorem (exact ordered-memory floor).** Given m, rate and class alphabet,
the block w determines the entire word uniquely. Given also p_in, the final
exact probability vector determines it as well.

**Proof.** Reduce w modulo b coordinatewise. All terms except i=0 vanish;
the one marked component has residue (b-a)a^(m-1) mod b = -a^m mod b,
which is nonzero because gcd(a,b)=1. Thus the first class is determined.
Subtract its whole term and divide every coordinate by b. The resulting
vector has exactly the same formula for the remaining word of length m-1.
Induct to the empty word and verify zero terminal remainder. The final
probability gives w=B p_out-A p_in. This proves injectivity, not just
the absence of a sampled collision. The inverse rejects non-word
integer blocks via residues, nonnegativity and zero remainder.

For ANY fixed routing plan in which each event visits one leaf in a
specified tree, observing the **full exact endpoint bank of that tree**
with the fixed initial bank and visit plan gives all its leaf words by
the preceding proof. Re-interleaving in the known event order recovers
the global label word. There are C^m possible words, so every lossless
fixed-width state that determines these exact probabilities (and hence
the full declared future interface of v0.5 including empty read) needs
at least ceil(log2(C^m)) bits *given the plan, initial bank, alphabet,
rate and event count*. A variable-length code without a fixed-width
assumption has a different coding convention; no lower bound on physical
entropy or hardware bits is inferred. It suffices to encode the word as
the base-C number with chronological digits k_i, retaining leading
zeros through known m. Its range is 0,...,C^m-1. Therefore the bit
bound is attained, up to byte padding in the executable serializer.
With redundant, invalid or constrained labelled sequences the
admitted word count may differ.

This is a hard limit for exact restoration: an exponentially small
nonzero coefficient still contains exact information. It is compatible
with the finite rank preservation insight but is not a rank equality.
Even a single rational coordinate may encode a growing number of bits.
Claims of exact bounded-bit memory independent of m are incompatible
with this fixed-rate, all-words, full-probability interface.

## IEMC-2. Lossless exact compression, including routing cost

Two executable representations:

1. Standalone per-leaf word bank. Encode the word length at every leaf
   in canonical varints, concatenate all labels into one base-C
   payload. Restore the exact leaf probabilities by reusing NECL-3
   and the shared initial probability bank. No raw feature rows or
   external routing plan are needed to resume per-leaf inference/update
   (old routes are unnecessary once each ordered leaf word is known).
   It may cost more time to reconstitute the probability bank. It does
   not necessarily recover the global event order between leaves.
2. Plan-conditional global word. Store global labels once, sharing them
   across the trees, with exact fixed-width payload. For standalone
   reconstruction, also serialize the full route schedule: in each
   event the local leaf index in each tree is a mixed-radix digit.
   Route schedule cost is measured separately and charged when not
   already supplied. No “free” routing memory.

The native codecs are exact and agree with direct probabilities on
all admitted inputs. The strong conventional exact baseline stores
the common denominator and C-1 integer numerators per probability
row in canonical varints (last numerator determined by unit mass).
General zlib compression of both formats is an additional baseline.
Also show float64 probability cost, which is not an exact comparator.
These are serialized sizes, excluding the identical frozen model,
known class/rate/shape headers and transient decode work. They are
not live Python heap allocation, physical energy or universal
compression guarantees.

## IEMC-3. Joint complementary memory — sharp certified recognition

Switch the target *explicitly* to class decision. The exact probability
interface of v0.5 is not removed from main. In a known route schedule,
let I_i be the ordered event IDs visiting leaf i (m_i=|I_i|).
Let K_h be the **union** of the last h IDs in every leaf; h=0 gives
the empty set. Retain the corresponding labels once in a base-C
payload in sorted event-ID order. The set K_h is derived entirely
from the known schedule, independent of labels. It is not an
assumption of statistical independence.

For each leaf, let alpha_ij=(1-r)r^(m_i-1-local_position(j)).
The exact returned vector has lower part and missing mass

    L_i = r^m_i p_i0 + sum_(j in I_i intersect K_h) alpha_ij e_(k_j),
    rho_i = sum_(j in I_i minus K_h) alpha_ij,
    p_i = L_i + sum_(j in I_i minus K_h) alpha_ij e_(k_j).
    sum L_i + rho_i = 1.

The prior term is known and is NOT erased. If an earlier visit of
one leaf is retained because another leaf's suffix needs the same
label, reuse its actual weighted contribution. This is a concrete
MR/IMC-style cross-return memory sharing on an explicitly typed
finite source; not the CRF's unitary first-return coefficient.

For any valid query with selected leaf indices S, average these
equations to get L=mean L_i and rho=mean rho_i. Each missing event
has a nonnegative aggregate coefficient, so every completion has
p_j>=L_j and p_j<=L_j+rho; its total mass is one. The extrema are
**sharp jointly for any pair of classes** because assigning every
missing event to a single class moves ALL unresolved aggregate
mass to that class simultaneously. The same missing event contributes
consistently to every tree; no independent-per-leaf fictitious
completion is used. This assumes the declared one-hot alphabet
has no further side constraints on missing labels.

Let k be the smallest index maximizing L. Then all admissible label
completions have the same exact argmax k (smallest-index tie policy) iff

    L_k-L_j >= rho   for j>k,
    L_k-L_j >  rho   for j<k.                     (2)

Proof: p_k-p_j >= L_k-L_j-rho, which gives sufficiency including
the specified tie rule. Necessity if an inequality fails: assign
every unknown event label j and take the attaining lower gap.
If all completions have one winner, it must be k (assign missing
mass to k; rho=0 gives the deterministic tie). Therefore this is
a sharp prove-or-HOLD decision gate, not a guessed label. It
certifies agreement with the v0.5 model, not correctness of an
external ground-truth label. It presumes the declared plan and
retained labels are authentic. Independent cryptographic source
authentication is outside this module.

With h increased, K_h increases and uncertainty cannot grow;
a previously certified decision stays certified. Joint sharing
dominates a local plan-only suffix with the same horizon: every
local retained label is retained by the union. The joint gate
requires the original plan (or an equivalently retained weighted
incidence ledger); if the plan has been lost, do not reconstruct
it by guessing.

## IEMC-4. Actual bounded streaming mode and its obstruction

For routes arriving online, without the historical plan, retain at
each leaf its last min(h,m_i) labels as a base-C integer and capped
count min(h+1,m_i). Append by multiplication by C plus the new
label, modulo C^h, and update capped count. The cap h+1 denotes
an unknown prefix. Exact if m_i<=h: use the original initial
probability and NECL-3 block. Otherwise use its known suffix
w/b^h as L_i and rho_i=r^h; the unknown pre-suffix probability
is in the simplex. This is a larger enclosure than the plan-aware
one, because the earlier initial/known cross-leaf contributions
cannot be separately recovered. Gate (2) remains sufficient,
but need not be necessary for constrained, common-event online
histories. No discarded prefix is falsely reconstructed.

The number of possible per-leaf bounded protocol states is
R=sum_(k=0)^h C^k+C^h: all complete words of length <=h plus
overflow suffixes of length h. The implementation uses offsets
sum_(k=0)^(length-1) C^k followed by suffix rank, and packs leaf
states in mixed radix R. Its worst-case fixed serialized capacity
is ceil(log2(R^L)) bits up to byte padding for L leaves, independent
of the number of old observations. Not all combinations necessarily
occur under a particular ensemble; minimality of this global
online representation is not claimed. It answers any subsequent
query under the bound, and can continue online; it cannot provide
the full exact probability state if an old prefix is lost.

**No universal fixed-horizon full-decision guarantee for r=3/4.**
For binary class-1 probability in (0,1), the two maps rp and
rp+(1-r) have overlapping image interiors covering (0,1).
Starting at 1/2, repeatedly choose an inverse branch staying
strictly inside (0,1), h times. This gives a suffix of length h
whose image of (0,1) contains the decision boundary 1/2 in its
interior. From uniform prior, equally long all-zero and all-one
prefixes approach 0 and 1 respectively. For sufficiently long
prefixes, after the common suffix the decisions are opposite.
The suffix and capped counts are identical. Thus fixed h cannot
guarantee a correct non-abstaining full-model decision for all
words, even for one binary leaf. HOLD or additional authenticated
memory is essential. This is a genuine obstruction, not an
assertion that numerical decay is insufficient in every instance.

## IEMC-5. Execution selection: rational certification vs integer gates

For each bank of exact rational L_i and rho_i, choose the
positive common denominator of that row. Only the denominators
of the queried leaves need to be joined by lcm. If their lcm is D,
multiply each row's numerators by D/d_i and add. Comparing
integer margins against the total missing numerator proves (2)
because the common factor 1/(D |S|) is positive and cancels.
The same result can be obtained with a single global denominator;
it saves query scaling but can greatly expand the compiled cache.
The memory-first default is per-leaf denominators; global cache
is an optional measured speed tradeoff, not free storage. The
ordinary exact integer argmax using full probabilities is a
strong conventional comparison. Row-local integer gates and
global integer gates must match the exact Fraction gate. All
scales and cache sizes are measured separately from compact
serialized archives. No new logic gate hardware is claimed.

## IEMC-6. Demand-driven weighted return acquisition

When an authorized, exact label archive or other supplied observation
source and the route plan remain available, a specific query S does
not need to read the whole archive. Collapse all its leaf weights
at a common event identity j:

    beta_j = (1/|S|) sum_(i in S, j in I_i) alpha_ij,
    L0 = (1/|S|) sum_(i in S) r^m_i p_i0,
    p_S = L0 + sum_j beta_j e_(k_j),  beta_j>=0.

This is the true query-specific shared return, not a new temporal
or statistical assumption. The code seeds only the queried leaves
and clears the denominators locally to derive integer weights.
Equal event IDs are added before acquisition: one read supplies all
its contributions. After each authenticated read add its weight to
the observed component, subtract its weight from the unread mass,
and apply (2). Stop immediately on PASS, or return HOLD at a
declared read budget. With the full relevant sources accessible
the unread mass eventually vanishes, so it always agrees with
the full exact target, including ties.

**Optimal worst-case unread mass at a fixed number of reads.**
Sort the distinct events by nonincreasing beta_j, resolving equal
weights deterministically by event ID. For any k, the sum of the
first k weights is at least the sum of any k different weights:
if another set misses a heavier item in favor of a lighter one,
exchange them until it equals a top-k set. Thus residual mass
rho is minimized among all k-read acquisition sets. This is
not a proof that this order always minimizes the first PASS time
for the actual labels, since labels affect the margin; compare
against recent-first acquisition with the same stopping gate.
Unrestricted source reads and budgeted reads are both tested.
The archive and schedule remain side information; fewer reads
does not imply the external archive has been erased. A shared
cache across queries is optional, not included in the read counts.

## Real-data evidence and matched baselines

Four bundled sklearn datasets, same 25 v0.5 curvature trees, seed,
fit-only menu, development labels and held-out routes. Exact v0.5
probability hashes match on all 681 held-out vectors; every full leaf
state reconstructs exactly. No new fitting or test-label tuning. Dev
order is seeded shuffled, not physical time. HORIZONS=(0,2,4,8,16,32)
and fixed read budget 8 are declared experimental controls, not
optimized based on test outcomes. All results below concern agreement
with the earlier model, not new classification accuracy.

| Data | Test | Exact probability bank bytes | Packed leaf words bytes | zlib exact / leaf bytes (local) |
|---|---:|---:|---:|---:|
| Iris | 39 | 1,125 | 404 | 66 / 209 |
| Wine | 45 | 1,488 | 491 | 741 / 447 |
| Breast Cancer | 143 | 2,709 | 934 | 1,524 / 554 |
| Digits | 454 | 46,742 | 7,511 | 16,825 / 6,566 |

Digits obtains 6.22x uncompressed serialization reduction, 2.56x
after both formats are zlib-compressed, but exact probability zlib
is substantially smaller on Iris. Ordinary exact query-state decoding
is faster than rebuilding posteriors from packed leaf histories.
Full-plan Digits needs 9,554 route bytes + 186 global label bytes;
its 9,740 bytes is larger than standalone packed leaf words. The
minimal conditional label budget is 1,485 bits (447 ten-class events),
rounded to 186 bytes. It is NOT the total memory budget.

| Data | Dev | Joint h=2 retained labels | h=2 PASS | Joint h=8 retained labels | h=8 PASS | Online no plan h=8 PASS |
|---|---:|---:|---:|---:|---:|---:|
| Iris | 36 | 14 | 39/39 | 36 | 39/39 | 39/39 |
| Wine | 45 | 36 | 44/45 | 43 | 45/45 | 44/45 |
| Breast Cancer | 142 | 64 | 141/143 | 96 | 143/143 | 143/143 |
| Digits | 447 | 375 | 452/454 | 416 | 454/454 | 448/454 |

All certified decisions match the full exact v0.5 model. Zero wrong
PASS; uncovered cases HOLD. At h=2 the joint scheme gives 676/681
PASS with 489/670 labels retained **conditional on the route plan**.
At h=8 it gives 681/681 with 591/670 labels; the seed-specific result
is not a universal guarantee. Without a historical plan the bounded
h=8 online scheme gives 674/681 PASS and seven HOLD; at h=16 all
681 PASS on this fixture. Bounded online memory may be larger than
an exact compressed bank for short sparse histories: Digits h=8
serializes to 9,921 bytes, larger than 7,511-byte exact leaf words,
but has fixed worst-case capacity as future event count grows.
At h=2 its 2,770 bytes support only 16/454 Digits PASS, a material
quality tradeoff. Joint h=8 Digits label payload 173 bytes plus
9,554 bytes route plan, not merely 173 bytes end-to-end.

| Data | Read all relevant source events | Recent-first reads to PASS | Mass-first reads to PASS | Mass-first budget 8 PASS |
|---|---:|---:|---:|---:|
| Iris | 255 | 66 | 66 | 39/39 |
| Wine | 841 | 309 | 198 | 43/45 |
| Breast Cancer | 9,407 | 877 | 625 | 136/143 |
| Digits | 26,722 | 7,217 | 3,970 | 347/454 |

Both unrestricted acquisition policies certify all 681 exact
decisions. Reads count repeated event requests across test queries,
not distinct observations or memory bytes. Digits mass-first reads
45.0% fewer labels than matched recent-first stopping and 85.1%
fewer than reading every relevant event. This is an acquisition
advantage on the declared workload; constructing the weighted plans
costs considerably more than direct already-compiled exact argmax.
The local simulated read is cheap; no latency advantage on a real
external device is established. No ground-truth accuracy gain is
claimed. For an application with costly label acquisition or distant
memory, this is a direct threshold to measure; for cheap local
scores prefer the simpler exact compiled bank.

The cache choice matters: global integer denominator gives a
large cache on Digits; row-local denominators give the same exact
decision with much less compiled storage. See the benchmark for
current measured bytes, compile and query times and the stronger
ordinary exact integer argmax. Direct exact integer argmax can be
faster, particularly with global compilation; compressed archive
bytes exclude compiled cache. No new hardware measurement, strict
UGD execution backend or asymptotic bit-speed claim.

### Reproduction and evidence

    python applications/recognition_unified/intrinsic_exponential_memory_replay.py
    python -O applications/recognition_unified/intrinsic_exponential_memory_replay.py

[Code](intrinsic_exponential_memory.py) · [Replay](intrinsic_exponential_memory_replay.py) ·
[Exact certificate](intrinsic_exponential_memory_certificate.json) ·
[Benchmark](intrinsic_exponential_memory_benchmark.json).

14,888 explicit finite algebra checks: exhaustive word inversions
through length six for two/three classes and four reduced rates,
crossing-route exhaustive missing-label completion and sharp
bounds, integer-gate equivalence, bounded-memory roundtrip,
same-suffix opposite outcome for horizons 0–32, malformed payload
and HOLD controls, and demand-driven acquisition agreement.
The real replay additionally verifies every exact state, certificate
hash, serialization roundtrip, shared mass containment, top-k
residual comparison to recent prefixes and source-read decisions.
Written induction, counting, convexity, and exchange arguments
prove the general scoped results; the checks demonstrate execution,
not formal proof-assistant verification or external peer review.
