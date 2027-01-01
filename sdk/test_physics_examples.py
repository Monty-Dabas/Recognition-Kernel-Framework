"""Independent exact controls for the public physics example suite."""
from fractions import Fraction as Q
import json
import subprocess
import sys
import unittest

from recognition_sdk import Axis, Schema, compile_readout, identity_view, make_view
from recognition_sdk import physics_examples as p
from recognition_sdk._physics_geometry import spherical_geometry, electromagnetic_source


class PhysicsExamples(unittest.TestCase):
    def test_all_examples_and_adverse_controls(self):
        receipt = p.run()
        self.assertEqual(set(receipt["examples"]), set(p.EXAMPLES))
        self.assertEqual(len(receipt["examples"]), 13)
        for name, row in receipt["examples"].items():
            with self.subTest(name=name):
                self.assertTrue(row["residual"])
                self.assertFalse(any(row["residual"]))
                self.assertTrue(any(row["adverse_residual"]))

    def test_lorentz_and_observer_controls(self):
        sr = p.sr_lorentz()["diagnostic"]
        self.assertEqual(sr["boosted_vector"], (Q(25,2),Q(-7,2),3,2))
        self.assertEqual(sr["invariant"], 131)
        self.assertEqual(sr["boosted_rest"],(5,-3,0,0))
        obs = p.observer_curvature()["diagnostic"]
        self.assertEqual(obs["compressed_full"], (2,0,0,0))
        self.assertEqual(obs["excursion"], (2,0,0,0))

    def test_curvature_multiple_independent_parameter_fixtures(self):
        # Tensor code computes from metric jets. Compare against independent
        # closed-form stress components, including cosmological constant.
        for m, charge, lam, r in [
            (0,0,0,3), (1,0,0,7), (0,0,Q(1,100),4),
            (1,Q(1,2),0,6), (2,Q(3,4),Q(1,500),9),
        ]:
            with self.subTest(m=m,charge=charge,lam=lam,r=r):
                q,r = Q(charge),Q(r)
                g,G,R = spherical_geometry(m,q,lam,r)
                f = -g[0]
                density=q*q/r**4
                expect=(f*density,-density/f,r*r*density,r*r*density)
                eq=tuple(tuple(G[i][j]+(lam*g[i] if i==j else 0)
                               for j in range(4)) for i in range(4))
                self.assertEqual(eq,tuple(tuple(expect[i] if i==j else 0
                                                for j in range(4)) for i in range(4)))
                self.assertEqual(eq,electromagnetic_source(g,q,r))
                if m==q==lam==0:
                    self.assertEqual(R,0)
                if q:
                    self.assertNotEqual(eq,electromagnetic_source(g,0,r))
        with self.assertRaises(ValueError):
            spherical_geometry(1,0,0,2)  # Schwarzschild chart horizon
        with self.assertRaises(ValueError):
            spherical_geometry(0,0,0,0)

    def test_nontrivial_field_and_circuit_results(self):
        self.assertEqual(p.paired_fields()["diagnostic"]["field_norms"],(26,52))
        self.assertEqual(p.resistor_ladder()["diagnostic"]["normalized_admittance"],Q(39,83))
        self.assertEqual(p.resistor_ladder()["diagnostic"]["input_power"],Q(156,83))
        self.assertEqual(p.yang_mills_rates()["diagnostic"]["rank_one"],(0,0,Q(5,4)))

    def test_no_assert_dependency_and_cli(self):
        # Explicit exception, not assert (also works under python -O).
        with self.assertRaises(ValueError):
            p.checked("wrong", (1,), (2,), (3,))
        with self.assertRaises(ValueError):
            p.checked("ineffective-adverse", (2,), (2,), (2,))
        with self.assertRaises(ValueError):
            p.run(("nonexistent",))
        for mode in ("-B","-OB"):
            raw=subprocess.check_output([sys.executable,mode,"-m","recognition_sdk.physics_examples",
                                         "--example","general-relativity","--json"],text=True)
            self.assertEqual(set(json.loads(raw)["examples"]),{"general-relativity"})

    def test_supplied_observation_gate(self):
        schema=Schema("two-readings",(Axis("a","mV"),Axis("b","mV")))
        target=make_view(schema,"difference",(Axis("d","mV"),),((-1,1),))
        readout=compile_readout(identity_view(schema),target)
        self.assertEqual(readout.read("r",("2","3"),units=("mV","mV")).value.fractions(),(1,))
        with self.assertRaises(ValueError):
            readout.read("r",("2","3"),units=("V","mV"))
        with self.assertRaises(ValueError):
            readout.read("r",(2.0,3),units=("mV","mV"))
        blind=make_view(schema,"partial",(Axis("a","mV"),),((1,0),))
        with self.assertRaises(ValueError):
            compile_readout(blind,target)


if __name__=="__main__":
    unittest.main()
