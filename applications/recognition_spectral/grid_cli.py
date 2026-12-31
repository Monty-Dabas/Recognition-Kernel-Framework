"""Exact two-grid finite certificate from JSON with declared index support."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
from .engine import rational
from .grid import compile_pair, select_pair, scale_gate


def audit(obj):
    ids=[row["index"] for row in obj["samples"]]
    values=[rational(row["residual"]) for row in obj["samples"]]
    if "moduli" in obj and "candidate_moduli" in obj:
        raise ValueError("declare fixed moduli OR candidate menu")
    if "moduli" in obj:
        plan=compile_pair(ids,*obj["moduli"])
    else:
        plan=select_pair(ids,obj["candidate_moduli"])
    bins=plan.observe(values)
    return {"moduli":plan.moduli,"support":ids,"rank":plan.rank,"nullity":len(ids)-plan.rank,
            "occupied_bins":len(plan.vertices),"minimum_observation_channels":plan.rank,
            "channels":[str(a) for a in plan.encode(bins)],
            "certificate":plan.certify(bins),
            "recovered_coefficients":plan.recover(bins) if plan.injective else None,
            "dc_absolute_scale":scale_gate(sum(values,F(0)),sum(map(abs,values),F(0)),obj["absolute_tolerance"])}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("request",type=Path)
    obj=json.loads(p.parse_args().request.read_text())
    print(json.dumps(audit(obj),indent=2,sort_keys=True,default=str))


if __name__=="__main__":
    main()
