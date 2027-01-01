"""Focused controls; no underlying predecessor suite/certificate replay."""
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Q
from pathlib import Path

from . import BY_ID, EXPERIMENTS, evaluate, number, template, _feature, _classify

def alter(record, **values):
    for key,value in values.items():
        record["observations"][key]["value"]=str(value)
    return record

class ExperimentTests(unittest.TestCase):
    def test_every_protocol_positive_negative(self):
        self.assertEqual(len(EXPERIMENTS),40)
        for e in EXPERIMENTS:
            with self.subTest(e=e.id):
                pos=evaluate(template(e.id))
                neg=evaluate(template(e.id,"negative"))
                self.assertEqual(pos["verdict"],"PASS")
                self.assertTrue(all(c["lower"]==c["upper"]==c["residue"]=="0" for c in pos["checks"]))
                self.assertEqual(neg["verdict"],"FAIL")
                self.assertTrue(any(c["status"]=="FAIL" and Q(c["residue"])!=0 for c in neg["checks"]))
                self.assertNotEqual(pos["input_sha256"],neg["input_sha256"])
                self.assertEqual(pos["evidence_type"],"synthetic")
                self.assertEqual(len(pos["checks"]),len(e.checks))

    def test_voltage_and_current_exact_residues(self):
        r=evaluate(alter(template("voltage-offset"), p0=Q(5),n0=Q(2),p1=Q("12.1"),n1=Q(9)))
        self.assertEqual(r["checks"][0]["residue"],"1/10")
        r=evaluate(template("current-reversal","negative"))
        self.assertEqual({c["check"]:Q(c["residue"]) for c in r["checks"]},
                         {"voltage":Q(0),"current":Q(1,200),"cross_power":Q(1,100)})

    def test_lorentz_independent_analytical_controls(self):
        # Hyperbolic rational parameterization generates independently known
        # beta/gamma, followed by direct conventional transform and invariant.
        for t in (Q(-3,4),Q(-1,3),Q(0),Q(1,5),Q(2,3),Q(3,4)):
            g=(1+t*t)/(1-t*t); b=2*t/(1+t*t)
            for ct,x in ((Q(5),Q(0)),(Q(5),Q(3)),(Q(4),Q(4)),(Q(1),Q(4)),(Q(-3),Q(2))):
                ct1=g*(ct-b*x);x1=g*(x-b*ct)
                self.assertEqual(ct1*ct1-x1*x1,ct*ct-x*x)
                r=evaluate(alter(template("lorentz-boost"),ct0=ct,x0=x,ct1=ct1,x1=x1,b=b,g=g))
                self.assertEqual(r["verdict"],"PASS")
        # An interval-only verifier would incorrectly accept this wrong boost.
        wrong=evaluate(template("lorentz-boost","negative"))
        self.assertEqual({c["check"]:c["status"] for c in wrong["checks"]},
             {"lorentz_factor":"PASS","ct_transform":"PASS","x_transform":"FAIL","interval":"PASS"})

    def test_rotations_independent_oracle(self):
        for t in (Q(-3),Q(-1),Q(-1,3),Q(0),Q(1,2),Q(1),Q(3)):
            c=(1-t*t)/(1+t*t);s=2*t/(1+t*t)
            for x,y in [(Q(3),Q(4)),(Q(-2),Q(5)),(Q(0),Q(1))]:
                x1=c*x-s*y;y1=s*x+c*y
                self.assertEqual(x*x+y*y,x1*x1+y1*y1)
                r=evaluate(alter(template("planar-rotation"),x0=x,y0=y,x1=x1,y1=y1,c=c,s=s))
                self.assertEqual(r["verdict"],"PASS")
        self.assertEqual(evaluate(template("planar-rotation","negative"))["checks"][-1]["status"],"PASS")

    def test_uncertainty_and_threshold_boundaries(self):
        rec=alter(template("voltage-polarity"),v0=1,v1=-1)
        rec["observations"]["v1"]["abs_bound"]="1/20"
        rec["tolerances"]["polarity"]["value"]="1/10"
        self.assertEqual(evaluate(rec)["verdict"],"PASS")
        rec["observations"]["v1"]["abs_bound"]="1/5"
        self.assertEqual(evaluate(rec)["verdict"],"HOLD")
        rec["observations"]["v1"]["value"]="-3/5"
        self.assertEqual(evaluate(rec)["verdict"],"FAIL")
        # Boundary-inclusive PASS, overlapping band HOLD, disjoint FAIL.
        for interval,expected in [((-1,1),"PASS"),((-2,1),"HOLD"),((1,2),"HOLD"),
                                  ((2,3),"FAIL"),((-3,-2),"FAIL"),((-1,-1),"PASS")]:
            self.assertEqual(_classify(tuple(map(Q,interval)),Q(1)),expected)

    def test_nonlinear_interval_contains_sampled_points(self):
        # Squaring a range crossing zero must not produce negative energy.
        value,bound=_feature(("x","x"),{"x":Q(0)},{"x":(Q(-2),Q(3))})
        self.assertEqual((value,bound),(Q(0),(Q(0),Q(9))))
        for a in [Q(-2),Q(-1),Q(0),Q(1),Q(3)]:
            for b in [Q(-5),Q(-2),Q(0),Q(2)]:
                _,(lo,hi)=_feature(("x","x","y"),{"x":Q(0),"y":Q(0)},
                                  {"x":(Q(-2),Q(3)),"y":(Q(-5),Q(2))})
                self.assertLessEqual(lo,a*a*b);self.assertLessEqual(a*a*b,hi)

    def test_invalid_inputs_refuse(self):
        mutations=(
            lambda r:r["observations"].pop("v0"),
            lambda r:r["observations"].update(extra={"value":1,"unit":"V","abs_bound":0}),
            lambda r:r["observations"]["v0"].update(unit="mV"),
            lambda r:r["observations"]["v0"].update(value=0.1),
            lambda r:r["observations"]["v0"].update(value=True),
            lambda r:r["observations"]["v0"].update(value="NaN"),
            lambda r:r["observations"]["v0"].update(value="1/0"),
            lambda r:r["observations"]["v0"].update(abs_bound="-1"),
            lambda r:r["tolerances"]["polarity"].update(value="-1"),
            lambda r:r["tolerances"]["polarity"].update(unit="A"),
            lambda r:r.update(evidence_type="fresh_measurement"),
            lambda r:r["provenance"].update(calibration=""),
            lambda r:r.update(schema_version=True),
        )
        for mutate in mutations:
            r=template("voltage-polarity");mutate(r)
            with self.assertRaises(ValueError):evaluate(r)
        for v in ("1e99999","0"*101,"1/00","--1",True,None,0.1):
            with self.assertRaises(ValueError):number(v)
        r=alter(template("lorentz-boost"),b="1")
        with self.assertRaises(ValueError):evaluate(r)
        r=template("lorentz-boost");r["observations"]["b"]["abs_bound"]="1/2"
        with self.assertRaises(ValueError):evaluate(r)
        r=alter(template("lc-energy"),cap=0)
        with self.assertRaises(ValueError):evaluate(r)

    def test_measurement_label_not_authentication(self):
        r=template("voltage-polarity")
        r["evidence_type"]="archived_measurement"
        r["provenance"]["source"]="test-only caller label; not a real source"
        result=evaluate(r)
        self.assertEqual(result["evidence_type"],"archived_measurement")
        self.assertIn("not independently verified",result["claim_boundary"])

    def test_no_aggregate_hides_any_failure(self):
        for id in ("em-duality","optical-rotation","quantum-phase-gate","lorentz-boost"):
            result=evaluate(template(id,"negative"))
            self.assertEqual(result["verdict"],"FAIL")
            self.assertIn("PASS",[c["status"] for c in result["checks"]])

    def test_cli_outputs_and_codes(self):
        cmd=[sys.executable]+(["-O"] if sys.flags.optimize else [])+["-B","-m","sdk.physics_experiments"]
        out=subprocess.run(cmd+["list"],capture_output=True,text=True,check=True)
        self.assertEqual(len(json.loads(out.stdout)),40)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"r.json"
            for variant,code in (("positive",0),("negative",3)):
                p.write_text(json.dumps(template("voltage-polarity",variant)))
                r=subprocess.run(cmd+["check",str(p)],capture_output=True,text=True)
                self.assertEqual(r.returncode,code)
                self.assertEqual(json.loads(r.stdout)["verdict"],"PASS" if code==0 else "FAIL")
            r=template("voltage-polarity")
            r["observations"]["v0"]["abs_bound"]="1"
            p.write_text(json.dumps(r))
            out=subprocess.run(cmd+["check",str(p)],capture_output=True,text=True)
            self.assertEqual(out.returncode,2)
            p.write_text('{"schema_version":1,"schema_version":1}')
            out=subprocess.run(cmd+["check",str(p)],capture_output=True,text=True)
            self.assertEqual(out.returncode,4)
            self.assertEqual(json.loads(out.stdout)["verdict"],"INVALID")

if __name__=="__main__":
    unittest.main()
