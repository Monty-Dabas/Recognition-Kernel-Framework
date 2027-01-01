"""PDRC v0.3: exact semantic sufficiency and unchanged plan/response traces."""
import argparse
from dataclasses import asdict, replace
from fractions import Fraction as Q
from pathlib import Path
from random import Random
from time import perf_counter_ns
from statistics import median
from unittest.mock import patch
import json, platform

from . import purpose_network as pn
from .purpose_network import Network, Recipe, compile_purpose, _SemanticGate
from .representation import Axis, View, make_view, compile_encoder
from .purpose_network_replay import model, views, GOALS, direct, oracle
from .representation_replay import ck, digest, rejects, load_rows, prepare, windows, MANIFEST
from .engine import decoder, basis

HERE=Path(__file__).resolve().parent
CERT=HERE/"semantic_planning_certificate.json"
BENCH=HERE/"semantic_planning_benchmark.json"


def rank(M,n):
    """Independent Fraction row swap/elimination, not production gate."""
    A=[list(map(Q,r)) for r in M];i=0
    for j in range(n):
        k=next((k for k in range(i,len(A)) if A[k][j]),None)
        if k is None:continue
        A[i],A[k]=A[k],A[i]
        for k in range(i+1,len(A)):
            if A[k][j]:
                c=A[k][j]/A[i][j]
                A[k]=[a-c*b for a,b in zip(A[k],A[i],strict=True)]
        i+=1
    return i


def stack(N,labels):
    return tuple(r for k in labels for r in N.facts[k].matrix)


def contains(N,required,labels):
    A=stack(N,labels)
    return rank(A,N.n)==rank(A+required,N.n)


class DecoderGate:
    """Literal v0.2 complete() gate, using the original full decoder."""
    def __init__(self,facts,n,required):
        self.facts=tuple(facts.values());self.n=n;self.required=required
    def rows(self,s):
        return tuple(r for i,v in enumerate(self.facts) if s&(1<<i) for r in v.matrix)
    def __call__(self,s):
        try:decoder(self.rows(s),self.required,self.n)
        except ValueError:return False
        return True


class RankGate(DecoderGate):
    """Conventional rational rank-only control, no coefficient decoder."""
    def __call__(self,s):
        A=basis(self.rows(s),self.n)
        return len(basis(A+self.required,self.n))==len(A)


class RebuildGate(_SemanticGate):
    """Same integer row signature and answer LRU, but full basis on each miss."""
    def _basis(self,sig):
        b=()
        while sig:
            bit=sig&-sig;sig^=bit
            b=pn._extend_basis(b,self.lines[bit.bit_length()-1])
        return b


def plan_with(gate,N,P,**kwargs):
    # Shared planner and exact same objective/tie/order/budget, only predicate differs.
    with patch.object(pn,"_SemanticGate",gate):
        return N.plan(P,**kwargs)


def purpose(N,names,actions=None):
    target=make_view(next(iter(N.facts.values())).source,"purpose",
                     tuple(Axis(k,N.facts[k].target.axes[0].unit) for k in names),
                     tuple(N.facts[k].matrix[0] for k in names))
    return compile_purpose(target,actions)


def finite():
    rng=Random(20270103);gates=decoders=plans=oracle_checks=0
    evidence=[]
    for trial in range(96):
        n=rng.randrange(1,6)
        def row():return tuple(Q(rng.randrange(-4,5),rng.randrange(1,6)) for _ in range(n))
        raw={str(i):tuple(row() for _ in range(1+rng.randrange(2))) for i in range(6)}
        raw["1"]=(tuple(-Q(3,7)*x for x in raw["0"][0]),)
        raw["2"]=(tuple(Q(0) for _ in range(n)),)+raw["2"]
        raw["target"]=(row(),row())
        f=views(raw);source=f["target"].source
        # A declared cyclic world action tests all-future closure as well as current output.
        shift=View(source,source,tuple(tuple(Q(j==(i+1)%n) for j in range(n)) for i in range(n)))
        P=compile_purpose(f.pop("target"),{"shift":shift} if trial%3==0 else {})
        R=[]
        for j in range(7):
            R.append(Recipe(str(j),tuple(rng.sample(tuple(f),rng.randrange(3))),
                            tuple(rng.sample(tuple(f),1+rng.randrange(2))),rng.randrange(1,5),"read"))
        N=Network(f,R);G=_SemanticGate(N.facts,n,P.required);D=DecoderGate(N.facts,n,P.required)
        for s in range(1<<len(f)):
            expected=contains(N,P.required,N.labels(s))
            ck(G(s)==expected,"independent span result");gates+=1
            if s%4==0:
                ck(D(s)==expected,"prior decoder result");decoders+=1
        seed=tuple(rng.sample(tuple(f),rng.randrange(2)))
        disabled=tuple(r.name for r in rng.sample(R,rng.randrange(2)))
        for cap in (1,5,pn.MAX_STATES):
            kwargs={"initial":seed,"disabled":disabled,"max_states":cap}
            a=N.plan(P,**kwargs);b=plan_with(DecoderGate,N,P,**kwargs)
            ck(a==b,"literal Plan changed");plans+=1
            if cap==pn.MAX_STATES:
                opt=oracle(R,(),seed,disabled,lambda k:contains(N,P.required,k))
                ck(a.status==("FAIL" if opt is None else "PASS") and a.cost==opt,"subset oracle")
                oracle_checks+=1
            evidence.append(asdict(a))
    return {"catalogues":96,"rank_membership_checks":gates,"old_decoder_checks":decoders,
            "literal_plan_matches":plans,"subset_optima":oracle_checks,"plan_sha256":digest(evidence)}


