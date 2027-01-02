import unittest
from fractions import Fraction
from research.panini_grammar.vertical_slice import DEFAULT_REQUEST
from sdk.rkl_paninian_frame_learning import FrameLearning

class FrameLearningTest(unittest.TestCase):
    def test_shared_frame(self):
        a,b=FrameLearning("review"),FrameLearning("review")
        request=dict(DEFAULT_REQUEST)
        wire=a.observe(request,"peer","one",1)
        self.assertTrue(b.receive(wire,authorize=lambda e,p:True))
        self.assertFalse(b.receive(wire,authorize=lambda e,p:True))
        frame,prob=b.predict(request,"two")
        self.assertEqual(frame["status"],"licensed")
        self.assertEqual(prob,(Fraction(1,3),Fraction(2,3)))
        frame,prob=b.predict(dict(request,verb_number="dual"),"three")
        self.assertEqual(frame["status"],"rejected")
        self.assertEqual(prob,(Fraction(1,2),Fraction(1,2)))
        with self.assertRaises(ValueError):
            FrameLearning("different").receive(wire,authorize=lambda e,p:True)
