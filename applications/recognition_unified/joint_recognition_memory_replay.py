"""NRLE v0.3 exact joint-recognition memory, restoration and frozen-service replay."""
from fractions import Fraction as Q
from itertools import combinations,product
import argparse, hashlib, json, platform
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import numpy as np
from recognition_learning_replay import split,digest
from adaptive_recognition_learning import fit_menu, encode, leaves, pick, learn, forest_predictions
from adaptive_recognition_learning_replay import forest
from joint_recognition_memory import (JointSchema,JointMemory,layout,signature_for,compiled_scores,
    predict_compiled,predict_direct,signed_defect,restore)

HERE=Path(__file__).resolve().parent
CERT=HERE/"joint_recognition_memory_certificate.json"
BENCH=HERE/"joint_recognition_memory_benchmark.json"


def check(v):
    if not v:raise AssertionError("joint recognition check failed")
    return 1


def direct_counts(ends,records,c):
    out=[[0]*c for _ in range(ends[-1])]
    for s,y in records:
        for i in s:out[i][y]+=1
    return tuple(map(tuple,out))


def rank_dense(a):
    a=[list(map(Q,r)) for r in a];r=0
    for j in range(len(a[0])):
        p=next((i for i in range(r,len(a)) if a[i][j]),None)
        if p is None:continue
        a[r],a[p]=a[p],a[r];v=a[r][j]
        a[r]=[x/v for x in a[r]]
        for i in range(r+1,len(a)):
            v=a[i][j]
            if v:a[i]=[x-v*y for x,y in zip(a[i],a[r])]
        r+=1
        if r==len(a):break
    return r


def algebra():
    n=0;ends=(2,4,6);all_s=tuple(product(range(2),range(2,4),range(4,6)))
    # Every nonempty support in the 2x2x2 routing cube.
    for mask in range(1,256):
        support=tuple(s for j,s in enumerate(all_s) if mask>>j&1)
        schema=JointSchema(ends,support);n+=schema.certify()
        matrix=[[int(i in s) for s in support] for i in range(6)]
        n+=check(schema.rank==rank_dense(matrix))
        # Verify curvature zero/nonzero in the actual ordered bank.
        basis=[]
        for i in schema.bank:
            e,k=signed_defect(matrix[i],basis)
            n+=check(k>0);basis.append(matrix[i])
            n+=check(all(sum(a*b for a,b in zip(e,v))==0 for v in basis[:-1]))
            # One-return exact derived pool; energy law on active plane.
            x,y=restore(e,1,[Q(0)]*len(e))
            n+=check(x*x+sum(v*v for v in y)==1/(1+k))
            n+=check(4*((1-x)**2+sum(v*v for v in y))==4*k/(1+k))
            xr,yr=restore(tuple(-v for v in e),1,[Q(0)]*len(e))
            n+=check(xr==x and yr==tuple(-v for v in y))
        for row in matrix:
            n+=check(signed_defect(row,basis)[1]==0)
        records=[(s,(j%2)) for j,s in enumerate(support)]
        m=JointMemory(schema,2);a=JointMemory(schema,2);b=JointMemory(schema,2)
        for j,(s,y) in enumerate(records):
            m.learn(s,y);(a if j%2 else b).learn(s,y)
        counts=direct_counts(ends,records,2)
        n+=check(m.counts()==counts==a.merge(b).counts())
        compiled=compiled_scores(counts)
        for s in all_s:
            n+=check(predict_compiled(s,compiled)==predict_direct(s,counts))
        # Growth does not require lost historical joint atom counts.
        unknown=next((s for s in all_s if s not in schema.members),None)
        if unknown:
            try:m.learn(unknown,1)
            except ValueError:n+=1
            else:raise AssertionError("outside supported updates silently accepted")
            m2=m.extend_support([unknown]);n+=check(m2.counts()==counts)
            n+=check(schema.rank<=m2.schema.rank<=schema.rank+1)
            m2.learn(unknown,1)
            n+=check(m2.counts()==direct_counts(ends,records+[(unknown,1)],2))
    # Three coincident partitions: row rank is two, not six.
    schema=JointSchema(ends,[(0,2,4),(1,3,5)])
    n+=check(schema.rank==2)
    try:JointMemory(schema,2).merge(JointMemory(JointSchema(ends,schema.support,"different-routing"),2))
    except ValueError:n+=1
    else:raise AssertionError("different routing tags merged")
    # Flat direction leaves both components unchanged; complementary fixed component preserved.
    n+=check(restore([0,0],2,[3,4])==(2,(3,4)))
    n+=check(restore([1,0],0,[0,7])==(0,(0,7)))
    return {"checks":n,"support_schemas":255,"signed_curvature_and_reversal":"pass","support_growth":"pass"}


