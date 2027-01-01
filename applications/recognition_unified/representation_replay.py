"""RIP v0.1 exact certificates and same-output benchmarks.
Run from repo root: python -m applications.recognition_unified.representation_replay
"""
import argparse,csv,hashlib,io,json,platform
from collections import defaultdict
from datetime import date,datetime,timedelta
from itertools import product
from math import lcm
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from urllib.parse import quote
from urllib.request import urlopen,Request
import numpy as np
from .representation import *
from .fast import normalize
from .typed import compile_graph,encode_node,step_node,read_node,compile_guarded,witness

HERE=Path(__file__).resolve().parent
CERT=HERE/"representation_certificate.json"
BENCH=HERE/"representation_benchmark.json"
MANIFEST=HERE/"representation_sources.json"

def ck(x,msg="certificate mismatch"):
    if not x:raise RuntimeError(msg)

def rejects(fn):
    try:fn()
    except ValueError:return
    raise RuntimeError("missing rejection")

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def fstr(x):return str(x)
def mat(x):return [[str(a) for a in row] for row in x]
def schema(tag,n,unit):return Schema(tag,tuple(Axis(str(i),unit) for i in range(n)))
def view(s,name,labels,weights):
    return make_view(s,name,[Axis(a,s.axes[0].unit) for a in labels],weights)
def row(n,*pairs):
    v=[0]*n
    for j,w in pairs:v[j]+=w
    return tuple(v)

