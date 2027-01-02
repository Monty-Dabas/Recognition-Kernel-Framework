import os
import unittest
from sdk.rkl_execution_router import Device
from sdk.rkl_paninian_execution import PaninianExecution

class PaninianExecutionTest(unittest.TestCase):
    def test_route(self):
        p = PaninianExecution([Device("host","native-c99",32,64,8,1)], "test")
        result = p.execute(("i","i"),"local","one",{"host":lambda x:(-2*x[0],)},authorize=lambda e:True)
        self.assertEqual(result["grammar"]["normal_form"],("I",))
        self.assertEqual(result["execution"]["status"],"PASS")
        self.assertEqual(len(p.ledger.export()),1)

    @unittest.skipUnless(os.getenv("RKL_IEL_TEST")=="1","requires pinned IEL checkout")
    def test_iel(self):
        from covariant.execution_receipt import evaluate,replay
        devices = [Device("host","native-c99",32,64,8,1)]
        a,b = PaninianExecution(devices,"test"),PaninianExecution(devices,"test")
        a.execute(("i","i"),"local","one",{"host":lambda x:(-2*x[0],)},authorize=lambda e:True)
        cert = a.export(evaluate=evaluate)
        b.restore(cert,cert["head"],replay=replay,authorize=lambda e:True)
        self.assertEqual(a.ledger.export(),b.ledger.export())
        self.assertIs(b.engine.shared,b.ledger)
