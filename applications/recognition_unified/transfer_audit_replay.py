"""Source-linked cross-carrier audit; no RH or new quantum simulation claim."""
from itertools import product
from fractions import Fraction as Q
from math import prod, isqrt
from random import Random
from statistics import median
from time import perf_counter_ns
from pathlib import Path
from types import MappingProxyType
import argparse,json,platform

from . import purpose_network as pn
from .purpose_network import _SemanticGate, compile_purpose, Purpose
from .purpose_network import _coordinate_purpose
from .representation import Axis, Schema, View, make_view
from .fast import Vector
from .semantic_planning_replay import rank, plan_with, purpose
from .purpose_network_replay import model, GOALS
from .representation_replay import ck, digest

HERE=Path(__file__).resolve().parent
CERT=HERE/"transfer_audit_certificate.json"
BENCH=HERE/"transfer_audit_benchmark.json"
PRIMES=(65521,65519,65497)
MODULUS=prod(PRIMES)


def full_compile(target,world_actions=None):
    """Unchanged v0.3 general path, including its input validations."""
    if type(target) is not View:raise ValueError("typed purpose target")
    actions={} if world_actions is None else dict(world_actions)
    if len(actions)>32 or any(type(k) is not str or not k or type(v) is not View or
            v.source!=target.source or v.target!=target.source for k,v in actions.items()):
        raise ValueError("typed mandatory world actions")
    n=len(target.source.axes)
    g=pn.compile_graph({"world":n},{"world":target.matrix},
                    {k:("world","world",v.matrix) for k,v in actions.items()})
    return Purpose(target,g["basis"]["world"],g["read"]["world"],
                   MappingProxyType({k:v[2] for k,v in g["edges"].items()}))


def coordinate_case(n,rows,actions,unit="u"):
    s=Schema("declared/"+str(n),tuple(Axis(str(i),unit) for i in range(n)))
    target=make_view(s,"target",tuple(Axis(str(i),unit) for i in range(len(rows))),rows)
    return target,{k:View(s,s,v) for k,v in actions.items()}


def identity(n):
    return tuple(tuple(int(i==j) for j in range(n)) for i in range(n))


def perm(n,indices,signs):
    return tuple(tuple(signs[i] if j==indices[i] else 0 for j in range(n)) for i in range(n))


def bell():
    # Source-pinned NRQC bell_memory.conventional H/S on XX,XY,...,ZZ.
    # Reconstruct its matrices by exactly applying the source's forward
    # formula to independent standard basis tensors; no QPU or NRQC rerun.
    def forward(v,g):
        x,y,z=v[:3],v[3:6],v[6:]
        return z+tuple(-w for w in y)+x if g=="h" else tuple(-w for w in y)+x+z
    E=identity(9)
    A={g:tuple(zip(*(forward(e,g) for e in E))) for g in "hs"}
    return E,A,forward


