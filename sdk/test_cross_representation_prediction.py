"""CRP-1 locked predictions, separate fixture replay, non-identifiability controls."""
import copy
from fractions import Fraction as Q
from pathlib import Path
import unittest
from recognition_sdk import cross_representation_prediction as crp


ROOT=Path(__file__).resolve().parents[1]
DESIGN=crp.load(ROOT/"recognition_sdk/cross_representation_design.json")
PRED=crp.load(ROOT/"sdk/CRP1_PREDICTIONS.json")
OBS=crp.load(ROOT/"sdk/CRP1_SYNTHETIC_OBSERVATIONS.json")


class CrossPrediction(unittest.TestCase):
    def test_frozen_prediction_and_all_routes(self):
        self.assertEqual(crp.predict(DESIGN),PRED)
        self.assertEqual(len(PRED["results"]),17)
        self.assertEqual(len({c["source"]["repo"] for c in DESIGN["cases"]}),17)
        independent=crp.synthetic_records(DESIGN,PRED["sha256"])
        self.assertEqual(independent,OBS)
        r=crp.compare(PRED,independent)
        self.assertTrue(all(x["status"]=="CONSISTENT" for x in r["results"]))
        self.assertEqual(sum(len(x["checks"]) for x in r["results"]),170)

    def test_independent_numeric_predictions(self):
        out={r["id"]:r for r in PRED["results"]}
        for name,total,d in [("iot","2200","200"),("physics","4","2"),
                             ("quantum-calculator","1","1"),("thermodynamics","40","20")]:
            a,b=out[name]["runs"]
            self.assertEqual((a["sum"],b["sum"],a["contrast"],b["contrast"]),
                             (total,total,d,str(-Q(d))))
            self.assertEqual(out[name]["worst_case_abs_error_at_least"],d)

    def test_all_directional_falsifiers(self):
        bad=copy.deepcopy(OBS)
        for r in bad["records"]:
            r["runs"][1]["contrast"]=r["runs"][0]["contrast"]
        self.assertTrue(all(x["status"]=="FALSIFIER_CANDIDATE"
                            for x in crp.compare(PRED,bad)["results"]))

    def test_sum_only_estimator_minimax_oracle(self):
        # independent finite oracle for the theorem; not a proof by enumeration.
        for a in range(-3,4):
            for b in range(-3,4):
                if a==b:continue
                d=b-a
                errors=[max(abs(Q(k,2)-d),abs(Q(k,2)+d)) for k in range(-20,21)]
                self.assertEqual(min(errors),abs(d))
                self.assertEqual(2*b-(a+b),d)

    def test_missing_uncertain_and_mutation(self):
        limited=copy.deepcopy(OBS)
        limited["records"]=limited["records"][:1]
        limited["records"][0]["runs"][0]["contrast"]=["199","201"]
        result=crp.compare(PRED,limited)["results"]
        self.assertEqual(result[0]["status"],"INCONCLUSIVE")
        self.assertTrue(all(x["status"]=="NEED_EVIDENCE" for x in result[1:]))
        for mode in ("digest","unit","duplicate","binary_float"):
            bad=copy.deepcopy(OBS)
            if mode=="digest":bad["prediction_sha256"]="0"*64
            if mode=="unit":bad["records"][0]["unit"]="V"
            if mode=="duplicate":bad["records"].append(bad["records"][0])
            if mode=="binary_float":bad["records"][0]["runs"][0]["sum"]=[2200.0,2200.0]
            with self.assertRaises(ValueError,msg=mode):crp.compare(PRED,bad)
        modified=copy.deepcopy(PRED)
        modified["results"][0]["runs"][0]["contrast"]="999"
        with self.assertRaises(ValueError):crp.compare(modified,OBS)

    def test_actual_existing_iot_interface(self):
        from applications.iot_demonstrator.readout import Instrument
        for a,b,d in ((1000,1200,200),(1200,1000,-200)):
            instrument=Instrument()
            self.assertEqual(instrument.feed(f"RKF1,0,{a}").status,"HOLD")
            r=instrument.feed(f"RKF1,1,{b}")
            self.assertEqual((r.status,r.latest,r.difference),("EXACT",b,d))


if __name__=="__main__":
    unittest.main()