def timed(fn,repeats=5):
    times=[];out=None
    for _ in range(repeats):
        t=perf_counter_ns();out=fn();times.append(perf_counter_ns()-t)
    return out,int(median(times))


def conventional_integer(sigs,counts):
    """Independent common-denominator exact baseline, includes its own compile."""
    from math import lcm
    d=lcm(*(sum(row)+len(row) for row in counts));k=len(sigs[0])
    w=[[(a+1)*(d//(sum(row)+len(row))) for a in row] for row in counts]
    return [tuple(Q(sum(w[i][j] for i in s),d*k) for j in range(len(counts[0]))) for s in sigs]


def replay(benchmark):
    import sklearn
    from sklearn.datasets import load_iris,load_wine,load_breast_cancer,load_digits
    old=json.loads((HERE/"adaptive_recognition_learning_certificate.json").read_text())
    results={};measure={}
    for name,loader in (("iris",load_iris),("wine",load_wine),("breast_cancer",load_breast_cancer),("digits",load_digits)):
        x,raw=loader(return_X_y=True);y=list(map(int,raw));c=len(set(y))
        fit,dev,test=split(y);train=fit+dev
        # Use exactly the existing v0.2 service and split; heldout labels masked.
        fit_set=set(fit);train_set=set(train);fy=[z if i in fit_set else 0 for i,z in enumerate(y)]
        ty=[z if i in train_set else 0 for i,z in enumerate(y)]
        check(digest(x,y)==old["datasets"][name]["data_sha256"])
        menu=fit_menu(x,fy,fit);b=encode(x,menu)
        check(hashlib.sha256(json.dumps(menu,separators=(",",":")).encode()).hexdigest()==old["datasets"][name]["menu_sha256"])
        trees,_=forest(b,ty,c,train,False)
        ends,maps=layout(trees)
        tr=[signature_for(trees,maps,b[i]) for i in train]
        ts=[signature_for(trees,maps,b[i]) for i in test]
        def topology(t):
            return None if t.cut is None else (t.cut,topology(t.yes),topology(t.no))
        tag=hashlib.sha256(json.dumps([menu,[topology(t) for t in trees]],separators=(",",":")).encode()).hexdigest()
        schema,compile_ns=timed(lambda:JointSchema(ends,tr,tag),3)
        rank_checks=schema.certify()
        records=list(zip(tr,[y[i] for i in train]))
        def fit_joint():
            m=JointMemory(schema,c)
            for s,label in records:m.learn(s,label)
            return m
        m,ingest_ns=timed(fit_joint,3)
        counts,decode_ns=timed(m.counts,3)
        reference=tuple(tuple(n.counts) for t in trees for n in leaves(t))
        check(counts==reference==direct_counts(ends,records,c))
        direct,old_query_ns=timed(lambda:forest_predictions(trees,b,test),3)
        compiled,score_compile_ns=timed(lambda:compiled_scores(counts),3)
        fast,fast_ns=timed(lambda:[predict_compiled(s,compiled) for s in ts],5)
        conventional,conventional_ns=timed(lambda:conventional_integer(ts,reference),5)
        def route_test():return [signature_for(trees,maps,b[i]) for i in test]
        _,route_ns=timed(route_test,5)
        full_fast,full_fast_ns=timed(lambda:[predict_compiled(s,compiled) for s in route_test()],5)
        full_conventional,full_conventional_ns=timed(lambda:conventional_integer(route_test(),reference),5)
        check(direct==fast==conventional==full_fast==full_conventional)
        correct=sum(pick(p)==y[i] for p,i in zip(fast,test))
        check(correct==old["datasets"][name]["ensemble"]["correct"])
        check(len(reference)*c==old["datasets"][name]["all_tree_leaf_slots"])
        # Exact update admission on old support and one real unseen signature.
        novel=next((j for j,s in enumerate(ts) if s not in schema.members),None)
        extended=None
        if novel is not None:
            s=ts[novel]
            try:m.learn(s,y[test[novel]])
            except ValueError:pass
            else:raise AssertionError("new support must be declared before update")
            t=perf_counter_ns();grown=m.extend_support([s]);expansion_ns=perf_counter_ns()-t
            check(grown.counts()==counts)
            grown.learn(s,y[test[novel]])
            check(grown.counts()==direct_counts(ends,records+[(s,y[test[novel]])],c))
            extended={"rank_after":grown.schema.rank,"old_rank":schema.rank,"record_index":test[novel],"counts_match":True}
        else:expansion_ns=None
        # Metadata cost measured in coefficient slots, not claimed RAM savings.
        results[name]={"correct":correct,"n":len(test),"classes":c,"observed_routing_signatures":len(schema.support),
            "leaf_queries":len(reference),"joint_rank":schema.rank,"routing_contract_sha256":tag,"rank_witness_checks":rank_checks,
            "independent_frozen_count_slots":len(reference)*c,"signature_histogram_slots":len(schema.support)*c,
            "joint_minimum_count_slots":schema.rank*c,
            "echelon_nonzero_coefficients":sum(len(r) for r in schema.echelon),
            "decoder_nonzero_terms":sum(len(r) for r in schema.terms),
            "matched_exact_vectors":len(test),"matched_leaf_count_coordinates":len(reference)*c,
            "new_signature_predictions":sum(s not in schema.members for s in ts),
            "explicit_new_signature_update":extended,"compiled_integer_denominator_bits":compiled[0].bit_length()}
        if benchmark:
            import pickle
            measure[name]={"pickle_direct_counts_bytes":len(pickle.dumps(reference,protocol=5)),
                           "pickle_cold_joint_state_and_support_bytes":len(pickle.dumps((schema.tag,schema.ends,schema.support,m.state),protocol=5)),
                           "pickle_materialized_joint_schema_and_state_bytes":len(pickle.dumps(m,protocol=5)),
                           "route_ns":route_ns,"integer_route_and_cached_query_ns":full_fast_ns,
                           "conventional_integer_route_compile_query_ns":full_conventional_ns,
                           "rank_compile_ns":compile_ns,"joint_ingest_ns":ingest_ns,"leaf_decode_ns":decode_ns,
                           "old_v0_2_route_and_fraction_ns":old_query_ns,"integer_cache_compile_ns":score_compile_ns,
                           "integer_cached_signature_query_ns":fast_ns,"conventional_integer_compile_and_query_ns":conventional_ns,
                           "support_extension_ns":expansion_ns}
    return {"schema":"NRLE-0.3","sklearn":sklearn.__version__,"prior_certificate_sha256":hashlib.sha256((HERE/"adaptive_recognition_learning_certificate.json").read_bytes()).hexdigest(),
            "algebra":algebra(),"datasets":results}, {"platform":platform.platform(),"python":platform.python_version(),
            "timing_note":"Median paired local timings, cache and route/query costs distinct; cached signatures are same feature routes not precomputed predictions.","datasets":measure}


def main():
    parser=argparse.ArgumentParser();parser.add_argument("--write",action="store_true");parser.add_argument("--benchmark",action="store_true");a=parser.parse_args()
    result,bench=replay(a.benchmark)
    if a.write:
        CERT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        if a.benchmark:BENCH.write_text(json.dumps(bench,indent=2,sort_keys=True)+"\n")
    else:check(json.loads(CERT.read_text())==result)
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
