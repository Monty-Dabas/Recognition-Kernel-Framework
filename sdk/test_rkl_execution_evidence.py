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

    def test_shared_cold_start(self):
        from sdk.rkl_passport import passport
        from sdk.rkl_execution_router import Device
        from sdk.rkl_adaptive_execution import AdaptiveExecution
        source = "axis a V\ntarget x V 2"
        receipt, files = passport(source)
        ledger = ExecutionLedger(receipt["sha256"],"host",["a","b"])
        ledger.accept(ExecutionEvidence(receipt["sha256"],"host","peer","1","b",10),authorize=lambda _:True)
        self.assertEqual(ledger.curvature_recommend(["a","b"]),"b")
        devices = [Device(n,"native-c99",32,64,8,1) for n in ("a","b")]
        a = AdaptiveExecution(source,receipt,files,devices,shared=ledger,environment="host")
        self.assertEqual(a.choose(),"b")
        self.assertEqual(a.execute("1",(3,),{"b":lambda x:(7,)})["status"],"HOLD")
        self.assertEqual(a.choose(),"a")
        with self.assertRaises(ValueError):
            AdaptiveExecution(source,receipt,files,devices,shared=ledger,environment="other")