def algebra():
    n=0;s=schema("finite",2,"u");zeros=(0,0);rs=tuple(product((-1,0,1),repeat=2))
    def rank(a):
        nz=[r for r in a if any(r)]
        if not nz:return 0
        return 2 if any(x[0]*nz[0][1]!=x[1]*nz[0][0] for x in nz) else 1
    for a,b in product(rs,repeat=2):
        S=view(s,"S",["a","b"],(a,b));r=rank((a,b))
        for t in rs:
            T=view(s,"T",["t"],(t,))
            possible=rank((a,b,t))==r
            if possible:
                d=transfer(S,T)
                for x in product((-1,0,1),repeat=2):
                    ck(d.apply(encode(S,"x",x))==encode(T,"x",x));n+=1
            else:
                rejects(lambda:transfer(S,T))
                if r==0:h=(1,0) if t[0] else (0,1)
                else:
                    u=a if any(a) else b;h=(u[1],-u[0])
                ck(mv(S.matrix,zeros)==mv(S.matrix,h) and mv(T.matrix,zeros)!=mv(T.matrix,h));n+=1
    # Exact arbitrary composition, jointly sufficient cuts and collision witnesses.
    s=schema("composition",4,"u");I=relational(s);G=geometric(s);D=temporal(s);W=spectral(s)
    T=view(s,"sumdiff",["sum","diff"],[(1,1,1,1),(-1,0,0,1)])
    d=transfer(W,T);after=View(W.target,T.target,d.coefficients)
    ck(compose(W,after)==T);n+=1
    for x in product((-1,0,1),repeat=4):
        y=encode(I,"key",x);z=transfer(I,G).apply(y)
        ck(transfer(G,D).apply(z)==encode(D,"key",x))
        ck(transfer(D,W).apply(transfer(G,D).apply(z))==encode(W,"key",x))
        ck(transfer(W,T).apply(encode(W,"key",x))==encode(T,"key",x));n+=3
        b=geometric(s,False);a=view(s,"anchor",["x0"],[(1,0,0,0)])
        j=join(encode(a,"key",x),encode(b,"key",x))
        ck(transfer(j.view,I).apply(j)==y);n+=1
        for q in (b,spectral(s,(0,))): # translation blindness versus DC blindness
            rejects(lambda:transfer(q,I));n+=1
        # marginal intervals in a transformed view have correlations.
        bounds=tuple((Q(v)-1,Q(v)+1) for v in x)
        ext=tuple(mv(T.matrix,z) for z in product(*bounds))
        ck(box_read(T,bounds)==tuple((min(p),max(p)) for p in zip(*ext)));n+=1
    # One disconnected component without anchor cannot recover its absolute level.
    N=network(s,[(0,1),(2,3)],(0,));rejects(lambda:transfer(N,I))
    NN=network(s,[(0,1),(2,3)],(0,2));ck(transfer(NN,I).apply(encode(NN,"r",[1,2,3,4]))==encode(I,"r",[1,2,3,4]));n+=2
    # Graph cycle edge sums must agree: otherwise no common source.
    C=network(s,[(0,1),(1,2),(2,0)],(0,));bad=Encoded(C,"r",Vector.from_values([0,1,1,1]))
    rejects(lambda:transfer(C,C).apply(bad));n+=1
    a=view(s,"a",["a"],[(1,0,0,0)]);b=view(s,"b",["b"],[(1,0,0,0)])
    rejects(lambda:join(encode(a,"r",[1,0,0,0]),encode(b,"r",[2,0,0,0])))
    rejects(lambda:join(encode(a,"r",[1,0,0,0]),encode(b,"different",[1,0,0,0])))
    rejects(lambda:transfer(a,view(schema("other",4,"u"),"a",["a"],[(1,0,0,0)])))
    # A cyclic circulation is invisible in divergence but not edge readout.
    sf=schema("cycle",3,"u");F=flow(sf,[("a","b"),("b","c"),("c","a")])
    ck(encode(F,"r",[1,1,1])==encode(F,"r",[0,0,0]))
    rejects(lambda:transfer(F,relational(sf)));n+=5
    # Operation does NOT descend through a compressed view unless it preserves fibres.
    A=view(s,"first",["a"],[(1,0,0,0)])
    swap=make_view(s,"swap",s.axes,[(0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)])
    read_after=View(swap.target,A.target,A.matrix)
    rejects(lambda:transfer(A,compose(swap,read_after)));n+=1
    # Actual earlier typed graph closure finds the missing future coordinate.
    g=compile_graph({"s":4},{"s":A.matrix},{"swap":("s","s",swap.matrix)})
    ck(len(g["basis"]["s"])==2 and read_node(g,step_node(g,encode_node(g,"s",[1,2,3,4]),"swap"))==(Q(2),));n+=1
    # Correlation counterexample: x=(t,t) encoded into (x0, x0) from one source axis.
    u=schema("one",1,"u");dup=view(u,"dup",["a","b"],[(1,),(1,)])
    delta=make_view(dup.target,"delta",[Axis("delta","u")],[(1,-1)])
    ck(box_read(compose(dup,delta),[(0,1)])==((Q(0),Q(0)),))
    ck(box_read(delta,[(0,1),(0,1)])==((Q(-1),Q(1)),));n+=2
    ck([bound_gate(x,0) for x in ((0,0),(-1,-1),(-1,0))]==["PASS","FAIL","HOLD"]);n+=3
    rejects(lambda:View(s,Schema("wrong",(Axis("a","other"),)),((1,0,0,0),)))
    rejects(lambda:encode(I,"r",[1.0,0,0,0]));n+=2
    # Exact spectral coordinate projection DC sufficient for sum, not point value.
    dc=spectral(s,(0,));q=view(s,"sum",["q"],[(1,1,1,1)])
    ck(transfer(dc,q).apply(encode(dc,"r",[1,2,3,4]))==encode(q,"r",[1,2,3,4]));n+=1
    # Rank-minimal task storage and nonlinear fibre obstruction.
    T=view(s,"redundant",["a","b","a+b","zero"],[(1,0,0,0),(0,1,0,0),(1,1,0,0),(0,0,0,0)])
    M=minimal_task_view(T);ck(len(M.matrix)==2)
    for x in product((-1,0,1),repeat=4):ck(transfer(M,T).apply(encode(M,"r",x))==encode(T,"r",x));n+=1
    Z=view(s,"zero",["z"],[(0,0,0,0)]);mz=minimal_task_view(Z)
    ck(len(basis(mz.matrix,4))==0 and transfer(mz,Z).apply(encode(mz,"r",[1,2,3,4]))==encode(Z,"r",[1,2,3,4]));n+=1
    X=[(a,b) for a,b in product(range(3),repeat=2)]
    # Equal sum suffices for every deterministic function of sum, not product.
    for x,y in product(X,repeat=2):
        if sum(x)==sum(y):ck(sum(x)**2==sum(y)**2);n+=1
    ck(sum((0,2))==sum((1,1)) and 0*2!=1*1);n+=1
    # Reuse exact finite guarded quotient: same current output, different enabledness.
    states={"a":"same","b":"same","c":"other"};actions={"go":{"a":"c"}}
    g=compile_guarded(states,actions)
    ck(g["class"]["a"]!=g["class"]["b"] and witness(states,actions,"a","b")==("go",));n+=1
    return n

