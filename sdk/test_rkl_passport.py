import unittest
from sdk.rkl_passport import passport,verify_passport

class PassportTests(unittest.TestCase):
    def test_identity(self):
        source="axis a V\ntarget x V 1/3"
        receipt,files=passport(source,rational=True)
        self.assertEqual((receipt,files),passport(source,rational=True))
        self.assertTrue(verify_passport(source,receipt,files,rational=True))
        self.assertFalse(verify_passport(source,receipt,{**files,"rkl.c":files["rkl.c"]+" "},rational=True))
        self.assertFalse(verify_passport(source.replace("1/3","1/2"),receipt,files,rational=True))
