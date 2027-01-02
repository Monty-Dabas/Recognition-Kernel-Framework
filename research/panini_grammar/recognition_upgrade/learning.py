"""Exact residue-driven learning on the existing finite Pāṇinian role bank.

This is a bounded recognition adapter, not a Sanskrit parser, grammar learner,
or replacement for PG-RC/PDRC. It learns only which licensed role hypotheses
remain compatible with explicitly supplied context observations.
"""
from fractions import Fraction

from .verify import ROLES, VOICES, case


def _one_hot_residue(predicted, observed):
    """Return e_observed - e_predicted on the declared case alphabet 1..7."""
    return tuple(int(i == observed) - int(i == predicted) for i in range(1, 8))


def _projector(values):
    """Orthogonal projector onto vectors constant on each equal-value block."""
    n = len(values)
    out = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for i, value in enumerate(values):
        block = [j for j, other in enumerate(values) if other == value]
        for j in block:
            out[i][j] = Fraction(1, len(block))
    return out


def _matmul(a, b):
    return [[sum((a[i][k] * b[k][j] for k in range(len(b))), Fraction(0))
             for j in range(len(b[0]))] for i in range(len(a))]


def curvature_commutator(context_a, context_b, candidates=None):
    """Exact finite observation-order defect [P_a, P_b] on a role bank.

    P_context averages coordinates within equal-case blocks. This diagnostic
    is representation-specific and is not physical/geometric curvature.
    """
    bank = tuple(ROLES if candidates is None else candidates)
    if not bank or len(set(bank)) != len(bank) or any(r not in ROLES for r in bank):
        raise ValueError("a nonempty subset of licensed roles is required")
    if context_a not in VOICES or context_b not in VOICES:
        raise ValueError("unknown voice context")
    pa = _projector(tuple(case(r, context_a) for r in bank))
    pb = _projector(tuple(case(r, context_b) for r in bank))
    ab, ba = _matmul(pa, pb), _matmul(pb, pa)
    return tuple(tuple(ab[i][j] - ba[i][j] for j in range(len(bank)))
                 for i in range(len(bank)))


class RecognitionLearningState:
    """Incremental exact hypothesis refinement from observed grammatical cases."""

    def __init__(self, *, available_contexts=VOICES):
        available = tuple(available_contexts)
        if len(set(available)) != len(available) or any(v not in VOICES for v in available):
            raise ValueError("available_contexts must be distinct declared contexts")
        self.available_contexts = available
        self.observations = {}
        self.candidates = tuple(ROLES)
        self.history = []
        self.conflict = None

    @property
    def status(self):
        if self.conflict is not None or not self.candidates:
            return "CONTRADICTION"
        if len(self.candidates) == 1:
            return "SUPPORTED"
        return "REQUEST_EVIDENCE"

    @property
    def unresolved_dimension(self):
        # Affine dimension of the probability simplex on the surviving finite
        # hypothesis set; this is not a physical or continuous curvature.
        return max(0, len(self.candidates) - 1)

    def observe(self, context, observed_case):
        if context not in self.available_contexts:
            raise ValueError("context is not in the available observation catalogue")
        if type(observed_case) is not int or not 1 <= observed_case <= 7:
            raise ValueError("observed case must be an integer in 1..7")
        if context in self.observations:
            if self.observations[context] == observed_case:
                return self.snapshot()
            self.conflict = {"context": context,
                             "previous": self.observations[context],
                             "new": observed_case}
            self.candidates = ()
            self.history.append({"context": context, "observed": observed_case,
                                 "conflict": dict(self.conflict)})
            return self.snapshot()

        before = self.candidates
        residues = {role: _one_hot_residue(case(role, context), observed_case)
                    for role in before}
        survivors = tuple(role for role in before if not any(residues[role]))
        self.observations[context] = observed_case
        self.candidates = survivors
        self.history.append({
            "context": context,
            "observed": observed_case,
            "residue_by_candidate": {role: list(residue)
                                     for role, residue in residues.items()},
            "survivors": list(survivors),
            "eliminated": [role for role in before if role not in survivors],
            "unresolved_dimension": self.unresolved_dimension,
        })
        return self.snapshot()

    def next_context(self):
        if self.status != "REQUEST_EVIDENCE":
            return None
        remaining = [v for v in self.available_contexts if v not in self.observations]
        if not remaining:
            return None
        # Maximize the number of distinct outcomes on the surviving hypotheses.
        # Stable catalogue order breaks ties; no unobserved value is fabricated.
        return max(remaining, key=lambda v: len({case(r, v) for r in self.candidates}))

    def snapshot(self):
        return {
            "status": self.status,
            "observations": dict(self.observations),
            "candidates": list(self.candidates),
            "next_context": self.next_context(),
            "unresolved_dimension": self.unresolved_dimension,
            "history": list(self.history),
            "conflict": None if self.conflict is None else dict(self.conflict),
        }
