import unittest
from proof_lab.semantic_paninian_normal_form import build_demo_presentation,demo_claims
from proof_lab.semantic_paninian_types import ClaimRelation
from sdk.rkl_execution_router import Device
from sdk.rkl_paninian_cognitive import PaninianCognitive

class CognitiveTest(unittest.TestCase):
    def test_composition(self):
        c=PaninianCognitive(build_demo_presentation(),
            [Device("host","native-c99",32,64,8,1)],"test",semantic_label_contract="review",context_label_contract="review")
        claims=demo_claims()
        self.assertTrue(c.admit_claim("ref",claims["reference"])[0])
        result=c.inspect(("i","i"),claims["alias"])
        self.assertEqual(result["grammar"]["normal_form"],("I",))
        self.assertEqual(result["relations"][0][1].relation,ClaimRelation.IDENTICAL)
        executed=c.execute(("i","i"),"local","one",{"host":lambda x:(-2*x[0],)},authorize=lambda e:True)
        self.assertEqual(executed["execution"]["status"],"PASS")

    def test_learning(self):
        from fractions import Fraction
        devices=[Device("host","native-c99",32,64,8,1)]
        a,b=(PaninianCognitive(build_demo_presentation(),devices,"test",
              semantic_label_contract="review",context_label_contract="review") for _ in range(2))
        claim=demo_claims()["ambiguous"]
        wire=a.observe("semantic",claim,"peer","one",1)
        self.assertTrue(b.receive("semantic",wire,authorize=lambda e,p:True))
        self.assertEqual(b.predict("semantic",claim,"next")[1],
                         (Fraction(1,3),Fraction(2,3)))
        with self.assertRaises(ValueError):
            b.receive("grammar",wire,authorize=lambda e,p:True)
        wire=a.observe("grammar",("i","i"),"peer","two",1)
        self.assertTrue(b.receive("grammar",wire,authorize=lambda e,p:True))
        self.assertEqual(b.predict("grammar",("i","i"),"next"),
                         (Fraction(1,3),Fraction(2,3)))

        for c in (a,b):
            c.admit_claim("ref",demo_claims()["reference"])
        neg=demo_claims()["negated"]
        wire=a.observe("context",neg,"peer","three",1)
        self.assertTrue(b.receive("context",wire,authorize=lambda e,p:True))
        self.assertEqual(b.predict("context",neg,"next")[2],
                         (Fraction(1,3),Fraction(2,3)))
        with self.assertRaises(ValueError):
            b.receive("semantic",wire,authorize=lambda e,p:True)
