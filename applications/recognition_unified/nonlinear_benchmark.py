"""Local timing diagnostic; three exact matched trajectory arms, no CI threshold."""
import json
import platform
import statistics
import time
from fractions import Fraction as Q
from .nonlinear import compile_exact


def run(n, steps=1000, repeats=5):
    def mono(i,p=1):
        return tuple(p if i==j else 0 for j in range(n))
    maps={}
    for label,a,b in (("plus",1,1),("minus",-1,-2)):
        f=[{mono(i):Q(-1)} for i in range(n)]
        f[0]={mono(0):Q(a)}
        f[1]={mono(1):Q(1),mono(0,2):Q(b)}
        maps[label]=tuple(f)
    start=time.perf_counter_ns()
    plan=compile_exact(n,[{mono(1):Q(1)}],maps,2)
    compile_ms=(time.perf_counter_ns()-start)/1e6
    initial=tuple(Q(i+1,3) for i in range(n))
    labels=tuple("plus" if i%3 else "minus" for i in range(steps))
    coefficients=tuple((1,1) if l=="plus" else (-1,-2) for l in labels)

    def full():
        z=initial
        out=[]
        for a,b in coefficients:
            x,y=z[:2]
            z=(a*x,y+b*x*x)+tuple(-v for v in z[2:])
            out.append(z[1])
        return out

    def conventional_reduced():
        x,y=initial[:2]
        x2=x*x
        out=[]
        for a,b in coefficients:
            # a is always ±1, so x² stays constant for this declared workload.
            y+=b*x2
            out.append(y)
        return out

    def ure():
        z=plan.encode(initial)
        out=[]
        for label in labels:
            z=plan.advance(z,label)
            out.append(plan.read(z)[0])
        return out

    methods={"full_direct":full,"conventional_reduced":conventional_reduced,"nonlinear_ure":ure}
    wanted=full()
    records={name:[] for name in methods}
    names=list(methods)
    for k in range(repeats):
        for name in names[k%3:]+names[:k%3]:
            start=time.perf_counter_ns()
            result=methods[name]()
            end=time.perf_counter_ns()
            if result!=wanted:
                raise AssertionError(name)
            records[name].append((end-start)/1e6)
    return {"n":n,"rank":plan.rank,"steps":steps,"repeats":repeats,
            "compile_ms":round(compile_ms,3),
            "median_ms":{k:round(statistics.median(v),3) for k,v in records.items()},
            "exact_outputs_per_arm":steps*repeats}


if __name__=="__main__":
    print(json.dumps({"scope":"local synthetic rational replay; output equality only; not joules",
                      "python":platform.python_version(),
                      "cases":[run(n) for n in (8,32,64)]},indent=2,sort_keys=True))
