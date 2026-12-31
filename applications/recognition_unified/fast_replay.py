from . import engine as u
from .fast import Session,Vector,Kernel
from itertools import product
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import json,sys

def check(x):
    if not x:raise RuntimeError("fast exact replay mismatch")
def refuses(fn):
    try:fn()
    except (ValueError,AttributeError):return
    raise RuntimeError("missing refusal")
def run():
    I=u.rows([[1,0,0],[0,1,0],[0,0,1]],3)
    compared=0;nonpass=0
    for a,b,c,d in product((-1,0,1),repeat=4):
        A=u.rows([[a,b,0],[c,d,0],[0,0,2]],3)
        for t in (1,4,9):
            args=(3,[I[0]],[I[0]],{"a":A},[(I[1],1),(I[2],1)],{"a":t})
            old=u.compile_contract(*args);fast=Session(*args)
            check(old["status"]==fast.status and old["memory_rank"]==fast.rank)
            if fast.status!="PASS":
                refuses(lambda:fast.acquire([0]));nonpass+=1;continue
            for x in I+((F(2,3),F(-5,7),F(1,11)),):
                y=u.mv(old["acquisition"],x);p=u.acquire(old,y);q=fast.acquire(y)
                check(q.fractions()==p)
                for _ in range(8):
                    check(fast.read(q)==u.read(old,p));compared+=1
                    p=u.advance(old,p,"a");q=fast.advance(q,"a")
                    check(q.fractions()==p)
    # rational, zero-dimensional output and sparse map arithmetic
    for values in product((F(-1,3),F(0),F(2,5)),repeat=3):
        A=((F(1,7),0,F(-2,9)),(0,0,0))
        check(Kernel.compile(A,3).apply(Vector.from_values(values)).fractions()==u.mv(A,values))
    s=Session(2,[(1,0),(1,0)],[(1,0)],{},[],{})
    refuses(lambda:s.acquire([1,2]));refuses(lambda:s.acquire([True,True]))
    refuses(lambda:s.acquire([1.,1.]));refuses(lambda:s.advance(s.acquire([1,1]),"unknown"))
    refuses(lambda:setattr(s,"_status","FAIL"));refuses(lambda:s.read(Vector((1,2),1)))
    check(Session(1,[],[],{},[],{}).read(Vector((),1))==())
    return {"schema":"ure-fast/1","contracts":243,"matched_exact_reads":compared,"nonpass_refusals":nonpass,
            "rational_kernel_controls":27,"other_controls":7,"implementation_sha256":sha256(Path(__file__).with_name("fast.py").read_bytes()).hexdigest()}
if __name__=="__main__":
    raw=json.dumps(run(),sort_keys=True,indent=2)+"\n"
    if "--verify" in sys.argv:check(raw==Path(__file__).with_name("FAST_CERTIFICATE.json").read_text())
    print(raw,end="")
