"""Offline streaming aggregate for a fixed two-class receipt contract."""
from hashlib import sha256
import json
from .crd_checkpoint import encode,decode,require

def canonical(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")

def digest(v):
    return sha256(b"recognition-ops-stream-v1\0"+canonical(v)).hexdigest()

class ReceiptBank:
    def __init__(self,contract,classes):
        require(type(contract) is str and bool(contract),"contract ID")
        self.classes=tuple(map(canonical,classes))
        require(len(self.classes)==2 and self.classes[0]!=self.classes[1],"two distinct receipt classes required")
        self.binding=digest([contract,[x.hex() for x in self.classes]])

    def initial(self):
        return {"binding":self.binding,"n":0,"payload":encode((0,0),0).hex(),"head":"00"*32}

    def append(self,state,receipt,expected):
        require(state["binding"]==self.binding and digest(state)==expected,"untrusted prefix")
        v=canonical(receipt)
        require(v in self.classes,"unknown receipt class")
        n=state["n"];counts=list(decode(bytes.fromhex(state["payload"]),n,2))
        counts[self.classes.index(v)]+=1
        head=digest([self.binding,n+1,state["head"],v.hex()])
        return {"binding":self.binding,"n":n+1,"payload":encode(counts,n+1).hex(),"head":head}