def edge_cases():
    f=views({"a":[(1,0)],"alias":[(-3,0)],"b":[(0,1)],"zero":[(0,0)]})
    N=Network(f,[Recipe("cheap",(),("a",),1,"read"),Recipe("alias",(),("alias",),2,"read"),
                 Recipe("unlock",("alias",),("b",),1,"read"),
                 Recipe("backup",(),("b",),9,"read")])
    P=purpose(N,("b",))
    G=_SemanticGate(N.facts,N.n,P.required)
    ck(G.signature(N.mask(("a",)))==G.signature(N.mask(("alias",))))
    ck(N.plan(P).order==("alias","unlock") and N.plan(P).cost==3)
    ck(N.plan(P,initial=("a",)).cost==3)  # equivalent row is not authorization
    ck(N.plan(P,disabled=("alias",)).cost==9)
    ck(N.plan(P,max_states=1).status=="HOLD")
    ck(N.plan(purpose(N,("zero",))).order==())
    malformed=replace(P,required=((Q(1),),))
    ck(N.plan(malformed)==plan_with(DecoderGate,N,malformed) and N.plan(malformed).status=="FAIL")
    seen=[]
    def reader(k,labels,record):
        seen.append(k)
        if k=="unlock":return None
        return {v:compile_encoder(f[v])(record,(2,7)) for v in labels}
    status,records,order,failed,cost,_=N.resolve(P,{},"r",reader)
    ck((status,order,failed,cost)==("PASS",("alias","backup"),("unlock",),11))
    ck(tuple(seen)==("alias","unlock","backup") and N.recognize_purpose(P,records,"r").fractions()==(7,))
    rejects(lambda:N.recognize_purpose(P,{"a":compile_encoder(f["a"])("r",(2,7))},"r"))
    # Zero rows at arbitrary positions, large denominators and non-proportional dependent rows.
    rows={"a":[(Q(1,2**101),0,1)],"b":[(0,Q(1,3**81),-1)],
          "c":[(Q(1,2**101),Q(1,3**81),0)],"z":[(0,0,0)]}
    W=Network(views(rows),[]);P=purpose(W,("c",));S=_SemanticGate(W.facts,W.n,P.required)
    for s in range(16):ck(S(s)==contains(W,P.required,W.labels(s)))
    # Independent coordinate signatures force both bounded LRUs to evict.
    K=Network(views({str(i):[tuple(int(j==i) for j in range(11))] for i in range(11)}),[])
    T=purpose(K,("0","10"));F=_SemanticGate(K.facts,K.n,T.required);tested=0
    wanted=K.mask(("0","10"))
    for s in list(range(2048))+list(reversed(range(0,2048,7))):
        ck(F(s)==(s&wanted==wanted),"eviction changed result")
        ck(len(F._bases)<=pn.MAX_SEMANTIC_BASES and len(F._answers)<=pn.MAX_SEMANTIC_ANSWERS);tested+=1
    # No recursion on large row catalogue. Full-rank cover of many distinct rows.
    B=Network(views({str(i):[(1,i*64+j+1) for j in range(64)] for i in range(20)}),[])
    P=purpose(B,("0","1"));G=_SemanticGate(B.facts,B.n,P.required)
    ck(len(G.lines)==1280 and G((1<<20)-1))
    return {"named_alias_not_merged":True,"fallback_cost":cost,"fallback_trace":seen,
            "zero_purpose":True,"large_rational_mask_checks":16,"eviction_checks":tested,
            "basis_cap":pn.MAX_SEMANTIC_BASES,"answer_cap":pn.MAX_SEMANTIC_ANSWERS,"wide_row_catalogue":1280}


