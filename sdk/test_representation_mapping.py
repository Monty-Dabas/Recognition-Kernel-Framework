"""CRM conditional prediction, blindness, provenance and independent plan controls."""
import copy
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import random
import unittest

from recognition_sdk import representation_mapping as crm

ROOT=Path(crm.__file__).parent
CAT=crm._load(ROOT/"mapping_catalogue.json")
REQ=crm._load(ROOT/"mapping_demo_requests.json")


def record(values,kind="synthetic"):
    return {"record_id":"independent-fixture","evidence_kind":kind,"values":{
        k:{"unit":"normalized","lower":v[0] if isinstance(v,tuple) else v,
           "upper":v[1] if isinstance(v,tuple) else v}
        for k,v in values.items()}}


def raw_rank(rows,n):
    """Independent Gaussian elimination for the finite brute-force oracle."""
    a=[list(map(Q,row)) for row in rows];r=0
    for j in range(n):
        p=next((i for i in range(r,len(a)) if a[i][j]),None)
        if p is None:continue
        a[r],a[p]=a[p],a[r]
        div=a[r][j];a[r]=[x/div for x in a[r]]
        for i in range(r+1,len(a)):
            z=a[i][j];a[i]=[x-z*y for x,y in zip(a[i],a[r])]
        r+=1
    return r


def new_contract(row=(2,3,-1),matrix=None,probes=None,predicate=None,actions=None,bridge_actions=None):
    """New law not named or encoded in the built-in catalogue."""
    n=len(row);width=n if matrix is None else len(matrix[0])
    schema=lambda tag,k:{"tag":tag,"axes":[{"name":f"feature{i}","unit":"normalized"} for i in range(k)]}
    src=CAT["theorems"][0]["source"]
    t={"id":"new-untitled-law","source":src,"statement":"Synthetic arbitrary rational affine constraint.",
       "status":"declared-hypothesis","assumptions":["Explicit finite rational constructed features; not an assertion about a physical system."],
       "schema":schema("new-law",n),"row":list(row),"unit":"normalized",
       "predicate":predicate or {"kind":"eq","value":7}}
    b={"id":"new-bridge","source":src,"theorem_id":t["id"],"domain":"Synthetic new domain",
       "kind":"mathematical-fixture","protocol":"Measure held-out features separately.",
       "assumptions":["Conditional feature semantics supplied."],"schema":schema("new-domain",width),
       "mapping":matrix or [[int(i==j) for j in range(width)] for i in range(n)],
       "probes":probes or [{"id":f"p{i}","row":[int(i==j) for j in range(width)],
                           "unit":"normalized","cost":1,"method":"Actual independent feature."}
                          for i in range(width)]}
    if actions is not None:t["actions"]=actions
    if bridge_actions is not None:b["actions"]=bridge_actions
    return {"version":1,"theorems":[t],"bridges":[b]}


