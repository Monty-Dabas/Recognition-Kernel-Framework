from .typed import *
from itertools import product
from pathlib import Path
from hashlib import sha256
import json,sys
def check(b):
    if not b:raise RuntimeError("typed replay mismatch")
def refuses(f):
    try:f()
    except ValueError:return
    raise RuntimeError("typed refusal missing")
def run():
    dims={"a":2,"b":2,"c":2,"empty":0}
    E={"a":[(1,0)],"b":[(1,0)],"c":[(1,0)],"empty":[]}
    I=[(1,0),(0,1)];swap=I[::-1]
    edges={"e":("a","b",I),"f":("b","c",swap),"loop":("c","c",I),"erase":("c","empty",[]),"return":("empty","a",[(),()])}
    g=compile_graph(dims,E,edges)
    check(g["history"][:3]==[{"a":1,"b":1,"c":1,"empty":0},{"a":1,"b":2,"c":1,"empty":0},{"a":2,"b":2,"c":1,"empty":0}])
    check(g["extra"]=={"a":1,"b":1,"c":0,"empty":0})
    count=0
    for node,n in dims.items():
        for x in product((-1,0,1),repeat=n):
            queue=[(node,tuple(map(F,x)),encode_node(g,node,x))]
            for _ in range(7):
                nxt=[]
                for i,y,z in queue:
                    check(read_node(g,z)==mv(rows(E[i],dims[i]),y));count+=1
                    for label,(p,j,M) in edges.items():
                        if p==i:nxt.append((j,mv(rows(M,dims[i]),y),step_node(g,z,label)))
                queue=nxt
    refuses(lambda:step_node(g,encode_node(g,"a",(1,2)),"f"))
    refuses(lambda:step_node(g,encode_node(g,"a",(1,2)),"unknown"))
    # Exhaustive partial single-action maps on 3 states, 8 output colorings; pair BFS baseline.
    states=("0","1","2");checks=0
    for bits in product("01",repeat=3):
        outputs=dict(zip(states,bits))
        for dst in product((None,)+states,repeat=3):
            actions={"a":{s:t for s,t in zip(states,dst) if t is not None}}
            m=compile_guarded(outputs,actions)
            for x,y in product(states,repeat=2):
                check((m["class"][x]==m["class"][y])==(witness(outputs,actions,x,y) is None));checks+=1
    out={"x":"same","y":"same"}
    acts={"a":{"x":"x"}}
    m=compile_guarded(out,acts);check(witness(out,acts,"x","y")==("a",))
    refuses(lambda:guarded_step(m,m["class"]["y"],"a"))
    return {"schema":"ure-typed/1","graph_path_output_checks":count,"guarded_pairs":checks,
            "guarded_automata":512,"negative_controls":3,"implementation_sha256":sha256(Path(__file__).with_name("typed.py").read_bytes()).hexdigest()}
if __name__=="__main__":
    raw=json.dumps(run(),sort_keys=True,indent=2)+"\n"
    if "--verify" in sys.argv:check(raw==Path(__file__).with_name("TYPED_CERTIFICATE.json").read_text())
    print(raw,end="")