def load_rows(spec,cache):
    local=cache/(spec["id"]+".csv")
    if local.is_file():data=local.read_bytes()
    else:
        url="https://raw.githubusercontent.com/"+spec["repo"]+"/"+spec["ref"]+"/"+quote(spec["path"],safe="/")
        with urlopen(Request(url,headers={"User-Agent":"RIP-pinned-replay"}),timeout=120) as response:raw=response.read()
        actual=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        ck(actual==spec["source_blob_sha"],"source git blob mismatch")
        lines=raw.decode("utf-8-sig").splitlines()
        if spec["header"]:ck(lines[0]==spec["header"],"header mismatch")
        data=("\n".join(lines[spec["start_line"]-1:spec["end_line"]])+"\n").encode()
        local.parent.mkdir(parents=True,exist_ok=True);local.write_bytes(data)
    ck(hashlib.sha256(data).hexdigest()==spec["selected_sha256"],"pinned source slice mismatch")
    content=(spec["header"]+"\n" if spec["header"] else "")+data.decode("utf-8")
    result=list(csv.DictReader(io.StringIO(content)))
    ck(result and all(None not in r and None not in r.values() for r in result),"CSV width")
    return result

def dateparse(x):
    for fmt in ("%d-%b-%y","%m/%d/%y","%m/%d/%Y","%Y-%m-%d"):
        try:return datetime.strptime(x,fmt)
        except ValueError:pass
    raise ValueError("date:"+x)

def prepare(id,rows):
    if id=="environment":
        return [(datetime(*[int(r[k]) for k in ("year","month","day","hour")]),Q(r["pm2.5"])) for r in rows if r["pm2.5"]!="NA"],"ug/m3",timedelta(hours=1),Q(1)
    if id=="climate":
        # Single NASA series and frozen 1980–2024 window, never mix baselines.
        return [(datetime.strptime(r["Year"],"%Y-%m"),Q(r["Mean"])) for r in rows if r["Source"]=="GISTEMP" and "1980-01"<=r["Year"]<"2025-01"],"degC anomaly","month",Q(1,10)
    if id=="energy":
        return [(datetime.fromisoformat(r["Date"]),Q(r["Consumption"])) for r in rows if r["Consumption"]],"GWh/day",timedelta(days=1),Q(1)
    if id=="financial_market":
        return [(datetime.fromisoformat(r["DATE"]),Q(r["CLOSE"])) for r in rows if r["CLOSE"] and r["CLOSE"]!="."],"VIX points",None,Q(1,10)
    if id=="supply_chain":
        x=[(dateparse(r["Delivered to Client Date"]),int(r["ID"]),Q(r["Line Item Value"])) for r in rows]
        x.sort()
        return [((d,i),v) for d,i,v in x],"declared USD line item value",None,Q(1)
    raise ValueError(id)

