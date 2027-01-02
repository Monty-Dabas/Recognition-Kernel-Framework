"""Content-addressed links between observations and historical written evidence."""
import hashlib
import json
from sdk.paninian_knowledge import lookup

def canonical(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def bind(index,observation,stages):
    if type(observation) is not dict or type(stages) not in (list,tuple) or not 1<=len(stages)<=32:
        raise ValueError("observation and bounded stage references required")
    if any(type(n) is not int for n in stages) or len(set(stages))!=len(stages):
        raise ValueError("distinct integer stage references required")
    refs=[]
    for n in sorted(stages):
        row=lookup(index,n)
        refs.append({"stage":n,"path":row["path"],"sha256":row["sha256"],"state":row["state"]})
    body={"schema":"pg-observation-link/1","index_sha256":digest(index),
          "observation_sha256":digest(observation),"references":refs,
          "relation":"caller-selected historical reference"}
    return {"body":body,"sha256":digest(body)}

def verify(index,observation,receipt):
    try:
        stages=[row["stage"] for row in receipt["body"]["references"]]
        return canonical(receipt)==canonical(bind(index,observation,stages))
    except (ValueError,TypeError,KeyError,IndexError,AttributeError):
        return False
