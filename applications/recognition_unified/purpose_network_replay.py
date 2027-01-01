"""PDRC v0.1 exact independent subset oracle and purpose-specific archive pilots."""
import argparse,json,platform
from itertools import combinations
from random import Random
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from fractions import Fraction as Q
from .purpose_network import Network,Recipe,Unavailable,compile_purpose
from .representation import Axis,Schema,View,make_view,encode,compile_encoder,Encoded
from .fast import Vector
from .representation_replay import ck,rejects,digest,load_rows,prepare,windows,MANIFEST

HERE=Path(__file__).resolve().parent
CERT=HERE/"purpose_network_certificate.json"
BENCH=HERE/"purpose_network_benchmark.json"

def views(rows,unit="u"):
    n=len(next(iter(rows.values()))[0]);s=Schema("source",tuple(Axis(str(i),unit) for i in range(n)))
    return {k:make_view(s,k,[Axis(k+":"+str(j),unit) for j in range(len(a))],a) for k,a in rows.items()}

def oracle(recipes,goals,seed,disabled=(),accept=None):
    """Independent exhaustive recipe-subset reachability, no cone/Dijkstra."""
    R=[r for r in recipes if r.name not in disabled];answer=None
    for j in range(len(R)+1):
        for subset in combinations(R,j):
            cost=sum(r.cost for r in subset)
            if answer is not None and cost>=answer:continue
            available=set(seed);pending=list(subset)
            while True:
                fire=[r for r in pending if set(r.needs)<=available]
                if not fire:break
                for r in fire:available.update(r.gives);pending.remove(r)
            if (set(goals)<=available if accept is None else accept(available)):answer=cost
    return answer

def verify_order(N,p,goals,seed,disabled=()):
    if p.status!="PASS":return
    got=set(seed);cost=0
    for k in p.order:
        r=N.recipes[k]
        ck(k not in disabled and set(r.needs)<=got and not set(r.gives)<=got)
        got.update(r.gives);cost+=r.cost
    ck(set(goals)<=got and cost==p.cost)

