"""Threefold organisation audit: existing MR-05/RIP/PDRC, no new engine.
Exact checks and source hashes are frozen; runtimes are local observations.
"""
import argparse, csv, hashlib, json, platform
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from urllib.request import urlopen, Request
import numpy as np
from .engine import basis, decoder, mv
from .fast import Kernel, Vector
from .typed import compile_graph, encode_node, read_node, step_node
from .representation import Axis, Schema, View, compile_prepared, make_view
from .purpose_network import compile_purpose
from .prepared_representation_replay import rank
from .representation_replay import ck, rejects, digest

HERE=Path(__file__).resolve().parent
CERT=HERE/"threefold_certificate.json"
BENCH=HERE/"threefold_benchmark.json"
SOURCES={
 "eeg.csv":("https://raw.githubusercontent.com/datasets/eeg-eye-state/36a1a690898eb77eae653e5f6e021b7a8b88d5ba/data/eeg-eye-state.csv","4e209cfef129545b5a80a481baa4fce0af54fe29ec8a0882aef6374abbcf9a75"),
 "yeast.tsv":("https://raw.githubusercontent.com/bioc/TMixClust/755624756fea83dbfc2c9453c8033ba3111df4ec/inst/extdata/yeast_time_series.txt","dc56fec4ffa1371f7b99f570953382682fb64672e32d84bc8687ff4f9051881a"),
}
def sourced(cache,name):
    url,h=SOURCES[name];p=cache/name
    if not p.exists():
        cache.mkdir(parents=True,exist_ok=True)
        with urlopen(Request(url,headers={"User-Agent":"RKF-threefold-replay"}),timeout=60) as r: raw=r.read(4_000_000)
        ck(hashlib.sha256(raw).hexdigest()==h,"source hash");p.write_bytes(raw)
    ck(hashlib.sha256(p.read_bytes()).hexdigest()==h,"source hash")
    return p

def timing(fn,reps):
    ts=[]
    for _ in range(reps):
        t=perf_counter_ns();r=fn();ts.append(perf_counter_ns()-t)
    return r,int(median(ts))

def synthetic():
    states=tuple(product((-1,1),repeat=3))
    def f(x):a,b,c=x;return b,-a,a*c
    A=tuple(tuple(int(f(x)==y) for x in states) for y in states)
    obs={k:(tuple(x[j] for x in states),) for k,j in (("A",0),("C",2))}
    dim={k:8 for k in obs}
    separate={k:(k,k,A) for k in obs}
    identity=tuple(tuple(int(i==j) for j in range(8)) for i in range(8))
    graphs=[separate,{**separate,"AC":("A","C",identity)},
      {**separate,"AC":("A","C",identity),"CA":("C","A",identity)}]
    compiled=[compile_graph(dim,obs,g) for g in graphs]
    ranks=[{k:len(m["basis"][k]) for k in dim} for m in compiled]
    ck(ranks==[{"A":2,"C":4},{"A":6,"C":4},{"A":6,"C":6}],"feedback ranks")
    # Independent finite orbit rows by explicit state evolution over all mode paths.
    checks=0
    for g,m in zip(graphs,compiled,strict=True):
        for start in dim:
            queue=[(start,states)]
            seen=set();wordrows=set()
            while queue:
                mode,images=queue.pop()
                if (mode,images) in seen:continue
                seen.add((mode,images))
                j=0 if mode=="A" else 2
                wordrows.add(tuple(x[j] for x in images))
                for label,(i,k,M) in g.items():
                    if i==mode:
                        queue.append((k,images if label in ("AC","CA") else tuple(f(x) for x in images)))
            ck(rank(wordrows)==len(m["basis"][start]),"independent orbit rank")
            for xidx,x0 in enumerate(states):
                for seed in range(8):
                    x=x0;mode=start
                    z=encode_node(m,mode,tuple(int(j==xidx) for j in range(8)))
                    for t in range(25):
                        y=x[0 if mode=="A" else 2]
                        ck(read_node(m,z)==(y,),"feedback trace");checks+=1
                        switch=mode+("C" if mode=="A" else "A")
                        # Same causal choice on both paths using only readout and declared external seed.
                        label=switch if switch in g and (y+seed+t)%3==0 else mode
                        z=step_node(m,z,label)
                        if label==mode:x=f(x)
                        else:mode=g[label][1]
    z=encode_node(compiled[0],"A",(1,0,0,0,0,0,0,0))
    rejects(lambda:step_node(compiled[0],z,"AC"))
    rejects(lambda:step_node(compiled[0],z,"C"))
    old=compiled[0]["basis"]["A"];target=compiled[0]["basis"]["C"]
    rejects(lambda:decoder(old,target,8))
    repairs=[];bank=list(old)
    for r in target:
        if len(basis(bank+[r],8))>len(basis(bank,8)):
            repairs.append(r);bank.append(r)
    ck(len(repairs)==4 and len(basis(bank,8))==6)
    d=decoder(bank,target,8)
    for i in range(8):
        x=tuple(int(j==i) for j in range(8))
        ck(mv(d,mv(bank,x))==mv(target,x));checks+=1
    # Same current A, distinct next A: no memoryless reconstruction.
    ck(states[4][0]==states[6][0] and f(states[4])[0]!=f(states[6])[0])
    return {"mode_ranks":ranks,"exact_feedback_and_repair_reads":checks,
            "fresh_independent_rows_for_unannounced_A_to_C":len(repairs),
            "old_view_refusal":True,"undeclared_and_wrong_mode_refusals":2,"memoryless_collision":True}

