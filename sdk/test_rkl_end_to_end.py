import unittest
from fractions import Fraction
from sdk.rkl_network import RecognitionNetwork
from sdk.rkl_audit import audit_path
from sdk.rkl_shared_demo import SharedRecognition, Evidence
from sdk.rkl_exchange import encode, receive
from recognition_sdk.rkl import compile_rkl

class EndToEnd(unittest.TestCase):
    def test_pipeline(self):
        a = "axis a V\naxis b V\ntarget x V 1 0\ntarget y V 0 1\nflip a b\ninvariant x\ninvariant y"
        b = "axis a V\naxis b V\ntarget sum V 1 1\nflip a b\ninvariant sum"
        n = RecognitionNetwork({"a":a,"b":b},label_contract="outcome",links=(("a","b",1),))
        _,_,p = n.route("a","b")
        receiver = SharedRecognition(b,"outcome")
        for i,values in enumerate(((1,2),(2,-2),(3,4))):
            e = p.bridges[0].source.residue_readout.read(str(i),values,units=("V","V"))
            audit = audit_path(p,e)
            mapped = p.apply(e)
            bits = tuple(int(x!=0) for x in mapped.value.fractions())
            event = Evidence(receiver.schema,"a",str(i),bits,1)
            wire = encode(event)
            policy = lambda ev,payload: ev == event and payload == wire
            self.assertEqual(audit["receipt"]["record"],str(i))
            self.assertTrue(receive(receiver,wire,authorize=policy))
            self.assertFalse(receive(receiver,wire,authorize=policy))
        self.assertEqual(receiver.predict("future",(5,6)),(Fraction(1,4),Fraction(3,4)))
        self.assertEqual(receiver.predict("zero",(5,-5)),(Fraction(1,3),Fraction(2,3)))

    def test_literal_budget(self):
        with self.assertRaises(ValueError):
            compile_rkl("axis a V\ntarget x V 1e999999999")