def algebra():
    rng=Random(20270101);count=0;fail=0;success=0
    for _ in range(128):
        facts=views({str(i):[(1,)] for i in range(6)})
        R=[]
        for j in range(8):
            a=tuple(sorted(rng.sample(tuple(facts),rng.randrange(0,3))))
            b=tuple(sorted(rng.sample(tuple(facts),rng.randrange(1,3))))
            R.append(Recipe(str(j),a,b,rng.randrange(1,9),"read"))
        N=Network(facts,R)
        for trial in range(3):
            goal=tuple(rng.sample(tuple(facts),1+rng.randrange(3)))
            seed=tuple(rng.sample(tuple(facts),rng.randrange(3)))
            disabled=tuple(r.name for r in rng.sample(R,rng.randrange(3)))
            opt=oracle(R,goal,seed,disabled)
            for prune in (True,False):
                p=N.plan(goal,seed,disabled,prune=prune)
                ck(p.status==("FAIL" if opt is None else "PASS") and p.cost==opt,"oracle mismatch")
                verify_order(N,p,goal,seed,disabled);count+=1
            if opt is None:fail+=1
            else:success+=1
    f=views({"both":[(1,0),(0,1)],"a":[(1,0)],"b":[(0,1)],"sum":[(1,1)]})
    R=[Recipe("a_direct",(),("a",),4,"read"),Recipe("b_direct",(),("b",),4,"read"),
       Recipe("shared",(),("both",),5,"read"),Recipe("derive_a",("both",),("a",),1,"compute"),
       Recipe("derive_b",("both",),("b",),1,"compute"),Recipe("sum",("a","b"),("sum",),1,"compute")]
    N=Network(f,R);a,b=N.plan(("a",)),N.plan(("b",));ab=N.plan(("a","b"))
    ck((a.cost,b.cost,ab.cost)==(4,4,7));ck(N.plan(("sum",)).cost==8)
    ck(N.plan(("a","b"),max_states=1).status=="HOLD")
    ck(N.plan(("a","b"),disabled=("shared","a_direct")).status=="FAIL")
    # A false operator cannot be synthesized from its insufficient declared ports.
    rejects(lambda:Network(f,[Recipe("blind",("a",),("b",),1,"compute")]))
    def reader(name,labels,record):
        if name=="shared":return None
        return {k:encode(f[k],record,(Q(2,3),Q(-5,7))) for k in labels}
    state,values,order,failed,cost,_=N.resolve(("sum",),{},"r",reader)
    ck(state=="PASS" and failed==("shared",) and cost==9 and values["sum"].value.fractions()==(Q(-1,21),))
    # Previously acquired actual facts survive an unavailable conditional source.
    M=Network(f,[Recipe("a",(),("a",),1,"read"),Recipe("cheap",("a",),("b",),1,"read"),
                 Recipe("backup",(),("b",),4,"read"),Recipe("sum",("a","b"),("sum",),1,"compute")])
    def reader2(name,labels,record):
        if name=="cheap":raise Unavailable(name)
        return {k:encode(f[k],record,(3,5)) for k in labels}
    st,v,op,fl,co,_=M.resolve(("sum",),{},"r",reader2)
    ck(st=="PASS" and op==("a","backup","sum") and fl==("cheap",) and co==6)
    ck(M.plan(("sum",),("a",),("cheap",)).cost==5)
    # Contradictory actual values must not silently become a new graph.
    good={"a":encode(f["a"],"r",(3,5))}
    rejects(lambda:M.apply("backup",good,"r",lambda *args:{"b":encode(f["b"],"other",(3,5))}))
    bad={"a":encode(f["a"],"r",(3,5)),"both":encode(f["both"],"r",(4,5))}
    rejects(lambda:N.validate(bad,"r"))
    rejects(lambda:N.apply("sum",good,"r",reader))
    # Same algebraic view does not imply same available port, cost or permissions.
    eq=views({"x":[(1,)],"alias":[(1,)],"target":[(1,)]})
    E=Network(eq,[Recipe("to_target",("alias",),("target",),1,"compute")])
    ck(E.plan(("target",),("x",)).status=="FAIL" and E.plan(("target",),("alias",)).cost==1)
    # Empty input may produce declared zero, not nonzero.
    zero=views({"zero":[(0,)],"one":[(1,)]})
    Z=Network(zero,[Recipe("zero",(),("zero",),1,"compute")])
    ck(Z.apply("zero",{},"r",lambda *a:None)["zero"].value.fractions()==(0,))
    rejects(lambda:Network(zero,[Recipe("fake",(),("one",),1,"compute")]))
    # A semantic purpose chooses representation, rather than a fixed target label.
    # Current first coordinate vs future first coordinate after world swap.
    f=views({"left":[(1,0)],"right":[(0,1)],"sum":[(1,1)]})
    R=[Recipe("left",(),("left",),2,"read"),Recipe("right",(),("right",),2,"read"),
       Recipe("sum",(),("sum",),1,"read")]
    N=Network(f,R);source=f["left"].source
    swap=View(source,source,((0,1),(1,0)))
    now=compile_purpose(f["left"]);future=compile_purpose(f["left"],{"swap":swap})
    ck((now.rank,future.rank)==(1,2))
    ck(N.plan(now).cost==2 and N.plan(future).cost==3)
    p=N.plan(future)
    ck("sum" in p.order and len(p.order)==2)
    st,got,_,_,co,_=N.resolve(future,{},"p",lambda name,ks,rec:{k:encode(f[k],rec,(2,5)) for k in ks})
    ck(st=="PASS" and co==3)
    z=N.recognize_purpose(future,got,"p")
    ck(future.read.apply(z).fractions()==(2,) and future.read.apply(future.world["swap"].apply(z)).fractions()==(5,))
    ck(N.plan(future,disabled=("left","right")).status=="FAIL")
    rejects(lambda:N.recognize_purpose(future,{"sum":encode(f["sum"],"p",(2,5))},"p"))
    # Independent two-dimensional rank oracle for semantic planning.
    def rank2(a):
        a=tuple(r for r in a if any(r))
        if not a:return 0
        return 2 if any(a[0][0]*r[1]!=a[0][1]*r[0] for r in a) else 1
    semantic_matches=0
    for _ in range(48):
        rr={str(i):[(rng.randrange(-1,2),rng.randrange(-1,2))] for i in range(5)}
        rr["target"]=[(rng.randrange(-1,2),rng.randrange(-1,2))]
        f=views(rr);source=f["target"].source;facts={k:v for k,v in f.items() if k!="target"}
        R=[]
        for j in range(7):
            needs=tuple(rng.sample(tuple(facts),rng.randrange(0,3)))
            gives=tuple(rng.sample(tuple(facts),rng.randrange(1,3)))
            R.append(Recipe(str(j),needs,gives,rng.randrange(1,5),"read"))
        N=Network(facts,R);use_swap=rng.randrange(2)
        S=View(source,source,((0,1),(1,0)))
        P=compile_purpose(f["target"],{"swap":S} if use_swap else {})
        t=rr["target"][0];wanted=(t,t[::-1]) if use_swap else (t,)
        ck(P.rank==rank2(wanted))
        def accept(available):
            rows=tuple(rr[k][0] for k in available)
            return rank2(rows+wanted)==rank2(rows)
        seed=tuple(rng.sample(tuple(facts),rng.randrange(2)))
        disabled=tuple(r.name for r in rng.sample(R,rng.randrange(2)))
        opt=oracle(R,(),seed,disabled,accept)
        p=N.plan(P,seed,disabled)
        ck(p.status==("FAIL" if opt is None else "PASS") and p.cost==opt)
        if opt is not None:
            available=set(seed)
            for k in p.order:
                r=N.recipes[k];ck(k not in disabled and set(r.needs)<=available);available.update(r.gives)
            ck(accept(available))
        semantic_matches+=1
    return {"semantic_oracle_matches":semantic_matches,"semantic_purpose":{"current_rank":1,"future_rank":2,"current_cost":2,"future_cost":3,
                                "future_world_swap_verified":True,"complementary_views_selected":True},
            "random_catalogues":128,"oracle_queries":384,"planner_oracle_comparisons":count,
            "feasible":success,"infeasible":fail,"shared_individual_costs":[4,4],"shared_joint_cost":7,
            "conditional_replan_cost":5,"retained_replan_total":6,"unavailable_shared_total":9,
            "equal_row_named_port_distinguished":True,"budget_hold":True,"negative_controls":6}

