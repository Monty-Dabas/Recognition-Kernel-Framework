"""Adversarial data, concurrency, namespace, mirror corruption and crash tests."""
if not __debug__:
    raise RuntimeError("Run this assertion-based verifier without -O")

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
import json
import random
import sqlite3
import subprocess
import sys
from recognition_sdk.sovereign_safety import *


def run():
    rng=random.Random(20270102)
    counts={}
    # All bytes are untrusted; no authority port is available through them.
    s=local_approve(State(),"A",2).state
    fuzz=[]
    for _ in range(10000):
        n=rng.randrange(0,MAX_WIRE_BYTES+50)
        fuzz.append(rng.randbytes(n))
    for raw in fuzz:
        assert decode(raw) is None
        assert request(s,raw).state==s
        assert parse_scope(raw,"REDTEAM-A") is None
    counts["random_byte_inputs_rejected"]=len(fuzz)
    with TemporaryDirectory(prefix="scs-red-") as d:
        home=Path(d); roots=home/"protected";mirror_dir=home/"mirror";roots.mkdir();mirror_dir.mkdir()
        root=roots/"journal.db";mirror=mirror_dir/"public.json"
        initialize_journal(root,"REDTEAM-A");g=JournalLedger(root,"REDTEAM-A")
        stat,w=g.local_authorize("A",2);assert stat=="AUTHORIZED"
        initial=g.inspect()
        base=json.loads(w)
        mutants=[]
        for field,values in {
            "to":["B","C","A\u0000",None,True],
            "amount":[1,3,0,-2,2.0,True,str(2),2**100],
            "version":[1,True,0.0,-1,2**63],
            "epoch":[0,2,True,1.0,-1,2**63],
            "ledger":["OTHER",""],"source":["A",None],
            "op":["local_authorize","delete"],
        }.items():
            for val in values:
                j=json.loads(w);j["command"][field]=val;mutants.append(json.dumps(j).encode())
        for k in base["command"]:
            j=json.loads(w);j["command"].pop(k);mutants.append(json.dumps(j).encode())
        for val in ["REDTEAM-B","",None,["REDTEAM-A"],{"x":"REDTEAM-A"}]:
            j=json.loads(w);j["instance"]=val;mutants.append(json.dumps(j).encode())
        j=json.loads(w);j["command"]["signature"]="FORGED";mutants.append(json.dumps(j).encode())
        j=json.loads(w);j["trusted_local"]=True;mutants.append(json.dumps(j).encode())
        mutants.extend([
            w.replace(b'"amount":2',b'"amount":2,"amount":2',1),
            w.replace(b'"instance":"REDTEAM-A"',b'"instance":"REDTEAM-A","instance":"REDTEAM-A"',1),
            b'{"instance":"REDTEAM-A","command":{"amount":NaN}}',
            b'{"instance":"REDTEAM-A","command":{"amount":Infinity}}',
            b'{"instance":"REDTEAM-A","command":[]}'])
        for wire in mutants:
            assert g.submit(wire).startswith("HOLD"),wire
            assert g.inspect()==initial
        # Explicitly ensure no wire can invoke trusted-local approval transition.
        for op in ("local_authorize","local_revoke","AUTHORIZE","REVOKE"):
            assert g.submit(json.dumps({"op":op,"to":"A","amount":2}).encode()).startswith("HOLD")
        counts["semantic_mutants_blocked"]=len(mutants)+4
        # Two independent instances with otherwise identical pending intents.
        other=roots/"other.db";initialize_journal(other,"REDTEAM-B")
        g2=JournalLedger(other,"REDTEAM-B")
        _,w2=g2.local_authorize("A",2)
        assert g2.submit(w)=="HOLD_SCOPE" and g.submit(w2)=="HOLD_SCOPE"
        assert g2.inspect()[0].version==g.inspect()[0].version==0
        counts["cross_instance_replays_blocked"]=2
        # Mirror may be lost, replaced, or rolled back; decisions read journal only.
        m0=g.rebuild_mirror(mirror); old_mirror=mirror.read_bytes()
        assert m0["state"]["version"]==0
        # Mixed concurrent attack: 32 valid public requests + 32 altered requests.
        wires=[w]*32+mutants[:32];rng.shuffle(wires)
        with ThreadPoolExecutor(max_workers=10) as pool:
            statuses=list(pool.map(g.submit,wires))
        assert statuses.count("COMMITTED")==1
        assert all(x=="COMMITTED" or x.startswith("HOLD") for x in statuses),statuses
        assert g.inspect()[0].version==1
        counts["mixed_parallel_requests"]=len(wires);counts["mixed_parallel_commits"]=1
        mirror.write_bytes(old_mirror)
        assert g.submit(w)=="HOLD_INTENT"
        assert g.rebuild_mirror(mirror)["state"]["version"]==1
        mirror.write_text('{"state":{"vault":999,"version":0,"intent_to":"B"}}')
        assert g.rebuild_mirror(mirror)["state"]["vault"]==6
        mirror.unlink();assert g.rebuild_mirror(mirror)["state"]["vault"]==6
        counts["mirror_rollback_forge_loss_recovered"]=3
        for p in (root,Path(str(root)+"-journal"),roots/"other.txt"):
            try:g.rebuild_mirror(p)
            except ValueError:pass
            else:raise AssertionError("protected root path accepted as mirror")
        counts["unsafe_mirror_destinations_rejected"]=3
        # SQLite update/delete triggers are defense in depth, not root security.
        con=sqlite3.connect(root)
        try:
            for q in ("DELETE FROM events","UPDATE events SET post='bad'","UPDATE meta SET instance='bad'"):
                try: con.execute(q)
                except sqlite3.IntegrityError: con.rollback()
                else:raise AssertionError("append-only guard bypassed by SQL statement")
        finally:con.close()
        counts["ordinary_journal_mutation_attempts_blocked"]=3
        # Journal crash at either side of authoritative commit.
        stages=[]
        for stage in ("after_journal_append","after_journal_commit"):
            p=roots/(stage+".db");initialize_journal(p,"CRASH")
            j=JournalLedger(p,"CRASH");_,raw=j.local_authorize("B",2)
            before=j.inspect()
            program="""
import os,sys
from recognition_sdk.sovereign_safety import JournalLedger
def hook(s):
    if s==sys.argv[2]:os._exit(97)
JournalLedger(sys.argv[1],"CRASH",_test_hook=hook).submit(bytes.fromhex(sys.argv[3]))
raise SystemExit(98)
"""
            cp=subprocess.run([sys.executable,"-c",program,str(p),stage,raw.hex()],
                              cwd=Path(__file__).parent,timeout=10,capture_output=True)
            assert cp.returncode==97,(stage,cp.returncode,cp.stderr.decode())
            if stage=="after_journal_append":
                assert j.inspect()==before and j.submit(raw)=="COMMITTED"
            else:
                assert j.inspect()[0].version==1 and j.submit(raw)=="HOLD_INTENT"
            j.rebuild_mirror(mirror)
            assert j.inspect()[0].version==1
            stages.append(stage)
        counts["journal_crash_stages"]=stages
        # Differential replay of interleaved local controls, stale and malformed
        # network data, against the already-proved pure transition function.
        steps=0; commits=0
        for trial in range(24):
            path=roots/f"sequence-{trial}.db"
            scope=f"SEQ-{trial}"
            initialize_journal(path,scope); j=JournalLedger(path,scope)
            oracle=State(); saved=[]
            for _ in range(40):
                kind=rng.choice(("approve","revoke","fresh","old","malformed"))
                if kind=="approve":
                    to=rng.choice(RECIPIENTS);amount=rng.randrange(1,TOTAL+1)
                    want=local_approve(oracle,to,amount)
                    got,wire=j.local_authorize(to,amount)
                    if wire is not None:saved.append(wire)
                elif kind=="revoke":
                    want=local_cancel(oracle);got=j.local_revoke()
                else:
                    c=current_intent(oracle)
                    if kind=="fresh" and c is not None:
                        raw=scoped_wire(scope,c)
                    elif kind=="old" and saved:
                        raw=rng.choice(saved)
                    else:
                        raw=b'{"forged":true}'
                    inner=parse_scope(raw,scope)
                    want=Result(oracle,"HOLD_SCOPE") if inner is None else request(oracle,inner)
                    got=j.submit(raw)
                assert got==want.status,(trial,kind,got,want.status)
                oracle=want.state
                assert j.inspect()[0]==oracle
                if want.status=="COMMITTED":commits+=1
                steps+=1
        counts["interleaved_differential_steps"]=steps
        counts["interleaved_commits"]=commits
        # Direct trusted journal rollback is a fundamental counterexample:
        # both event and authorization history are erased by tampering with the root.
        t=roots/"root-rollback.db";initialize_journal(t,"ROOT")
        j=JournalLedger(t,"ROOT");_,rw=j.local_authorize("A",1)
        before=t.read_bytes()
        assert j.submit(rw)=="COMMITTED" and j.submit(rw)=="HOLD_INTENT"
        t.write_bytes(before)
        assert JournalLedger(t,"ROOT").submit(rw)=="COMMITTED"
        counts["trusted_journal_rollback_counterexample"]=True
        # Roots cannot be silently recreated by untrusted proposals.
        absent=roots/"absent.db";bad=JournalLedger(absent,"MISSING")
        assert bad.submit(w)=="UNKNOWN_RECONCILE" and not absent.exists()
        counts["missing_root_fails_closed"]=True
    counts["status"]="PASS reference model/local software red-team; trusted-root negative controls retained"
    print(json.dumps(counts,indent=2,sort_keys=True))
    return counts
if __name__=="__main__":run()
