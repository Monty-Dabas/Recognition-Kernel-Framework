"""Local diagnostic: exact matched outputs; cost/compile separated, no timing gate."""
import argparse
import json
import platform
import statistics
import time
from fractions import Fraction as Q
from .adaptive_nonlinear import compile_adaptive, compile_memory
from .adaptive_nonlinear_replay import system, var, plus, scale, evaluate
from .nonlinear import compile_exact


def timing(methods,repeats):
    wanted=next(iter(methods.values()))()
    records={k:[] for k in methods}
    keys=list(methods)
    for i in range(repeats):
        for k in keys[i%len(keys):]+keys[:i%len(keys)]:
            start=time.perf_counter_ns();out=methods[k]();end=time.perf_counter_ns()
            if out!=wanted:
                raise AssertionError(k)
            records[k].append((end-start)/1e6)
    return {k:round(statistics.median(v),3) for k,v in records.items()}


def timed(fn):
    t=time.perf_counter_ns();p=fn()
    return p,round((time.perf_counter_ns()-t)/1e6,3)


def fixed_known_subset(m,steps,repeats):
    n=2*m;features,actions=system(m,False)
    # Embed a narrow action into a model whose other declared action accesses every mode.
    local=[var(n,i) for i in range(m)]
    for i in range(m):
        target=plus(features[0],features[1]) if i==0 else scale(features[i],1 if i==1 else -1)
        local.append(plus(target,scale(var(n,i,2),-1)))
    actions["local"]=tuple(local)
    old,oc=timed(lambda: compile_exact(n,[features[0]],actions,2))
    adaptive,ac=timed(lambda: compile_adaptive(n,[features[0]],actions,2))
    memory,mc=timed(lambda: compile_memory(adaptive,labels=["local"]))
    reduced,rc=timed(lambda: compile_exact(n,[features[0]],{"local":actions["local"]},2))
    initial=tuple(Q(i+1,3) for i in range(n))

    def direct_full():
        x=initial[:m];y=initial[m:];x2=tuple(v*v for v in x);out=[]
        for _ in range(steps):
            p=tuple(a+b for a,b in zip(y,x2,strict=True))
            y=(p[0]+p[1]-x2[0],y[1])+tuple(-p[j]-x2[j] for j in range(2,m))
            out.append(y[0]+x2[0])
        return out

    def specialized():
        a=evaluate(features[0],initial);b=evaluate(features[1],initial);out=[]
        for _ in range(steps):
            a+=b;out.append(a)
        return out

    def generic(plan):
        z=plan.encode(initial);out=[]
        for _ in range(steps):
            z=plan.advance(z,"local");out.append(plan.read(z)[0])
        return out

    def v02():
        b=adaptive.encode(initial,len(adaptive.layers)-1)
        z=memory.encode(b.values);out=[]
        for _ in range(steps):
            z=memory.advance(z,"local");out.append(z[0])
        return out

    med=timing({"direct_full":direct_full,"v01_all_actions":lambda:generic(old),
                "v01_local_only":lambda:generic(reduced),
                "v02_intrinsic_memory":v02,"conventional_specialized":specialized},repeats)
    return {"physical_variables":n,"global_rank":old.rank,
            "known_local_rank":memory.cut_width+memory.memory_rank,
            "v01_local_rank":reduced.rank,"steps":steps,"repetitions":repeats,
            "compile_ms":{"v01_global":oc,"v02_global":ac,"v02_local_memory":mc,"v01_local":rc},
            "median_replay_ms":med,"matched_outputs_per_arm":steps*repeats}


def adaptive_policy(m,steps,repeats):
    n=2*m;features,actions=system(m,False)
    plan=compile_adaptive(n,[features[0]],actions,2)
    initial=tuple(Q(i+1,3) for i in range(n))
    # Shared exact sensor oracle, precomputed outside every timed method.
    # Only the explicitly requested reading is accessed by each policy.
    source=tuple(evaluate(f,initial) for f in features)
    offer=dict(plan.basis[1])

    recipe,compile_ms=timed(lambda:plan.compile_repair(0,1,[(offer,1)]))

    def adaptive(cached):
        b=plan.encode(initial,0);out=[]
        for t in range(steps):
            ticket=plan.bind_repair(b,recipe) if cached else plan.plan_repair(b,1,[(offer,1)])
            if ticket.chosen!=(0,):
                raise AssertionError("unexpected measurement plan")
            b=plan.complete_repair(b,ticket,(source[(t+1)%m],))
            b=plan.advance(b,"forward");out.append(plan.read(b)[0])
            if b.depth!=0:
                raise AssertionError("unexpected retained horizon")
        return out

    def manual():
        visible=source[0];out=[]
        for t in range(steps):
            visible=source[(t+1)%m];out.append(visible)
        return out

    med=timing({"v02_dynamic":lambda:adaptive(False),"v02_cached_recipe":lambda:adaptive(True),"conventional_same_observation_policy":manual},repeats)
    return {"physical_variables":n,"global_rank":plan.rank,"maximum_retained_features":2,
            "initial_visible_acquisition":1,"fresh_acquisitions_per_arm":steps,
            "steps":steps,"repetitions":repeats,"recipe_compile_ms":compile_ms,"median_replay_ms":med,
            "matched_outputs_per_arm":steps*repeats,
            "note":"observer receives only declared requested reading; source oracle generation excluded from both"}


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--steps",type=int,default=1000)
    p.add_argument("--repeats",type=int,default=5);a=p.parse_args()
    if a.steps<1 or a.repeats<1:
        raise ValueError("positive benchmark counts")
    print(json.dumps({"python":platform.python_version(),
                      "scope":"local synthetic rational replay; no energy/field claim",
                      "known_action_subset":[fixed_known_subset(m,a.steps,a.repeats)
                                             for m in (8,16,32)],
                      "adaptive_same_policy":[adaptive_policy(m,a.steps,a.repeats)
                                              for m in (8,16,32)]},indent=2,sort_keys=True))
