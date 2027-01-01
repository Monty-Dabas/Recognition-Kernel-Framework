"""Common Representation Mapping (CRM-1): conditional, exact prediction contracts.

A theorem is supplied as a typed finite rational affine predicate over
declared features, not arbitrary prose or an automatically proved theorem.
The bridge, calibration, physical hypotheses and evidence are supplied, not
inferred. No outcome is a proof, an experimental authentication or authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as Q
import argparse
import hashlib
import json
import re
from pathlib import Path

from recognition_sdk import (
    Axis, Schema, View, Network, Recipe, box_read, compile_purpose,
    compile_readout, compile_transfer, compose, identity_view, make_view,
    verify_engine_sources,
)
# Use the canonical exact rational row algebra; no second solver or planner.
from applications.recognition_unified.engine import basis, dot
from applications.recognition_spectral.engine import rational


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _text(x):
    _require(type(x) is str and bool(x.strip()), "nonempty text required")
    return x


def _keys(d, required, optional=()):
    _require(type(d) is dict and set(required) <= d.keys() <= set(required)|set(optional),
             "missing/unknown declaration field")
    return d


def _strings(xs):
    _require(type(xs) is list and bool(xs), "explicit nonempty assumption list required")
    return tuple(_text(x) for x in xs)


def _source(d):
    _keys(d, ("repo","commit","path"), ("blob",))
    _require(type(d["repo"]) is str and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",d["repo"]) is not None,
             "owner/repository source required")
    _require(re.fullmatch(r"[0-9a-f]{40}",d["commit"]) is not None,
             "immutable Git commit reference required")
    _text(d["path"])
    if "blob" in d:
        _require(re.fullmatch(r"[0-9a-f]{40}",d["blob"]) is not None,"invalid source blob")
    return dict(d)


def _schema(d):
    _keys(d,("tag","axes"))
    _require(type(d["axes"]) is list and 1<=len(d["axes"])<=32,"1..32 carrier features")
    return Schema(_text(d["tag"]),tuple(Axis(_text(a["name"]),_text(a["unit"]))
                    for a in (_keys(x,("name","unit")) for x in d["axes"])))


def _matrix(m):
    _require(type(m) is list and all(type(r) is list for r in m),"matrix array required")
    return tuple(tuple(rational(x) for x in row) for row in m)


def _actions(schema,d):
    _require(type(d) is dict and len(d)<=8,"up to eight finite declared actions")
    return {_text(k):View(schema,schema,_matrix(m)) for k,m in d.items()}


@dataclass(frozen=True)
class Predicate:
    kind: str
    value: Q
    high: Q|None = None

    @staticmethod
    def parse(d):
        _keys(d,("kind","value"),("high",))
        _require(d["kind"] in ("eq","ne","ge","gt","le","lt","band"),
                 "unsupported predicate (use a finite affine predicate)")
        v=rational(d["value"])
        if d["kind"]=="band":
            _require("high" in d,"band requires high endpoint")
            hi=rational(d["high"])
            _require(v<=hi,"reversed prediction band")
        else:
            _require("high" not in d,"high only for band")
            hi=None
        return Predicate(d["kind"],v,hi)

    def contains(self,x):
        x=rational(x);v=self.value
        if self.kind=="band":return v<=x<=self.high
        return {"eq":x==v,"ne":x!=v,"ge":x>=v,"gt":x>v,"le":x<=v,"lt":x<v}[self.kind]

    def classify(self,lo,hi):
        """Whole measured outer interval: compatible/excluded/ambiguous."""
        _require(lo<=hi,"reversed measured interval")
        v=self.value
        if self.kind=="eq":
            inside=lo==hi==v; outside=hi<v or lo>v
        elif self.kind=="ne":
            inside=hi<v or lo>v; outside=lo==hi==v
        elif self.kind=="ge":
            inside=lo>=v; outside=hi<v
        elif self.kind=="gt":
            inside=lo>v; outside=hi<=v
        elif self.kind=="le":
            inside=hi<=v; outside=lo>v
        elif self.kind=="lt":
            inside=hi<v; outside=lo>=v
        else:
            inside=lo>=v and hi<=self.high; outside=hi<v or lo>self.high
        return ("CONSISTENT_WITH_PREDICTION" if inside else
                "FALSIFIER_CANDIDATE" if outside else "INCONCLUSIVE")

    def bounded_interval(self):
        if self.kind=="eq":return self.value,self.value
        if self.kind=="band":return self.value,self.high
        return None


@dataclass(frozen=True)
class Theorem:
    id: str
    source: dict
    statement: str
    status: str
    assumptions: tuple
    view: View
    predicate: Predicate
    actions: dict

    @staticmethod
    def parse(d):
        _keys(d,("id","source","statement","status","assumptions","schema","row","unit","predicate"),
              ("actions",))
        schema=_schema(d["schema"]);name=_text(d["id"])
        _require(d["status"] in ("declared-proved-model","declared-hypothesis","test-specification"),
                 "declare theorem/model evidence class")
        _require(type(d["row"]) is list,"row array required")
        view=make_view(schema,name,(Axis("law",_text(d["unit"])),),
                       (tuple(rational(x) for x in d["row"]),))
        return Theorem(name,_source(d["source"]),_text(d["statement"]),d["status"],
                       _strings(d["assumptions"]),view,Predicate.parse(d["predicate"]),
                       _actions(schema,d.get("actions",{})))


@dataclass(frozen=True)
class Probe:
    view: View
    cost: int
    method: str


@dataclass(frozen=True)
class Bridge:
    id: str
    source: dict
    theorem_id: str
    domain: str
    kind: str
    protocol: str
    assumptions: tuple
    projection: View
    probes: dict
    actions: dict

    @staticmethod
    def parse(d,theorem):
        _keys(d,("id","source","theorem_id","domain","kind","protocol","assumptions","schema","mapping","probes"),
              ("actions",))
        _require(d["theorem_id"]==theorem.id,"theorem bridge identity mismatch")
        schema=_schema(d["schema"])
        projection=View(schema,theorem.view.source,_matrix(d["mapping"]))
        _require(d["kind"] in ("physical-conditional","archived-data-protocol","software-test","mathematical-fixture"),
                 "declare evidence and representation kind")
        _require(type(d["probes"]) is list and 1<=len(d["probes"])<=32,"bounded probe catalogue")
        probes={}
        for p in d["probes"]:
            _keys(p,("id","row","unit","cost","method"))
            id=_text(p["id"])
            _require(id not in probes and type(p["cost"]) is int and p["cost"]>0,
                     "unique probe id and positive declared cost")
            _require(type(p["row"]) is list,"probe row array required")
            view=make_view(schema,id,(Axis(id,_text(p["unit"])),),
                           (tuple(rational(x) for x in p["row"]),))
            probes[id]=Probe(view,p["cost"],_text(p["method"]))
        actions=_actions(schema,d.get("actions",{}))
        _require(set(actions)==set(theorem.actions),"declared action families differ")
        for k in actions:
            _require(compose(actions[k],projection).matrix==compose(projection,theorem.actions[k]).matrix,
                     "action bridge does not intertwine: "+k)
        return Bridge(_text(d["id"]),_source(d["source"]),theorem.id,_text(d["domain"]),
                      d["kind"],_text(d["protocol"]),_strings(d["assumptions"]),projection,probes,actions)


def _stack(schema, views, name="observed"):
    return make_view(schema,name,
                     tuple(Axis(f"p{i}",a.unit) for i,a in enumerate(a for v in views for a in v.target.axes)),
                     tuple(r for v in views for r in v.matrix))


def _blind_witness(rows,target,n):
    """Use canonical echelon basis to expose two indistinguishable records."""
    bank=basis(rows,n)
    pivots=[next(i for i,v in enumerate(r) if v) for r in bank]
    for j in range(n):
        if j in pivots:continue
        v=[Q(0)]*n;v[j]=Q(1)
        for p,r in reversed(tuple(zip(pivots,bank))):
            v[p]=-sum(r[k]*v[k] for k in range(p+1,n))
        if dot(target,v):
            _require(not any(dot(r,v) for r in rows),"invalid blindness witness")
            return tuple(v)
    return None


class Mapping:
    """Compiled conditional transport and exact measurement design."""
    def __init__(self,theorem,bridge):
        _require(theorem.id==bridge.theorem_id and bridge.projection.target==theorem.view.source,
                 "unrelated theorem and representation")
        self.theorem=theorem;self.bridge=bridge
        self.target=compose(bridge.projection,theorem.view)
        self.schema=bridge.projection.source
        self.network=Network({k:p.view for k,p in bridge.probes.items()},
                             tuple(Recipe("read:"+k,(),(k,),p.cost,"read") for k,p in bridge.probes.items()))
        self.purpose=compile_purpose(self.target)
        self.row=self.target.matrix[0]

    def _nontrivial(self):
        return any(self.row)

    def structure(self):
        """Finite declared symmetry/commutation diagnostics, not spacetime flatness."""
        actions=self.bridge.actions
        return {"row_invariant_under":{k:compose(v,self.target).matrix==self.target.matrix for k,v in actions.items()},
                "action_pairs":[{"first":a,"second":b,
                    "full_commute":compose(actions[a],actions[b]).matrix==compose(actions[b],actions[a]).matrix,
                    "observed_commute":compose(compose(actions[a],actions[b]),self.target).matrix==
                                        compose(compose(actions[b],actions[a]),self.target).matrix}
                    for i,a in enumerate(actions) for b in tuple(actions)[i+1:]]}

    def plan(self,initial=(),max_states=200000,*,all_future=False):
        _require(type(all_future) is bool,"explicit all-future flag required")
        initial=tuple(initial)
        _require(len(set(initial))==len(initial) and set(initial)<=self.bridge.probes.keys(),
                 "unknown or duplicate initial probe")
        if not self._nontrivial():
            return {"status":"NO_NONTRIVIAL_PREDICTION" if self.theorem.predicate.contains(0)
                    else "INCOMPATIBLE_BRIDGE","row":self.row}
        purpose=compile_purpose(self.target,self.bridge.actions) if all_future else self.purpose
        result=self.network.plan(purpose,initial,max_states=max_states)
        response={"status":result.status,"cost":result.cost,"reads":tuple(n.removeprefix("read:") for n in result.order),
                  "retained_rank":purpose.rank,"row":self.row,"explored":result.explored,
                  "all_future":all_future}
        if result.status=="FAIL":
            rows=tuple(p.view.matrix[0] for p in self.bridge.probes.values())
            for target in purpose.required:
                witness=_blind_witness(rows,target,len(self.schema.axes))
                if witness is not None:
                    response["blind_direction"]=witness
                    response["lost_target_change"]=dot(target,witness)
                    response["minimum_extra_unrestricted_rows"]=len(basis(rows+purpose.required,len(self.schema.axes)))-len(basis(rows,len(self.schema.axes)))
                    break
        return response

    def _observations(self,record):
        _keys(record,("record_id","evidence_kind","values"))
        _text(record["record_id"])
        _require(record["evidence_kind"] in ("synthetic","archive-supplied","measurement-supplied"),
                 "declare observed data provenance; not authenticated by engine")
        _require(type(record["values"]) is dict and record["values"].keys()<=self.bridge.probes.keys(),
                 "unknown supplied observations")
        labels=tuple(sorted(record["values"]))
        views=[];bounds=[]
        for k in labels:
            v=_keys(record["values"][k],("unit","lower","upper"))
            probe=self.bridge.probes[k].view
            _require(v["unit"]==probe.target.axes[0].unit,"measurement unit mismatch")
            lo,hi=rational(v["lower"]),rational(v["upper"])
            _require(lo<=hi,"invalid observation interval")
            views.append(probe);bounds.append((lo,hi))
        return labels,tuple(views),tuple(bounds)

    def _interval(self,views,bounds,target,record_id):
        if not views:
            return None,"NEED_EVIDENCE"
        src=_stack(self.schema,views)
        exact=all(lo==hi for lo,hi in bounds)
        values=tuple(lo for lo,_ in bounds)
        units=tuple(a.unit for a in src.target.axes)
        # Check the actual record even when the requested output is blind.
        if exact:
            try:
                compile_readout(src,src).read(record_id,values,units=units)
            except ValueError:
                return None,"INCONSISTENT_OBSERVATIONS"
        elif len(basis(src.matrix,len(self.schema.axes)))!=len(src.matrix):
            # No interval-feasibility theorem for dependent observations here.
            return None,"HOLD_DEPENDENT_INTERVALS"
        try:
            read=compile_readout(src,target)
        except ValueError:
            return None,"NEED_EVIDENCE"
        if exact:
            value=read.read(record_id,values,units=units).value.fractions()[0]
            return (value,value),None
        transfer=compile_transfer(src,target)
        mapped=View(src.target,target.target,transfer.coefficients)
        return box_read(mapped,bounds)[0],None

    def evaluate(self,record):
        """Test the theorem residual against separately supplied evidence."""
        if not self._nontrivial():return self.plan()
        labels,views,bounds=self._observations(record)
        interval,gate=self._interval(views,bounds,self.target,record["record_id"])
        if gate:
            return {"status":gate,"acquisition":self.plan(labels)}
        return {"status":self.theorem.predicate.classify(*interval),"interval":interval,
                "record_id":record["record_id"],"evidence_kind":record["evidence_kind"]}

    def _prediction_digest(self,record,heldout,interval):
        # Deterministic content commitment, not a signature or timestamp.
        # Bind the complete admitted mathematics, bridge and source metadata.
        t,b=self.theorem,self.bridge
        axes=lambda s:(s.tag,tuple((a.name,a.unit) for a in s.axes))
        contract={"theorem":{"id":t.id,"source":t.source,"status":t.status,"statement":t.statement,
                             "assumptions":t.assumptions,"carrier":axes(t.view.source),
                             "row":t.view.matrix,"predicate":t.predicate.__dict__,
                             "actions":{k:v.matrix for k,v in t.actions.items()}},
                  "bridge":{"id":b.id,"source":b.source,"domain":b.domain,"kind":b.kind,
                            "protocol":b.protocol,"assumptions":b.assumptions,
                            "carrier":axes(b.projection.source),"projection":b.projection.matrix,
                            "probes":{k:{"row":p.view.matrix,"unit":p.view.target.axes[0].unit,
                                         "cost":p.cost,"method":p.method} for k,p in b.probes.items()},
                            "actions":{k:v.matrix for k,v in b.actions.items()}},
                  "conditioning_record":record,"heldout":heldout,"interval":interval}
        raw=json.dumps(contract,sort_keys=True,separators=(",",":"),default=str).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def predict_probe(self,record,heldout):
        """Use theorem as an explicit premise to infer a genuinely held-out port.

        If the measurement is already identifiable without the law, do not
        call it a novel theorem-conditioned prediction. No circular testing.
        """
        labels,views,bounds=self._observations(record)
        _require(heldout in self.bridge.probes and heldout not in labels,"held-out probe required")
        if not self._nontrivial():return self.plan()
        predicted=self.bridge.probes[heldout].view
        prior,gate=self._interval(views,bounds,predicted,record["record_id"])
        if gate=="INCONSISTENT_OBSERVATIONS" or gate=="HOLD_DEPENDENT_INTERVALS":
            return {"status":gate}
        if prior is not None:
            return {"status":"ALREADY_IDENTIFIABLE_WITHOUT_THEOREM","interval":prior}
        band=self.theorem.predicate.bounded_interval()
        if band is None:return {"status":"NEED_BOUNDED_THEOREM_CONSTRAINT"}
        # Check the actual evidence against the law if already identifiable.
        law_interval,law_gate=self._interval(views,bounds,self.target,record["record_id"])
        if law_interval is not None and self.theorem.predicate.classify(*law_interval)=="FALSIFIER_CANDIDATE":
            return {"status":"OBSERVATIONS_EXCLUDE_PREMISE","interval":law_interval}
        augmented=views+(self.target,); augmented_bounds=bounds+(band,)
        interval,gate=self._interval(augmented,augmented_bounds,predicted,record["record_id"])
        if gate:return {"status":gate}
        return {"status":"CONDITIONAL_PREDICTION","heldout":heldout,
                "unit":predicted.target.axes[0].unit,"interval":interval,
                "method":self.bridge.probes[heldout].method,
                "premise_used":self.theorem.id,"evidence_kind":record["evidence_kind"],
                "conditioning_record_id":record["record_id"],
                "prediction_digest":self._prediction_digest(record,heldout,interval)}

    def compare_heldout(self,conditioning,heldout,prediction_digest,test_record):
        """Replay the committed prediction, then compare a subsequent held-out record.

        The digest must be kept independently before the measurement; it does
        not authenticate acquisition, record identities, test timing or proof.
        """
        pre=self.predict_probe(conditioning,heldout)
        _require(pre["status"]=="CONDITIONAL_PREDICTION" and
                 pre["prediction_digest"]==prediction_digest,"prediction commitment mismatch")
        labels,_,bounds=self._observations(test_record)
        _require(labels==(heldout,) and test_record["record_id"]!=conditioning["record_id"],
                 "separate held-out record containing only the requested probe required")
        _require(test_record["evidence_kind"]==conditioning["evidence_kind"],
                 "conditioning and held-out evidence class mismatch")
        lo,hi=bounds[0]
        predicted=Predicate("band",*pre["interval"])
        return {"status":predicted.classify(lo,hi),"predicted_interval":pre["interval"],
                "measured_interval":(lo,hi),"unit":pre["unit"],
                "prediction_digest":prediction_digest,"test_record_id":test_record["record_id"],
                "evidence_kind":test_record["evidence_kind"]}


def load_catalogue(d):
    _keys(d,("version","theorems","bridges"))
    _require(type(d["version"]) is int and d["version"]==1,"unsupported manifest version")
    _require(type(d["theorems"]) is list and 1<=len(d["theorems"])<=64 and
             type(d["bridges"]) is list and 1<=len(d["bridges"])<=128,"catalogue budget")
    theorems={}
    for spec in d["theorems"]:
        t=Theorem.parse(spec)
        _require(t.id not in theorems,"duplicate theorem id")
        theorems[t.id]=t
    maps={}
    for spec in d["bridges"]:
        _require(type(spec) is dict,"bridge object required")
        _require(spec.get("theorem_id") in theorems,"no theorem mapping; supply explicit bridge")
        b=Bridge.parse(spec,theorems[spec["theorem_id"]])
        _require(b.id not in maps,"duplicate bridge id")
        maps[b.id]=Mapping(theorems[b.theorem_id],b)
    return maps


def run(catalogue,requests=None):
    baseline=verify_engine_sources()
    maps=load_catalogue(catalogue)
    if requests is not None:
        _keys(requests,("requests",))
        _require(type(requests["requests"]) is list and len(requests["requests"])<=128,"request budget")
    else:
        requests={"requests":[{"bridge":k} for k in maps]}
    out=[]
    for req in requests["requests"]:
        _keys(req,("bridge",),("record","heldout","all_future","prediction_digest","test_record"))
        _require(req["bridge"] in maps,"no admitted bridge for requested representation")
        m=maps[req["bridge"]]
        item={"bridge":m.bridge.id,"domain":m.bridge.domain,"kind":m.bridge.kind,
              "theorem":m.theorem.id,"theorem_status":m.theorem.status,
              "theorem_source":m.theorem.source,"bridge_source":m.bridge.source,
              "assumptions":m.theorem.assumptions+m.bridge.assumptions,
              "protocol":m.bridge.protocol,"predicate":m.theorem.predicate.__dict__,
              "structure":m.structure(),
              "plan":m.plan(all_future=req.get("all_future",False))}
        if "record" in req:
            item["evaluation"]=m.evaluate(req["record"])
            if "heldout" in req:item["heldout_prediction"]=m.predict_probe(req["record"],req["heldout"])
            if "test_record" in req or "prediction_digest" in req:
                _require(all(k in req for k in ("heldout","prediction_digest","test_record")),
                         "comparison requires held-out probe, committed digest and new observation")
                item["committed_comparison"]=m.compare_heldout(req["record"],req["heldout"],
                                                               req["prediction_digest"],req["test_record"])
        else:_require(not any(k in req for k in ("heldout","test_record","prediction_digest")),
                      "held-out inference needs explicit conditioning data (possibly empty)")
        out.append(item)
    return {"engine_baseline":baseline,"scope":"conditional finite affine mapping over declared features; no automatic theorem proof, physical bridge discovery, authentication or action authority",
            "predictions":out}


def _load(path):
    # JSON input only; no executable expressions or imports supplied by user.
    def reject_float(_):raise ValueError("use rational strings, not JSON floats")
    def reject_duplicate(pairs):
        out={}
        for k,v in pairs:
            _require(k not in out,"duplicate JSON key")
            out[k]=v
        return out
    return json.loads(Path(path).read_text(encoding="utf-8"),parse_float=reject_float,
                      parse_constant=reject_float,object_pairs_hook=reject_duplicate)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue",type=Path)
    parser.add_argument("--requests",type=Path)
    parser.add_argument("--demo",action="store_true",help="bundled declared synthetic examples; no experimental data")
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    if args.demo:
        _require(args.catalogue is None and args.requests is None,"choose demo or user files")
        catalogue=_load(root/"mapping_catalogue.json");requests=_load(root/"mapping_demo_requests.json")
    else:
        _require(args.catalogue is not None,"supply --catalogue or --demo")
        catalogue=_load(args.catalogue);requests=_load(args.requests) if args.requests else None
    print(json.dumps(run(catalogue,requests),default=str,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
