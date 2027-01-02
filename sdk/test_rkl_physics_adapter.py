import unittest
from fractions import Fraction
from sdk.rkl_physics_adapter import replay_example

class PhysicsAdapterTests(unittest.TestCase):
    def test_controls(self):
        for name in ("lorentz","observer-curvature"):
            learner, good, bad = replay_example(name)
            self.assertEqual(learner.predict("new-good",good),(Fraction(2,3),Fraction(1,3)))
            self.assertEqual(learner.predict("new-bad",bad),(Fraction(1,3),Fraction(2,3)))
        a,_,_ = replay_example("lorentz")
        b,_,_ = replay_example("observer-curvature")
        with self.assertRaises(ValueError):
            b.accept(a.export()[0])
