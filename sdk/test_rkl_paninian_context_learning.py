import unittest
from fractions import Fraction
from proof_lab.semantic_paninian_normal_form import build_demo_presentation,demo_claims
from proof_lab.semantic_paninian_types import ClaimRelation
from sdk.rkl_paninian_context_learning import ContextLearning

class ContextLearningTest(unittest.TestCase):
    def test_context_evidence(self):
        p=build_demo_presentation()
        a,b=ContextLearning(p,"review"),ContextLearning(p,"review")
        claims=demo_claims()
        for c in (a,b):
            c.context.admit("ref",claims["reference"])
        wire=a.observe(claims["negated"],"peer","one",1)
        self.assertTrue(b.receive(wire,authorize=lambda e,p:True))
        self.assertFalse(b.receive(wire,authorize=lambda e,p:True))
        _,relations,prob=b.predict(claims["negated"],"next")
        self.assertEqual(relations[0][1].relation,ClaimRelation.CONTRADICTS_POLARITY)
        self.assertEqual(prob,(Fraction(1,3),Fraction(2,3)))
        _,_,prob=b.predict(claims["alias"],"alias")
        self.assertEqual(prob,(Fraction(1,2),Fraction(1,2)))
