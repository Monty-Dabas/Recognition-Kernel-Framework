# PG-RC-1–6 — Pāṇinian recognition completion and mantra operator composition

30 December 2026 (IST). **Additive finite domain adapter after PG1001, not PG1002.**
No new grammatical positions, sūtra IDs or readings are credited. No source
variant, predecessor code, corpus or frozen certificate is rewritten.

## 2 January — finite Recognition Learning adapter

The additive [RRCL-1 residue-driven learner](../RECOGNITION_LEARNING.md) is implemented in [`learning.py`](learning.py), with exact controls in [`test_learning.py`](test_learning.py). It reuses this package's seven-role bank and T68 case map; it does not change the frozen PG-RC certificate, corpus, or grammar scope. Its current partition-projector commutator is exactly zero, a retained negative control rather than evidence of nonzero curvature learning.

## Source contract and audit

Grammar base: [dbf58ed0](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/dbf58ed0b798a1939c909122d320d4352d7b0172).
Use [PG1001 completion map](../COMPLETION_MAP.md), [grammar specification](../GRAMMAR_SPEC.md),
[PG14 native lift](../grammar_construction/NATIVE_OPERATOR_LIFT.md),
[T58](../../../theorum/58_paninian_seam_calculus_theorem.md),
[T67](../../../theorum/67_pada_to_line_external_sandhi_theorem.md) and
[T68](../../../theorum/68_karaka_vibhakti_carrier_theorem.md).
The canonical operator engine remains [operator_foundation](../../../operator_foundation/README.md);
this package is a separate domain adapter, not a second engine.

