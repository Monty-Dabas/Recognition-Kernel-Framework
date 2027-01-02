import unittest
from fractions import Fraction
from sdk.rkl_paninian import PaninianRecognition

class PaninianBridgeTest(unittest.TestCase):
    def test_shared_conflict(self):
        a, b = PaninianRecognition(), PaninianRecognition()
        j = ("i", "i")
        self.assertEqual(a.recognize(j)["normal_form"], ("I",))
        self.assertEqual(a.recognize(j)["features"], (1,))
        wire = a.observe(j, "peer", "one", 1)
        self.assertTrue(b.receive(wire, authorize=lambda e,p: p == wire))
        self.assertFalse(b.receive(wire, authorize=lambda e,p: p == wire))
        self.assertEqual(b.predict(j, "next"), (Fraction(1,3), Fraction(2,3)))
        self.assertEqual(b.recognize(j), a.recognize(j))
        with self.assertRaises(ValueError):
            b.recognize(("invalid", "i"))
