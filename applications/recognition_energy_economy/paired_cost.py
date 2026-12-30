"""Offline REE interval accounting for explicitly declared equivalent services.
No hardware acquisition, automatic action, or claim that submitted evidence is true.
"""
import argparse
from fractions import Fraction
import json

def rational(x):
    if isinstance(x, bool) or not isinstance(x, (int,str)):
        raise ValueError("exact integer or rational string required")
    return Fraction(x)

def parse_interval(v):
    if not isinstance(v,list) or len(v)!=2:
        raise ValueError("interval must be a pair")
    l,u=map(rational,v)
    if l<0 or u<l:
        raise ValueError("invalid nonnegative interval")
    return l,u

def analyze(data):
    if not isinstance(data,dict) or set(data)!={"schema","unit","evidence","pairs"}:
        raise ValueError("invalid manifest")
    if data["schema"]!="ree-paired/1" or data["unit"] not in ("declared_cost","application_bytes","joules"):
        raise ValueError("unknown schema/unit")
    if data["evidence"] not in ("synthetic","operator_supplied_meter_intervals"):
        raise ValueError("unknown evidence class")
    if data["unit"]=="joules" and data["evidence"]!="operator_supplied_meter_intervals":
        raise ValueError("synthetic proxies cannot be labelled joules")
    if data["unit"]!="joules" and data["evidence"]!="synthetic":
        raise ValueError("meter report must use joules")
    if not isinstance(data["pairs"],list) or not data["pairs"]:
        raise ValueError("empty trial set")
    seen=set()
    lo=hi=Fraction(0)
    n=0
    for p in data["pairs"]:
        if not isinstance(p,dict) or set(p)!={"pair_id","baseline","candidate"}:
            raise ValueError("invalid pair")
        if not isinstance(p["pair_id"],str) or not p["pair_id"] or p["pair_id"] in seen:
            raise ValueError("missing/duplicate pair ID")
        seen.add(p["pair_id"])
        keys={"workload_id","service_contract_id","boundary_id","horizon_id",
              "offered","completed","output_id","cost_interval","trace_id"}
        a,b=p["candidate"],p["baseline"]
        for row in (a,b):
            if not isinstance(row,dict) or set(row)!=keys:
                raise ValueError("invalid trial record")
            for key in keys-{"offered","completed","cost_interval"}:
                if not isinstance(row[key],str) or not row[key]:
                    raise ValueError("missing identity")
            if (type(row["offered"]) is not int or type(row["completed"]) is not int
                or not 0<=row["completed"]<=row["offered"] or row["offered"]<=0):
                raise ValueError("invalid service counts")
            if row["trace_id"] in seen:
                raise ValueError("duplicate trace")
            seen.add(row["trace_id"])
        for key in keys-{"cost_interval","trace_id"}:
            if a[key]!=b[key]:
                raise ValueError("unmatched service/boundary/horizon: "+key)
        al,au=parse_interval(a["cost_interval"])
        bl,bu=parse_interval(b["cost_interval"])
        lo+=bl-au
        hi+=bu-al
        n+=a["offered"]
    return {"unit":data["unit"],"evidence":data["evidence"],
            "pairs":len(data["pairs"]),"offered_per_variant":n,
            "saving_total_interval":[str(lo),str(hi)],
            "saving_per_offered_interval":[str(lo/n),str(hi/n)],
            "conditional_verdict":"SAVING" if lo>0 else "WORSE" if hi<0 else "UNRESOLVED",
            "scope":"submitted equivalent-service intervals only; operator must independently verify calibration, disjoint boundaries, quality, completeness and trace provenance"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest")
    args=p.parse_args()
    with open(args.manifest,encoding="utf-8") as f:
        print(json.dumps(analyze(json.load(f)),indent=2,sort_keys=True))
