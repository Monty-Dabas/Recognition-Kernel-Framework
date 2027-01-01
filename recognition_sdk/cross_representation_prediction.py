"""CRP-1: predeclared exchange-collision and repair experiment.

Software/synthetic fixtures only unless the caller supplies independently
acquired readings. A digest binds content, not identity or collection time.
Uses the existing typed Recognition Kernel; no alternate engine.
"""
from fractions import Fraction as Q
from pathlib import Path
import argparse
import hashlib
import json

from recognition_sdk import (Axis, Schema, View, box_read, compile_readout,
                             compile_transfer, identity_view, make_view,
                             verify_engine_sources)
from applications.recognition_spectral.engine import rational

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True).encode()).hexdigest()


def bounds(x):
    need(type(x) is list and len(x) == 2, "two exact interval endpoints required")
    a, b = map(rational, x)
    need(a <= b, "reversed interval")
    return a, b


def enc(x):
    if isinstance(x, Q):
        return str(x)
    if isinstance(x, (list, tuple)):
        return [enc(v) for v in x]
    if isinstance(x, dict):
        return {k: enc(v) for k, v in x.items()}
    return x


def views(unit):
    s = Schema("CRP-labelled-pair", (Axis("a", unit), Axis("b", unit)))
    score = make_view(s, "summary", (Axis("sum", unit),), ((1, 1),))
    target = make_view(s, "contrast", (Axis("difference", unit),), ((-1, 1),))
    augmented = make_view(s, "repaired", (Axis("sum", unit), Axis("b", unit)),
                          ((1, 1), (0, 1)))
    # Compile failure is an essential prediction, not an unexpected exception.
    try:
        compile_readout(score, target)
    except ValueError:
        pass
    else:
        raise ValueError("unexpected recovery from sum alone")
    coefficient = compile_transfer(augmented, target).coefficients
    need(coefficient == ((-1, 2),), "unexpected repair coefficient")
    return s, score, target, augmented


def case_values(case):
    # This is the declared mathematical feature bridge. For the three
    # non-unit bridges the preparation values are different from observables.
    p = tuple(map(rational, case["preparation"]))
    need(len(p) == 2, "two labelled preparation values required")
    scale = rational(case["scale"])
    need(scale > 0 and p[0] != p[1], "nondegenerate positive calibration required")
    if case["id"] == "quantum-calculator":
        need(p == (0, 1) and scale == 1, "declared pure occupation protocol")
    return tuple(scale * x for x in p)


def predict(design):
    verify_engine_sources()
    need(type(design) is dict and design.get("version") == 1 and
         type(design.get("cases")) is list and 1 <= len(design["cases"]) <= 64,
         "unsupported design")
    out = []
    seen = set()
    for c in design["cases"]:
        need(set(c) == {"id", "domain", "source", "unit", "preparation", "scale",
                        "protocol", "scope", "tolerance", "comparison_kind"},
             "unknown/missing design fields")
        k, unit = c["id"], c["unit"]
        need(k not in seen and type(k) is str and bool(k), "duplicate case")
        seen.add(k)
        need(c["comparison_kind"] in ("physical-model", "digital-fixture",
                                      "archive-feature-protocol"), "unknown scope")
        a, b = case_values(c)
        tol = rational(c["tolerance"])
        need(tol >= 0 and 2 * tol < abs(b-a), "tolerance must resolve exchange")
        s, _, target, repaired = views(unit)
        joint = make_view(s, "readouts", (Axis("sum", unit), Axis("difference", unit),
                                            Axis("repair_b", unit)),
                          ((1, 1), (-1, 1), (0, 1)))
        encoder = compile_readout(identity_view(s), joint)
        pair = []
        for label, inp in (("A", (a,b)), ("B", (b,a))):
            total, contrast, second = encoder.read(label, inp, units=(unit,unit)).value.fractions()
            recovered = compile_readout(repaired,target).read(label,(total,second),
                                                                units=(unit,unit)).value.fractions()[0]
            need(recovered == contrast, "repair mismatch")
            pair.append({"run":label, "sum":total, "contrast":contrast, "repair_b":second})
        need(pair[0]["sum"] == pair[1]["sum"] and
             pair[0]["contrast"] == -pair[1]["contrast"], "exchange mismatch")
        out.append({"id":k,"domain":c["domain"],"unit":unit,
                    "kind":c["comparison_kind"],"runs":pair,
                    "worst_case_abs_error_at_least":abs(b-a),
                    "minimum_extra_rows":1,"repair_coefficients":[-1,2],
                    "absolute_readout_tolerance":tol})
    body = enc({"format":"CRP-1/prediction/1", "design":design,
                "results":out, "evidence":"predictions only; no observations used"})
    return {**body,"sha256":digest(body)}


def validate_prediction(p):
    need(type(p) is dict and "design" in p, "prediction required")
    need(p == predict(p["design"]), "prediction content/commitment mismatch")


def classify(observed, expected):
    lo, hi = observed
    a, b = expected
    if lo >= a and hi <= b:
        return "CONSISTENT"
    if hi < a or lo > b:
        return "FALSIFIER_CANDIDATE"
    return "INCONCLUSIVE"


