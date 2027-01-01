"""Reproduce AI/IEL current interface versus the actual SDK planner aliases.

No production code modified. The AI candidate is a temporary byte-pinned
operator test of the same IEL planner using SDK exports. The release gate
and its original manifest remain unchanged.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import platform
import random
import statistics
import sys
from tempfile import TemporaryDirectory
import time
from unittest.mock import patch
import shutil

SDK_REVISION="dfcad07a65ca6045b7a597bc0ed83cd7b76f12c7"
AI_REVISION="ab3b8292091f36ac4d145e35366d50d9ffdde15a"
IEL_REVISION="7fea6042d904d4dd34b25fae0672cb633c47b740"

# Explicitly allow just the SDK facade and source manifest, in addition to
# the existing _engine verification of all ten canonical core files.
SHIM = '''
def _sdk_engine_for_audit(root):
    revision, pn, rep, u, fast = _direct_engine_for_audit(root)
    root = Path(root).resolve(strict=True)
    hashes = {
        "recognition_sdk/__init__.py": "05670c1014f744672a1fe64d07483c12f88ab5bce2cf3ff222a9480999e92388",
        "recognition_sdk/engine_sources.json": "bc9574f6284f9c2cea15566461cb46cd68bf6e239ba283f932d369f393a99195",
    }
    for relative, expected in hashes.items():
        p = root / relative
        require(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==expected,
                "pinned SDK source differs")
    if "recognition_sdk" in sys.modules:
        origin = getattr(sys.modules["recognition_sdk"], "__file__", None)
        require(origin and Path(origin).resolve()==(root/"recognition_sdk/__init__.py").resolve(),
                "SDK origin differs")
    sys.path.insert(0,str(root))
    try:
        import recognition_sdk as sdk
    finally:
        sys.path.pop(0)
    require(sdk.__version__=="1.0.0rc1" and sdk.Network is pn.Network
            and sdk.compile_purpose is pn.compile_purpose and sdk.Encoded is rep.Encoded
            and sdk.make_view is rep.make_view, "SDK planning aliases changed")
    return revision, sdk, sdk, u, fast

_direct_engine_for_audit = _engine
_engine = _sdk_engine_for_audit
'''


def measure(arms,repeat):
    expected=next(iter(arms.values()))()
    names=tuple(arms)
    times={k:[] for k in names}
    for k in names:
        if arms[k]() != expected:
            raise RuntimeError("unequal full output: "+k)
    for i in range(repeat):
        order=names[i%len(names):]+names[:i%len(names)]
        if i%2: order=order[::-1]
        for k in order:
            t=time.perf_counter_ns()
            actual=arms[k]()
            times[k].append(time.perf_counter_ns()-t)
            if actual!=expected:
                raise RuntimeError("unequal full output: "+k)
    return {"records":len(expected),
            "output_sha256":hashlib.sha256(json.dumps(expected,sort_keys=True,separators=(",",":")).encode()).hexdigest(),
            "timings":{k:{"samples_ns":v,"median_ns":int(statistics.median(v))} for k,v in times.items()}}


def catalog(key,bank):
    return {"schema":"iel-adaptive-evidence/1","case_id":key,
            "probes":[{"id":f"probe-{i}","row":row} for i,row in enumerate(bank)]}


def run(ai,iel,rkf,repeats):
    for root in (ai,iel,rkf):
        sys.path.insert(0,str(root))
    from covariant import adaptive_evidence as planner
    from ai_trust_enablement import evidence_planning as adapter
    regpath=iel/"covariant/examples/applications/registry.json"
    registry=json.loads(regpath.read_text())
    old_engine=planner._engine
    # Use identical code except for the SDK exports and two SDK byte checks.
    scope=dict(planner.__dict__)
    exec(SHIM,scope)
    sdk_engine=scope["_engine"]
    rng=random.Random(20270101)
    workloads=[(registry,catalog(c["id"],[]),c["id"]) for c in registry["cases"]]
    workloads += [(registry,catalog("grid-site",[[1,1],[1,0],[0,1]]),"grid-site"),
                  (registry,catalog("ai-missing",[[1,0],[0,1]]),"ai-missing"),
                  (registry,catalog("ai-missing",[[1,0]]),"ai-missing")]
    for _ in range(24):
        n=rng.randrange(1,5)
        def rows(k): return [[rng.randrange(-2,3) for _ in range(n)] for _ in range(k)]
        a,bank,t=rows(rng.randrange(4)),rows(rng.randrange(7)),rows(1)[0]
        r={"schema":registry["schema"],"cases":[{"id":"test","question":"test","unit":"u",
              "source":"synthetic exact","rows":a,"readings":[0]*len(a),"target":t}]}
        workloads.append((r,catalog("test",bank),"test"))
    def iel_run(engine):
        with patch.object(planner,"_engine",engine):
            return [planner.plan(r,c,k,rkf_checkout=rkf) for r,c,k in workloads]
    ielresult=measure({"existing_direct":lambda:iel_run(old_engine),
                       "sdk_aliases":lambda:iel_run(sdk_engine)},repeats)
    # Benchmark real AI recommend() including its child process, snapshots,
    # receipt checks and legacy gate, against byte-identical temporary IEL
    # copies except the deliberately tested loader shim.
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        old, new = tmp/"old",tmp/"sdk"
        required=set(adapter.iel_release.MANIFEST["files"]) | {
            "covariant/adaptive_evidence.py","covariant/ure_engine_sources.json"}
        for root in (old,new):
            for rel in required:
                out=root/rel
                out.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(iel/rel,out)
            adapter.iel_release.verify(root)
        candidate=new/"covariant/adaptive_evidence.py"
        original=candidate.read_text()
        # Insert before __main__, preserving the actual entry point.
        marker='if __name__ == "__main__":'
        if original.count(marker)!=1:
            raise RuntimeError("unexpected planner entry point")
        candidate.write_text(original.replace(marker,SHIM+"\n"+marker))
        new_hash=hashlib.sha256(candidate.read_bytes()).hexdigest()
        cases=[("grid-site",50,[[1,1],[1,0],[0,1]]),
               ("ai-missing",2,[[1,0],[0,1]]),("ai-missing",2,[[1,0]]),
               ("ai-library",2,[]),("conflicting-meter",120,[])]
        paths=[]
        for i,(key,val,bank) in enumerate(cases):
            cat=tmp/f"cat{i}.json"
            cat.write_text(json.dumps(catalog(key,bank)))
            paths.append(({"claim_id":key,"value":val},cat))
        def ai_run(root,pin):
            # Test-only pin of the exact modified candidate; release receipts
            # still use the original seven-source manifest.
            with patch.object(adapter,"URE_PLANNER_SHA256",pin):
                return [adapter.recommend(req,regpath,cat,root,rkf_checkout=rkf)
                        for req,cat in paths]
        airesult=measure({"existing_direct":lambda:ai_run(old,adapter.URE_PLANNER_SHA256),
                          "sdk_aliases":lambda:ai_run(new,new_hash)},repeats)
    return {"sdk_revision":SDK_REVISION,"iel_revision":IEL_REVISION,"ai_revision":AI_REVISION,
            "python":platform.python_version(),"repeats":repeats,
            "scope":"complete IEL plan and full AI recommend on existing synthetic cases; identical returned records/receipts; temporary candidate only, same underlying exact planning algorithm; SDK provenance checks included, no LLM or hardware timing",
            "iel":ielresult,"ai":airesult}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("ai","iel","rkf"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--repeats",type=int,default=5)
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    if not 3<=args.repeats<=9: parser.error("3..9 repeats")
    result=json.dumps(run(args.ai.resolve(),args.iel.resolve(),args.rkf.resolve(),args.repeats),indent=2,sort_keys=True)+"\n"
    if args.out:
        with args.out.open("x",encoding="utf-8") as f: f.write(result)
    else: print(result)
