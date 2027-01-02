import unittest
from fractions import Fraction
from sdk.rkl_shared_demo import SharedRecognition
from sdk.rkl_exchange import encode, decode, receive

SOURCE = "axis a V\ntarget x V 1\nflip a\ninvariant x"

class ExchangeTests(unittest.TestCase):
    def test_wire(self):
        a = SharedRecognition(SOURCE, "outcome v1")
        b = SharedRecognition(SOURCE, "outcome v1")
        event = a.evidence("app-a", "1", (2,), 1)
        wire = encode(event)
        self.assertEqual(decode(wire), event)
        self.assertEqual(encode(decode(wire)), wire)
        with self.assertRaises(ValueError):
            receive(b, wire, authorize=lambda e,p: False)
        self.assertEqual(b.predict("future", (3,)), (Fraction(1,2),)*2)
        policy = lambda e,p: e == event and p == wire
        self.assertTrue(receive(b, wire, authorize=policy))
        self.assertFalse(receive(b, wire, authorize=policy))
        self.assertEqual(b.predict("future", (3,)), (Fraction(1,3),Fraction(2,3)))
        for invalid in (b"{}", b" "*4097, wire.replace(b'"label":1',b'"label":true'),
                        wire.replace(b'"label":1',b'"label":1,"label":0'),
                        wire.replace(b'rkl-evidence/1',b'rkl-evidence/2')):
            with self.assertRaises(ValueError):
                decode(invalid)