def model(unit,distractors=6):
    def row(*pairs):
        x=[0]*8
        for i,c in pairs:x[i]+=c
        return tuple(x)
    rows={f"x{i}":[row((i,1))] for i in range(8)}
    rows.update({"last":[row((7,1))],"change":[row((7,1),(6,-1))],
      "sum_left":[row(*[(i,1) for i in range(4)])],"sum_right":[row(*[(i,1) for i in range(4,8)])],
      "sum8":[row(*[(i,1) for i in range(8)])],"last_first":[row((7,1),(0,-1))]})
    R=[Recipe(f"read{i}",(),(f"x{i}",),2,"read") for i in range(8)]
    R += [Recipe("read_all",(),tuple(f"x{i}" for i in range(8)),13,"read"),
          Recipe("read_left",(),tuple(f"x{i}" for i in range(4)),7,"read"),
          Recipe("read_right",(),tuple(f"x{i}" for i in range(4,8)),7,"read"),
          Recipe("read_tail2",(),("x6","x7"),3,"read"),
          Recipe("last",("x7",),("last",),1,"compute"),
          Recipe("change",("x6","x7"),("change",),1,"compute"),
          Recipe("fuse_short",("x6","x7"),("last","change"),1,"compute"),
          Recipe("sum_left",tuple(f"x{i}" for i in range(4)),("sum_left",),1,"compute"),
          Recipe("sum_right",tuple(f"x{i}" for i in range(4,8)),("sum_right",),1,"compute"),
          Recipe("sum_join",("sum_left","sum_right"),("sum8",),1,"compute"),
          Recipe("sum_direct",tuple(f"x{i}" for i in range(8)),("sum8",),2,"compute"),
          Recipe("last_first",("x0","x7"),("last_first",),1,"compute")]
    # Unrelated materializable views deliberately included as a scaling/control
    # fixture, not inferred sensor capabilities of the five archives.
    for i in range(distractors):
        k=f"other{i}";rows[k]=[row((i%8,1))];R.append(Recipe(k,(),(k,),1,"read"))
    f=views(rows,unit);return Network(f,R)
