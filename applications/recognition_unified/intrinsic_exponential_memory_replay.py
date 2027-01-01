"""Source-pinned exact memory floor, joint uncertainty and real-data replay."""
import argparse,hashlib,json,platform,zlib
from itertools import product
from fractions import Fraction as Q
from pathlib import Path
from time import perf_counter_ns
from statistics import median
from math import gcd
import numpy as np
from intrinsic_exponential_memory import *
from native_exponential_learning import update_leaves,predict
from native_exponential_learning_replay import sha,sgd,ck
from native_curvature_learning import fit_curvature_tree
from adaptive_recognition_learning import fit_menu,encode,leaves,probs,pick,signature
from joint_recognition_memory import layout,signature_for
from recognition_learning_replay import split,digest
HERE=Path(__file__).resolve().parent
CERT=HERE/"intrinsic_exponential_memory_certificate.json"
BENCH=HERE/"intrinsic_exponential_memory_benchmark.json"
HORIZONS=(0,2,4,8,16,32)

def algebra():
    n=0
    for c in (2,3):
        for m in range(7):
            seen=set()
            for word in product(range(c),repeat=m):
                p=pack_word(word,c)
                n+=ck(unpack_word(p,c,m)==word)
                seen.add(p)
                for a,b in ((1,2),(2,3),(3,4),(2,5)):
                    block=make_block(word,c,a,b)
                    n+=ck(recover_word(block,m,a,b)==word)
                    # Noncanonical block cannot slip through: unit scalar
                    # seed w after reconstruction checked by replay.
                    n+=ck(make_block(recover_word(block,m,a,b),c,a,b)==block)
            n+=ck(len(seen)==c**m and 2**payload_bits(c,m)>=len(seen))
            if m:n+=ck(2**(payload_bits(c,m)-1)<len(seen))
    # Two trees with crossing partitions. For every label word and horizon,
    # compare exact all-completions gate against exhaustive completions.
    initial=((Q(1,2),Q(1,2)),(Q(2,3),Q(1,3)),(Q(1,3),Q(2,3)),(Q(1,4),Q(3,4)))
    schedule=((0,2),(1,2),(0,3),(1,3),(0,2))
    pos=positions(schedule,4)
    n+=ck(decode_schedule(encode_schedule(schedule,(2,4)),(2,4),len(schedule))==schedule)
    for labels in product(range(2),repeat=len(schedule)):
        full=update_leaves(initial,tuple(zip(schedule,labels)))
        for h in range(4):
            ids=joint_indices(pos,h);known=decode_joint(encode_joint(labels,pos,2,h),pos,2,h)
            n+=ck(known=={j:labels[j] for j in ids})
            bank=incomplete_bank(initial,pos,known)
            local=incomplete_bank(initial,pos,dict(enumerate(labels)),local_h=h)
            ot=OnlineTail(4,2,h)
            for s,k in zip(schedule,labels):ot.learn(s,k)
            clone=OnlineTail.deserialize(ot.serialize(),4,2,h)
            n+=ck(ot.bank(initial)==clone.bank(initial))
            # every possible missing assignment: actual attainable extreme
            missing=tuple(j for j in range(len(labels)) if j not in known)
            completions=[]
            for extra in product(range(2),repeat=len(missing)):
                fill=dict(known);fill.update(zip(missing,extra))
                completions.append(update_leaves(initial,tuple(zip(schedule,[fill[j] for j in range(len(labels))]))))
            for s in product((0,1),(2,3)):
                lo,rho=query_bound(s,bank);exact=predict(s,full)
                n+=ck(all(x<=v<=x+rho for x,v in zip(lo,exact)))
                n+=ck(rho<=query_bound(s,local)[1]<=query_bound(s,ot.bank(initial))[1])
                plan=demand_plan(s,initial,pos)
                d,asked,rem=demand_recognize(plan,lambda j:labels[j])
                n+=ck(d==pick(exact) and all(j in {k for k,_ in plan[1]} for j in asked))
                d0,asked0,rem0=demand_recognize(plan,lambda j:labels[j],budget=0)
                n+=ck(not asked0 and (d0 is None or d0==pick(exact)))
                allp=[predict(s,z) for z in completions]
                choices={pick(v) for v in allp}
                want=next(iter(choices)) if len(choices)==1 else None
                n+=ck(certified_decision(lo,rho)==want and integer_gate(s,compile_integer_bank(bank))==want
                      and row_integer_gate(s,compile_row_bank(bank))==want)
                for j in range(2):
                    n+=ck(min(v[j] for v in allp)==lo[j] and max(v[j] for v in allp)==lo[j]+rho)
    # No fixed finite horizon gives all exact decisions for arbitrary known
    # p and histories: tie/near-tie ambiguity when unresolved mass is positive.
    n+=ck(certified_decision((Q(1,4),Q(1,4)),Q(1,2)) is None)
    n+=ck(certified_decision((Q(1,2),Q(0)),Q(1,2))==0)
    n+=ck(certified_decision((Q(0),Q(1,2)),Q(1,2)) is None)
    # For r=3/4 the two scalar maps cover [0,1] with interior overlap.
    # Pick suffix backwards so 1/2 lies strictly inside its image of [0,1].
    # Long all-zero/all-one prefixes with the same length reach opposite
    # sides of the threshold despite identical retained suffix.
    r=Q(3,4);p=(Q(1,2),Q(1,2))
    for h in range(33):
        x=Q(1,2);rev=[]
        for _ in range(h):
            k=0 if x<r else 1
            x=(x-(1-r)*k)/r
            ck(0<x<1);rev.append(k)
        suffix=tuple(reversed(rev));m=0
        while not r**m/2<min(x,1-x):m+=1
        z=make_block((0,)*m+suffix,2).apply(p)
        w=make_block((1,)*m+suffix,2).apply(p)
        n+=ck(pick(z)!=pick(w))
    # Reversal, disconnected information, malformed payloads and routes.
    n+=ck(make_block((0,1),2)!=make_block((1,0),2))
    for f in (lambda:unpack_word(b"\xff",3,1),lambda:recover_word(Block(3,4,(0,0,1)),2),
              lambda:certified_decision((Q(1),Q(1)),Q(0)),lambda:OnlineTail.deserialize(b"\xff",1,2,1)):
        try:f()
        except ValueError:n+=1
        else:raise AssertionError("invalid input accepted")
    return n

