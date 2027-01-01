"""Exact proofs replay and matched frozen-routing real data comparisons."""
from fractions import Fraction as Q
from itertools import product
from statistics import median
from time import perf_counter_ns
from pathlib import Path
import argparse,hashlib,json,platform
import numpy as np
from adaptive_recognition_learning import fit_menu,encode,leaves,probs,pick,signature
from native_curvature_learning import fit_curvature_tree
from joint_recognition_memory import layout,signature_for
from recognition_learning_replay import split,digest
from native_exponential_learning import *
HERE=Path(__file__).resolve().parent
CERT=HERE/"native_exponential_learning_certificate.json"
BENCH=HERE/"native_exponential_learning_benchmark.json"

def ck(v):
    if not v:raise AssertionError("native exponential learning certificate failure")
    return 1

def sgd(p,labels,a=3,b=4):
    """Independent conventional one-hot squared-error gradient descent."""
    p=tuple(p)
    for k in labels:
        p=tuple(x+Q(b-a,b)*(int(j==k)-x) for j,x in enumerate(p))
    return p

def forward_integer(p,labels,a=3,b=4):
    """Conventional exact affine recurrence with integer common denominator."""
    w=[0]*len(p);B=1;A=1
    for k in labels:
        w=[a*x+(b-a)*B*int(j==k) for j,x in enumerate(w)]
        B*=b;A*=a
    return tuple((A*x+v)/B for x,v in zip(p,w))

def direct_bank(initial,events):
    p=list(initial)
    for sig,k in events:
        for i in sig:p[i]=sgd(p[i],(k,))
    return tuple(p)

def forward_bank(initial,events):
    g=[[] for _ in initial]
    for sig,k in events:
        for i in sig:g[i].append(k)
    return tuple(forward_integer(p,ks) for p,ks in zip(initial,g))

def float_bank(initial,events):
    # Strong conventional in-place floating SGD, same route and step.
    p=np.array(initial,dtype=float)
    for sig,k in events:
        ix=list(sig);p[ix]*=.75;p[ix,k]+=.25
    return p

