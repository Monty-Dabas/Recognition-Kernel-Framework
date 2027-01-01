"""python3.12 -m sdk.physics_experiments {list,describe,demo,template,check}."""
import argparse
import json
from pathlib import Path
import sys

from . import BY_ID, EXPERIMENTS, demo, describe, evaluate, template

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise ValueError("duplicate JSON field: "+k)
        result[k]=v
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("list")
    desc=sub.add_parser("describe");desc.add_argument("experiment",choices=BY_ID)
    d=sub.add_parser("demo");d.add_argument("--compact",action="store_true")
    t=sub.add_parser("template");t.add_argument("experiment",choices=BY_ID);t.add_argument("--negative",action="store_true")
    c=sub.add_parser("check");c.add_argument("path",type=Path)
    args=p.parse_args(argv)
    try:
        if args.command=="list":
            result=[{k:v for k,v in describe(e).items() if k in ("id","title","category","kind")} for e in EXPERIMENTS]
        elif args.command=="describe": result=describe(BY_ID[args.experiment])
        elif args.command=="template": result=template(args.experiment,"negative" if args.negative else "positive")
        elif args.command=="demo":
            result=demo()
            if args.compact:
                result=[{"experiment":row["experiment"],"positive":row["positive"]["verdict"],
                         "negative":row["negative"]["verdict"],"checks":len(row["positive"]["checks"])}
                        for row in result]
        else:
            with args.path.open("rb") as f: raw=f.read(262145)
            if len(raw)>262144: raise ValueError("input exceeds 256 KiB")
            result=evaluate(json.loads(raw,object_pairs_hook=unique))
        print(json.dumps(result,indent=2,ensure_ascii=True))
        if args.command=="check": return {"PASS":0,"HOLD":2,"FAIL":3}[result["verdict"]]
        return 0
    except (ValueError,TypeError,KeyError,OverflowError,OSError) as exc:
        print(json.dumps({"verdict":"INVALID","reason":str(exc)}))
        return 4

if __name__=="__main__":
    sys.exit(main())
