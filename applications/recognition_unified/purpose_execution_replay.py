"""PDRC v0.2: matched old/full-cache/delta execution and exact adversarial image tests."""
import argparse,json,platform
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter_ns
from .engine import decoder
from .fast import Kernel,Vector
from .purpose_network import Network,Recipe,Unavailable,MAX_IMAGE_GATES,compile_purpose
from .representation import Encoded,View,compile_encoder
from .purpose_network_replay import model,views,GOALS,direct
from .prepared_representation_replay import rank
from .representation_replay import ck,digest,load_rows,prepare,windows,MANIFEST

HERE=Path(__file__).resolve().parent
CERT=HERE/"purpose_execution_certificate.json"
BENCH=HERE/"purpose_execution_benchmark.json"

def vec(records,labels):
    return Vector.from_values(q for k in labels for q in records[k].value.fractions())

class FullProjection:
    """Independent v0.1 image rule; optional precompiled full projection cache.
    All values, identifiers, duplicate gates and recipe steps match PDRC.
    """
    def __init__(self,N,cache=False):
        self.N=N;self.cache={} if cache else None
    def validate(self,records,record):
        if type(record) is not str or not record:raise ValueError("record id required")
        for k,x in records.items():
            if k not in self.N.facts or type(x) is not Encoded or x.view!=self.N.facts[k] or x.record!=record:
                raise ValueError("typed record mismatch")
        labels=tuple(sorted(records))
        P=None if self.cache is None else self.cache.get(labels)
        if P is None:
            a=tuple(r for k in labels for r in self.N.facts[k].matrix)
            P=Kernel.compile(decoder(a,a,self.N.n),len(a))
            if self.cache is not None:self.cache[labels]=P
        y=vec(records,labels)
        if P.apply(y).fractions()!=y.fractions():raise ValueError("inconsistent source record")
    def apply(self,k,records,record,read):
        self.validate(records,record);r=self.N.recipes[k]
        if any(x not in records for x in r.needs):raise ValueError("missing prerequisites")
        if r.kind=="compute":
            flat=self.N.kernels[k].apply(vec(records,r.needs)).fractions()
            s={};i=0
            for j in r.gives:
                z=i+len(self.N.facts[j].matrix)
                s[j]=Encoded(self.N.facts[j],record,Vector.from_values(flat[i:z]));i=z
        else:
            s=read(k,r.gives,record)
            if s is None:raise Unavailable(k)
            if not isinstance(s,dict) or set(s)!=set(r.gives):raise ValueError("incomplete actual read")
        for k,x in s.items():
            if k in records and (type(x) is not Encoded or x.view!=records[k].view or x.record!=record or
                                 x.value.fractions()!=records[k].value.fractions()):
                raise ValueError("changed retained fact")
        out=dict(records);out.update(s);self.validate(out,record);return out
    def execute(self,order,records,record,read):
        # Equivalent public initial validation even for empty order.
        self.validate(records,record)
        for k in order:records=self.apply(k,records,record,read)
        return records

def accept(fn):
    try:return True,fn()
    except ValueError:return False,None

def image_oracle(N,records):
    rows=tuple(r for k in sorted(records) for r in N.facts[k].matrix)
    vals=vec(records,sorted(records)).fractions()
    return rank(rows)==rank(tuple(r+(y,) for r,y in zip(rows,vals,strict=True)))

