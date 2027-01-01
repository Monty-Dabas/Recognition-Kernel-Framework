"""Local synthetic matched benchmark; timings are diagnostic, not CI gates."""
import json, platform, statistics, time, tracemalloc
from fractions import Fraction as F
from .ngre import Return, ugd_mark, ugd, gate_packet, gate_decision, eg, tvsp_source
from .fast import Session

I=((1,0),(0,1))

def timed(fn,repeats=7):
    samples=[]
    for _ in range(repeats):
        start=time.perf_counter_ns()
        fn()
        samples.append((time.perf_counter_ns()-start)/1e6)
    tracemalloc.start()
    fn()
    peak=tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return {"median_ms":round(statistics.median(samples),6),
            "min_ms":round(min(samples),6),"peak_python_bytes":peak}

def sequential_integer(s,v,n):
    p,q=s.slope.numerator,s.slope.denominator
    # Numerator recurrence; normalize only at output.
    x,y=v
    for _ in range(n):
        x,y=q*x-p*y,p*x+q*y
    f=F(q**n,(p*p+q*q)**n)
    return f*x,f*y

def conventional_power(s,v,n):
    """Optimized conventional Gaussian integer binary powering, 3 products."""
    p,q=s.slope.numerator,s.slope.denominator
    def times(x,y):
        a,b=x;c,d=y
        ac,bd=a*c,b*d
        return ac-bd,(a+b)*(c+d)-ac-bd
    x,y=(1,0),(q,p)
    m=n
    while m:
        if m&1:
            x=times(x,y)
        m>>=1
        if m:
            y=times(y,y)
    a,b=times(x,v)
    f=F(q**n,(p*p+q*q)**n)
    return f*a,f*b

def strict_replay(n):
    state=ugd.digit(0,0,0,K=4)
    delta=ugd.digit(0,0,1,K=4)
    for _ in range(n):
        state=ugd.add_digits(state,delta)
    return state

def conventional_ledger(n):
    return (int(n>0),max(0,n-1),n)

def sequential_gate(model,a,b,s,v,cap):
    # Match the exact gate service, including certificate and strict ledger,
    # not a cheaper unverified classifier.
    cert=eg.evaluate(model)
    L,B,C,rails,threshold,margin,error,branch=eg.read_model(model)
    x,y=map(F,v)
    M=s.matrix
    for n in range(cap+1):
        if x*x+y*y<=error*error:
            score=eg.event(L,B,C,F(a),F(b))["score"]+x
            bit=1 if score>=threshold+margin else 0
            mark=strict_replay(n)
            return {"status":"PASS_MODEL","bit":bit,"steps":n,"score":score,
                    "residue":(x,y),"squared_bound":x*x+y*y,
                    "ugd_digit":mark.digits[0],"ugd_ledger":mark.ledger,
                    "ugd_total":mark.total_seam(),"gate_digest":cert["model_sha256"]}
        x,y=M[0][0]*x+M[0][1]*y,M[1][0]*x+M[1][1]*y
    return {"status":"HOLD","reason":"uncertified residual"}

def optimized_gate(model,a,b,s,v,cap):
    # An independent exact monotone search with conventional powering.
    cert=eg.evaluate(model)
    L,B,C,rails,threshold,margin,error,branch=eg.read_model(model)
    initial=sum(F(x)**2 for x in v)
    def enough(n):
        return initial*s.ratio**n <= error*error
    if enough(0):
        steps=0
    else:
        lo,hi=0,min(1,cap)
        while hi<cap and not enough(hi):
            lo,hi=hi,min(2*hi,cap)
        if not enough(hi):
            return {"status":"HOLD","reason":"uncertified residual"}
        while hi-lo>1:
            mid=(hi+lo)//2
            if enough(mid):hi=mid
            else:lo=mid
        steps=hi
    x,y=conventional_power(s,v,steps)
    score=eg.event(L,B,C,F(a),F(b))["score"]+x
    bit=int(score>=threshold+margin)
    d,l,total=conventional_ledger(steps)
    return {"status":"PASS_MODEL","bit":bit,"steps":steps,"score":score,
            "residue":(x,y),"squared_bound":initial*s.ratio**steps,
            "ugd_digit":(0,d),"ugd_ledger":l,"ugd_total":total,
            "gate_digest":cert["model_sha256"]}

def run():
    s=Return(F(4,3));v=(2,-3)
    def prepare():return Session(2,I,I,{"pool":s.matrix},(),{"pool":s.ratio})
    u=prepare()
    if u.status!="PASS":raise RuntimeError("URE refused")
    rows=[]
    for n in (1,32,256,1024,4096):
        def ure():
            z=u.acquire(v)
            for _ in range(n):
                z=u.advance(z,"pool")
            return u.read(z)
        fns={"ure_v1_1":ure,"conventional_integer_steps":lambda:sequential_integer(s,v,n),
             "ngre_jump":lambda:s.jump(v,n),"optimized_conventional_power":lambda:conventional_power(s,v,n)}
        result=s.jump(v,n)
        if any(f()!=result for f in fns.values()):raise RuntimeError("unmatched")
        rows.append(dict(n=n,denominator_bits=max(x.denominator.bit_length() for x in result),
                         timings={k:timed(f) for k,f in fns.items()}))
    marks=[]
    for n in (32,1024,4096):
        state=strict_replay(n);m=ugd_mark(n)
        if state!=m or conventional_ledger(n)!=(m.digits[0][1],m.ledger,m.total_seam()):
            raise RuntimeError("ledger mismatch")
        marks.append(dict(n=n,strict_replay=timed(lambda:strict_replay(n)),
                          ngre_strict_mark=timed(lambda:ugd_mark(n)),
                          conventional_closed_count=timed(lambda:conventional_ledger(n))))
    # Slow slope produces a long restoration history, not a different truth map.
    s2=Return(F(1,10));model=gate_packet()
    v2=(2,-3)
    fg=lambda:gate_decision(model,1,1,s2,v2,4096)
    fb=lambda:sequential_gate(model,1,1,s2,v2,4096)
    fo=lambda:optimized_gate(model,1,1,s2,v2,4096)
    result=fg()
    if result!=fo() or result!=fb() or result["status"]!="PASS_MODEL":raise RuntimeError("gate mismatch")
    actual,_,_=tvsp_source(1)
    actual_n=256
    if actual.jump(v,actual_n)!=conventional_power(actual,v,actual_n):
        raise RuntimeError("source fixture mismatch")
    actual_row={"slope":str(actual.slope),"n":actual_n,"ratio_squared":str(actual.ratio),
                "ngre_jump":timed(lambda:actual.jump(v,actual_n)),
                "optimized_conventional":timed(lambda:conventional_power(actual,v,actual_n))}
    return {"tvsp_source_fixture":actual_row,"fixture":"synthetic rank-two RC-1 + IDS with full exact final read",
            "python":platform.python_version(),"repeats":7,"timing":"local sequential medians; no CI threshold",
            "ure_compile":timed(prepare),"ngre_compile":timed(lambda:Return(F(4,3))),
            "matched_full_residue":rows,"matched_ugd_mark":marks,
            "matched_gate_service":{"steps":result["steps"],"native":timed(fg),"conventional_sequential":timed(fb),"optimized_conventional":timed(fo)},
            "limitations":"No general graph, SAT, language or real-data comparison; peak traced Python allocations, not RSS or joules; strong conventional powering computes the same algebra."}

if __name__=="__main__":print(json.dumps(run(),indent=2,sort_keys=True))
