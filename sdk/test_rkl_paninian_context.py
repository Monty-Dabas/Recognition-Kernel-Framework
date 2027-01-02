import unittest
from proof_lab.semantic_paninian_normal_form import build_demo_presentation,demo_claims
from proof_lab.semantic_paninian_types import ClaimRelation
from sdk.rkl_paninian_context import PaninianContext

class ContextTest(unittest.TestCase):
    def test_context(self):
        c=PaninianContext(build_demo_presentation())
        claims=demo_claims()
        self.assertTrue(c.admit("ref",claims["reference"])[0])
        self.assertFalse(c.admit("ref",claims["reference"])[0])
        for key,relation in (("alias",ClaimRelation.IDENTICAL),
                             ("broader",ClaimRelation.LEFT_ENTAILS_RIGHT),
                             ("negated",ClaimRelation.CONTRADICTS_POLARITY),
                             ("wrong_year",ClaimRelation.CONTRADICTS_TIME)):
            _, comparisons=c.inspect(claims[key])
            self.assertEqual(comparisons[0][1].relation,relation)
        self.assertFalse(c.admit("amb",claims["ambiguous"])[0])
        with self.assertRaises(ValueError):
            c.admit("ref",claims["negated"])
