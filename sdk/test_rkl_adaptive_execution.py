import unittest
from unittest.mock import patch
from sdk.rkl_adaptive_execution import AdaptiveExecution
from sdk.rkl_execution_router import Device
from sdk.rkl_passport import passport

class AdaptiveTests(unittest.TestCase):
    def make(self):
        source = "axis a V\ntarget x V 2"
        receipt, files = passport(source)
        devices = [Device(n, "native-c99", 32, 64, 8, 1) for n in ("a", "b")]
        return AdaptiveExecution(source, receipt, files, devices)

    def test_learning(self):
        a = self.make()
        runners = {n: lambda x: (2*x[0],) for n in ("a","b")}
        with patch("sdk.rkl_adaptive_execution.perf_counter_ns", side_effect=[0,100,200,210,300,310]):
            self.assertEqual(a.execute("1",(3,),runners)["device"],"a")
            self.assertEqual(a.execute("2",(4,),runners)["device"],"b")
            result = a.execute("3",(5,),runners)
        self.assertEqual(result["device"],"b")
        self.assertEqual(result["value"],(10,))
        self.assertEqual(a.stats["b"],(2,20))

    def test_refusal(self):
        a = self.make()
        runners = {"a":lambda x:(6.0,), "b":lambda x:(7,)}
        self.assertEqual(a.execute("1",(3,),runners)["status"],"HOLD")
        self.assertEqual(a.execute("2",(3,),runners)["status"],"HOLD")
        self.assertEqual(a.execute("3",(3,),runners)["status"],"HOLD")
        self.assertEqual(a.stats,{"a":(0,0),"b":(0,0)})
