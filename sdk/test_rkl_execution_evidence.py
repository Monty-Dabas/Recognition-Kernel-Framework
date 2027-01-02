import unittest
from dataclasses import replace
from fractions import Fraction
from sdk.rkl_execution_evidence import ExecutionLedger, ExecutionEvidence

class EvidenceTests(unittest.TestCase):
    def test_merge(self):
        p = "a"*64
        a,b = (ExecutionLedger(p,"host-contract",["a","b"]) for _ in range(2))
        e = ExecutionEvidence(p,"host-contract","host1","1","a",100)
        events = [e,replace(e,event="2",elapsed_ns=101),
                  replace(e,origin="host2",route="b",elapsed_ns=20)]
        for ledger,seq in ((a,events),(b,reversed(events))):
            for v in seq:
                self.assertTrue(ledger.accept(v,authorize=lambda _:True))
            self.assertFalse(ledger.accept(e,authorize=lambda _:True))
        self.assertEqual(a.export(),b.export())
        self.assertEqual(a.means(),{"a":Fraction(201,2),"b":Fraction(20)})
        self.assertEqual(a.recommend(["a","b"]),"b")
        for v in (replace(e,environment="other"),replace(e,elapsed_ns=3),
                  replace(e,event="3",elapsed_ns=True)):
            with self.assertRaises(ValueError):
                a.accept(v,authorize=lambda _:True)
        with self.assertRaises(ValueError):
            a.accept(replace(e,event="4"),authorize=lambda _:False)
        self.assertEqual(len(a.export()),3)
