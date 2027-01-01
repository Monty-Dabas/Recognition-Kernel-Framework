import copy
import unittest
from paired_cost import analyze

def fixture():
    b={"workload_id":"synthetic-1","service_contract_id":"same-full-receipt","boundary_id":"whole-device",
       "horizon_id":"same-horizon","offered":10,"completed":10,"output_id":"same-output",
       "trace_id":"reference","cost_interval":[90,100]}
    a=dict(b,trace_id="candidate",cost_interval=[70,80])
    return {"schema":"ree-paired/1","unit":"declared_cost","evidence":"synthetic",
            "pairs":[{"pair_id":"pair-a","baseline":b,"candidate":a}]}

class TestPaired(unittest.TestCase):
    def test_valid(self):
        r=analyze(fixture())
        self.assertEqual(r["saving_total_interval"],["10","30"])
        self.assertEqual(r["saving_per_offered_interval"],["1","3"])
        self.assertEqual(r["conditional_verdict"],"SAVING")
    def test_ambiguous(self):
        f=fixture()
        f["pairs"][0]["candidate"]["cost_interval"]=[85,110]
        self.assertEqual(analyze(f)["conditional_verdict"],"UNRESOLVED")
    def test_mismatch(self):
        for k,v in (("completed",9),("boundary_id","other"),("output_id","other"),
                    ("horizon_id","other"),("trace_id","reference"),("cost_interval",[2,1])):
            f=fixture(); f["pairs"][0]["candidate"][k]=v
            with self.assertRaises(ValueError): analyze(f)
        f=fixture(); f["unit"]="joules"
        with self.assertRaises(ValueError): analyze(f)
        f=fixture(); f["pairs"].append(copy.deepcopy(f["pairs"][0]))
        with self.assertRaises(ValueError): analyze(f)

if __name__=="__main__":
    unittest.main()