def archive(spec,cache):
    series,unit,cad,_=prepare(spec["id"],load_rows(spec,cache))
    w=windows(series,cad);w=w[:16]+w[-16:];ck(len(w)==32)
    N=model(unit,0);enc={k:compile_encoder(v) for k,v in N.facts.items()};result={}
    frozen=json.loads((HERE/"purpose_network_certificate.json").read_text())["datasets"][spec["id"]]["tasks"]
    for task,names in GOALS.items():
        P=purpose(N,names);p=N.plan(P)
        # Same plan as the prior gate, independently checked on this typed network.
        ck(p==plan_with(DecoderGate,N,P))
        output=[];traces=[]
        for i,x in enumerate(w):
            record=str(i);trace=[]
            def read(k,labels,r):
                trace.append(k)
                return {v:enc[v](r,x) for v in labels}
            got=N.execute_order(p.order,{},record,read)
            z=N.recognize_purpose(P,got,record);actual=P.read.apply(z).fractions()
            ck(actual==direct(x,task),"real record direct arithmetic mismatch")
            ck(tuple(trace)==tuple(k for k in p.order if N.recipes[k].kind=="read"))
            output.append([str(v) for v in actual]);traces.append(trace)
        ck(digest(output)==frozen[task]["outputs_sha256"],"frozen v0.1 target digest")
        result[task]={"plan":asdict(p),"records":len(w),"scalar_readouts":len(names)*len(w),
                      "output_sha256":digest(output),"read_trace_sha256":digest(traces)}
    return result


def timings():
    result={}
    fixtures=[]
    for d,task in ((0,"newest_change"),(3,"newest_change"),(0,"rolling_four"),(3,"rolling_four")):
        N=model("u",d);fixtures.append((f"{d}:{task}",N,purpose(N,GOALS[task])))
    # Strict diagonal dominance makes these 10 dense observation rows
    # independent. Their sum has nonzero coefficient for every one.
    n=10;rng=Random(77)
    A=[tuple(20 if i==j else rng.randrange(-2,3) for j in range(n)) for i in range(n)]
    f=views({**{str(i):[a] for i,a in enumerate(A)},"goal":[tuple(sum(r[j] for r in A) for j in range(n))]})
    P=compile_purpose(f.pop("goal"));N=Network(f,[Recipe(k,(),(k,),1,"read") for k in f])
    fixtures.append(("dense10",N,P))
    for label,N,P in fixtures:
        expected=N.plan(P)
        variants={"prior_decoder":DecoderGate,"rational_rank_only":RankGate,
                  "integer_signature_rebuild":RebuildGate,"incremental_signature":_SemanticGate}
        times={k:[] for k in variants}
        # Rotate order deterministically to avoid systematically favoring one arm.
        names=tuple(variants)
        for trial in range(3):
            for name in names[trial:]+names[:trial]:
                t=perf_counter_ns();p=plan_with(variants[name],N,P);times[name].append(perf_counter_ns()-t)
                ck(p==expected,"benchmark Plan changed")
        result[label]={"explored":expected.explored,"cost":expected.cost,
                              "samples_ns":times,"median_ns":{k:int(median(v)) for k,v in times.items()}}
        print("benchmark",label,result[label]["median_ns"],flush=True)
    return {"python":platform.python_version(),"scope":"local interleaved 3 cold per-plan runs; same typed model and literal Plan; construction and execution excluded; alternative gates are conventional exact controls","tasks":result}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--cache",type=Path,default=Path(".representation-data"))
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--benchmark",action="store_true")
    args=parser.parse_args()
    result={"schema":"PDRC-0.3","finite":finite(),"edge_cases":edge_cases(),"datasets":{}}
    print("finite semantic controls PASS",result["finite"],flush=True)
    for spec in json.loads(MANIFEST.read_text()):
        result["datasets"][spec["id"]]=archive(spec,args.cache)
        print(spec["id"],"64 exact semantic task outputs",flush=True)
    # Convert tuple plan fields to the frozen JSON representation.
    result=json.loads(json.dumps(result))
    if args.write:CERT.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    else:ck(result==json.loads(CERT.read_text()),"frozen semantic planning certificate mismatch")
    print("PDRC v0.3 exact replay PASS",digest(result),flush=True)
    if args.benchmark:
        if not args.write:raise ValueError("benchmark artifact requires --write")
        BENCH.write_text(json.dumps(timings(),sort_keys=True,indent=2)+"\n")


if __name__=="__main__":main()