def timed(fn,reps):
    ts=[]
    for _ in range(reps):
        t=perf_counter_ns();out=fn();ts.append(perf_counter_ns()-t)
    return out,int(median(ts))

def force(low):
    return max(range(len(low)),key=lambda j:(low[j],-j))

def report(bank,tests,exact):
    passed=wrong=forced_wrong=0;max_mass=Q(0);total=Q(0)
    for s,p in zip(tests,exact):
        lo,rho=query_bound(s,bank);total+=rho;max_mass=max(max_mass,rho)
        ck(all(x<=v<=x+rho for x,v in zip(lo,p)))
        got=certified_decision(lo,rho);want=pick(p)
        if got is not None:passed+=1;wrong+=int(got!=want)
        forced_wrong+=int(force(lo)!=want)
    ck(wrong==0)
    return {"pass":passed,"hold":len(tests)-passed,"wrong_certified":wrong,
            "uncertified_forced_disagreement":forced_wrong,
            "mean_unknown_mass":str(total/len(tests)),"max_unknown_mass":str(max_mass)}

def trial(x,y,name,reps):
    old=json.loads((HERE/"native_exponential_learning_certificate.json").read_text())["datasets"][name]
    fit,dev,test=split(y,20270101);c=len(set(y));fs=set(fit)
    fy=[v if i in fs else 0 for i,v in enumerate(y)]
    menu=fit_menu(x,fy,fit);b=encode(x,menu)
    trees=[fit_curvature_tree(b,fy,c,fit,seed=20270101+j,depth=13,min_leaf=2,
           mtry=None if j==0 else 48)[0] for j in range(25)]
    ends,maps=layout(trees);initial=tuple(probs(n.counts) for t in trees for n in leaves(t))
    schedule=tuple(signature_for(trees,maps,b[i]) for i in dev)
    labels=tuple(y[i] for i in dev);tests=tuple(signature_for(trees,maps,b[i]) for i in test)
    events=tuple(zip(schedule,labels));L=len(initial)
    full,tfull=timed(lambda:update_leaves(initial,events),reps)
    exact=tuple(predict(s,full) for s in tests)
    ck(sha([[str(v) for v in p] for p in exact])==old["probability_sha256"])
    ck(sha([signature(t) for t in trees])==old["routing_sha256"])
    ck(digest(x,y)==old["data_sha256"])
    # Exact self-contained leaf word format vs conventional exact and floats.
    words=route_words(schedule,labels,L,c)
    packed,tpack=timed(lambda:encode_leaf_words(words,c),reps)
    restored,tread=timed(lambda:tuple(make_block(g,c).apply(p) for g,p in zip(decode_leaf_words(packed,L,c),initial)),reps)
    ck(restored==full)
    qbank,tqpack=timed(lambda:encode_probability_bank(full),reps)
    qread,tqread=timed(lambda:decode_probability_bank(qbank,L,c),reps)
    ck(qread==full)
    recovered=tuple(recover_word(make_block(g,c),len(g)) for g in words)
    ck(recovered==words)
    # Reconstruct the global word by observing only the first tree's endpoint
    # probabilities (given prior, schedule and leaf visits).
    k=0;recovered_first=[]
    for i in range(ends[0]):
        m=len(words[i]);D=4**m;A=3**m
        w=tuple(D*v-A*p for v,p in zip(full[i],initial[i]))
        ck(all(x.denominator==1 for x in w))
        recovered_first.append(iter(recover_word(Block(A,D,tuple(map(int,w))),m)))
    got=tuple(next(recovered_first[s[0]]) for s in schedule);ck(got==labels)
    global_payload=pack_word(labels,c);schedule_payload=encode_schedule(schedule,ends)
    ck(decode_schedule(schedule_payload,ends,len(labels))==schedule)
    ck(unpack_word(global_payload,c,len(labels))==labels)
    pos=positions(schedule,L)
    # Plan encoder and lengths are accounted separately; no hidden route data.
    raw_schedule=len(labels)*len(ends)*4
    outcome={"rows":len(y),"classes":c,"leaves":L,"fit":len(fit),"dev":len(dev),"test":len(test),
        "event_visits":sum(map(len,words)),"probability_sha256":old["probability_sha256"],
        "v05_exact_matches":len(test),"v05_leaf_matches":L,"fixed_plan_min_label_bits":payload_bits(c,len(labels)),
        "exact_serial_bytes":{"packed_leaf_words":len(packed),
           "conventional_exact_probability":len(qbank),
           "conventional_float64_probability":8*L*c,"global_label_payload":len(global_payload),
           "global_label_byte_baseline":len(labels),"schedule":len(schedule_payload),
           "schedule_uint32_baseline":raw_schedule,
           "global_self_contained":len(schedule_payload)+len(global_payload)},
        "horizons":{}}
    # zlib is a strong general compression baseline. Byte sizes may depend on
    # implementation/version, hence measurements, not portable certificate.
    zp=zlib.compress(packed);zq=zlib.compress(qbank)
    ck(zlib.decompress(zp)==packed and zlib.decompress(zq)==qbank)
    fc,tfc=timed(lambda:compile_integer_bank(tuple((p,Q(0)) for p in full)),reps)
    direct,tdir=timed(lambda:[exact_integer_argmax(s,fc) for s in tests],reps)
    ck(direct==[pick(p) for p in exact])
    fr,tfr=timed(lambda:compile_row_bank(tuple((p,Q(0)) for p in full)),reps)
    directrow,tdr=timed(lambda:[row_integer_gate(s,fr,exact=True) for s in tests],reps)
    ck(directrow==direct)
    timing={"full_row_cache_bytes":row_cache_bytes(fr),"full_row_compile_ns":tfr,
            "exact_row_argmax_ns":tdr,"zlib_version":zlib.ZLIB_RUNTIME_VERSION,"packed_leaf_words_zlib_bytes":len(zp),
            "conventional_exact_probability_zlib_bytes":len(zq),
            "full_compiled_cache_bytes":compiled_bytes(fc),
            "full_compile_ns":tfc,"exact_integer_argmax_ns":tdir,"full_update_ns":tfull,"leaf_word_encode_ns":tpack,"leaf_word_decode_and_rebuild_ns":tread,
            "exact_probability_encode_ns":tqpack,"exact_probability_decode_ns":tqread,"horizons":{}}
    for h in HORIZONS:
        ids=joint_indices(pos,h);payload=encode_joint(labels,pos,c,h)
        known=decode_joint(payload,pos,c,h)
        joint,tjoint=timed(lambda:incomplete_bank(initial,pos,known),reps)
        local,tlocal=timed(lambda:incomplete_bank(initial,pos,dict(enumerate(labels)),local_h=h),reps)
        def online():
            o=OnlineTail(L,c,h)
            for s,k in events:o.learn(s,k)
            return o
        o,tonline=timed(online,reps);onbank,tonread=timed(lambda:o.bank(initial),reps)
        state=o.serialize();ck(OnlineTail.deserialize(state,L,c,h).bank(initial)==onbank)
        j=report(joint,tests,exact);l=report(local,tests,exact);q=report(onbank,tests,exact)
        jc,tjc=timed(lambda:compile_integer_bank(joint),reps)
        lc,tlc=timed(lambda:compile_integer_bank(local),reps)
        oc,toc=timed(lambda:compile_integer_bank(onbank),reps)
        jd,tj=timed(lambda:[integer_gate(s,jc) for s in tests],reps)
        ld,tl=timed(lambda:[integer_gate(s,lc) for s in tests],reps)
        od,tq=timed(lambda:[integer_gate(s,oc) for s in tests],reps)
        for ds,bank in ((jd,joint),(ld,local),(od,onbank)):
            ck(ds==[certified_decision(*query_bound(s,bank)) for s in tests])
        jr,tjr=timed(lambda:compile_row_bank(joint),reps)
        rd,trd=timed(lambda:[row_integer_gate(s,jr) for s in tests],reps)
        ck(rd==jd)
        frac_decisions,tfrac=timed(lambda:[certified_decision(*query_bound(s,joint)) for s in tests],reps)
        ck(frac_decisions==jd)
        ck(j["pass"]>=l["pass"]>=q["pass"])
        ck(all(r[1]<=s[1]<=t[1] for r,s,t in zip(joint,local,onbank)))
        outcome["horizons"][str(h)]={"known_events":len(ids),"joint_label_bytes":len(payload),
            "joint_plus_routing_bytes":len(payload)+len(schedule_payload),
            "local_retained_visits":sum(min(h,len(g)) for g in words),
            "online_fixed_state_bytes":len(state),"joint":j,"local_plan":l,"online_no_archive":q}
        timing["horizons"][str(h)]={"joint_compile_ns":tjoint,"local_plan_compile_ns":tlocal,
            "online_update_ns":tonline,"online_compile_ns":tonread,"joint_integer_compile_ns":tjc,"local_integer_compile_ns":tlc,"online_integer_compile_ns":toc,
            "joint_compiled_cache_bytes":compiled_bytes(jc),"joint_row_cache_bytes":row_cache_bytes(jr),
            "joint_row_compile_ns":tjr,"joint_row_query_ns":trd,"online_compiled_cache_bytes":compiled_bytes(oc),
            "joint_fraction_query_ns":tfrac,"joint_query_ns":tj,
            "local_plan_query_ns":tl,"online_query_ns":tq}
    plans,tplan=timed(lambda:[demand_plan(s,initial,pos) for s in tests],reps)
    mass,tmass=timed(lambda:[demand_recognize(p,lambda j:labels[j]) for p in plans],reps)
    recent,trecent=timed(lambda:[demand_recognize(p,lambda j:labels[j],recent=True) for p in plans],reps)
    budgeted,tbudget=timed(lambda:[demand_recognize(p,lambda j:labels[j],budget=8) for p in plans],reps)
    ck([v[0] for v in mass]==[pick(p) for p in exact]==[v[0] for v in recent])
    ck(all(v[0] is None or v[0]==pick(p) for v,p in zip(budgeted,exact)))
    # Independent sum of actual labels over integer weights must reconstruct
    # each exact v0.5 probability vector. Top-k weight optimality is verified
    # by comparing total unread mass to every chronological prefix.
    for plan,p in zip(plans,exact):
        lo,weights,D=plan;z=list(lo)
        recent_weights=sorted(weights,reverse=True);u=v=0
        for (j,w),(_,q) in zip(weights,recent_weights):
            z[labels[j]]+=w;u+=w;v+=q;ck(u>=v)
        ck(tuple(Q(t,D) for t in z)==p)
    def acquisition(rows):
        return {"pass":sum(v[0] is not None for v in rows),"hold":sum(v[0] is None for v in rows),
                "total_label_reads":sum(len(v[1]) for v in rows),"max_reads":max(len(v[1]) for v in rows),
                "distinct_event_ids":len({j for v in rows for j in v[1]})}
    outcome["demand_driven"]={"full_relevant_event_reads":sum(len(p[1]) for p in plans),
        "mass_order":acquisition(mass),"recent_order":acquisition(recent),"budget_8":acquisition(budgeted)}
    timing["demand_driven"]={"plan_ns":tplan,"mass_gate_ns":tmass,"recent_gate_ns":trecent,"budget_8_gate_ns":tbudget}
    return outcome,timing

def main():
    import sklearn
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    parser=argparse.ArgumentParser();parser.add_argument("--write",action="store_true");args=parser.parse_args()
    result={"schema":"NRLE-0.6","sklearn":sklearn.__version__,"algebra_checks":algebra(),
            "v05_certificate_sha256":hashlib.sha256((HERE/"native_exponential_learning_certificate.json").read_bytes()).hexdigest(),
            "datasets":{}}
    timing={"python":platform.python_version(),"platform":platform.platform(),
            "scope":"local medians 3; encoding, reconstruction, compile, query separated; no timing correctness gate",
            "datasets":{}}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        x,y=loader(return_X_y=True);r,t=trial(x,list(map(int,y)),name,3 if args.write else 1)
        result["datasets"][name]=r;timing["datasets"][name]=t
        print(name,r["exact_serial_bytes"],[(h,z["joint"]["pass"],z["online_no_archive"]["pass"],z["known_events"]) for h,z in r["horizons"].items()],flush=True)
    if args.write:
        CERT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        BENCH.write_text(json.dumps(timing,indent=2,sort_keys=True)+"\n")
    else:ck(result==json.loads(CERT.read_text()))
    print("exact replay PASS",result["algebra_checks"],flush=True)
if __name__=="__main__":main()