def contiguous(times,cad):
    if cad=="month":return all(12*(b.year-a.year)+b.month-a.month==1 for a,b in zip(times,times[1:]))
    return cad is None or all(b-a==cad for a,b in zip(times,times[1:]))

def windows(series,cad,width=8):
    series=sorted(series)
    ck(len({t for t,_ in series})==len(series),"duplicate time/row key")
    return [tuple(v for _,v in series[i-width:i]) for i in range(width,len(series)+1) if contiguous([t for t,_ in series[i-width:i]],cad)]

def timed(fn,reps):
    ts=[]
    for _ in range(reps):
        t=perf_counter_ns();v=fn();ts.append(perf_counter_ns()-t)
    return v,int(median(ts))

def shared(id,series,unit,cad,eps,reps):
    s=schema(id+"/ordered-eight",8,unit);T=view(s,"readout",["last","sum8","change","sum_tail4"],
        [row(8,(7,1)),(1,)*8,row(8,(0,-1),(7,1)),(0,0,0,0,1,1,1,1)])
    ws=windows(series,cad);ck(ws)
    dc=lcm(*(v.denominator for w in ws for v in w));xs=tuple(Vector(tuple(v.numerator*(dc//v.denominator) for v in w),dc) for w in ws)
    ids=tuple(str(i) for i in range(len(ws)))
    direct,tc=timed(lambda:compile_encoder(T),reps)
    truth,tt=timed(lambda:tuple(direct(i,x) for i,x in zip(ids,xs)),reps)
    # Conventional direct vectorized integer matrix multiply. Guard against
    # overflow BEFORE selecting int64; object dtype supplies exact big integers.
    maxx=max(abs(v) for x in xs for v in x.numerators)
    im=tuple(tuple(int(v) for v in r) for r in T.matrix)
    safe=maxx*max(sum(abs(v) for v in r) for r in im)<2**63
    dtype=np.int64 if safe else object
    def numpy_direct():
        a=np.array([v.numerators for v in xs],dtype=dtype);b=np.array(im,dtype=dtype)
        y=a@b.T
        return tuple(Encoded(T,i,normalize(tuple(map(int,r)),dc)) for i,r in zip(ids,y))
    numpy_out,tn=timed(numpy_direct,reps);ck(numpy_out==truth)
    # Independent, straightforward integer sums with the exact same result type.
    def direct_sums():
        result=[]
        for i,x in zip(ids,xs):
            v=x.numerators;z=(v[-1],sum(v),v[-1]-v[0],sum(v[4:]))
            result.append(Encoded(T,i,normalize(z,dc)))
        return tuple(result)
    py,tp=timed(direct_sums,reps);ck(py==truth)
    repset={"relational":relational(s),"geometric":geometric(s),"temporal":temporal(s),
         "network":network(s,[(i,(i+1)%8) for i in range(8)],(0,)),
         "spectral":spectral(s),"task_minimal":minimal_task_view(T)}
    out={};times={}
    for name,S in repset.items():
        (enc,adapt),tcompile=timed(lambda:(compile_encoder(S),transfer(S,T)),reps)
        bank,te=timed(lambda:tuple(enc(i,x) for i,x in zip(ids,xs)),reps)
        got,tr=timed(lambda:tuple(adapt.apply(x) for x in bank),reps)
        ck(got==truth,name+" readout");out[name]={"rank":len(basis(S.matrix,8)),"coordinates":len(S.matrix),
            "exact_matches":len(got),"decoder_sha256":digest(mat(adapt.coefficients))}
        times[name]={"compile_ns":tcompile,"encode_ns":te,"readout_with_consistency_ns":tr}
    # Cross-view interoperability on every real window, not merely equal target outputs.
    chain=tuple(repset[name] for name in ("geometric","temporal","network","spectral","relational"))
    adapters=tuple(transfer(a,b) for a,b in zip(chain,chain[1:]))
    enc0=compile_encoder(chain[0]);enc1=compile_encoder(chain[-1])
    for i,x in zip(ids,xs):
        y=enc0(i,x)
        for a in adapters:y=a.apply(y)
        ck(y==enc1(i,x))
    # Same target but a partially observed source, comparing against all 4 corners.
    delta=view(s,"delta",["delta"],[row(8,(0,-1),(7,1))])
    gates=defaultdict(int);bounds_hash=[]
    for x in ws:
        b=[(v,v) for v in x]
        for j in (0,7):b[j]=(x[j]-eps,x[j]+eps)
        interval=box_read(delta,b)[0]
        ext=[z-x for x,z in product(b[0],b[7])]
        ck(interval==(min(ext),max(ext)))
        gate=bound_gate(interval,0);gates[gate]+=1
        ck(gate==("PASS" if all(v>=0 for v in ext) else "FAIL" if all(v<0 for v in ext) else "HOLD"))
        bounds_hash.append([str(v) for v in interval])
    result={"windows":len(ws),"unit":unit,"source_rows_used":len(series),"first":str(sorted(series)[0][0]),"last":str(sorted(series)[-1][0]),
        "cadence":str(cad),"task_rank":len(basis(T.matrix,8)),"cross_view_roundtrips":len(xs),"representations":out,
        "readout_sha256":digest([list(map(str,y.value.fractions())) for y in truth]),
        "uncertainty":{"radius_each_endpoint":str(eps),"gates":dict(gates),"extrema_sha256":digest(bounds_hash)}}
    timing={"exact_direct_compile_ns":tc,"exact_direct_ns":tt,"direct_specialized_integer_ns":tp,"numpy_direct_ns":tn,"numpy_dtype":"int64" if safe else "object",
            "representation":times}
    return result,timing

def specific(id,raw,series,unit,cad,reps):
    # Retrospective exact readouts; conventional baselines compute SAME outputs.
    if id in ("environment","climate"):
        width=24 if id=="environment" else 12
        s=schema(id+"/mean",width,unit);T=view(s,"mean",["mean"],[(Q(1,width),)*width])
        S=temporal(s);ws=windows(series,cad,width)
        def rep():
            a=transfer(S,T);e=compile_encoder(S)
            return tuple(a.apply(e(str(i),x)).value.fractions()[0] for i,x in enumerate(ws))
        def base():return tuple(sum(x,Q(0))/width for x in ws)
        ans,tr=timed(rep,reps);conv,tb=timed(base,reps);ck(ans==conv)
        return {"task":"24-hour observed sample mean" if id=="environment" else "12-month mean of monthly anomalies (equal-month weights)","matches":len(ws),"output_sha256":digest(list(map(str,ans)))},{"representation_ns":tr,"direct_ns":tb}
    if id=="energy":
        s=Schema(id+"/components",tuple(Axis(v,"GWh/day") for v in ("consumption","wind","solar")))
        S=flow(s,[("load","net"),("net","wind"),("net","solar")])
        T=view(s,"residual",["consumption_minus_wind_solar"],[(1,-1,-1)])
        xs=tuple((r["Date"],tuple(Q(r[k]) for k in ("Consumption","Wind","Solar"))) for r in raw if all(r[k] for k in ("Consumption","Wind","Solar")))
        def rep():
            a=transfer(S,T);enc=compile_encoder(S)
            return tuple(a.apply(enc(i,x)).value.fractions()[0] for i,x in xs)
        ans,tr=timed(rep,reps);conv,tb=timed(lambda:tuple(x[0]-x[1]-x[2] for _,x in xs),reps);ck(ans==conv)
        return {"task":"reported consumption minus reported wind and solar; not physical energy balance","matches":len(ans),"output_sha256":digest(list(map(str,ans)))},{"representation_ns":tr,"direct_ns":tb}
    if id=="financial_market":
        s=Schema(id+"/OHLC",tuple(Axis(v,"VIX points") for v in ("open","high","low","close")))
        S=geometric(s,False);T=view(s,"range_and_move",["high-low","close-open"],[(0,1,-1,0),(-1,0,0,1)])
        xs=tuple((r["DATE"],tuple(Q(r[k]) for k in ("OPEN","HIGH","LOW","CLOSE"))) for r in raw if all(r[k] and r[k]!="." for k in ("OPEN","HIGH","LOW","CLOSE")))
        def rep():
            a=transfer(S,T);enc=compile_encoder(S)
            return tuple(a.apply(enc(i,x)).value.fractions() for i,x in xs)
        ans,tr=timed(rep,reps);conv,tb=timed(lambda:tuple((x[1]-x[2],x[3]-x[0]) for _,x in xs),reps);ck(ans==conv)
        rejects(lambda:transfer(S,relational(s)))
        return {"task":"VIX intraday high-low range and close-open movement; not a signal","matches":len(ans),"output_sha256":digest([list(map(str,v)) for v in ans]),"level_blindness_rejected":True},{"representation_ns":tr,"direct_ns":tb}
    if id=="supply_chain":
        # No freight/whole-shipment inference: signed sums of line-item values.
        source=tuple((int(r["ID"]),"vendor:"+r["Vendor"],"country:"+r["Country"],Q(r["Line Item Value"])) for r in raw)
        ck(len({r[0] for r in source})==len(source))
        def base():
            y=defaultdict(Q)
            for i,a,b,v in source:y[a]-=v;y[b]+=v
            return dict(y)
        def rep():
            y=defaultdict(Q);n=0
            for k in range(0,len(source),16):
                batch=source[k:k+16];s=Schema(id+"/edges/"+str(k),tuple(Axis(str(i),unit) for i,_,_,_ in batch))
                F=flow(s,[(a,b) for _,a,b,_ in batch]);xs=[v for _,_,_,v in batch]
                got=encode(F,str(k),xs).value.fractions()
                for a,v in zip(F.target.axes,got):y[a.name]+=v
                n+=len(batch)
            return dict(y)
        actual,tr=timed(rep,reps);conv,tb=timed(base,reps);ck(actual==conv)
        # Additional interoperability controls, not charged to matched timings.
        for k in range(0,len(source),16):
            batch=source[k:k+16];s=Schema(id+"/edges/"+str(k),tuple(Axis(str(i),unit) for i,_,_,_ in batch))
            F=flow(s,[(a,b) for _,a,b,_ in batch]);xs=[v for _,_,_,v in batch]
            got=encode(F,str(k),xs)
            S=temporal(s) # source edge sequence can also be represented as increments
            ck(transfer(S,F).apply(encode(S,str(k),xs))==got)
            T=view(s,"incoming_total",["total"],[(1,)*len(batch)])
            ck(transfer(F,T).apply(got).value.fractions()==(sum(xs,Q(0)),))
            ck(sum(got.value.fractions(),Q(0))==0)
        return {"task":"signed vendor/country sums of declared line item value; not freight or inventory conservation",
            "matches":len(conv),"line_items":len(source),"blocks":(len(source)+15)//16,"output_sha256":digest({k:str(v) for k,v in conv.items()})},{"representation_ns":tr,"direct_ns":tb}
    raise ValueError(id)

def forecast(id,series,unit,cad):
    """Conventional exact ridge AR(8), frozen on chronological development.
    All readouts use the same fitted model, not a new learning claim.
    """
    if id=="supply_chain":
        return {"status":"not evaluated: selected delivery-line items are not a complete regular time series"}
    data=sorted(series);cases=[]
    for j in range(8,len(data)):
        if contiguous([t for t,_ in data[j-8:j+1]],cad):
            cases.append((data[j][0],tuple(v for _,v in data[j-8:j]),data[j][1]))
    n=7*len(cases)//10;train=cases[:n];test=cases[n:]
    ck(train and test and train[-1][0]<test[0][0])
    # Exact centered least squares with predeclared scale-adapted ridge.
    # The ridge penalty is 1% of mean training feature sum of squares.
    mu=tuple(sum((x[k] for _,x,y in train),Q(0))/n for k in range(8))
    my=sum((y for _,x,y in train),Q(0))/n
    centered=[(tuple(x[j]-mu[j] for j in range(8)),y-my) for _,x,y in train]
    gram=tuple(tuple(sum((x[j]*x[k] for x,y in centered),Q(0)) for k in range(8)) for j in range(8))
    rhs=tuple(sum((x[j]*y for x,y in centered),Q(0)) for j in range(8))
    lam=sum((gram[j][j] for j in range(8)),Q(0))/800
    if not lam:lam=Q(1)
    G=tuple(tuple(g+lam*(j==k) for k,g in enumerate(r)) for j,r in enumerate(gram))
    inv=decoder(G,tuple(row(8,(j,1)) for j in range(8)),8)
    w=mv(inv,rhs);ck(mv(G,w)==rhs)
    intercept=my-dot(w,mu)
    s=schema(id+"/forecast",8,unit);T=view(s,"ar8",["linear_part"],[w]);S=spectral(s)
    a=transfer(S,T);enc=compile_encoder(S);pred=[]
    errors=defaultdict(Q)
    for date,x,y in test:
        causal=dot(w,x)+intercept
        p=a.apply(enc(str(date),x)).value.fractions()[0]+intercept
        ck(p==causal)
        pred.append(str(p))
        for name,z in (("ridge_direct",causal),("ridge_spectral",p),("persistence",x[-1]),("rolling_mean8",sum(x,Q(0))/8),
                       ("linear_drift",x[-1]+(x[-1]-x[0])/7)):
            errors[name]+=abs(z-y)
    return {"status":"retrospective chronological one-observation-ahead; past holdout observations available for subsequent forecasts",
        "development":n,"holdout":len(test),"first_holdout":str(test[0][0]),"last_holdout":str(test[-1][0]),
        "ridge_coefficients_sha256":digest([list(map(str,w)),str(intercept),str(lam)]),
        "exact_prediction_matches":len(test),"prediction_sha256":digest(pred),
        "mae":{k:str(v/len(test)) for k,v in errors.items()}}

def main():
    p=argparse.ArgumentParser();p.add_argument("--cache",type=Path,default=Path(".representation-data"));p.add_argument("--write",action="store_true");args=p.parse_args()
    result={"schema":"RIP-0.1","algebra_checks":algebra(),"sources_manifest_sha256":hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),"datasets":{}}
    timing={"python":platform.python_version(),"numpy":np.__version__,"platform":platform.platform(),"scope":"local median of three runs when writing; same exact Encoded output; source read/parse excluded; measured compile, encode, and readout separately; no hardware or forecasting claim","datasets":{}}
    for spec in json.loads(MANIFEST.read_text()):
        id=spec["id"];raw=load_rows(spec,args.cache);s,u,c,e=prepare(id,raw)
        d,t=shared(id,s,u,c,e,3 if args.write else 1);d["domain"],t["domain"]=specific(id,raw,s,u,c,3 if args.write else 1)
        d["forecast"]=forecast(id,s,u,c);d["source_csv_rows"]=len(raw);result["datasets"][id]=d;timing["datasets"][id]=t
        print(id,d["windows"],d["domain"]["matches"],"exact gates",d["uncertainty"]["gates"],flush=True)
    if args.write:
        CERT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        BENCH.write_text(json.dumps(timing,indent=2,sort_keys=True)+"\n")
    else:ck(result==json.loads(CERT.read_text()),"frozen certificate mismatch")
    print("RIP exact replay PASS",result["algebra_checks"],flush=True)
if __name__=="__main__":main()
