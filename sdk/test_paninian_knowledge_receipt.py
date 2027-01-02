import unittest
from copy import deepcopy
from pathlib import Path
from sdk.paninian_knowledge import build_index
from sdk.paninian_knowledge_receipt import bind,verify

class ReceiptTest(unittest.TestCase):
    def test_binding(self):
        index=build_index(Path(__file__).resolve().parents[1]/"research"/"panini_grammar")
        observation={"status":"licensed","record":"one"}
        receipt=bind(index,observation,[1001,53])
        self.assertTrue(verify(index,observation,receipt))
        self.assertEqual(receipt,bind(index,observation,[53,1001]))
        self.assertFalse(verify(index,dict(observation,status="rejected"),receipt))
        changed=deepcopy(receipt)
        changed["body"]["references"][0]["sha256"]="0"*64
        self.assertFalse(verify(index,observation,changed))
        changed_index=deepcopy(index)
        changed_index["stages"][0]["title"]="changed"
        self.assertFalse(verify(changed_index,observation,receipt))
        with self.assertRaises(ValueError):
            bind(index,observation,[53,53])

if __name__=="__main__":
    unittest.main()