def algebra():
    rng=Random(20270101)
    full=delta=steps=dependent_reject=independent_accept=0
    for _ in range(160):
        n=rng.randrange(1,5)
        def row():return tuple(Q(rng.randrange(-2,3),rng.randrange(1,4)) for _ in range(n))
        data={str(i):[row() for _ in range(rng.randrange(1,4))] for i in range(5)}
        # Include exact zero, duplicated and coupled rows intentionally.
        data["0"]=[(0,)*n, *data["0"]];data["4"]=[data["1"][0],*data["4"]]
        f=views(data);keys=tuple(f)
        old=tuple(sorted(rng.sample(keys,rng.randrange(5))))
        gives=tuple(sorted(rng.sample(keys,rng.randrange(1,6))))
        N=Network(f,[Recipe("read",(),gives,1,"read")])
        R=FullProjection(N);C=FullProjection(N,True)
        for j in range(4):
            x=tuple(Q(rng.randrange(-4,5),rng.randrange(1,5)) for _ in range(n))
            enc={k:compile_encoder(v)("r",x) for k,v in f.items()}
            unrestricted={k:enc[k] for k in rng.sample(keys,rng.randrange(6))}
            if unrestricted and j%2:
                k=rng.choice(tuple(unrestricted));q=list(unrestricted[k].value.fractions());q[0]+=Q(1,5)
                unrestricted[k]=Encoded(f[k],"r",Vector.from_values(q))
            expected=image_oracle(N,unrestricted)
            ck(accept(lambda:N.validate(unrestricted,"r"))[0]==expected==accept(lambda:R.validate(unrestricted,"r"))[0])
            ck(accept(lambda:C.validate(unrestricted,"r"))[0]==expected);full+=1
            initial={k:enc[k] for k in old};supplied={k:enc[k] for k in gives}
            if j%2:
                k=rng.choice(gives);q=list(supplied[k].value.fractions());q[-1]+=Q(1,7)
                supplied[k]=Encoded(f[k],"r",Vector.from_values(q))
            merged={**initial,**supplied}
            expected=image_oracle(N,merged) and all(initial[k]==supplied[k] for k in set(old)&set(gives))
            read=lambda *args:supplied
            a=accept(lambda:N.execute_order(("read",),initial,"r",read))
            b=accept(lambda:R.execute(("read",),initial,"r",read))
            c=accept(lambda:C.execute(("read",),initial,"r",read))
            ck(a==b==c and a[0]==expected)
            if j%2:
                if expected:independent_accept+=1
                else:dependent_reject+=1
            delta+=1
    # Explicit exact counterexamples, including zero rows and noncanonical rational inputs.
    f=views({"a":[(1,0)],"b":[(0,1)],"s":[(1,1)],"alias":[(1,0)],"zero":[(0,0)]})
    N=Network(f,[Recipe("a",(),("a","alias"),1,"read"),Recipe("b",("a",),("b",),1,"read"),
       Recipe("sum",("a","b"),("s","zero"),1,"compute"),Recipe("s",(),("s",),1,"read"),
       Recipe("a2",(),("a",),1,"read")])
    R=FullProjection(N);C=FullProjection(N,True)
    from .representation import encode
    def values(name,labels,record):return {k:encode(f[k],record,(Q(2,3),Q(-5,7))) for k in labels}
    order=("a","b","sum","s","a2")
    result=N.execute_order(order,{},"r",values)
    ck(result==R.execute(order,{},"r",values)==C.execute(order,{},"r",values))
    # Equivalent but noncanonical integer vector must compare by value.
    def alternative(name,labels,record):
        v=values(name,labels,record)
        return {k:Encoded(x.view,record,Vector(tuple(2*i for i in x.value.numerators),2*x.value.denominator)) for k,x in v.items()}
    ck(N.execute_order(("a2",),result,"r",alternative)["a"].value.fractions()==result["a"].value.fractions())
    failures=[
        ("s",result,lambda *args:{"s":Encoded(f["s"],"r",Vector.from_values([99]))}),
        ("a",{},lambda *args:{"a":encode(f["a"],"r",(1,2))}),
        ("a",{},lambda *args:{"a":encode(f["a"],"r",(1,2)),"alias":encode(f["alias"],"r",(2,2))}),
        ("a",{},lambda *args:{"a":encode(f["a"],"bad",(1,2)),"alias":encode(f["alias"],"r",(1,2))}),
        ("a",{},lambda *args:{"a":encode(f["s"],"r",(1,2)),"alias":encode(f["alias"],"r",(1,2))}),
        ("sum",{},values),
        ("a2",{"zero":Encoded(f["zero"],"r",Vector.from_values([1]))},values),
        ("a2",{"a":Encoded(f["a"],"r",Vector.from_values([0])),"alias":Encoded(f["alias"],"r",Vector.from_values([1]))},values),
    ]
    for name,initial,read in failures:
        ck(not accept(lambda:N.execute_order((name,),initial,"r",read))[0])
        ck(not accept(lambda:R.execute((name,),initial,"r",read))[0])
        ck(not accept(lambda:C.execute((name,),initial,"r",read))[0]);steps+=1
    # Retained state after explicit unavailable recipe and successful replan.
    f=views({"a":[(1,0)],"b":[(0,1)],"s":[(1,1)]})
    N=Network(f,[Recipe("a",(),("a",),1,"read"),Recipe("cheap",("a",),("b",),1,"read"),
       Recipe("backup",(),("b",),4,"read"),Recipe("sum",("a","b"),("s",),1,"compute")])
    calls=[]
    def read(name,labels,record):
        calls.append(name)
        if name=="cheap":raise Unavailable(name)
        return {k:encode(f[k],record,(3,5)) for k in labels}
    st,got,op,fl,co,_=N.resolve(("s",),{},"r",read)
    ck(st=="PASS" and co==6 and op==("a","backup","sum") and fl==("cheap",)
       and calls==["a","cheap","backup"] and got["s"].value.fractions()==(8,))
    # Semantic future purpose still uses the same acquisition and all-word readout.
    src=f["a"].source;swap=View(src,src,((0,1),(1,0)))
    p=compile_purpose(f["a"],{"swap":swap});z=N.recognize_purpose(p,got,"r")
    ck(p.rank==2 and p.read.apply(z).fractions()==(3,) and p.read.apply(p.world["swap"].apply(z)).fractions()==(5,))
    # Different records with same label pattern must not reuse numeric data.
    for a,b in product(range(-2,3),repeat=2):
        rec=f"other-{a}-{b}"
        def reader(name,labels,record):return {k:encode(f[k],record,(a,b)) for k in labels}
        out=N.execute_order(("a","backup","sum"),{},rec,reader)
        ck(out["s"].value.fractions()==(a+b,));steps+=1
    # Bounded cache eviction, no stale metadata. 9 independent aliases produce >128 patterns.
    f=views({str(i):[(1,)] for i in range(9)})
    N=Network(f,[])
    for mask in range(256):
        r={k:encode(v,"r",(mask,)) for k,v in f.items() if mask>>int(k)&1}
        N.validate(r,"r");ck(len(N._image_gates)<=MAX_IMAGE_GATES)
    N.validate({"0":encode(f["0"],"x",(1,))},"x")
    ck(not accept(lambda:N.validate({"0":encode(f["0"],"x",(1,)),"1":encode(f["1"],"x",(2,))},"x"))[0])
    return {"full_image_rank_oracle_cases":full,"delta_rank_oracle_cases":delta,
            "perturbed_compatible_reads":independent_accept,"perturbed_refused_reads":dependent_reject,
            "explicit_controls_and_record_reuse":steps,"fallback_verified":True,
            "semantic_future_verified":True,"noncanonical_values_verified":True,
            "cache_eviction_patterns":256,"cache_bound":MAX_IMAGE_GATES}