class CommonRepresentationMapping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.maps=crm.load_catalogue(CAT)

    def test_registry_and_demo(self):
        self.assertEqual(len(CAT["theorems"]),17)
        self.assertEqual(len(self.maps),23)
        result=crm.run(CAT,REQ)["predictions"]
        self.assertEqual(len(result),36)
        self.assertEqual(sum(x["plan"]["status"]=="FAIL" for x in result),1)
        self.assertEqual(sum(x.get("heldout_prediction",{}).get("status")=="CONDITIONAL_PREDICTION"
                             for x in result),13)
        self.assertEqual(sum(x.get("evaluation",{}).get("status")=="CONSISTENT_WITH_PREDICTION"
                             for x in result),22)
        self.assertFalse(any(x.get("evaluation",{}).get("status")=="FALSIFIER_CANDIDATE" for x in result))

    def test_source_specific_heldout_and_adverse(self):
        m=self.maps["r46-three-section-lab"]
        self.assertEqual(m.predict_probe(record({"voltage":2}),"current")["interval"],(Q(78,83),)*2)
        self.assertEqual(m.evaluate(record({"voltage":2,"current":"78/83"}))["status"],"CONSISTENT_WITH_PREDICTION")
        self.assertEqual(m.evaluate(record({"voltage":2,"current":1}))["status"],"FALSIFIER_CANDIDATE")
        self.assertEqual(m.evaluate(record({"voltage":2,"current":("9/10","1")}))["status"],"INCONCLUSIVE")
        self.assertEqual(m.predict_probe(record({"voltage":("19/10","21/10")}),"current")["interval"],
                         (Q(741,830),Q(819,830)))
        with self.assertRaises(ValueError):
            m.predict_probe(record({"voltage":2,"current":"78/83"}),"current")

    def test_arbitrary_new_theorem_and_nonidentity_mapping(self):
        # x=Bz; law 2*x1+3*x2−x3=7. B swaps first two and
        # gives third feature as z3+z1. Pullback is 2*z1+2*z2−z3.
        c=new_contract(matrix=[[0,1,0],[1,0,0],[1,0,1]])
        m=crm.load_catalogue(c)["new-bridge"]
        self.assertEqual(m.row,(2,2,-1))
        result=m.predict_probe(record({"p0":2,"p1":3}),"p2")
        self.assertEqual(result["interval"],(3,3))
        good=record({"p0":2,"p1":3,"p2":3})
        bad=record({"p0":2,"p1":3,"p2":4})
        self.assertEqual(m.evaluate(good)["status"],"CONSISTENT_WITH_PREDICTION")
        self.assertEqual(m.evaluate(bad)["status"],"FALSIFIER_CANDIDATE")
        self.assertEqual(m.evaluate(record({"p0":2}))["status"],"NEED_EVIDENCE")

    def test_blind_and_collapsed_bridge(self):
        p=self.maps["material-blind-magnitude"].plan()
        self.assertEqual(p["status"],"FAIL")
        a,b=p["blind_direction"]
        self.assertEqual(a+b,0)
        self.assertNotEqual(b-a,0)
        self.assertEqual(p["minimum_extra_unrestricted_rows"],1)
        for rhs,status in ((0,"NO_NONTRIVIAL_PREDICTION"),(1,"INCOMPATIBLE_BRIDGE")):
            c=new_contract(row=(1,-1),matrix=[[1],[1]],predicate={"kind":"eq","value":rhs})
            self.assertEqual(crm.load_catalogue(c)["new-bridge"].plan()["status"],status)

    def test_directly_identifiable_and_dependent_intervals(self):
        ps=[{"id":"a","row":[1,0],"unit":"normalized","cost":1,"method":"a"},
            {"id":"duplicate","row":[2,0],"unit":"normalized","cost":1,"method":"2a"},
            {"id":"b","row":[0,1],"unit":"normalized","cost":1,"method":"b"}]
        c=new_contract(row=(1,-1),probes=ps,predicate={"kind":"eq","value":0})
        m=crm.load_catalogue(c)["new-bridge"]
        self.assertEqual(m.predict_probe(record({"a":2}),"duplicate")["status"],"ALREADY_IDENTIFIABLE_WITHOUT_THEOREM")
        self.assertEqual(m.evaluate(record({"a":2,"duplicate":5}))["status"],"INCONSISTENT_OBSERVATIONS")
        self.assertEqual(m.evaluate(record({"a":(1,2),"duplicate":(2,4)}))["status"],"HOLD_DEPENDENT_INTERVALS")
        self.assertEqual(m.predict_probe(record({"a":2,"duplicate":5}),"b")["status"],"INCONSISTENT_OBSERVATIONS")
        self.assertEqual(m.predict_probe(record({"a":2,"duplicate":4}),"b")["interval"],(2,2))

    def test_predicate_boundary(self):
        values={"eq":("INCONCLUSIVE","CONSISTENT_WITH_PREDICTION","FALSIFIER_CANDIDATE"),
                "ne":("INCONCLUSIVE","FALSIFIER_CANDIDATE","CONSISTENT_WITH_PREDICTION"),
                "ge":("CONSISTENT_WITH_PREDICTION","CONSISTENT_WITH_PREDICTION","CONSISTENT_WITH_PREDICTION"),
                "gt":("INCONCLUSIVE","FALSIFIER_CANDIDATE","CONSISTENT_WITH_PREDICTION"),
                "le":("INCONCLUSIVE","CONSISTENT_WITH_PREDICTION","FALSIFIER_CANDIDATE"),
                "lt":("FALSIFIER_CANDIDATE","FALSIFIER_CANDIDATE","FALSIFIER_CANDIDATE")}
        for kind,expect in values.items():
            p=crm.Predicate.parse({"kind":kind,"value":0})
            self.assertEqual(tuple(p.classify(Q(a),Q(b)) for a,b in ((0,1),(0,0),(1,1))),expect)
        self.assertEqual(crm.Predicate.parse({"kind":"band","value":1,"high":3}).classify(Q(2),Q(3)),
                         "CONSISTENT_WITH_PREDICTION")

    def test_action_intertwining_and_future_closure(self):
        m=self.maps["typed-action-diagnostic"];s=m.structure()
        self.assertTrue(s["row_invariant_under"]["swap"])
        self.assertFalse(s["row_invariant_under"]["flip_first"])
        self.assertFalse(s["action_pairs"][0]["full_commute"])
        self.assertFalse(s["action_pairs"][0]["observed_commute"])
        self.assertEqual(m.plan()["retained_rank"],1)
        self.assertEqual(m.plan(all_future=True)["retained_rank"],2)
        c=new_contract(row=(1,0),actions={"swap":[[0,1],[1,0]]},
                       bridge_actions={"swap":[[1,0],[0,1]]})
        with self.assertRaises(ValueError):
            crm.load_catalogue(c)

    def test_minimum_cost_against_independent_subset_oracle(self):
        rng=random.Random(391)
        for i in range(48):
            n=3;target=tuple(rng.randint(-2,2) for _ in range(n))
            if not any(target):target=(1,0,0)
            rows=[tuple(rng.randint(-2,2) for _ in range(n)) for _ in range(5)]
            costs=[rng.randint(1,6) for _ in rows]
            probes=[{"id":f"p{j}","row":list(r),"unit":"normalized","cost":costs[j],"method":"synthetic"}
                    for j,r in enumerate(rows)]
            m=crm.load_catalogue(new_contract(row=target,probes=probes))["new-bridge"]
            actual=m.plan()
            oracle=[]
            for k in range(len(rows)+1):
                for inds in combinations(range(len(rows)),k):
                    subset=[rows[j] for j in inds]
                    if raw_rank(subset,n)==raw_rank(subset+[target],n):
                        oracle.append(sum(costs[j] for j in inds))
            if oracle:
                self.assertEqual(actual["status"],"PASS")
                self.assertEqual(actual["cost"],min(oracle))
            else:
                self.assertEqual(actual["status"],"FAIL")
                v=actual["blind_direction"]
                self.assertTrue(all(sum(a*b for a,b in zip(r,v))==0 for r in rows))
                self.assertNotEqual(sum(a*b for a,b in zip(target,v)),0)

    def test_provenance_unit_and_unsupported_refusals(self):
        m=self.maps["r46-three-section-lab"]
        bad=record({"voltage":2});bad["values"]["voltage"]["unit"]="mV"
        with self.assertRaises(ValueError):m.evaluate(bad)
        with self.assertRaises(ValueError):m.evaluate(record({"voltage":2.0}))
        with self.assertRaises(ValueError):m.evaluate(record({"invented":2}))
        bad=copy.deepcopy(CAT);bad["theorems"][0]["source"]["commit"]="main"
        with self.assertRaises(ValueError):crm.load_catalogue(bad)
        bad=copy.deepcopy(CAT);bad["bridges"][0]["theorem_id"]="unknown"
        with self.assertRaises(ValueError):crm.load_catalogue(bad)
        bad=new_contract(predicate={"kind":"arbitrary-symbolic-quantified","value":0})
        with self.assertRaises(ValueError):crm.load_catalogue(bad)
        with self.assertRaises(ValueError):crm.run(CAT,{"requests":[{"bridge":"no-such-domain"}]})

    def test_committed_heldout_comparison(self):
        m=self.maps["r46-three-section-lab"]
        conditioning=record({"voltage":2})
        p=m.predict_probe(conditioning,"current")
        digest=p["prediction_digest"]
        self.assertEqual(len(digest),64)
        self.assertEqual(m.predict_probe(conditioning,"current")["prediction_digest"],digest)
        observed=record({"current":"78/83"});observed["record_id"]="independent-after"
        self.assertEqual(m.compare_heldout(conditioning,"current",digest,observed)["status"],"CONSISTENT_WITH_PREDICTION")
        observed["values"]["current"]["lower"]=1;observed["values"]["current"]["upper"]=1
        self.assertEqual(m.compare_heldout(conditioning,"current",digest,observed)["status"],"FALSIFIER_CANDIDATE")
        with self.assertRaises(ValueError):
            m.compare_heldout(record({"voltage":3}),"current",digest,observed)
        with self.assertRaises(ValueError):
            m.compare_heldout(conditioning,"current","0"*64,observed)
        observed["record_id"]=conditioning["record_id"]
        with self.assertRaises(ValueError):
            m.compare_heldout(conditioning,"current",digest,observed)

    def test_band_prediction_and_unbounded_refusal(self):
        m=crm.load_catalogue(new_contract(row=(1,-1),predicate={"kind":"band","value":1,"high":3}))["new-bridge"]
        self.assertEqual(m.predict_probe(record({"p0":5}),"p1")["interval"],(2,4))
        m=crm.load_catalogue(new_contract(row=(1,-1),predicate={"kind":"gt","value":1}))["new-bridge"]
        self.assertEqual(m.predict_probe(record({"p0":5}),"p1")["status"],"NEED_BOUNDED_THEOREM_CONSTRAINT")


if __name__=="__main__":
    unittest.main()
