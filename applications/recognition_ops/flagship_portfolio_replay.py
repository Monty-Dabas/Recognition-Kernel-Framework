"""Additive exact flagship portfolio controls, no field or physical-energy claims."""
from fractions import Fraction as Q
import json
from pathlib import Path
from .contracts import _CATALOG

EXPECTED = [
    "climate.storm_outcome",
    "climate.model_spread",
    "food.cold_chain_excursion",
    "food.assay_batch_link",
    "grid.warning_outcome",
    "grid.capacity_change",
    "food_security.crop_forecast_error",
    "food_security.inventory_balance",
    "health.report_evidence_link",
    "health.monitoring_gap",
    "ai.claim_source_link",
    "ai.sum_reconciliation",
    "water.groundwater_forecast_error",
    "water.paired_lab_difference",
    "security.transcript_binding",
    "security.issuer_sequence",
    "finance.duplicate_transaction_id",
    "finance.stress_forecast_error",
    "disaster.flood_warning_outcome",
    "disaster.slope_displacement",
    "agriculture.soil_sample_link",
    "agriculture.irrigation_excess",
    "logistics.delivery_delay",
    "logistics.custody_sequence",
    "research.product_reconciliation",
    "research.calibration_link",
    "quantum.shot_reconciliation",
    "quantum.error_count_excess",
    "environment.air_quality_error",
    "environment.emissions_balance"
]

def replay():
    count = 0
    def check(condition):
        nonlocal count
        if not condition:
            raise RuntimeError("flagship portfolio exact check failed")
        count += 1

    check(len(EXPECTED) == 30 == len(set(EXPECTED)))
    check(sorted(EXPECTED) == sorted(c["id"] for c in _CATALOG))
    doc = Path(__file__).with_name("FLAGSHIP_COMMERCIAL_PORTFOLIO.md").read_text(encoding="utf-8")
    for cid in EXPECTED:
        check(doc.count("`" + cid + "`") == 1)
    # IRPS on a two-dimensional skew block S=sJ, J²=-I, four finite steps.
    for initial in map(Q, (0, 1, -1, 2, -2)):
        s = initial
        for _ in range(3):
            nxt = s**3 / (1 + 2*s*s)
            check((s == 0) == (nxt == 0))
            check((s > 0) == (nxt > 0))
            check(abs(nxt) <= abs(s)/2)
            # telescoping Cayley generator composition with the signed correction
            b = s/(1+s*s)
            check(nxt == (s-b)/(1+s*b))
            s = nxt
    # Distinct real finite supports with equal first two moments and count.
    a, b = (0,3,3), (1,1,4)
    for k in range(3):
        check(sum(x**k for x in a) == sum(x**k for x in b))
    check(sum(x**3 for x in a) != sum(x**3 for x in b))
    # Synthetic symmetric source {−2,2,+i,−i}. p=x appears positive,
    # yet p=x(x²−4) vanishes on real support and squares to −25 on each imaginary mark.
    def mul(z,w):
        a,b = z
        c,d = w
        return (a*c-b*d,a*d+b*c)
    def moment_square(coeff):
        total = (Q(0),Q(0))
        for z in ((Q(-2),Q(0)),(Q(2),Q(0)),(Q(0),Q(1)),(Q(0),Q(-1))):
            p = (Q(0),Q(0))
            for c in reversed(coeff):
                a,b = mul(p,z)
                p = (a+c,b)
            a,b = mul(p,p)
            total = (total[0]+a,total[1]+b)
        return total
    check(moment_square([0,1]) == (6,0))
    check(moment_square([0,-4,0,1]) == (-50,0))
    # Exact cost margin; ties, overhead loss, and a worse candidate are retained.
    for B,C,c,h,want in [(16,8,1,0,8),(8,8,1,0,0),(16,8,1,8,0),
                         (16,8,1,9,-1),(8,16,1,0,-8),(16,8,0,1,-1)]:
        net = (Q(B)-Q(C))*Q(c)-Q(h)
        check(net == want)
        check((net > 0) == ((B-C)*c > h))
    return {"scope":"synthetic finite controls, not field benchmarks",
            "contracts":len(EXPECTED),"checks":count,"status":"PASS",
            "physical_joules_measured":False,
            "commercial_superiority_established":False}

if __name__ == "__main__":
    print(json.dumps(replay(),sort_keys=True))