def timed(fn,reps):
    ts=[]
    for _ in range(reps):
        t=perf_counter_ns();r=fn();ts.append(perf_counter_ns()-t)
    return r,int(median(ts))

def archive(spec,cache,reps):
    raw=load_rows(spec,cache);series,unit,cad,_=prepare(spec["id"],raw);allw=windows(series,cad)
    ck(len(allw)>=32);w=allw[:16]+allw[-16:]
    results={};times={}
    for name,goals in GOALS.items():
        N=model(unit);p=N.plan(goals);ck(p.status=="PASS")
        enc={k:compile_encoder(v) for k,v in N.facts.items()}
        R=FullProjection(N);C=FullProjection(N,True)
        def execute(executor,records):
            out=[];trace=[]
            for i,source in enumerate(records):
                record=str(i)
                def read(k,labels,rec):
                    trace.append((k,labels,rec))
                    return {v:enc[v](rec,source) for v in labels}
                got=executor(p.order,{},record,read)
                out.append(tuple((k,tuple(str(q) for q in got[k].value.fractions())) for k in sorted(got)))
            return tuple(out),tuple(trace)
        # Cold single record, warm identical 32-window batch; cost/plan/encoders shared.
        cold_native,cn=timed(lambda:execute(N.execute_order,w[:1]),1)
        cold_cache,cc=timed(lambda:execute(C.execute,w[:1]),1)
        ck(cold_native==cold_cache)
        a,ta=timed(lambda:execute(N.execute_order,w),reps)
        b,tb=timed(lambda:execute(R.execute,w),reps)
        c,tc=timed(lambda:execute(C.execute,w),reps)
        ck(a==b==c,"every named fact and actual read trace")
        targets=tuple(tuple(dict(o)[k][0] for k in goals) for o in a[0])
        d,td=timed(lambda:tuple(tuple(str(q) for q in direct(x,name)) for x in w),reps)
        ck(targets==d,"raw direct target output")
        results[name]={"matched_records":len(w),"matched_scalar_facts":sum(len(q) for o in a[0] for _,q in o),
                       "actual_reads":len(a[1]),"declared_cost":p.cost,"target_sha256":digest(d),
                       "all_facts_and_trace_sha256":digest(a)}
        times[name]={"native_cold_one_ns":cn,"full_cache_cold_one_ns":cc,"native_batch_ns":ta,
                     "legacy_batch_ns":tb,"full_cache_batch_ns":tc,"direct_raw_batch_ns":td,
                     "legacy_over_native":tb/ta,"full_cache_over_native":tc/ta}
    return {"eligible_windows":len(allw),"selected_windows":len(w),"tasks":results},times

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--cache",type=Path,default=Path(".representation-data"));ap.add_argument("--write",action="store_true");a=ap.parse_args()
    result={"schema":"PDRC-execution-0.2","algebra":algebra(),"datasets":{}}
    times={"scope":"local median 3 for warm batch; cold one record separately; plan and encoders excluded; full record+callback trace matched; raw direct targets only","python":platform.python_version(),"datasets":{}}
    reps=3 if a.write else 1
    old=json.loads((HERE/"purpose_network_certificate.json").read_text())
    for spec in json.loads(MANIFEST.read_text()):
        k=spec["id"];result["datasets"][k],times["datasets"][k]=archive(spec,a.cache,reps)
        for name,t in result["datasets"][k]["tasks"].items():
            ck(t["target_sha256"]==old["datasets"][k]["tasks"][name]["outputs_sha256"])
        print(k,"same frozen task outputs and all named facts/reads",flush=True)
    if a.write:
        CERT.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
        BENCH.write_text(json.dumps(times,sort_keys=True,indent=2)+"\n")
    else:ck(result==json.loads(CERT.read_text()),"frozen PDRC v0.2 certificate mismatch")
    print("PDRC v0.2 exact replay PASS",digest(result),flush=True)
if __name__=="__main__":main()
