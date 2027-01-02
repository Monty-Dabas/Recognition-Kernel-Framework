"""Content-addressed links between observations and historical written evidence."""
import hashlib
import json
from sdk.paninian_knowledge import lookup

def canonical(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def _bind(index,observation,stages,index_hash):
    if type(observation) is not dict or type(stages) not in (list,tuple) or not 1<=len(stages)<=32:
        raise ValueError("observation and bounded stage references required")
    if any(type(n) is not int for n in stages) or len(set(stages))!=len(stages):
        raise ValueError("distinct integer stage references required")
    refs=[]
    for n in sorted(stages):
        row=lookup(index,n)
        refs.append({"stage":n,"path":row["path"],"sha256":row["sha256"],"state":row["state"]})
    body={"schema":"pg-observation-link/1","index_sha256":index_hash,
          "observation_sha256":digest(observation),"references":refs,
          "relation":"caller-selected historical reference"}
    return json.loads(canonical({"body":body,"sha256":digest(body)}))

def bind(index,observation,stages):
    return _bind(index,observation,stages,digest(index))

class PreparedKnowledge:
    """Private canonical snapshot; hash the unchanged corpus once per batch."""
    def __init__(self,index):
        raw=canonical(index)
        self._index=json.loads(raw)
        self._hash=hashlib.sha256(raw).hexdigest()

    def bind(self,observation,stages):
        return _bind(self._index,observation,stages,self._hash)

    def verify(self,observation,receipt):
        try:
            stages=[row["stage"] for row in receipt["body"]["references"]]
            return canonical(receipt)==canonical(self.bind(observation,stages))
        except (ValueError,TypeError,KeyError,IndexError,AttributeError):
            return False

def verify(index,observation,receipt):
    try:
        stages=[row["stage"] for row in receipt["body"]["references"]]
        return canonical(receipt)==canonical(bind(index,observation,stages))
    except (ValueError,TypeError,KeyError,IndexError,AttributeError):
        return False
