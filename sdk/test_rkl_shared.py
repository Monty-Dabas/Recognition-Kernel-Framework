import unittest
from fractions import Fraction
from dataclasses import replace
from sdk.rkl_shared_demo import SharedRecognition

SOURCE = "axis a V\ntarget x V 1\nflip a\ninvariant x"

class SharedTests(unittest.TestCase):
    def test_exchange(self):
        a = SharedRecognition(SOURCE, "binary outcome v1")
        b = SharedRecognition(SOURCE, "binary outcome v1")
        e = a.evidence("app-a", "1", (2,), 1)
        self.assertTrue(a.accept(e))
        self.assertEqual(b.predict("future", (7,)), (Fraction(1,2),)*2)
        self.assertTrue(b.accept(e))
        self.assertFalse(b.accept(e))
        self.assertEqual(b.predict("future", (7,)), (Fraction(1,3), Fraction(2,3)))
        with self.assertRaises(ValueError):
            b.accept(replace(e, label=0))
        f = b.evidence("app-b", "1", (3,), 0)
        b.accept(f)
        for event in b.export():
            a.accept(event)
        self.assertEqual(a.export(), b.export())
        self.assertEqual(a.predict("future", (7,)), b.predict("future", (7,)))
        self.assertEqual(a.predict("future", (7,)), (Fraction(1,2),)*2)
        with self.assertRaises(ValueError):
            SharedRecognition(SOURCE, "different outcome").accept(e)
        with self.assertRaises(ValueError):
            b.accept(replace(e, record="2", bits=(True,)))
