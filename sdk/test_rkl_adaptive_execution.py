import unittest
from unittest.mock import patch
from sdk.rkl_adaptive_execution import AdaptiveExecution
from sdk.rkl_execution_router import Device
from sdk.rkl_passport import passport

class AdaptiveTests(unittest.TestCase):
    def make(self, **options):
        source = "axis a V\ntarget x V 2"
        receipt, files = passport(source)
        devices = [Device(n, "native-c99", 32, 64, 8, 1) for n in ("a", "b")]
        return AdaptiveExecution(source, receipt, files, devices, **options)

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

    def test_dynamic_recovery(self):
        a = self.make(window=2, exploration_interval=2)
        runners = {n: lambda x: (2*x[0],) for n in ("a","b")}
        durations = [10,100,100,100,1,1,1,1]
        ticks = [v for i,d in enumerate(durations) for v in (i*1000,i*1000+d)]
        with patch("sdk.rkl_adaptive_execution.perf_counter_ns", side_effect=ticks):
            routes = [a.execute(str(i),(3,),runners)["device"] for i in range(len(durations))]
        self.assertEqual(routes[:3],["a","b","a"])
        self.assertEqual(routes[-1],"b")
        self.assertTrue(all(len(v)<=2 for v in a.recent.values()))

    def test_curvature_order(self):
        a = self.make(curvature=True)
        runners = {n: lambda x: (2*x[0],) for n in ("a","b")}
        with patch("sdk.rkl_adaptive_execution.perf_counter_ns", side_effect=[0,100,200,210,300,310]):
            for i in range(2):
                a.execute(str(i),(3,),runners)
            self.assertEqual(a.execute("3",(3,),runners)["device"],"b")

    def test_available(self):
        a = self.make()
        self.assertEqual(a.execute("1",(3,),{"b":lambda x:(6,)})["device"],"b")
        self.assertEqual(a.execute("2",(3,),{})["status"],"HOLD")

    def test_native_routes(self):
        from sdk.rkl_native_runner import native_runner
        source = "axis a V\ntarget x V 2"
        a = self.make()
        with native_runner(source, optimization="-O0") as r0, native_runner(source) as r2:
            for i in range(-10,11):
                result = a.execute(str(i),(i,),{"a":r0,"b":r2})
                self.assertEqual(result["status"],"PASS")
                self.assertEqual(result["value"],(2*i,))
        self.assertEqual(sum(v[0] for v in a.stats.values()),21)
