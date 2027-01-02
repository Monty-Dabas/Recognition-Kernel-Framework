# Pāṇini Recognition Learning — finite RRCL-1 adapter

2 January 2027. Additive, source-bound continuation of PG-RC and PR #70.
This package does not replace the operator foundation, the existing PG-RC
candidate bank, PDRC, or the grammar/source review process.

## Scope and honest status

The first implementation is deliberately narrow: seven supplied semantic-role
hypotheses, two supplied voice contexts, and the existing T68 case assignment.
It is not free-text Sanskrit interpretation, unrestricted Aṣṭādhyāyī parsing,
a grammar induction system, or data-trained AI. It learns a finite state by
eliminating licensed hypotheses when an explicitly supplied observation has
nonzero exact residue.

## RRCL-1 — residue-driven recognition

Let H_0 be the seven licensed role hypotheses. For a context c and observed
case y, define the one-hot residue

    r_c(h;y) = e_y - e_{case(h,c)}  in Z^7.

Update the hypothesis set by

    H_{t+1} = { h in H_t : r_c(h;y) = 0 }.

A nonempty singleton is SUPPORTED; a larger set requests evidence; an empty
set is CONTRADICTION. A repeated identical observation is idempotent. A
conflicting repeated observation is retained as a contradiction, never
silently overwritten. The unresolved simplex dimension is |H_t|-1 and is
nonincreasing under compatible observations.

For the existing bank, passive case 3 leaves {agent, instrument}; the active
context separates them. The learner chooses the available context with the
largest number of distinct outcomes on the surviving hypotheses, breaking
ties by the declared context order. It never fabricates a missing observation.

## RRCL-2 — finite recognition-curvature diagnostic

For each context c, partition the current role bank by its predicted case.
Let P_c be the exact rational orthogonal projector onto vectors constant on
each partition block. The finite order-defect diagnostic is

    K_(a,b) = P_a P_b - P_b P_a.

This is an algebraic diagnostic for this declared observation representation,
not spacetime curvature, physical geometry, or a learned universal law.
On the current seven-role bank, the kartari partition is discrete, so
P_kartari = I and K_(kartari,karmaṇi) = 0 exactly. This zero is a useful
negative control: the present bank does not demonstrate nonzero curvature
learning. A nonzero case requires additional independently sourced
observation maps whose partitions genuinely interact; it must not be
manufactured by relabelling the current zero result.

## Reproduction

From the repository root, run:

    python3.12 -B -m unittest research.panini_grammar.recognition_upgrade.test_learning
    python3.12 -OB -m unittest research.panini_grammar.recognition_upgrade.test_learning
    python3.12 -B -m research.panini_grammar.recognition_upgrade.verify

The existing PG-RC certificate and corpus are not rewritten. The new tests
check exact residues, all seven role recoveries, passive ambiguity, invalid
and contradictory evidence, idempotence, order independence, monotone
unresolved dimension, unavailable-context refusal, and the zero-commutator
control. These finite tests are not independent linguistic validation.
