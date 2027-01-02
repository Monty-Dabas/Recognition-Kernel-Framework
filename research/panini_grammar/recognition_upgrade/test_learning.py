"""Exact controls for the finite Pāṇinian residue-learning adapter."""
import unittest
from .learning import RecognitionLearningState, curvature_commutator
from .verify import ROLES, VOICES, case


class RecognitionLearningTests(unittest.TestCase):
    def test_every_role_is_recovered_from_its_two_contexts(self):
        for role in ROLES:
            state = RecognitionLearningState()
            first = state.observe("karmaṇi", case(role, "karmaṇi"))
            if first["status"] == "REQUEST_EVIDENCE":
                self.assertEqual(first["next_context"], "kartari")
                final = state.observe("kartari", case(role, "kartari"))
            else:
                final = first
            self.assertEqual(final["status"], "SUPPORTED")
            self.assertEqual(final["candidates"], [role])

    def test_passive_collision_retains_both_hypotheses(self):
        state = RecognitionLearningState()
        result = state.observe("karmaṇi", 3)
        self.assertEqual(set(result["candidates"]), {"agent", "instrument"})
        self.assertEqual(result["next_context"], "kartari")
        self.assertEqual(result["unresolved_dimension"], 1)

    def test_residue_is_zero_exactly_for_survivors(self):
        state = RecognitionLearningState()
        result = state.observe("karmaṇi", 3)
        row = result["history"][0]["residue_by_candidate"]
        self.assertEqual(row["agent"], [0] * 7)
        self.assertEqual(row["instrument"], [0] * 7)
        self.assertNotEqual(row["patient"], [0] * 7)

    def test_contradictory_second_context_is_rejected(self):
        state = RecognitionLearningState()
        state.observe("karmaṇi", 3)
        result = state.observe("kartari", 2)
        self.assertEqual(result["status"], "CONTRADICTION")
        self.assertEqual(result["candidates"], [])

    def test_repeated_identical_observation_is_idempotent(self):
        state = RecognitionLearningState()
        first = state.observe("karmaṇi", 3)
        second = state.observe("karmaṇi", 3)
        self.assertEqual(first, second)

    def test_conflicting_repeat_is_not_silently_overwritten(self):
        state = RecognitionLearningState()
        state.observe("kartari", 1)
        result = state.observe("kartari", 2)
        self.assertEqual(result["status"], "CONTRADICTION")
        self.assertEqual(result["conflict"]["previous"], 1)

    def test_unresolved_dimension_never_increases(self):
        for role in ROLES:
            state = RecognitionLearningState()
            dimensions = [state.unresolved_dimension]
            for context in VOICES:
                result = state.observe(context, case(role, context))
                dimensions.append(result["unresolved_dimension"])
            self.assertEqual(dimensions, sorted(dimensions, reverse=True))

    def test_context_order_gives_same_final_candidate(self):
        for role in ROLES:
            a, b = RecognitionLearningState(), RecognitionLearningState()
            for context in VOICES:
                a.observe(context, case(role, context))
            for context in reversed(VOICES):
                b.observe(context, case(role, context))
            self.assertEqual(a.snapshot()["candidates"], b.snapshot()["candidates"])

    def test_unavailable_context_is_not_requested(self):
        state = RecognitionLearningState(available_contexts=("karmaṇi",))
        result = state.observe("karmaṇi", 3)
        self.assertEqual(result["next_context"], None)
        self.assertEqual(result["status"], "REQUEST_EVIDENCE")

    def test_invalid_observation_types_are_rejected(self):
        for value in (True, 0, 8, 1.0):
            with self.assertRaises(ValueError):
                RecognitionLearningState().observe("kartari", value)

    def test_current_bank_curvature_commutator_is_exactly_zero(self):
        matrix = curvature_commutator("kartari", "karmaṇi")
        self.assertTrue(all(value == 0 for row in matrix for value in row))

    def test_invalid_curvature_bank_is_rejected(self):
        with self.assertRaises(ValueError):
            curvature_commutator("kartari", "unknown")


if __name__ == "__main__":
    unittest.main()