def coordinate_audit():
    E,A,forward=bell();proofs=[];matches=0
    for mask in range(1,512):
        target,acts=coordinate_case(9,tuple(E[i] for i in range(9) if mask>>i&1),A)
        a=compile_purpose(target,acts);b=full_compile(target,acts)
        ck(a==b,"Bell exact Purpose changed")
        # Source graph preserves second index. All first-index columns reachable.
        kept={i%3 for i in range(9) if mask>>i&1}
        ck(a.required==tuple(tuple(map(Q,E[i])) for i in range(9) if i%3 in kept))
        proofs.append([mask,a.rank]);matches+=1
    # Direct signed dynamics on all 24 Bell orbit correlations, 15 words,
    # including H-H hidden second return and an arbitrary signed data vector.
    start=(1,0,0,0,-1,0,0,0,1);queue=[start];seen=set()
    while queue:
        v=queue.pop()
        if v in seen:continue
        seen.add(v);queue.extend(forward(v,g) for g in "hs")
    ck(len(seen)==24)
    reads=0;out=[]
    for ids in ((8,),(0,8)):
        target,acts=coordinate_case(9,tuple(E[i] for i in ids),A)
        p=_coordinate_purpose(target,acts)
        active=tuple(i for i,ei in enumerate(E) if tuple(map(Q,ei)) in p.required)
        ck(len({tuple(v[i] for i in active) for v in seen})==(6 if len(ids)==1 else 24))
        for v in sorted(seen):
            for k in range(4):
                for word in product("hs",repeat=k):
                    x=tuple(Q(w) for w in v);z=Vector.from_values(x[i] for i in active)
                    for g in word:x=forward(x,g);z=p.world[g].apply(z)
                    actual=p.read.apply(z).fractions()
                    ck(actual==tuple(x[i] for i in ids),"signed word response")
                    out.append([str(x) for x in actual]);reads+=len(ids)
    rng=Random(20270101);generic=0
    for trial in range(48):
        n=rng.randrange(1,13);E=identity(n)
        rows=[]
        for _ in range(rng.randrange(1,8)):
            i=rng.randrange(n);scale=Q(rng.randrange(-5,6),rng.randrange(1,6))
            rows.append(tuple(scale*v for v in E[i]))
        A={str(g):perm(n,rng.sample(range(n),n),[rng.choice((-1,1)) for _ in range(n)])
           for g in range(rng.randrange(4))}
        t,a=coordinate_case(n,rows,A);candidate=compile_purpose(t,a)
        ck(candidate==full_compile(t,a),"generic Purpose mismatch")
        generic+=1
    # Strict fallback: noncoordinate target; non-unit/zero/repeated columns;
    # dense action. All are valid linear inputs for the old compiler.
    E=identity(2);controls=0
    for rows,A in [([(1,1)],{"g":E}), ([(1,0)],{"g":((2,0),(0,1))}),
                   ([(1,0)],{"g":((1,0),(1,0))}), ([(1,0)],{"g":((0,0),(0,1))}),
                   ([(1,0)],{"g":((1,1),(0,1))})]:
        t,a=coordinate_case(2,rows,A)
        ck(_coordinate_purpose(t,a) is None)
        ck(compile_purpose(t,a)==full_compile(t,a));controls+=1
    t,a=coordinate_case(2,[(0,0)],{"g":E})
    ck(_coordinate_purpose(t,a)==full_compile(t,a) and _coordinate_purpose(t,a).rank==0)
    return {"bell_banks":matches,"bell_word_scalar_checks":reads,
            "bell_rank_sha256":digest(proofs),"bell_response_sha256":digest(out),
            "generic_exact_purpose_matches":generic,"fallback_controls":controls,"zero_rank":True}


def modular_rank(A,n,p):
    bank={}
    for row in A:
        r=[v%p for v in row]
        for i,b in sorted(bank.items()):
            v=r[i]
            if v:r=[(a-v*c)%p for a,c in zip(r,b,strict=True)]
        i=next((i for i,v in enumerate(r) if v),None)
        if i is not None:
            inv=pow(r[i],-1,p);bank[i]=tuple((v*inv)%p for v in r)
            if len(bank)==n:return n
    return len(bank)


def minor_bound(A,k,n):
    if k>min(len(A),n):return 0
    # Hadamard with Euclidean norm <= row L1 norm; largest k rows.
    return prod(sorted((sum(map(abs,row)) for row in A),reverse=True)[:k])


def prime_certificate(A,T,n):
    # Structural lines have already been cleared of denominators individually.
    # Rank mod p gives a LOWER bound. Upper rank is licensed only by
    # divisibility of all higher minors plus a strict integer magnitude bound.
    r=max(modular_rank(A,n,p) for p in PRIMES)
    if r==n:return True
    B=A+T;s=max(modular_rank(B,n,p) for p in PRIMES)
    if s>r and MODULUS>minor_bound(A,r+1,n):return False
    if s==r and MODULUS>minor_bound(B,r+1,n):return True
    return None


class PrimeGate(_SemanticGate):
    """Audit-only fair three-prime predicate with exact v0.3 fallback."""
    def __call__(self,s):
        if not self.wanted:return True
        sig=self.signature(s)
        if sig in self._answers:
            self._answers.move_to_end(sig);return self._answers[sig]
        A=tuple(r for i,r in enumerate(self.lines) if sig>>i&1)
        v=prime_certificate(A,self.wanted,len(self.wanted[0]))
        if v is None:return super().__call__(s)
        pn._remember(self._answers,sig,v,pn.MAX_SEMANTIC_ANSWERS)
        return v


