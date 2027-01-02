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

    def test_symmetry_residue(self):
        source = "axis a V\naxis b V\ntarget observed V 0 1\n"
        good = compile_rkl(source + "flip a\ninvariant observed")
        bad = compile_rkl(source + "flip b\ninvariant observed")
        self.assertEqual(good.verify("r", (3, 7))["residue"], (0,))
        self.assertTrue(good.verify("r", (3, 7))["pass"])
        self.assertEqual(bad.verify("r", (3, 7))["residue"], (-14,))
        self.assertFalse(bad.verify("r", (3, 7))["pass"])
        with self.assertRaises(ValueError):
            compile_rkl(source + "flip unknown\ninvariant observed")
        with self.assertRaises(ValueError):
            compile_rkl(source + "flip a")

    def test_structural_vs_accidental_and_direct_residue(self):
        source = "axis a V\naxis b V\ntarget observed V 2 -3\nflip a\ninvariant observed"
        p = compile_rkl(source)
        self.assertEqual(p.structural_invariant, (False,))
        self.assertTrue(p.verify("zero", (0, 7))["pass"])
        for i in range(-20, 21):
            values = (i, 7)
            before = p.run("r", values).value.fractions()[0]
            after = p.transformed.read("r", values, units=p.units).value.fractions()[0]
            self.assertEqual(p.verify("r", values)["residue"], (after-before,))
        good = compile_rkl("axis a V\naxis b V\ntarget observed V 0 1\nflip a\ninvariant observed")
        self.assertEqual(good.structural_invariant, (True,))
        with self.assertRaises(ValueError):
            compile_rkl("axis a V\ntarget x V 1/0")

    def test_recognition_memory_reuses_program_not_observations(self):
        from recognition_sdk.rkl import RecognitionMemory
        memory = RecognitionMemory(2)
        p = memory.prepare(SOURCE)
        self.assertIs(p, memory.prepare(SOURCE))
        self.assertEqual(p.run("a", (1, 3)).value.fractions(), (2,))
        self.assertEqual(p.run("b", (1, 8)).value.fractions(), (7,))
        self.assertEqual((memory.hits, memory.misses), (1, 1))
        memory.prepare(SOURCE + "# second")
        memory.prepare(SOURCE + "# third")
        self.assertIsNot(p, memory.prepare(SOURCE))
        with self.assertRaises(ValueError):
            memory.prepare("invalid")
        memory.clear()
        self.assertEqual((memory.hits, memory.misses), (0, 0))
