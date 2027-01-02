import unittest
from sdk.rkl_passport import passport
from sdk.rkl_execution_router import Device,select_device

class RouterTests(unittest.TestCase):
    def test_selection(self):
        s="axis a V\ntarget x V 1"
        p,f=passport(s)
        small=Device("small","embedded-c99",16,32,4,1)
        edge=Device("edge","embedded-c99",32,64,8,2)
        host=Device("host","native-c99",32,64,1024,5)
        self.assertEqual(select_device(s,p,f,[small])["status"],"HOLD")
        self.assertEqual(select_device(s,p,f,[host,small,edge])["device"],"edge")
        self.assertEqual(select_device(s,p,f,[edge,host])["device"],"edge")
        with self.assertRaises(ValueError):
            select_device(s,p,{**f,"rkl.c":"bad"},[edge])
