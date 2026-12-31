from .engine import *
from applications.recognition_spectral.edge import full_threshold
from itertools import product
from hashlib import sha256
from pathlib import Path
import json,sys
def check(x):
    if not x: raise RuntimeError("URE replay failure")
def refuses(f):
    try: f()
    except ValueError: return
    raise RuntimeError("refusal missing")
def rrank(M,n):
    # Independent column elimination.
    C=[[F(r[j]) for r in M] for j in range(n)];k=0
    for i in range(len(M)):
        p=next((j for j in range(k,n) if C[j][i]),None)
        if p is None: continue
        C[k],C[p]=C[p],C[k]
        for j in range(k+1,n):
            z=C[j][i]/C[k][i]
            C[j]=[a-z*b for a,b in zip(C[j],C[k],strict=True)]
        k+=1
    return k
def run():
    n=3;I=rows([[1,0,0],[0,1,0],[0,0,1]],n)
    count=0; verdicts={k:0 for k in ("PASS","FAIL","HOLD")}
    for a,b,c,d in product((-1,0,1),repeat=4):
        A=rows([[a,b,0],[c,d,0],[0,0,2]],n)
        for t in (1,4,9):
            mc=compile_contract(n,[I[0]],[I[0]],{"a":A},[(I[1],1),(I[2],1)],{"a":t})
            W=[I[0],mul(I[0],A),mul(mul(I[0],A),A)]
            check(mc["memory_rank"]==rrank(W,n))
            check(mc["cost"]==rrank([I[0]]+W,n)-1)
            gram=tuple(tuple(dot(x,y) for y in zip(*A)) for x in zip(*A))
            truth=full_threshold(gram,t)
            g=mc["status"]; verdicts[g]+=1
            check(g=="HOLD" or (g=="PASS")==truth)
            if g=="PASS":
                for x in I+((F(1),F(2),F(-1)),):
                    z=acquire(mc,mv(mc["acquisition"],x))
                    for _ in range(5):
                        check(read(mc,z)==mv([I[0]],x));count+=1
                        z=advance(mc,z,"a");x=mv(A,x)
            else: refuses(lambda:acquire(mc,[0]*len(mc["acquisition"])))
    # Closure can expose a direction omitted by present observation.
    swap=(I[1],I[0],I[2])
    blind=compile_contract(n,[I[0]],[I[0]],{"swap":swap},[],{"swap":1})
    check(blind["status"]=="FAIL" and blind["unrestricted_extra"]==1)
    m=compile_contract(n,[I[0],I[0]],[I[0]],{"swap":swap},[(I[1],1)],{"swap":1})
    check(m["status"]=="PASS" and m["memory_rank"]==2)
    refuses(lambda:acquire(m,[1,2,0]))
    refuses(lambda:advance(m,[1,2],"unlisted"))
    refuses(lambda:compile_contract(n,[],[],{"swap":swap},[],{}))
    # Hidden third direction violates the full norm even if the output never sees it.
    bad=compile_contract(n,[I[0]],[I[0]],{"a":(I[0],I[1],(0,0,9))},[],{"a":1})
    check(bad["status"]=="FAIL")
    return {"schema":"ure/1","contracts":243,"verdicts":verdicts,"matched_response_checks":count,
            "negative_controls":5,"engine_sha256":sha256(Path(__file__).with_name("engine.py").read_bytes()).hexdigest(),
            "physical_joules_measured":False}
if __name__=="__main__":
    raw=json.dumps(run(),sort_keys=True,indent=2)+"\n"
    if "--verify" in sys.argv: check(raw==Path(__file__).with_name("CERTIFICATE.json").read_text())
    print(raw,end="")
