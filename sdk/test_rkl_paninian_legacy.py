import unittest
from sdk.rkl_paninian_cognitive import PaninianCognitive
from research.panini_grammar.vertical_slice import DEFAULT_REQUEST, generate

class LegacyRuntimeTest(unittest.TestCase):
    def test_frames(self):
        # This method is stateless; no new learning state is required.
        facade=PaninianCognitive.__new__(PaninianCognitive)
        for root,sense in (("gam","motion"),("bhU","being"),("labh","obtain")):
            for number in ("singular","dual","plural"):
                for boundary in ("samhita","avasana"):
                    request=dict(DEFAULT_REQUEST,root_lexeme=root,root_sense=sense,
                                 agent_number=number,verb_number=number,boundary=boundary)
                    with self.subTest(request=request):
                        actual=facade.generate_frame(request)
                        self.assertEqual(actual,generate(request))
                        self.assertEqual(actual["status"],"licensed")
                        self.assertTrue(actual["events"]["verbal"])
        self.assertEqual(facade.generate_frame(dict(DEFAULT_REQUEST,verb_number="dual"))["status"],"rejected")
        self.assertEqual(facade.generate_frame(dict(DEFAULT_REQUEST,root_lexeme="unknown"))["status"],"unsupported")