def schema(name,n):return Schema(name,tuple(Axis(str(i),"u") for i in range(n)))
def register(d,outputs):
    n=2*d;s=schema("two-sample register",n);inp=schema("new measured sample",d);out=schema("readouts",len(outputs))
    A=tuple(tuple(int(j==i+d) for j in range(n)) for i in range(n))
    B=tuple(tuple(int(i==j+d) for j in range(d)) for i in range(n))
    return compile_prepared(View(inp,s,B),View(s,out,outputs),{"append":View(s,s,A)})
def centroid(x,y):
    # Train on exact integer quantization, round centroids to the same integer lattice.
    groups=[tuple(row for row,k in zip(x,y,strict=True) if k==a) for a in (0,1)]
    ck(all(groups),"both training classes")
    mu=[tuple(round(Q(sum(c),len(c))) for c in zip(*g,strict=True)) for g in groups]
    w=tuple(2*(b-a) for a,b in zip(*mu,strict=True))
    t=sum(b*b-a*a for a,b in zip(*mu,strict=True))
    return w,t
def eeg(path,reps):
    with path.open(newline="") as f:
        r=csv.reader(f);header=next(r);data=[(tuple(round(Q(v)*100) for v in row[:-1]),int(row[-1])) for row in r]
    ck(len(data)==14980 and len(header)==15 and header[-1]=="class")
    x=tuple(a for a,_ in data);y=tuple(b for _,b in data)
    cut=8988 # first 60% train (all classifier constants trained there)
    delta=lambda a,b:tuple(v-u for u,v in zip(a,b,strict=True))
    w,t=centroid(x[:cut],y[:cut]);v,u=centroid(tuple(delta(x[i-1],x[i]) for i in range(1,cut)),y[1:cut])
    outputs=((0,)*14+w, tuple(-z for z in v)+v)
    m=register(14,outputs);single=register(14,outputs[:1]);change=register(14,outputs[1:])
    ck((single.rank,change.rank,m.rank)==(1,2,3))
    # Seed the held-out register with the last observed training sample.
    feed=x[cut-1:];truth=y[cut:]
    def native():
        z=m.prepare(feed[0]);ans=[]
        for values in feed[1:]:
            z=m.step(z,"append",values);score=m.read(z).fractions()
            ck(all(q.denominator==1 for q in score),"EEG score lattice");ans.append(tuple(int(q) for q in score))
        return tuple(ans)
    def direct():
        return tuple((sum(a*b for a,b in zip(w,b)),sum(z*(j-i) for z,i,j in zip(v,a,b))) for a,b in zip(feed,feed[1:]))
    # Independent optimized exact array comparator: bound every product/sum before int64.
    bound=max(abs(z) for a in feed for z in a)*max(sum(map(abs,w)),2*sum(map(abs,v)))
    ck(bound<2**63,"int64 score bound")
    arr=np.asarray(feed,dtype=np.int64);wa=np.asarray(w,dtype=np.int64);va=np.asarray(v,dtype=np.int64)
    def optimized():
        return tuple(map(tuple,np.stack((arr[1:]@wa,(arr[1:]-arr[:-1])@va),axis=1).tolist()))
    a,ta=timing(native,reps);b,tb=timing(direct,reps);c,tc=timing(optimized,reps)
    ck(a==b==c and len(a)==len(truth),"EEG exact scores")
    pred=[(int(i>=t),int(j>=u)) for i,j in a]
    correct=[sum(z[k]==r for z,r in zip(pred,truth,strict=True)) for k in range(2)]
    maj=int(2*sum(y[:cut])>=cut)
    result={"rows":len(x),"train":cut,"test":len(truth),"test_positive":sum(truth),
            "quantization":"round source decimal * 100 (no clipping)","rank":[single.rank,change.rank,m.rank],
            "full_register":28,"matched_scalar_scores":2*len(a),"correct":correct,
            "train_majority_correct":sum(maj==r for r in truth),"thresholds":[t,u],
            "weights":[list(w),list(v)],"score_digest":digest(a)}
    # Time full execute and conversion to identical Python integers; m held precompiled.
    return result,{"native_ns":ta,"direct_python_ns":tb,"optimized_numpy_ns":tc}

