import unittest
import os
from copy import deepcopy
from sdk.rkl_execution_evidence import ExecutionLedger, ExecutionEvidence
from sdk.rkl_iel_bridge import export_receipt, import_receipt

@unittest.skipUnless(os.environ.get("RKL_IEL_TEST")=="1","requires pinned IEL checkout")
class IELBridgeTests(unittest.TestCase):
    def test_transfer(self):
        from covariant.execution_receipt import evaluate, replay
        p = "a"*64
        a = ExecutionLedger(p,"host",["a","b"])
        b = ExecutionLedger(p,"host",["a","b"])
        a.accept(ExecutionEvidence(p,"host","peer","1","b",10),authorize=lambda _:True)
        c = export_receipt(a,evaluate=evaluate)
        imported = import_receipt(b,c,c["head"],replay=replay,authorize=lambda _:True)
        self.assertEqual(imported.export(),a.export())
        self.assertEqual(imported.recommend(["a","b"]),"b")
        self.assertEqual(b.export(),())
        with self.assertRaises(ValueError):
            import_receipt(b,c,c["head"],replay=replay,authorize=lambda _:False)
        tampered = deepcopy(c)
        tampered["records"][0]["tau"]["payload"]["evidence"]["elapsed_ns"]=20
        with self.assertRaises(ValueError):
            import_receipt(b,tampered,c["head"],replay=replay,authorize=lambda _:True)
