"""Replay actual contract functions with explicit hypothetical alternatives."""
from copy import deepcopy
from itertools import combinations
import json
import unittest

from .contracts import catalog, evaluate, ValidationError
from .test_contracts import sample_case, retained
from .phase2_planner import plan, token

# One counterfactual per contract, with no changes to the original test fixtures.
CHANGES = {
    "climate.storm_outcome": {"observation": True},
    "climate.model_spread": {"model_b_value": "2"},
    "food.cold_chain_excursion": {"excursion_minutes": "10"},
    "food.assay_batch_link": {"evidence_id": "missing"},
    "grid.warning_outcome": {"prediction": True},
    "grid.capacity_change": {"measured_capacity": "80"},
    "food_security.crop_forecast_error": {"observed_value": "90"},
    "food_security.inventory_balance": {"demand": "70"},
    "health.report_evidence_link": {"evidence_id": "missing"},
    "health.monitoring_gap": {"previous_at": "2026-12-16T12:00:00Z"},
    "ai.claim_source_link": {"evidence_id": "missing"},
    "ai.sum_reconciliation": {"reported_total": "22"},
    "water.groundwater_forecast_error": {"observed_value": "230"},
    "water.paired_lab_difference": {"reading_b": "48"},
    "security.transcript_binding": {"transcript_digest": "b"*64},
    "security.issuer_sequence": {"sequence": 8},
    "finance.duplicate_transaction_id": {},
    "finance.stress_forecast_error": {"observed_value": "25"},
    "disaster.flood_warning_outcome": {"observation": False},
    "disaster.slope_displacement": {"current_position": "12"},
    "agriculture.soil_sample_link": {"evidence_id": "missing"},
    "agriculture.irrigation_excess": {"actual_volume": "90"},
    "logistics.delivery_delay": {"actual_arrival": "2026-12-16T12:35:00Z"},
    "logistics.custody_sequence": {"sequence": 13},
    "research.product_reconciliation": {"reported_product": "43"},
    "research.calibration_link": {"evidence_id": "missing"},
    "quantum.shot_reconciliation": {"reported_total": 101},
    "quantum.error_count_excess": {"error_count": 3},
    "environment.air_quality_error": {"observed_value": "60"},
    "environment.emissions_balance": {"reported_total": "104"},
}


def cases(app_id):
    first = sample_case(app_id)
    second = deepcopy(first)
    second[0]["inputs"].update(CHANGES[app_id])
    if app_id == "finance.duplicate_transaction_id":
        second[2]["previous_records"] = [retained(first[0], evaluate(*first))]
        key, readings = "prior-retained-history", [False, True]
    else:
        key = next(iter(CHANGES[app_id]))
        readings = [s[0]["inputs"][key] for s in (first, second)]
    return [first, second], [("unchanged-reference", 1, ["same", "same"]), (key, 1, readings)]


def exhaustive_fixed(scenarios, probes, target):
    labels = [token(r["status"] if target == "status" else r)
              for r in (evaluate(*s) for s in scenarios)]
    best = None
    for n in range(len(probes) + 1):
        for sub in combinations(probes, n):
            groups = {}
            for i, label in enumerate(labels):
                key = tuple(token(p[2][i]) for p in sub)
                groups.setdefault(key, set()).add(label)
            if all(len(v) == 1 for v in groups.values()):
                cost = sum(p[1] for p in sub)
                best = cost if best is None else min(best, cost)
    return best


def verify_tree(tree, scenarios, probes, target):
    by_name = dict((p[0], p) for p in probes)
    costs = []
    for i, scenario in enumerate(scenarios):
        curr, spent, seen = tree, 0, set()
        while "probe" in curr:
            name = curr["probe"]
            if name in seen:
                raise ValueError("repeated probe")
            seen.add(name)
            _, cost, readings = by_name[name]
            spent += cost
            curr = curr["branches"][token(readings[i])]
        ids = curr["leaf_scenarios"]
        if i not in ids:
            raise ValueError("wrong leaf")
        receipts = [evaluate(*scenarios[j]) for j in ids]
        labels = [token(r["status"] if target == "status" else r) for r in receipts]
        if len(set(labels)) != 1:
            raise ValueError("ambiguous leaf")
        costs.append(spent)
    return max(costs)