GOALS={"newest_change":("last","change"),"rolling_four":("last","sum8","last_first","sum_right")}

def timed(fn,reps=3):
    ts=[]
    for _ in range(reps):
        t=perf_counter_ns();res=fn();ts.append(perf_counter_ns()-t)
    return res,int(median(ts))

def planner_bench(reps):
    result={};timing={}
    for d in (0,4,6):
        N=model("u",d)
        for name,goal in GOALS.items():
            p,pt=timed(lambda:N.plan(goal),reps);b,bt=timed(lambda:N.plan(goal,prune=False),reps)
            ck(p.status==b.status=="PASS" and p.cost==b.cost)
            verify_order(N,p,goal,());verify_order(N,b,goal,())
            k=f"{d}:{name}"
            result[k]={"cost":p.cost,"pruned_order":list(p.order),"pruned_states":p.explored,
                       "full_states":b.explored,"cone_recipes":p.cone_size,"all_recipes":b.cone_size}
            timing[k]={"pruned_ns":pt,"unpruned_ns":bt,"speedup":bt/pt}
    return result,timing

def direct(w,name):
    return (w[-1],w[-1]-w[-2]) if name=="newest_change" else (w[-1],sum(w),w[-1]-w[0],sum(w[-4:]))

def archive(spec,cache,reps):
    raw=load_rows(spec,cache);series,unit,cad,_=prepare(spec["id"],raw)
    allw=windows(series,cad)
    # Fixed 16 earliest and 16 latest eligible windows, disjoint.
    ck(len(allw)>=32)
    w=allw[:16]+allw[-16:];N=model(unit);enc={k:compile_encoder(v) for k,v in N.facts.items()}
    result={};timing={}
    for name,goals in GOALS.items():
        p=N.plan(goals);full=N.plan(goals,prune=False)
        ck(p.status=="PASS" and full.cost==p.cost)
        def execute(plan):
            out=[]
            for i,source in enumerate(w):
                record=str(i);got={}
                def read(k,labels,rec):return {v:enc[v](rec,source) for v in labels}
                for k in plan.order:got=N.apply(k,got,record,read)
                out.append(tuple(got[k].value.fractions()[0] for k in goals))
            return tuple(out)
        x,t=timed(lambda:execute(p),reps);y,u=timed(lambda:execute(full),reps);z,v=timed(lambda:tuple(direct(a,name) for a in w),reps)
        ck(x==y==z and len(z)==32)
        result[name]={"matched_records":32,"declared_cost":p.cost,"outputs_sha256":digest([[str(q) for q in a] for a in z])}
        timing[name]={"purpose_execute_ns":t,"full_plan_execute_ns":u,"direct_raw_ns":v}
    return {"archive_windows":len(allw),"selected_windows":32,"tasks":result},timing

def main():
    p=argparse.ArgumentParser();p.add_argument("--cache",type=Path,default=Path(".representation-data"));p.add_argument("--write",action="store_true");a=p.parse_args()
    result={"schema":"PDRC-0.1","algebra":algebra(),"datasets":{}}
    reps=3 if a.write else 1
    result["planner"],times=planner_bench(reps);timing={"python":platform.python_version(),"scope":"median 3 local runs; equal cost exact forward-search objective, archive execution separately timed against raw direct readout; costs declared synthetic units, not seconds","planner":times,"datasets":{}}
    for spec in json.loads(MANIFEST.read_text()):
        result["datasets"][spec["id"]],timing["datasets"][spec["id"]]=archive(spec,a.cache,reps)
        print(spec["id"],"64 matched task outputs",flush=True)
    if a.write:
        CERT.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");BENCH.write_text(json.dumps(timing,sort_keys=True,indent=2)+"\n")
    else:ck(result==json.loads(CERT.read_text()),"frozen PDRC certificate mismatch")
    print("PDRC exact replay PASS",digest(result),flush=True)
if __name__=="__main__":main()
