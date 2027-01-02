import unittest
from fractions import Fraction
from recognition_sdk.rkl import compile_rkl

SOURCE = """axis reference mV
axis observed mV
target difference mV -1 1
"""

class RKLTests(unittest.TestCase):
    def test_exact_reusable_readout(self):
        program = compile_rkl(SOURCE)
        for i in range(20):
            result = program.run(str(i), (str(i), f"{i+2}.3"))
            self.assertEqual(result.value.fractions(), (Fraction(23, 10),))
            self.assertEqual(result.record, str(i))

    def test_refusals(self):
        for source in ("", "axis a V\ntarget x A 1",
                       "axis a V\ntarget x V 1 2", "import os"):
            with self.assertRaises(ValueError):
                compile_rkl(source)
        with self.assertRaises(ValueError):
            compile_rkl(SOURCE).run("r", (1.0, 2))