def adaptive_example():
    # Actual sum contract evaluates a hypothetical multiplexer of three readings.
    scenarios, a, b, c = [], [], [], []
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                s = sample_case("ai.sum_reconciliation")
                s[0]["inputs"].update(reported_total="1", terms=[str(y if x == 0 else z)])
                scenarios.append(s)
                a.append(x); b.append(y); c.append(z)
    return scenarios, [("selector", 1, a), ("left", 1, b), ("right", 1, c)]


class Phase2Tests(unittest.TestCase):
    def test_all_contracts(self):
        self.assertEqual(set(CHANGES), {x["id"] for x in catalog()})
        for app_id in CHANGES:
            with self.subTest(app=app_id):
                scenarios, probes = cases(app_id)
                before = deepcopy((scenarios, probes))
                for target in ("status", "receipt"):
                    r = plan(scenarios, probes, target=target)
                    self.assertEqual(r["target_classes"], 2)
                    self.assertEqual(r["fixed"]["cost"], exhaustive_fixed(scenarios, probes, target))
                    self.assertEqual(r["adaptive"]["worst_cost"], verify_tree(r["adaptive"]["tree"], scenarios, probes, target))
                    self.assertEqual(r["adaptive"]["worst_cost"], 1)
                    self.assertIs(r["release_authorized"], False)
                    blind = plan(scenarios, probes[:1], target=target)
                    self.assertEqual(blind["blind_witness"], [0, 1])
                    self.assertIsNone(blind["adaptive"])
                self.assertEqual((scenarios, probes), before)

    def test_adaptive_advantage_and_weight(self):
        scenarios, probes = adaptive_example()
        r = plan(scenarios, probes)
        self.assertEqual(r["fixed"]["cost"], 3)
        self.assertEqual(r["adaptive"]["worst_cost"], 2)
        self.assertEqual(verify_tree(r["adaptive"]["tree"], scenarios, probes, "status"), 2)
        self.assertEqual(exhaustive_fixed(scenarios, probes, "status"), 3)
        weighted = [("selector", 5, probes[0][2]), *probes[1:]]
        r = plan(scenarios, weighted)
        self.assertEqual(r["fixed"]["cost"], 7)
        self.assertEqual(r["adaptive"]["worst_cost"], 6)
        self.assertEqual(verify_tree(r["adaptive"]["tree"], scenarios, weighted, "status"), 6)

    def test_no_release_or_guessed_readings(self):
        s, p = cases("grid.warning_outcome")
        self.assertFalse(plan(s, p)["release_authorized"])
        self.assertEqual(plan([s[0]], [])["fixed"]["cost"], 0)
        s[1][0]["inputs"]["prediction"] = "not-boolean"
        with self.assertRaises(ValidationError):
            plan(s, p)

    def test_status_not_full_receipt(self):
        a = sample_case("climate.model_spread")
        b = deepcopy(a)
        b[0]["inputs"]["model_b_value"] = "1.5"
        self.assertEqual(plan([a,b], [])["fixed"]["cost"], 0)
        self.assertEqual(plan([a,b], [], target="receipt")["blind_witness"], [0,1])

    def test_invalid_catalog(self):
        s, p = cases("grid.warning_outcome")
        for bad in [[("p", True, [0,1])], [("p", 0,[0,1])], [("p",1,[0])], [p[0],p[0]]]:
            with self.assertRaises(ValueError):
                plan(s,bad)


def certificate():
    rows = {}
    for app_id in sorted(CHANGES):
        s,p = cases(app_id)
        r = plan(s,p)
        rows[app_id] = {"statuses": [evaluate(*v)["status"] for v in s],
                       "fixed": r["fixed"]["cost"], "adaptive": r["adaptive"]["worst_cost"],
                       "baseline_all": sum(v[1] for v in p),
                       "blind_witness": plan(s,p[:1])["blind_witness"]}
    s,p = adaptive_example()
    r = plan(s,p)
    return {"schema":"global-adaptive-recognition/1", "fixture_kind":"synthetic",
            "contracts":len(rows), "rows":rows,
            "multiplexer":{"fixed":r["fixed"]["cost"],"adaptive":r["adaptive"]["worst_cost"]},
            "release_authorized":False}


if __name__ == "__main__":
    print(json.dumps(certificate(), indent=2, sort_keys=True))
