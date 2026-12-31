from .edge import edge,full_threshold
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from hashlib import sha256
import json,sys

def check(c):
    if not c: raise RuntimeError("edge control failed")
def run():
    counts={"PASS":0,"FAIL":0,"HOLD":0}; checks=0
    for a,b,c,d,e,f in product((-1,0,1),repeat=6):
        A=((a,b,c),(b,d,e),(c,e,f))
        for t in (0,1,2):
            truth=full_threshold(A,t)
            for depth in (0,1):
                r=edge(A,[(1,0,0)],depth,t)
                check(r["status"]=="HOLD" or (r["status"]=="PASS")==truth)
                counts[r["status"]]+=1;checks+=1
    hidden=edge(((0,0),(0,3)),[(1,0)],1,1)
    cross=edge(((0,2),(2,0)),[(1,0)],0,1)
    check(hidden["status"]=="FAIL" and hidden["rank"]==1)
    check(cross["status"]=="HOLD" and cross["b2"]==4)
    check(edge(((0,2),(2,0)),[(1,0)],0,2)["status"]=="PASS")
    check(edge(((1,0),(0,1)),[],0,1,tail="1/10")["status"]=="HOLD")
    check(edge(((1,0),(0,1)),[],0,"11/10",tail="1/10")["status"]=="PASS")
    check(edge(((1,0),(0,1)),[(1,0),(0,1)],0,1)["status"]=="PASS")
    for A in (((1,1),(0,1)),((1,0),(0,1))):
        try: edge(A,[(1,0)],0,1,tail=-1 if A[0][1]==0 else 0)
        except ValueError: pass
        else: raise RuntimeError("malformed accepted")
    return {"schema":"rse-edge/1","exhaustive_verdicts":checks,"counts":counts,"negative_and_boundary_controls":8,
            "baseline":"exact full Schur PSD; same finite matrix/threshold","physical_energy_measured":False,
            "implementation_sha256":sha256(Path(__file__).with_name("edge.py").read_bytes()).hexdigest()}
if __name__=="__main__":
    if sys.version_info[:2]!=(3,12): raise RuntimeError("Python 3.12 required")
    s=json.dumps(run(),indent=2,sort_keys=True)+"\n"
    if "--verify" in sys.argv: check(s==Path(__file__).with_name("EDGE_CERTIFICATE.json").read_text())
    print(s,end="")
