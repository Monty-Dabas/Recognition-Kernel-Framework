import unittest
from unittest.mock import patch
from sdk.rkl_passport import passport
from sdk.rkl_execution_router import Device
from sdk.rkl_execution_evidence import ExecutionLedger, ExecutionEvidence
from sdk.rkl_adaptive_execution import AdaptiveExecution

class GuidedTests(unittest.TestCase):
    def engine(self, hint, guided, residue_guard=False):
        source = "axis a V\ntarget x V 2"
        receipt, files = passport(source)
        devices = [Device(n,"native-c99",32,64,8,1) for n in ("a","b")]
        ledger = ExecutionLedger(receipt["sha256"],"synthetic",["a","b"])
        ledger.accept(ExecutionEvidence(receipt["sha256"],"synthetic","peer","1",hint,10),authorize=lambda _:True)
        return AdaptiveExecution(source,receipt,files,devices,shared=ledger,environment="synthetic",guided=guided,residue_guard=residue_guard)
    def step(self, engine, i, costs):
        route = engine.choose()
        with patch("sdk.rkl_adaptive_execution.perf_counter_ns",side_effect=[0,costs[route]]):
            out = engine.execute(str(i),(i,),{n:lambda x:(2*x[0],) for n in costs})
        self.assertEqual(out["status"],"PASS")
        self.assertEqual(out["value"],(2*i,))
        return route
    def test_matched_and_adverse(self):
        costs = {"a":100,"b":10}
        for hint in ("a","b"):
            e = self.engine(hint,True)
            routes = [self.step(e,i,costs) for i in range(16)]
            self.assertEqual(routes[:8],[hint]*8)
            self.assertNotEqual(routes[8],hint)
            self.assertEqual(routes[9],"b")
        baseline = self.engine("b",False)
        self.assertEqual([self.step(baseline,i,costs) for i in range(2)],["b","a"])
    def test_wrong_output(self):
        e = self.engine("b",True)
        out = e.execute("bad",(3,),{"a":lambda x:(6,),"b":lambda x:(7,)})
        self.assertEqual(out["status"],"HOLD")
        self.assertEqual(e.choose(),"a")
    def test_changed_cost(self):
        e = self.engine("b",True)
        for i in range(9):
            self.step(e,i,{"a":100,"b":10})
        routes = [self.step(e,i,{"a":1,"b":1000}) for i in range(9,49)]
        self.assertGreaterEqual(routes[-8:].count("a"),7)
        # The last step is a scheduled exploration, not an exploitation decision.
        self.assertEqual(routes[-1],"b")

    def test_residue_guard(self):
        costs = {'a':100,'b':10}
        for hint, expected in [('a',['a','b']),('b',['b','b'])]:
            e = self.engine(hint,True,True)
            self.assertEqual([self.step(e,i,costs) for i in range(2)],expected)
