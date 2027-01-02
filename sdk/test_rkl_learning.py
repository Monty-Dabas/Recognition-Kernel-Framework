import unittest
from fractions import Fraction
from sdk.rkl_learning_demo import ResidueLearning

class LearningTests(unittest.TestCase):
    def test_prospective_update(self):
        learner = ResidueLearning("axis a V\ntarget x V 1\nflip a\ninvariant x")
        self.assertEqual(learner.predict("first", (2,)), (Fraction(1,2),)*2)
        before, after = learner.observe("first", (2,), 1)
        self.assertEqual(before, (Fraction(1,2),)*2)
        self.assertEqual(after, (Fraction(1,3), Fraction(2,3)))
        self.assertEqual(learner.predict("new", (7,)), after)
        self.assertEqual(learner.predict("zero", (0,)), before)
        with self.assertRaises(ValueError):
            learner.observe("bad", (2,), True)
        self.assertEqual(learner.predict("new", (7,)), after)

    def test_curvature_prediction(self):
        learner = ResidueLearning("axis a V\ntarget x V 1\nflip a\ninvariant x")
        learner.observe("first", (2,), 1)
        result = learner.curvature_predict("future", (7,))
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["winner"], 1)
        self.assertEqual(result["probabilities"], (Fraction(1,3), Fraction(2,3)))
        other = learner.curvature_predict("zero", (0,))
        self.assertEqual(other["ties"], 1)
