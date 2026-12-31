"""Independent finite exact replay for RSE v0.2 modular grids."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import json
from .grid import compile_pair, fold, energy, interval_rank, select_pair, scale_gate

CHECKS=0


def check(ok,message):
    global CHECKS
    CHECKS+=1
    if not ok:
        raise RuntimeError(message)


def direct_rank(indices,m,n):
    """Independent dense rational elimination of full stacked residue rows."""
    a=[[F(i%k==r) for i in indices] for k in (m,n) for r in range(k)]
    rank=0
    for j in range(len(indices)):
        p=next((p for p in range(rank,len(a)) if a[p][j]),None)
        if p is None:
            continue
        a[rank],a[p]=a[p],a[rank]
        for k in range(rank+1,len(a)):
            z=a[k][j]/a[rank][j]
            a[k]=[u-z*v for u,v in zip(a[k],a[rank])]
        rank+=1
    return rank


def cross_energy(values,m):
    """Pair expansion, with signed collisions, independent of folding."""
    return sum((x*y for i,x in values for j,y in values if (i-j)%m==0),F(0))


def run():
    global CHECKS
    CHECKS=0
    menu=((2,3),(2,4),(3,4),(3,3),(5,7))
    universe=tuple(range(-1,6))
    graph_cases=0
    for n in range(len(universe)+1):
        for idx in combinations(universe,n):
            for m,k in menu:
                p=compile_pair(idx,m,k)
                graph_cases+=1
                check(p.rank==direct_rank(idx,m,k),"graph/dense rank")
                check(p.injective==(len(p.peel)==n),"forest criterion")
                for v in [tuple(F(i+2,3) for i in idx),tuple(F((-1)**i) for i in range(n)),(F(0),)*n]:
                    bins=p.observe(v)
                    check(p.decode(p.encode(bins))==bins,"minimal channel reconstruction")
                    check(len(p.encode(bins))==p.rank,"rank channel count")
                    e=energy(bins)
                    for side,mod in enumerate((m,k)):
                        b={r:a for (s,r),a in bins.items() if s==side}
                        check(b==fold(zip(idx,v),mod),"fold direct")
                        check(energy(b)==cross_energy(list(zip(idx,v)),mod),"signed collision expansion")
                        check(sum(v,F(0))**2<=len(b)*energy(b),"absolute grid DC bound")
                    if p.injective:
                        check(p.recover(bins)==v,"leaf exact inverse")
                        check(sum(x*x for x in v)<=p.inverse_energy_factor*e,"inverse energy bound")
                    elif not e:
                        check(p.certify(bins)["status"]=="BLIND_ZERO_POSSIBLE","never certify blind zero")
    for m,k,n,shift in product(range(1,8),range(1,8),range(13),(-7,0,5)):
        idx=tuple(range(shift,shift+n))
        check(compile_pair(idx,m,k).rank==interval_rank(n,m,k),"contiguous LCM rank")
    # Actual shortest blind polynomial at grids 2,3: (x+1)(x^3-1).
    v=(-1,-1,0,1,1)
    blind=compile_pair(range(5),2,3)
    check(not any(blind.observe(v).values()),"LCM null witness")
    check(blind.certify(blind.observe(v))["status"]=="BLIND_ZERO_POSSIBLE","zero gate")
    try:
        blind.recover(blind.observe(v))
    except ValueError:
        check(True,"non-injective rejected")
    else:
        check(False,"blind inverse accepted")
    good=compile_pair(range(6),3,4)
    for v in product((-1,0,1),repeat=6):
        b=good.observe(v)
        check(good.recover(b)==v,"exhaustive six-index inverse")
        check((good.certify(b)["status"]=="CERTIFIED_ZERO")==(not any(v)),"full zero gate")
        check(sum(x*x for x in v)<=good.inverse_energy_factor*energy(b),"exhaustive inverse energy")
    # Large-index support: no width-dependent dense allocation.
    sparse=(0,10**12+1,10**12+4,10**12+7)
    selected=select_pair(sparse,(2,3,4,5,7,11))
    check(selected.injective,"adaptive selection")
    check(selected.recover(selected.observe((1,-2,3,-4)))==(1,-2,3,-4),"large-index inverse")
    # Same relative cancellation, different absolute outcome; scaling actual mass matters.
    small=scale_gate(F(1,10**6),1,F(1,1000))
    big=scale_gate(1000,10**9,F(1,1000))
    check(small["relative"]==big["relative"] and small["pass_absolute"] and not big["pass_absolute"],
          "relative cancellation cannot substitute absolute tolerance")
    # Collisions may increase or decrease energy (signed), never assume monotonic.
    check(energy(fold([(0,1),(2,-1)],2))==0,"negative collision")
    check(energy(fold([(0,1),(2,1)],2))==4,"positive collision")
    for bad in (lambda:compile_pair([1,1],2,3),lambda:compile_pair([1],0,3),
                lambda:good.observe([0.1]*6),lambda:good.decode([0]*5),
                lambda:good.recover({}),lambda:scale_gate(2,1,0)):
        try:
            bad()
        except ValueError:
            check(True,"malformed rejected")
        else:
            check(False,"invalid accepted")
    corrupt=good.observe([0]*6)
    corrupt[good.vertices[0]]=F(1)
    try:
        good.recover(corrupt)
    except ValueError:
        check(True,"component imbalance rejected")
    else:
        check(False,"inconsistent bins accepted")
    return {"status":"PASS","checks":CHECKS,"graph_cases":graph_cases,
            "six_index":{"moduli":[3,4],"full_bins":len(good.vertices),"minimum_channels":good.rank,
                         "rank":good.rank,"inverse_energy_factor":good.inverse_energy_factor,
                         "vectors":3**6},
            "five_index_negative":{"moduli":[2,3],"rank":blind.rank,"nullity":5-blind.rank,
                                   "blind_vector":[-1,-1,0,1,1]},
            "large_sparse_indices":{"moduli":list(selected.moduli),"rank":selected.rank,
                                    "occupied_bins":len(selected.vertices)},
            "scale_control":{"same_relative":"1/1000000","absolute_small":"1/1000000",
                             "absolute_large":"1000","threshold":"1/1000"},
            "limits":"Exact finite signed rational coefficient model; declared support and metadata required. No universal signal, RH or hardware cost claim."}


if __name__=="__main__":
    import sys
    out=json.dumps(run(),sort_keys=True,indent=2)+"\n"
    if "--verify" in sys.argv:
        check(out==Path(__file__).with_name("GRID_CERTIFICATE.json").read_text(),"frozen certificate mismatch")
    print(out,end="")
