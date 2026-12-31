"""Use all thirty unchanged contract evaluators; exact synthetic aggregates only."""
from itertools import product
from collections import Counter
from copy import deepcopy
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
import json,sys,struct
from .contracts import catalog,evaluate
from .test_phase2_planner import CHANGES,cases
from .crd_checkpoint import encode,decode,histogram,g3_recover,paired_cost,require
ROOT=Path(__file__).parent

def build():
    require(set(CHANGES)=={x["id"] for x in catalog()},"contract inventory")
    rows={}
    for key in sorted(CHANGES):
        s,_=cases(key);before=deepcopy(s)
        receipts=[evaluate(*v) for v in s]
        require(receipts[0]!=receipts[1],"distinct receipt classes required")
        # Freeze the full objects as category values; no status-only aliasing.
        labels=[json.dumps(x,sort_keys=True,separators=(",",":")) for x in receipts]
        ncases=0
        for word in product(range(2),repeat=4):
            counts=histogram(word,2)
            conventional=tuple(Counter(labels[i] for i in word)[x] for x in labels)
            require(counts==conventional,"independent raw receipt count")
            payload=encode(counts,len(word))
            baseline=struct.pack(">QQ",*conventional)
            # Matched conventional omit-last codec uses exactly the same contract.
            matched=struct.pack(">Q",conventional[0])
            require(payload==matched and decode(payload,len(word),2)==conventional,"codec parity")
            require(len(payload)==8 and len(baseline)==16,"wire payload sizes")
            ncases+=1
        require(s==before,"original scenarios modified")
        # Same total, different histories and aggregate; and same aggregate,
        # different ordering. Neither phase nor aggregate proves chronology.
        require(histogram((0,0,0,0),2)!=histogram((1,1,1,1),2),"total blindness")
        require(histogram((0,1,0,1),2)==histogram((1,0,1,0),2),"order collision")
        rows[key]={"receipt_classes":2,"words":ncases,"raw_histogram_bytes_excluding_shared_metadata":16,
                   "relative_payload_bytes_excluding_shared_metadata":8,"matched_conventional_bytes":8,
                   "history_order_not_recoverable":True}
    for k in (1,2,3,4):
        for word in product(range(k),repeat=4):
            counts=histogram(word,k)
            require(decode(encode(counts,4),4,k)==counts,"general k replay")
    for n in (-100,-2,-1,0,1,2,100):
        require(g3_recover(3*n%6,F(2*n,5))==(n,2*n),"G3 reverse and forward")
    reject=0
    for call in (lambda:decode(b"",2,2),lambda:decode(struct.pack(">Q",3),2,2),
                 lambda:encode((1,2),2),lambda:encode((True,0),1),
                 lambda:g3_recover(1,F(4,5)),lambda:g3_recover(0,F(2,7)),
                 lambda:decode(b"",0,0)):
        try:call()
        except ValueError:reject+=1
        else:raise ValueError("negative control accepted")
    require(paired_cost(8,F(1,10),F(1,2))==F(3,10),"positive scenario")
    require(paired_cost(8,F(1,10),1)==F(-1,5),"overhead loss")
    return {"schema":"crd-additive-checkpoints/1","contracts":len(rows),"rows":rows,"contract_words":sum(r["words"] for r in rows.values()),
            "shared_metadata_excluded":True,"matched_optimum_ties":True,"negative_controls":reject,
            "g3_signed_cases":7,"physical_joules_measured":False,"release_authorized":False,
            "source_sha256":{p:sha256((ROOT/p).read_bytes()).hexdigest() for p in ("crd_checkpoint.py","crd_checkpoint_replay.py","contracts.py","test_phase2_planner.py","test_contracts.py")}}
if __name__=="__main__":
    p=ROOT/"CRD_CHECKPOINT_CERTIFICATE.json";s=json.dumps(build(),sort_keys=True,indent=2)+"\n"
    if "--write" in sys.argv:p.write_text(s)
    else:
        require(p.read_text()==s,"certificate mismatch")
        print("PASS: 30 contracts, 480 exact aggregate words; matched conventional ties")