def compare(prediction, observations):
    validate_prediction(prediction)
    need(type(observations) is dict and set(observations) ==
         {"format","prediction_sha256","evidence_kind","records"}, "invalid observations")
    need(observations["format"]=="CRP-1/observations/1" and
         observations["prediction_sha256"]==prediction["sha256"], "wrong precommit")
    kind=observations["evidence_kind"]
    need(kind in ("synthetic","independently-supplied","archived"), "declare evidence class")
    need(type(observations["records"]) is list, "records array required")
    expected = {x["id"]:x for x in prediction["results"]}
    results, record_ids = {}, set()
    for rec in observations["records"]:
        need(type(rec) is dict and set(rec)=={"id","record_id","unit","runs"},
             "invalid record")
        k, rid = rec["id"], rec["record_id"]
        need(k in expected and k not in results and type(rid) is str and rid and
             rid not in record_ids, "unknown/duplicate case or record")
        record_ids.add(rid)
        e=expected[k]
        need(rec["unit"]==e["unit"] and type(rec["runs"]) is list and
             len(rec["runs"])==2, "units and two runs required")
        _,_,target,augmented=views(e["unit"])
        transfer=compile_transfer(augmented,target)
        transfer_view=View(augmented.target,target.target,transfer.coefficients)
        tol=rational(e["absolute_readout_tolerance"])
        checks=[]
        for run, pre in zip(rec["runs"],e["runs"],strict=True):
            need(type(run) is dict and set(run)=={"run","sum","contrast","repair_b"} and
                 run["run"]==pre["run"], "run labels and three independent readouts required")
            measured={name:bounds(run[name]) for name in ("sum","contrast","repair_b")}
            for name,v in measured.items():
                val=rational(pre[name])
                checks.append({"run":run["run"],"check":name,
                               "status":classify(v,(val-tol,val+tol))})
            # Predict held-out contrast from only the newly supplied aggregate
            # and tagged repair reading; then compare with separate contrast.
            interval=box_read(transfer_view,(measured["sum"],measured["repair_b"]))[0]
            checks.append({"run":run["run"],"check":"independent_repair",
                           "prediction_interval":interval,"status":
                           classify(measured["contrast"],(interval[0]-tol,interval[1]+tol))})
        # Test exchange itself, independent of the numerical preparation model.
        r0,r1=rec["runs"]
        for name, sign in (("sum",-1),("contrast",1)):
            l0,h0=bounds(r0[name]);l1,h1=bounds(r1[name])
            residual=(l0-h1,h0-l1) if sign==-1 else (l0+l1,h0+h1)
            checks.append({"check":"exchange_"+name,"residual":residual,
                           "status":classify(residual,(-2*tol,2*tol))})
        statuses={x["status"] for x in checks}
        status=("FALSIFIER_CANDIDATE" if "FALSIFIER_CANDIDATE" in statuses else
                "INCONCLUSIVE" if "INCONCLUSIVE" in statuses else "CONSISTENT")
        results[k]={"id":k,"status":status,"checks":checks}
    return enc({"format":"CRP-1/comparison/1","prediction_sha256":prediction["sha256"],
                "evidence_kind":kind,"results":[results.get(k,{"id":k,"status":"NEED_EVIDENCE"})
                                                for k in expected]})


def synthetic_records(design, prediction_sha256):
    """Independent-of-prediction software comparator, not independent data.

    Uses only declared preparation values, never expected readout values.
    Quantum uses explicit basis-state populations, physics Ohm's law, thermal
    constant heat capacity. Other protocols are labelled scalar fixtures.
    """
    result=[]
    for c in design["cases"]:
        raw=tuple(map(Q,c["preparation"]))
        scale=Q(c["scale"])
        runs=[]
        for label,p in (("A",raw),("B",raw[::-1])):
            if c["id"]=="quantum-calculator":
                amplitudes=[0]*4
                amplitudes[2*int(p[0])+int(p[1])]=1
                values=[sum(Q(v*v) for j,v in enumerate(amplitudes) if j & mask)
                        for mask in (2,1)]
            elif c["id"]=="physics":
                resistance=1/scale
                values=[v/resistance for v in p]
            elif c["id"]=="thermodynamics":
                values=[v*scale for v in p]
            else:
                values=[v*scale for v in p]
            a,b=values
            # Compute observed summary/contrast independently of SDK.
            fields={"sum":sum(values),"contrast":b-a,"repair_b":values[1]}
            runs.append({"run":label,**{k:[str(v),str(v)] for k,v in fields.items()}})
        result.append({"id":c["id"],"record_id":"synthetic-"+c["id"],
                       "unit":c["unit"],"runs":runs})
    return {"format":"CRP-1/observations/1","prediction_sha256":prediction_sha256,
            "evidence_kind":"synthetic","records":result}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--predict",action="store_true")
    group.add_argument("--synthetic-observations",type=Path,metavar="PREDICTION")
    group.add_argument("--compare",nargs=2,type=Path,metavar=("PREDICTION","OBSERVATIONS"))
    parser.add_argument("--design",type=Path,default=HERE/"cross_representation_design.json")
    args=parser.parse_args(argv)
    if args.predict:
        out=predict(load(args.design))
    elif args.synthetic_observations:
        p=load(args.synthetic_observations)
        validate_prediction(p)
        out=synthetic_records(p["design"],p["sha256"])
    else:
        out=compare(load(args.compare[0]),load(args.compare[1]))
    print(json.dumps(out,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
