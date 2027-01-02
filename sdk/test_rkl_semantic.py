import unittest
from sdk.rkl_semantic import compile_bridge

HEAD = "axis a V\naxis b V\n"
A = HEAD + "target x V 1 0\ntarget y V 0 1\nflip a b\ninvariant x\ninvariant y"
B = HEAD + "target sum V 1 1\nflip a b\ninvariant sum"
C = HEAD + "target x V 1 0\nflip a b\ninvariant x"

class SemanticTests(unittest.TestCase):
    def test_exact_transfer(self):
        bridge = compile_bridge(A, B, source_contract="same", target_contract="same")
        for i in range(-5,6):
            for j in range(-5,6):
                encoded = bridge.source.residue_readout.read("r", (i,j), units=("V","V"))
                result = bridge.map_residue(encoded)
                expected = bridge.target.verify("r", (i,j))["residue"]
                self.assertEqual(result.value.fractions(), expected)
                self.assertEqual(result.record, "r")
                self.assertEqual(bridge.map_bits(encoded), tuple(int(x!=0) for x in expected))
        with self.assertRaises(ValueError):
            compile_bridge(C,B,source_contract="same",target_contract="same")
        with self.assertRaises(ValueError):
            compile_bridge(A,B,source_contract="one",target_contract="two")
