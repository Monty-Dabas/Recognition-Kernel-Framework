import unittest
from proof_lab.semantic_paninian_normal_form import build_demo_presentation,demo_claims
from proof_lab.semantic_paninian_types import ClaimRelation
from sdk.rkl_execution_router import Device
from sdk.rkl_paninian_cognitive import PaninianCognitive

class CognitiveTest(unittest.TestCase):
    def test_composition(self):
        c=PaninianCognitive(build_demo_presentation(),
            [Device("host","native-c99",32,64,8,1)],"test")
        claims=demo_claims()
        self.assertTrue(c.admit_claim("ref",claims["reference"])[0])
        result=c.inspect(("i","i"),claims["alias"])
        self.assertEqual(result["grammar"]["normal_form"],("I",))
        self.assertEqual(result["relations"][0][1].relation,ClaimRelation.IDENTICAL)
        executed=c.execute(("i","i"),"local","one",{"host":lambda x:(-2*x[0],)},authorize=lambda e:True)
        self.assertEqual(executed["execution"]["status"],"PASS")
