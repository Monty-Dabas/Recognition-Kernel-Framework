import json
import unittest
from recognition_sdk.rkl_native import export_c99
from sdk.rkl_wasm import wasm_bundle

class WasmTests(unittest.TestCase):
    def test_reuse(self):
        s = "axis a V\ntarget x V 1/2\ntarget y V 1/3\ntarget z V 0"
        e = export_c99(s,rational=True)
        self.assertEqual(e.denominators,(2,3,1))
        self.assertEqual(e.unique_rows,2)
        self.assertEqual(e.nonzero_terms,1)
        self.assertIn("tmp[1] = tmp[0]",e.c_source)
        c,m,cmd = wasm_bundle(s,rational=True)
        self.assertEqual(json.loads(m)["denominators"],[2,3,1])
        self.assertIn("int64_t get_output",c)
        self.assertIn("--target=wasm32",cmd)
