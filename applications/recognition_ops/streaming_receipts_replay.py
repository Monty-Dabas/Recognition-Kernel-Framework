"""Exercise all frozen contract scenarios and prefix continuations."""
from itertools import product
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
from .contracts import catalog,evaluate
from .test_phase2_planner import CHANGES,cases
from .crd_checkpoint import decode,require
from .streaming_receipts import ReceiptBank,digest,canonical

def build():
    require(set(CHANGES)=={x["id"] for x in catalog()},"contract inventory")
    words=splits=controls=0
    for key in sorted(CHANGES):
        scenarios,_=cases(key)
        classes=[evaluate(*v) for v in scenarios]
        bank=ReceiptBank(key,classes)
        for word in product(range(2),repeat=4):
            states=[bank.initial()]
            for i in word:states.append(bank.append(states[-1],classes[i],digest(states[-1])))
            final=states[-1];count=Counter(word)
            require(decode(bytes.fromhex(final["payload"]),4,2)==(count[0],count[1]),"batch tally mismatch")
            h=bank.initial()["head"]
            for n,i in enumerate(word,1):h=digest([bank.binding,n,h,canonical(classes[i]).hex()])
            require(h==final["head"],"batch chain mismatch")
            for split in range(5):
                t=states[split]
                for i in word[split:]:t=bank.append(t,classes[i],digest(t))
                require(t==final,"suffix mismatch")
                splits+=1
            words+=1
        state=bank.initial()
        try:bank.append(state,classes[0],"11"*32)
        except ValueError:controls+=1
        else:raise ValueError("untrusted state accepted")
        try:bank.append(state,{"outside_codebook":True},digest(state))
        except ValueError:controls+=1
        else:raise ValueError("unknown receipt admitted")
    return {"schema":"recognition-ops-streaming/1","contracts":len(CHANGES),"words":words,"matched_prefix_splits":splits,
            "negative_controls":controls,"source_sha256":{p:sha256(Path(__file__).with_name(p).read_bytes()).hexdigest() for p in ("contracts.py","test_phase2_planner.py","streaming_receipts.py")},
            "release_authorized":False,"physical_joules_measured":False}
if __name__=="__main__":print(json.dumps(build(),sort_keys=True,indent=2))
