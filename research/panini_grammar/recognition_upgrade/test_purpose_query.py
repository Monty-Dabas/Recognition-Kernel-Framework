"""Direct interface controls on the unchanged seven-role comparison bank."""
import unittest
from .purpose_query import recognize
from .verify import ROLES,VOICES,case,decide


class PurposeQueryTests(unittest.TestCase):
    def test_declared_bank(self):
        # Seven roles and all valid observations in the two-context bank.
        for role in ROLES:
            readings={}
            first=recognize(readings)
            self.assertEqual(first["requested_contexts"],["kartari"])
            for voice in first["requested_contexts"]:
                readings[voice]=case(role,voice)
            self.assertEqual(recognize(readings)["role"],role)
            for v in VOICES:
                one={v:case(role,v)}
                result=recognize(one)
                baseline=decide(one)
                self.assertEqual(result["status"],baseline["status"])
                if baseline["status"]=="REQUEST_EVIDENCE":
                    self.assertEqual(result["requested_contexts"],baseline["probes"])
                else:
                    self.assertEqual(result["role"],role)
            self.assertEqual(recognize({v:case(role,v) for v in VOICES})["role"],role)

    def test_missing_and_contradictory(self):
        collision=recognize({"karmaṇi":3})
        self.assertEqual(set(collision["candidates"]),{"agent","instrument"})
        self.assertEqual(collision["requested_contexts"],["kartari"])
        blind=recognize({"karmaṇi":3},available=("karmaṇi",))
        self.assertEqual(blind["catalogue_status"],"FAIL")
        self.assertEqual(blind["requested_contexts"],[])
        self.assertEqual(recognize({"kartari":1,"karmaṇi":2})["status"],"CONTRADICTION")
        for reading in ({"unknown":1},{"kartari":True},{"kartari":8}):
            with self.assertRaises(ValueError):recognize(reading)


if __name__=="__main__":
    unittest.main()
