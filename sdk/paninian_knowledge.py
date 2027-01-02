"""Read-only PG research index; written evidence is not executable grammar."""
import argparse
import hashlib
import json
import re
from pathlib import Path

STAGE=re.compile(r"^# PG([1-9][0-9]*)\b")
COUNTS=("finite_positions","nominal_positions","nominal_readings")

def build_index(grammar):
    grammar=Path(grammar).resolve()
    work=(grammar/"CURRENT_WORK.md").read_text(encoding="utf-8")
    latest=int(re.search(r"\bPG(\d+)\b",work.splitlines()[0])[1])
    stages={}
    for path in sorted([grammar/"README.md",*grammar.glob("*/README.md")]):
        raw=path.read_bytes()
        title=raw.decode("utf-8").splitlines()[0]
        match=STAGE.match(title)
        if not match:
            continue
        n=int(match[1])
        if n in stages:
            raise ValueError("duplicate stage "+str(n))
        row={"stage":n,"title":title,"path":path.relative_to(grammar).as_posix(),
             "sha256":hashlib.sha256(raw).hexdigest(),"counts":{},"state":None}
        state=path.with_name("STATE.json")
        if n>=53:
            data=state.read_bytes()
            obj=json.loads(data)
            if obj.get("stage","PG"+str(n))!="PG"+str(n):
                raise ValueError("state identity mismatch")
            for key in COUNTS:
                if key in obj:
                    if type(obj[key]) is not int or obj[key]<0:
                        raise ValueError("invalid census")
                    row["counts"][key]=obj[key]
            row["state"]={"path":state.relative_to(grammar).as_posix(),
                          "sha256":hashlib.sha256(data).hexdigest()}
        stages[n]=row
    if sorted(stages)!=list(range(1,latest+1)):
        raise ValueError("noncontiguous stage register")
    return {"schema":"pg-written-index/1","latest":latest,
            "stages":[stages[n] for n in sorted(stages)]}

def lookup(index,stage):
    if type(stage) is not int or not 1<=stage<=index["latest"]:
        raise ValueError("unknown stage")
    row=index["stages"][stage-1]
    if row["stage"]!=stage:
        raise ValueError("index identity mismatch")
    return row

def search(index,query,limit=20):
    if type(query) is not str or not query.strip() or type(limit) is not int or not 1<=limit<=100:
        raise ValueError("invalid search")
    terms=query.casefold().split()
    return [row for row in index["stages"]
            if all(term in (row["title"]+" "+row["path"]).casefold() for term in terms)][:limit]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("grammar",type=Path)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    index=build_index(args.grammar)
    args.output.write_text(json.dumps(index,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n",encoding="utf-8")
    print("Indexed",index["latest"],"written stages")

if __name__=="__main__":
    main()
