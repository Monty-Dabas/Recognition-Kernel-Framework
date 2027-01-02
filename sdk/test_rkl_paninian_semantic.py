import unittest
from fractions import Fraction
from proof_lab.semantic_paninian_normal_form import build_demo_presentation,demo_claims
from proof_lab.semantic_paninian_types import NormalizationStatus
from sdk.rkl_paninian_semantic import SemanticRecognition

class SemanticRecognitionTest(unittest.TestCase):
    def test_learning_preserves_ambiguity(self):
        p=build_demo_presentation()
        a,b=SemanticRecognition(p,"needs review"),SemanticRecognition(p,"needs review")
        claim=demo_claims()["ambiguous"]
        wire=a.observe(claim,"peer","one",1)
        self.assertTrue(b.receive(wire,authorize=lambda e,p:p==wire))
        self.assertFalse(b.receive(wire,authorize=lambda e,p:p==wire))
        result,prob=b.predict(claim,"next")
        self.assertEqual(prob,(Fraction(1,3),Fraction(2,3)))
        self.assertEqual(result.status,NormalizationStatus.AMBIGUOUS_BINDU)
        self.assertIsNone(result.canonical)
        result,prob=b.predict(demo_claims()["reference"],"known")
        self.assertEqual(result.status,NormalizationStatus.NORMALIZED)
        self.assertEqual(prob,(Fraction(1,2),Fraction(1,2)))
        other=SemanticRecognition(p,"different label")
        with self.assertRaises(ValueError):
            other.receive(wire,authorize=lambda e,p:True)