def algebra():
    n=0
    for x,y in product([Q(-2),Q(-1,3),Q(0),Q(1,3),Q(2)],repeat=2):
        z=(x,y);n+=ck(j_reflect(j_reflect(z))==z)
        for t in (Q(-1),Q(0),Q(1,2),Q(1)):
            # Independent high-degree series for the two eigenspaces.
            from math import factorial
            v=j_exp(z,t,6);n+=ck(v["status"]=="PASS")
            for k in range(2):
                poly=sum(t**j/factorial(j)*(z[k] if j%2==0 else z[1-k]) for j in range(25))
                bound=2*max(abs(x),abs(y))*abs(t)**25/factorial(25)
                lo,hi=v["value"][k];n+=ck(max(lo,poly-bound)<=min(hi,poly+bound))
        for r in (Q(1,4),Q(3,4),Q(1)):
            q=restore_pair(z,r);n+=ck(sum(q)==sum(z) and q[0]-q[1]==r*(x-y))
            # RC-1 D=4 P_-; signed defect and squared size.
            n+=ck(2*(q[0]-q[1])**2==r*r*2*(x-y)**2)
            n+=ck(restore_pair(q,r)==restore_pair(z,r*r))
    # Independent rational complex matrix Taylor oracle. Represent complex
    # entries as real and imaginary Fraction pairs, no complex float premise.
    from math import factorial
    def cmul(x,y):return (x[0]*y[0]-x[1]*y[1],x[0]*y[1]+x[1]*y[0])
    def cadd(x,y):return (x[0]+y[0],x[1]+y[1])
    def cmatrix(A,B):
        return tuple(tuple(cadd(cmul(A[i][0],B[0][j]),cmul(A[i][1],B[1][j]))
                     for j in range(2)) for i in range(2))
    for a,xi in product((-2,-1,0,1,2),repeat=2):
        E=tuple(tuple((Q(int(i==j)),Q(0)) for j in range(2)) for i in range(2))
        X=(((Q(0),Q(-xi)),(Q(a),Q(0))),((Q(a),Q(0)),(Q(0),Q(-xi))))
        P=Y=E
        for k in range(1,25):
            P=cmatrix(P,X)
            P=tuple(tuple(tuple(v/k for v in entry) for entry in row) for row in P)
            Y=tuple(tuple(cadd(Y[i][j],P[i][j]) for j in range(2)) for i in range(2))
        bound=Q(2*(abs(a)+abs(xi))**25,factorial(25))
        got=sheet_phase(a,xi,1,8)
        for i,j in product(range(2),repeat=2):
            for k,part in enumerate(("real","imag")):
                lo,hi=got[part][i][j];v=Y[i][j][k]
                n+=ck(max(lo,v-bound)<=min(hi,v+bound))
    for w in (-2,-1,0,1,2):
        from native_curvature_learning import I,K,R,mm,scale,add,exponential_matrix
        g=scale(R,Q(w));v=mm(g,K)
        n+=ck(mm(v,K)==g and add(mm(K,g),mm(g,K))==scale(I,0))
        for t in (Q(0),Q(1,2),Q(1)):
            out=marked_cut_change(w,t);m=exponential_matrix(w,0,t,6)["matrix"]
            n+=ck(out["cut"]==tuple(tuple(m[i][1-j] for j in range(2)) for i in range(2)))
    # Floating comparison is supplementary, not used for rational proof.
    for a,xi in product((-2,-1,0,1,2),repeat=2):
        from scipy.linalg import expm
        z=sheet_phase(a,xi,1,10);n+=ck(z["status"]=="PASS")
        mat=expm(np.array([[-1j*xi,a],[a,-1j*xi]],dtype=complex))
        for i,j in product(range(2),repeat=2):
            for val,part in ((mat[i,j].real,"real"),(mat[i,j].imag,"imag")):
                l,h=z[part][i][j];n+=ck(float(l)-1e-12<=val<=float(h)+1e-12)
    for c in (2,3):
        p=tuple(Q(j+1,c*(c+1)//2) for j in range(c))
        for a,b in ((1,2),(2,3),(3,4)):
            for length in range(6):
                for seq in product(range(c),repeat=length):
                    blk=make_block(seq,c,a,b)
                    want=sgd(p,seq,a,b)
                    n+=ck(blk.apply(p)==want==forward_integer(p,seq,a,b))
                    q=p
                    for k in seq:q=restore_label(q,k,a,b)
                    n+=ck(q==want)
                    for i in range(length+1):
                        n+=ck(make_block(seq[:i],c,a,b).then(make_block(seq[i:],c,a,b))==blk)
    n+=ck(make_block((0,1),2)!=make_block((1,0),2))
    n+=ck(j_exp((1,2),100,0)["status"]=="HOLD")
    for f in (lambda:make_block([2],2),lambda:make_block([0],2,4,3),
              lambda:restore_label((Q(1),Q(1)),0),lambda:restore_pair((0,1),-1)):
        try:f()
        except ValueError:n+=1
        else:raise AssertionError("invalid input accepted")
    return n

def timed(fn,reps):
    ts=[]
    for _ in range(reps):
        t=perf_counter_ns();out=fn();ts.append(perf_counter_ns()-t)
    return out,int(median(ts))

def sha(o):
    return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def metrics(p,y):
    return {"correct":sum(pick(v)==k for v,k in zip(p,y)),
            "brier":str(sum(sum((x-int(j==k))**2 for j,x in enumerate(v)) for v,k in zip(p,y))/len(y))}

def trial(x,y,reps):
    fit,dev,test=split(y,20270101);c=len(set(y));fs=set(fit)
    ck(not (fs&set(dev) or fs&set(test) or set(dev)&set(test)))
    fit_labels=[v if i in fs else 0 for i,v in enumerate(y)]
    menu=fit_menu(x,fit_labels,fit);bits=encode(x,menu)
    # Exactly v0.4 learner and hyperparameters, but fit-only routing/training
    # to give v0.5 a disjoint chronological development update stream.
    trees=[fit_curvature_tree(bits,fit_labels,c,fit,seed=20270101+j,
            depth=13,min_leaf=2,mtry=None if j==0 else 48)[0] for j in range(25)]
    ends,maps=layout(trees)
    initial=tuple(probs(n.counts) for t in trees for n in leaves(t))
    # split() supplies a deterministic row order, not physical chronology.
    events=[(signature_for(trees,maps,bits[i]),y[i]) for i in dev]
    tests=[signature_for(trees,maps,bits[i]) for i in test]
    pa,ta=timed(lambda:update_leaves(initial,events),reps)
    pb,tb=timed(lambda:direct_bank(initial,events),reps)
    pc,tc=timed(lambda:forward_bank(initial,events),reps)
    pf,tf=timed(lambda:float_bank(initial,events),reps)
    ck(pa==pb==pc)
    err=float(np.max(np.abs(pf-np.array(pa,dtype=float))))
    ck(err<=1e-12)
    p=[predict(s,pa) for s in tests]
    ck(p==[predict(s,pb) for s in tests])
    baseline=[predict(s,initial) for s in tests]
    # Strong separate comparator: cumulative exact fit+dev histogram
    # on the SAME frozen tree, not exponential target (distinct estimator).
    counts=[list(n.counts) for t in trees for n in leaves(t)]
    for sig,k in events:
        for i in sig:counts[i][k]+=1
    hist=[probs(row) for row in counts]
    target=[y[i] for i in test]
    return ({"rows":len(y),"classes":c,"fit":len(fit),"dev":len(dev),"test":len(test),
        "split_sha256":sha([fit,dev,test]),"data_sha256":digest(x,y),
        "routing_sha256":sha([signature(t) for t in trees]),
        "leaves":len(initial),"event_visits":sum(len(s) for s,k in events),
        "matched_exact_leaves":len(pa),"matched_exact_test_vectors":len(p),
        "native":metrics(p,target),"frozen":metrics(baseline,target),
        "cumulative_histogram":metrics([predict(s,hist) for s in tests],target),
        "probability_sha256":sha([[str(v) for v in row] for row in p]),
        "max_fraction_denominator_bits":max(v.denominator.bit_length() for row in pa for v in row)},
        {"block_ns":ta,"exact_gradient_ns":tb,"forward_integer_ns":tc,"float_gradient_ns":tf,
         "max_float_difference":err,"repeats":reps})

def main():
    import sklearn
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    parser=argparse.ArgumentParser();parser.add_argument("--write",action="store_true")
    args=parser.parse_args();result={"schema":"NRLE-0.5","sklearn":sklearn.__version__,
        "algebra_checks":algebra(),"datasets":{}}
    bench={"python":platform.python_version(),"platform":platform.platform(),
           "scope":"update only, includes grouping, same frozen routes, medians of 3; no timing gate","datasets":{}}
    for name,load in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        x,y=load(return_X_y=True)
        r,b=trial(x,list(map(int,y)),3 if args.write else 1)
        result["datasets"][name]=r;bench["datasets"][name]=b
        print(name,r["native"]["correct"],r["test"],"update ms",round(b["block_ns"]/1e6,3),round(b["exact_gradient_ns"]/1e6,3),flush=True)
    if args.write:
        CERT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        BENCH.write_text(json.dumps(bench,indent=2,sort_keys=True)+"\n")
    else:ck(result==json.loads(CERT.read_text()))
    print("exact replay PASS",result["algebra_checks"],flush=True)
if __name__=="__main__":main()