def prime_audit():
    ck(all(all(p%d for d in range(2,isqrt(p)+1)) for p in PRIMES))
    rng=Random(20270101);pass_n=fail_n=hold_n=0
    for trial in range(500):
        n=rng.randrange(1,7)
        def row():
            return tuple(rng.randrange(-3,4)*(MODULUS if trial%7==0 and rng.randrange(2) else 1) for _ in range(n))
        A=tuple(row() for _ in range(rng.randrange(0,8)))
        T=tuple(row() for _ in range(rng.randrange(1,4)))
        v=prime_certificate(A,T,n);truth=rank(A,n)==rank(A+T,n)
        if v is None:hold_n+=1
        else:
            ck(v==truth,"false prime certificate")
            if v:pass_n+=1
            else:fail_n+=1
    # All three primes see the same row; over Q the new direction is independent.
    A=((1,0),);T=((1,MODULUS),)
    ck(all(modular_rank(A,2,p)==modular_rank(A+T,2,p)==1 for p in PRIMES))
    ck(prime_certificate(A,T,2) is None and rank(A+T,2)==2)
    # Bad-prime base rank collapse, even if targets are rationally contained.
    A=((1,0),(1,MODULUS));T=((0,1),)
    ck(prime_certificate(A,T,2) is None and rank(A,2)==2)
    return {"primes":PRIMES,"modulus":MODULUS,"independent_cases":500,
            "certified_pass":pass_n,"certified_fail":fail_n,"fallback":hold_n,
            "collision_controls":2}


def spectral_audit():
    # Same retained channel and every moment, different actual complement sign.
    from applications.recognition_spectral.edge import edge,full_threshold
    A=((Q(0),Q(0)),(Q(0),Q(1)))
    B=((Q(0),Q(0)),(Q(0),Q(-1)))
    seeds=((Q(1),Q(0)),)
    e1=edge(A,seeds,2,0);e2=edge(B,seeds,2,0)
    ck(e1["basis"]==e2["basis"]==seeds)
    ck((e1["status"],e2["status"])==("FAIL","PASS"))
    ck(not full_threshold(A,0) and full_threshold(B,0))
    # First return zero, second return one (actual Bell H complement motif).
    A=((Q(0),Q(1)),(Q(1),Q(0)))
    e=edge(A,seeds,0,Q(1,2))
    ck(e["b2"]==1 and e["status"]!="PASS")
    return {"retained_moment_collision":True,"same_projection_verdicts":[e1["status"],e2["status"]],
            "hidden_return_squared":str(e["b2"])}


def measure(calls,reps=3):
    ts={k:[] for k in calls};names=tuple(calls);ref=None
    for j in range(reps):
        for name in names[j:]+names[:j]:
            t=perf_counter_ns();x=calls[name]();ts[name].append(perf_counter_ns()-t)
            if ref is None:ref=x
            else:ck(x==ref,"benchmark outputs differ")
    return {"samples_ns":ts,"median_ns":{k:int(median(v)) for k,v in ts.items()}}


def benchmarks():
    E,A,_=bell();results={};prime={}
    cases=[("bell_ZZ",9,(E[8],),A),("bell_XX_ZZ",9,(E[0],E[8]),A)]
    for n in (16,32):
        E=identity(n);cases.append((f"signed_cycle_{n}",n,(E[0],),{"cycle":E[1:]+E[:1]}))
    E=identity(9)
    cases.append(("dense_target_fallback",9,(tuple(1 for _ in range(9)),),{"cycle":E[1:]+E[:1]}))
    for name,n,rows,A in cases:
        t,a=coordinate_case(n,rows,A)
        results[name]=measure({"general_compiler":lambda:full_compile(t,a),
                               "guarded_coordinate":lambda:compile_purpose(t,a)})
        print("compile",name,results[name]["median_ns"],flush=True)
    for d,task in ((0,"newest_change"),(3,"newest_change"),(0,"rolling_four"),(3,"rolling_four")):
        N=model("u",d);P=purpose(N,GOALS[task])
        prime[f"{d}:{task}"]=measure({"existing_v03":lambda:plan_with(_SemanticGate,N,P),
                                     "three_prime_with_fallback":lambda:plan_with(PrimeGate,N,P)})
        print("prime",d,task,prime[f"{d}:{task}"]["median_ns"],flush=True)
    return {"python":platform.python_version(),"scope":"local 3 interleaved cold calls, exact equal Purpose/Plan; source model construction excluded; prime prototype not production",
            "coordinate":results,"three_prime":prime}


def main():
    a=argparse.ArgumentParser();a.add_argument("--write",action="store_true");a.add_argument("--benchmark",action="store_true");args=a.parse_args()
    result={"schema":"RKF-transfer-audit-1","coordinate":coordinate_audit(),"three_prime":prime_audit(),"spectral":spectral_audit()}
    result=json.loads(json.dumps(result));print("audit",result,flush=True)
    if args.write:CERT.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    else:ck(result==json.loads(CERT.read_text()),"audit certificate mismatch")
    print("exact audit PASS",digest(result),flush=True)
    if args.benchmark:
        ck(args.write,"benchmark write required")
        BENCH.write_text(json.dumps(benchmarks(),sort_keys=True,indent=2)+"\n")


if __name__=="__main__":main()