def solve(A,b):
    M=[list(map(Q,r))+[Q(x)] for r,x in zip(A,b,strict=True)]
    n=len(M)
    for j in range(n):
        k=next(i for i in range(j,n) if M[i][j]);M[j],M[k]=M[k],M[j]
        c=M[j][j];M[j]=[x/c for x in M[j]]
        for i in range(n):
            if i!=j:
                c=M[i][j];M[i]=[x-c*y for x,y in zip(M[i],M[j],strict=True)]
    return tuple(r[-1] for r in M)
def yeast(path,reps):
    lines=path.read_text().splitlines();ck(lines[0].split()==["YPS183.T0","YPS183.T24","YPS183.T48","YPS183.T63","YPS183.T87"])
    records=sorted((r[0],tuple(Q(v) for v in r[1:])) for r in (s.split() for s in lines[1:]))
    ck(len(records)==125 and len({g for g,_ in records})==125 and all(len(z)==5 for _,z in records))
    rows=tuple((Q(1),)+v[:4] for _,v in records);y=tuple(v[4] for _,v in records)
    # Fixed gene-disjoint split, not independent organisms or temporally regular samples.
    cut=75;X=rows[:cut];Y=y[:cut]
    cols=tuple(zip(*X,strict=True))
    dot=lambda a,b:sum((i*j for i,j in zip(a,b,strict=True)),Q(0))
    normal=tuple(tuple(dot(a,b) for b in cols) for a in cols);rhs=tuple(dot(a,Y) for a in cols)
    w=solve(normal,rhs);ck(mv(normal,w)==rhs)
    s=schema("declared 0,24,48,63 min gene profile with constant",5)
    L=make_view(s,"OLS terminal forecast",[Axis("87 min","u")],[w])
    change=(0,-1,0,0,1)
    J=make_view(s,"forecast and latest-minus-first",[Axis("87 min","u"),Axis("63 minus 0","u")],[w,change])
    p=compile_purpose(L);joint=compile_purpose(J)
    ck((p.rank,joint.rank)==(1,2))
    enc=Kernel.compile(joint.required,5)
    def native():
        return tuple(joint.read.apply(enc.apply(Vector.from_values(row))).fractions() for row in rows[cut:])
    def direct():return tuple((dot(w,row),dot(change,row)) for row in rows[cut:])
    a,ta=timing(native,reps);b,tb=timing(direct,reps);ck(a==b)
    # Conventional optimized float64 least-squares fitted independently.
    xx=np.asarray(X,dtype=np.float64);yy=np.asarray(Y,dtype=np.float64)
    ww=np.linalg.lstsq(xx,yy,rcond=None)[0]
    test=np.asarray(rows[cut:],dtype=np.float64)
    def optimized():return np.stack((test@ww,test@np.asarray(change)),axis=1)
    c,tc=timing(optimized,reps);ck(np.allclose(c,np.asarray(a,dtype=np.float64),rtol=1e-10,atol=1e-10))
    mse=lambda pred:sum(((v-r)**2 for v,r in zip(pred,y[cut:],strict=True)),Q(0))/len(a)
    raw_mse=mse([r[0] for r in a]);persist=mse([r[-1] for r in rows[cut:]])
    return {"genes":len(records),"train":cut,"test":len(a),"rank":[p.rank,joint.rank],"full_carrier":5,
            "matched_exact_scalar_outputs":2*len(a),"optimized_float_tolerance":"rtol=atol=1e-10",
            "mse":str(raw_mse),"persistence_mse":str(persist),
            "mse_rounded_6":str(round(raw_mse,6)),"persistence_mse_rounded_6":str(round(persist,6)),
            "output_digest":digest([[str(v) for v in r] for r in a]),"ols_weights":[str(v) for v in w]},{
            "native_ns":ta,"direct_fraction_ns":tb,"optimized_numpy_ns":tc}

def main():
    p=argparse.ArgumentParser();p.add_argument("--cache",type=Path,default=Path(".biological-data"));p.add_argument("--write",action="store_true");a=p.parse_args()
    reps=3 if a.write else 1
    result={"schema":"threefold-role-audit-0.1","sources":{k:v[1] for k,v in SOURCES.items()},"synthetic":synthetic()}
    result["eeg"],e=eeg(sourced(a.cache,"eeg.csv"),reps)
    result["yeast"],y=yeast(sourced(a.cache,"yeast.tsv"),reps)
    if a.write:
        CERT.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
        BENCH.write_text(json.dumps({"scope":"local median 3 matched output executions; compile/train excluded; not a speed claim","python":platform.python_version(),"numpy":np.__version__,"eeg":e,"yeast":y},sort_keys=True,indent=2)+"\n")
    else:ck(result==json.loads(CERT.read_text()),"frozen threefold certificate mismatch")
    print("Threefold role audit PASS",digest(result),flush=True)
    print("mode ranks",result["synthetic"]["mode_ranks"],"EEG",result["eeg"]["matched_scalar_scores"],"yeast",result["yeast"]["matched_exact_scalar_outputs"],flush=True)
if __name__=="__main__":main()
