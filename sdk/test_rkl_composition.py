import unittest
from fractions import Fraction
from sdk.rkl_composition import compile_path
from sdk.rkl_transfer import transfer_evidence
from sdk.rkl_shared_demo import SharedRecognition

HEAD = "axis a V\naxis b V\n"
A = HEAD + "target x V 1 0\ntarget y V 0 1\nflip a b\ninvariant x\ninvariant y"
B = HEAD + "target sum V 1 1\nflip a b\ninvariant sum"
C = HEAD + "target twice V 2 2\nflip a b\ninvariant twice"

class CompositionTests(unittest.TestCase):
    def test_path(self):
        p = compile_path((A,B,C), label_contract="outcome")
        for i in range(-5,6):
            for j in range(-5,6):
                e = p.bridges[0].source.residue_readout.read("r",(i,j),units=("V","V"))
                self.assertEqual(p.apply(e), p.replay(e))
        with self.assertRaises(ValueError):
            compile_path((B,A,C),label_contract="outcome")
        e = p.bridges[0].source.residue_readout.read("r",(1,2),units=("V","V"))
        receiver = SharedRecognition(C,"outcome")
        with self.assertRaises(ValueError):
            transfer_evidence(p,receiver,e,origin="a",label=1,authorize=lambda *args:False)
        self.assertEqual(receiver.predict("next",(2,3)),(Fraction(1,2),)*2)
        for expected in (True,False):
            self.assertEqual(transfer_evidence(p,receiver,e,origin="a",label=1,
                             authorize=lambda *args:True),expected)
        self.assertEqual(receiver.predict("next",(2,3)),(Fraction(1,3),Fraction(2,3)))
        with self.assertRaises(ValueError):
            transfer_evidence(p,SharedRecognition(C,"other"),e,origin="a",label=1,
                              authorize=lambda *args:True)

    def test_audit(self):
        from sdk.rkl_audit import audit_path
        p = compile_path((A,B,C), label_contract="outcome")
        read = p.bridges[0].source.residue_readout
        a = read.read("r",(1,2),units=("V","V"))
        b = read.read("r",(2,2),units=("V","V"))
        self.assertEqual(audit_path(p,a),audit_path(p,a))
        self.assertNotEqual(audit_path(p,a)["sha256"],audit_path(p,b)["sha256"])
        self.assertEqual(audit_path(p,a)["receipt"]["hops"],2)
