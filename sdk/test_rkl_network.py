import unittest
from sdk.rkl_network import RecognitionNetwork
from sdk.rkl_feedback import RouteFeedback

HEAD = "axis a V\naxis b V\n"
A = HEAD + "target x V 1 0\ntarget y V 0 1\nflip a b\ninvariant x\ninvariant y"
B = HEAD + "target sum V 1 1\nflip a b\ninvariant sum"
C = HEAD + "target twice V 2 2\nflip a b\ninvariant twice"

class NetworkTests(unittest.TestCase):
    def test_network(self):
        n = RecognitionNetwork({"a":A,"b":B,"c":C},label_contract="outcome",
            links=(("a","b",1),("b","c",1),("a","c",5),("b","a",1)))
        self.assertEqual(n.refused,[("b","a")])
        nodes,cost,path = n.route("a","c")
        self.assertEqual((nodes,cost),(("a","b","c"),2))
        e = path.bridges[0].source.residue_readout.read("r",(1,2),units=("V","V"))
        self.assertEqual(path.apply(e),path.replay(e))
        f = RouteFeedback(n)
        with self.assertRaises(ValueError):
            f.observe("a","c",e,(9,9),authorize=lambda *args:False)
        self.assertEqual(n.route("a","c")[1],2)
        self.assertTrue(f.observe("a","c",e,(9,9),authorize=lambda *args:True))
        self.assertEqual(n.route("a","c")[:2],(("a","c"),5))
        with self.assertRaises(ValueError):
            n.route("b","a")