| December development | Exact application and boundary |
|---|---|
| [Layered Śūnya](https://github.com/Monty-Dabas/Publications/blob/e30422782d9d5b534eed22089a1baec113a7509c/papers/layered-shunya/THEOREM.md), [SCE](https://github.com/Monty-Dabas/Publications/blob/e30422782d9d5b534eed22089a1baec113a7509c/papers/layered-shunya/shunya-change-equivalence/THEOREM.md) | A marked split retains both channels; PG-RC uses a finite rational comparison projector, **not** the strict positive contraction/RH source or its stationary generator. |
| [LTN](https://github.com/Monty-Dabas/Publications/blob/e30422782d9d5b534eed22089a1baec113a7509c/papers/lambda-tower-necessity/THEOREM.md) | Ordered-word depth and cyclic generation motivate the finite path filtration; neither infinite depth nor the specific two-reflection zeta source is claimed for grammar. |
| [RST](https://github.com/Monty-Dabas/Publications/blob/e30422782d9d5b534eed22089a1baec113a7509c/papers/recognition-seam-topology/README.md), [AEG](../../../calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md) | Retain complementary channel and exact two-step seam defect; the metric is only the declared rational comparison chart. |
| [URRC](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/5c68d0486a47deceb52abfe1d1ad64af63433788/calculus/00-recognition-residue/UNIVERSAL_REPRESENTATION_CLOSURE.md), [RROC draft #22](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/a91a5099de37325f79e037a24c03cae15ff2167a/calculus/00-recognition-residue/rroc/THEOREM.md) | The target is the complete observable response signature over a declared finite domain; an ordered grammar transformation itself has a typed response and source. Draft pins are dependencies for review, not merged results. |
| [ROML draft #24](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/37f0d7976e7014b208566edd5a5aa4d3f02f1d80/calculus/00-recognition-residue/roml/THEOREM.md), [Recognition Completion](../../../applications/external_benchmarks/RECOGNITION_COMPLETION.md) | Exact candidate elimination and adaptive acquisition from two known context queries; not unsupervised recovery of all Sanskrit grammar, not a learned unknown operator algebra. |
| [RRC / seam calculus](../../../RECOGNITION_RESIDUE_CALCULUS.md), [IEL publication pilot](https://github.com/Monty-Dabas/Publications/blob/e30422782d9d5b534eed22089a1baec113a7509c/provenance/iel_publication/README.md) | Intermediate complementary term and source-bound hash-linked evidence; local receipt only, not the full IEL publication admission engine. |

## PG-RC-1. Recognition closure of a declared kāraka bank

Use T68's existing relation-to-case map on a single nominal role in a supplied
frame. The seven labels are agent, patient, instrument, recipient, source,
locus, śeṣa (the last is not a kāraka). Two declared comparison contexts
are kartari and karmaṇi. These are rule-map probes, **not** an assertion that
every lexical verb allows both actual sentences. Voice/role and lexical
admissibility remain sourced input. No attribute, multiple nominal ownership,
dvikarmaka, or free-text parsing is covered.

Let X be this seven-label comparison bank and r_v(x) the T68 vibhakti
assignment. For a partial report b on contexts J, define the fibre
F_b={x : r_v(x)=b(v) for every v in J}. A target is recognized precisely when
F_b is nonempty and the target is constant on it. An empty fibre contradicts
the bank; a nonconstant target requests evidence, not a guessed meaning.
Proof: a decoder exists on the observed fibre iff all its elements require
the same answer. When a decoder exists it is unique on that reading.
Thus the joint reading x -> (r_active(x),r_passive(x)) is the coarsest
faithful equivalence for these two queries, by equality of signatures.

The frozen T68 rules yield these signatures respectively:
(1,3), (2,1), (3,3), (4,4), (5,5), (7,7), (6,6).
All seven are distinct. Passive case 3 alone merges agent and instrument;
no case-only decoder separates them, and exactly one extra binary label
is necessary and sufficient on that fibre. Active case resolves it.
The comparison does not infer a real utterance's meaning if it is outside X.

## PG-RC-2. Least adaptive acquisition on this bank

Start with passive reading; acquire active reading only if the fibre has
more than one target. There are five singleton fibres and one two-element
fibre. Each singleton is already resolved; each ambiguous candidate has
to request an extra reading unless the task abstains. Active reading
separates the pair, hence the policy is pointwise minimal **with this
specified initial read and unit context-query costs**. On one instance per
role, 7+2=9 acquisitions rather than both contexts for all 7 (14).
This is a finite comparison against acquire-all, not a universal advantage.
In fact active-alone is injective on this particular bank, using 7 readings;
if initial context is freely selectable that is the stronger baseline.
A role is supported only relative to supplied admissible candidates.
An unknown or impossible reading is not a positive identification.

## PG-RC-3. Marked complementary geometry of the collision

Use the two-state comparison chart ordered (agent,instrument), with ordinary
rational coordinate pairing solely for this adapter. The passive read is
constant on this pair. On its linearization let P=(1/2)[[1,1],[1,1]]
project onto the common direction and Q=I-P. This is a marked cut;
neither channel is erased. D=diag(1,3) represents active case codes.

P^2=P, Q^2=Q, PQ=0, QDP is nonzero and has rank one. Direct multiplication
gives P D^2 P - (PDP)^2 = P D Q D P = P. Thus the second response cannot
be recovered by composing visible compressions alone. One missing direction
is necessary (rank QDP=1) and sufficient (retain the difference direction).
This is the precise seam-return identity from inserting P+Q, not a metric
of psychological meaning nor a physical energy/curvature claim. Changing
the numerical encoding changes the residue magnitude; the fibre distinction
and minimum one-bit statement do not depend on the numerical code.

## PG-RC-4. Mantra as a typed composition, with retained lambda history

Here “mantra operator” means a linguistic transformation of an admitted
phoneme/grammar carrier, not a claim about effects on matter or consciousness.

Use PG14's full declared B=C_Sigma<z_e,z_e*> free cut-path coefficient
algebra, finite-support history module M_lambda, algebra-valued pairing,
dagger and history grades. For each admitted event e:h->h', keep the actual
T67 prior/new token state, grammatical rule, pada provenance and ordered
event index. Set T_e(e_h a)=e_h'(1+z_e)a. On other history summands it acts
as zero. The typed composition T_w is defined for matching endpoints and
has payload (1+z_last)...(1+z_first). Coefficient augmentation epsilon
takes the empty-word coefficient, hence epsilon(product)=product of
epsilon and every event has epsilon=1. Applying to each basis element proves
pi_0(T_w x)=T_w,0(pi_0 x) for all finite-support x. The PG14 zero-reading
retains the whole history label and does not simply discard the complement.
Composition is associative; incompatible endpoints are not licensed paths.
Adjoint is the inherited algebraic adjoint, not automatically a valid
reverse recitation rule. No new relation on residue words is imposed.

Every prefix of an admitted path retains all earlier source events. For a
length-n path with distinct occurrence labels, expansion of its payload
has exactly 2^n ordered subwords (each occurrence subset selects one unique
word), and augmentation is 1. This is an exact finite word-depth construction,
not an infinite Lambda tower or a physical clock. Distinct ordered payloads
may have identical zero coefficient; e.g. (1+z_b)(1+z_a) vs
(1+z_a)(1+z_b). Thus surface/zero reading alone cannot recover history.

The adapter executes the existing T67 rules on both Gāyatrī lines, retaining
all 4 and 8 changed-state events respectively. It checks exact endpoints
against T67's readouts and attaches actual source provenance **5 derived,
5 supplied**, unchanged. T68 independently supplies the nominal case
agreement and implicit kartā record on its supplied semantic frames.
No additional Vedic forms, accent, metre or meanings are certified here.

## PG-RC-5. Evidence receipt and negative controls

For fixed source record H (base commit, pada provenance, initial state,
output), let h0=SHA256(canonical(H)), h_i=SHA256(canonical(previous,event_i)).
A replay verifies the expected source-derived transition list and the
externally specified expected head. If before/after, rule or order is edited,
a locally rehashed packet cannot pass exact comparison to the expected
record. This is a candidate/source bound consistency check; hash collision
resistance is not a mathematical identity, and a digest without trusted
input cannot certify a historical or linguistic claim. The receipt is not
an actual signed publication or a full IEL consensus protocol.

Controls: passive case collision; impossible joint reading; omitted
anabhihite guard changes passive patient case; noncommuting free words;
nonzero complementary residue; rehashed unlicensed-rule mutation.
No predecessor suite or certificate regeneration is requested.

## PG-RC-6. Executable record and gates

Run from the repository root with Python 3.12:
```sh
python3.12 -B -m research.panini_grammar.recognition_upgrade.verify > /tmp/pg-rc.json
cmp /tmp/pg-rc.json research/panini_grammar/recognition_upgrade/CERTIFICATE.json
```
The new [verifier](verify.py) and [record](CERTIFICATE.json) were run locally
in Python 3.12.16 using source files retrieved from the pinned base:
18 computed checks passed. The portable global application smoke check
also passed (30 synthetic examples/30 reversals/30 missing inputs refused,
90 transitions; digest 76b9913291e2743a9daf37241830673d8f43be2b6d90e03dbc9eea35ca1207e5).
This is an author-side replay of changed claims, not independent validation
or a full repository CI replay.

PG1001, 3,983 text IDs, 56,425 finite positions, 27,540 nominal positions,
31,311 nominal readings: all retained, no credits added. S1–S7 (including
four remaining Uṇādi 4.105 assignments), semantic interpretation breadth,
Vedic accent and the five previously supplied padas, source transmission,
general parser/generator and wider native operator realization remain open.
No raw mantra-to-physics or supernatural effect is inferred. The fuller
adaptive observation-model learner requires repeatable raw evidence and
scope/identifiability checks not supplied by these two contexts.



## 1 January — shared purpose-query interface

```sh
python3.12 -B -m research.panini_grammar.recognition_upgrade.purpose_query --karmani 3
```

The existing T68 role evaluator obtains the finite candidate bank and
keeps its supported/contradictory decisions authoritative. The shared
PDRC engine uses one-hot case-indicator rows over the surviving licensed
roles, with unit-cost, declared voice contexts. It selects the minimum
context request needed to distinguish these role indicators; no observations
are invented. For passive case 3, agent and instrument remain candidates,
and the selected request is the active context `kartari`. Supply
`--kartari 1` or `--kartari 3` to resolve against the existing table.
With no observations, the seven active-case labels already distinguish
the seven licensed roles, so the planner selects kartari. This is a
finite declared-bank observation request, not a claim about obtaining
or switching voice in real language, a general Sanskrit parser, or a
new PG stage. No grammatical rule, source, inventory, certificate,
or coverage credit has been changed.
