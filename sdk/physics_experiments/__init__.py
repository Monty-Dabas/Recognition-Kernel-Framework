"""Source-only physics comparison add-on for Recognition Kernel SDK 1.0rc1.

No device or network I/O. No physical law is inferred; known comparison
relations are explicitly lifted to typed feature charts and read by the
canonical SDK. Caller uncertainty bounds and provenance are not authenticated.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
import hashlib
import json
import re

import recognition_sdk as rk
from .catalog import BY_ID, EXPERIMENTS

SCHEMA_VERSION = 1
EVIDENCE_TYPES = {"synthetic", "archived_measurement", "fresh_measurement"}
NUM = re.compile(r"[+-]?(?:[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?|\.[0-9]+)\Z")

def number(value):
    if type(value) is int:
        if value.bit_length() > 333: raise ValueError("integer too large")
        return Q(value)
    if type(value) is not str or len(value)>100 or NUM.fullmatch(value) is None:
        raise ValueError("use bounded exact integer, decimal or rational string; no float/NaN")
    return Q(value)

def _mul(a,b):
    options=[x*y for x in a for y in b]
    return min(options),max(options)

def _power(a,n):
    if n==1: return a
    lo,hi=a
    if n%2: return lo**n,hi**n
    return (Q(0) if lo<=0<=hi else min(lo**n,hi**n)),max(lo**n,hi**n)

def _feature(variables, values, bounds):
    v=Q(1)
    interval=(Q(1),Q(1))
    for key,exponent in Counter(variables).items():
        v*=values[key]**exponent
        interval=_mul(interval,_power(bounds[key],exponent))
    return v,interval

@lru_cache(maxsize=256)
def _compiled(experiment_id, check):
    schema=rk.Schema("physics/"+experiment_id+"/"+check.name,
        tuple(rk.Axis("term_"+str(i),check.unit) for i in range(len(check.terms))))
    target=rk.make_view(schema,"residue",(rk.Axis(check.name,check.unit),),
                        (tuple(a for a,_ in check.terms),))
    return rk.compile_readout(rk.identity_view(schema),target),target

def _classify(interval,tolerance):
    # Canonical lower-bound gate applied to both sides of a signed band.
    lo,hi=interval
    lower=rk.bound_gate((lo,hi),-tolerance)
    upper=rk.bound_gate((-hi,-lo),-tolerance)
    if "FAIL" in (lower,upper): return "FAIL"
    if lower==upper=="PASS": return "PASS"
    return "HOLD"

def _text(value,name):
    if type(value) is not str or not value.strip() or len(value)>2000:
        raise ValueError("nonempty bounded "+name+" required")
    return value

def template(experiment_id, variant="positive"):
    e=BY_ID[experiment_id]
    if variant not in ("positive","negative"): raise ValueError("unknown fixture")
    vals=e.example if variant=="positive" else e.adversary
    return {
        "schema_version":SCHEMA_VERSION,"experiment":e.id,
        "record_id":e.id+"-"+variant,"evidence_type":"synthetic",
        "provenance":{"source":"constructed fixture, not measurement","method":e.method,
                      "assumptions":e.applicability,"calibration":"exact stipulated inputs",
                      "tolerance_basis":"exact identity control"},
        "observations":{key:{"value":value,"unit":unit,"abs_bound":"0"}
                        for (key,unit),value in zip(e.fields,vals,strict=True)},
        "tolerances":{c.name:{"value":"0","unit":c.unit} for c in e.checks}
    }

def _exact_keys(value, keys, context):
    if type(value) is not dict or set(value)!=set(keys):
        raise ValueError("missing/extra or malformed fields: "+context)

def evaluate(record):
    """Return per-check exact midpoint, conservative interval, and PASS/HOLD/FAIL.

    Input intervals are caller-provided hard bounds, not standard deviations.
    Feature dependencies may widen outputs; never infer a missing channel.
    The input schema is strict and experimental conditions remain caller claims.
    """
    _exact_keys(record,("schema_version","experiment","record_id","evidence_type",
        "provenance","observations","tolerances"),"record")
    if type(record["schema_version"]) is not int or record["schema_version"]!=SCHEMA_VERSION:
        raise ValueError("schema_version mismatch")
    key=_text(record["experiment"],"experiment")
    if key not in BY_ID: raise ValueError("unknown experiment")
    e=BY_ID[key]
    sdk_baseline=rk.verify_engine_sources()
    record_id=_text(record["record_id"],"record_id")
    claim=_text(record["evidence_type"],"evidence_type")
    if claim not in EVIDENCE_TYPES: raise ValueError("unknown evidence type")
    prov=record["provenance"]
    _exact_keys(prov,("source","method","assumptions","calibration","tolerance_basis"),"provenance")
    for key,value in prov.items(): _text(value,key)
    if claim!="synthetic" and prov["source"]=="constructed fixture, not measurement":
        raise ValueError("synthetic fixture cannot be relabelled as measurement")
    observations=record["observations"]
    _exact_keys(observations,(key for key,_ in e.fields),"observations")
    values,bounds={},{}
    for key,unit in e.fields:
        obs=observations[key]
        _exact_keys(obs,("value","unit","abs_bound"),key)
        if obs["unit"]!=unit: raise ValueError("unit mismatch: "+key)
        v,u=number(obs["value"]),number(obs["abs_bound"])
        if u<0: raise ValueError("negative uncertainty: "+key)
        values[key]=v
        bounds[key]=(v-u,v+u)
    for key in e.positive:
        if bounds[key][0]<=0: raise ValueError("positive domain not established: "+key)
    for key in e.subluminal:
        if not -1<bounds[key][0]<=bounds[key][1]<1: raise ValueError("subluminal domain not established: "+key)
    tolerances=record["tolerances"]
    _exact_keys(tolerances,(c.name for c in e.checks),"tolerances")
    results=[]
    for c in e.checks:
        tol=tolerances[c.name]
        _exact_keys(tol,("value","unit"),c.name)
        if tol["unit"]!=c.unit: raise ValueError("tolerance unit mismatch: "+c.name)
        t=number(tol["value"])
        if t<0: raise ValueError("negative tolerance")
        features,feature_bounds=zip(*(_feature(variables,values,bounds) for _,variables in c.terms))
        readout,target=_compiled(e.id,c)
        # Nonlinear feature lifts are explicit conventional preprocessing.
        # The core evaluates signed residues and certified rectangular ranges.
        val=readout.read(record_id,features,units=(c.unit,)*len(features)).value.fractions()[0]
        lo,hi=rk.box_read(target,feature_bounds)[0]
        if not lo<=val<=hi: raise RuntimeError("inconsistent bound")
        results.append({"check":c.name,"unit":c.unit,"residue":str(val),
                        "lower":str(lo),"upper":str(hi),"tolerance":str(t),
                        "status":_classify((lo,hi),t)})
    statuses={x["status"] for x in results}
    verdict="FAIL" if "FAIL" in statuses else "HOLD" if "HOLD" in statuses else "PASS"
    raw=json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
    return {"schema_version":SCHEMA_VERSION,"experiment":e.id,"record_id":record_id,
            "kind":e.kind,"evidence_type":claim,"input_sha256":hashlib.sha256(raw).hexdigest(),
            "sdk_baseline":sdk_baseline,"verdict":verdict,"checks":results,
            "claim_boundary":"Declared comparison only; input provenance/physical domain not independently verified."}

def demo():
    return [{"experiment":e.id,"category":e.category,"kind":e.kind,
             "positive":evaluate(template(e.id)),"negative":evaluate(template(e.id,"negative"))}
            for e in EXPERIMENTS]

def describe(e):
    return {"id":e.id,"title":e.title,"category":e.category,"kind":e.kind,
            "applicability":e.applicability,"method":e.method,"observations":dict(e.fields),
            "checks":[{"name":c.name,"unit":c.unit,
                       "terms":[{"coefficient":str(a),"variables":list(v)} for a,v in c.terms]}
                      for c in e.checks],"required_positive":list(e.positive),
            "required_subluminal_beta":list(e.subluminal)}
