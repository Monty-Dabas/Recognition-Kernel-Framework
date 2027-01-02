import unittest
from pathlib import Path
from sdk.paninian_knowledge import build_index,lookup,search

class KnowledgeTest(unittest.TestCase):
    def test_corpus(self):
        root=Path(__file__).resolve().parents[1]/"research"/"panini_grammar"
        index=build_index(root)
        self.assertEqual(index,build_index(root))
        self.assertEqual(index["latest"],1001)
        self.assertEqual(sum(row["state"] is not None for row in index["stages"]),949)
        self.assertEqual(lookup(index,1001)["counts"],{"finite_positions":56425,"nominal_positions":27540,"nominal_readings":31311})
        self.assertTrue(search(index,"Trivedī"))
        with self.assertRaises(ValueError):
            lookup(index,1002)

if __name__=="__main__":
    unittest.main()
