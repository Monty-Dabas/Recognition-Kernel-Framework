"""NZR exact replay and independent matched controls."""
import argparse
import hashlib
import json
import random
import statistics
import time
from dataclasses import replace,asdict
from itertools import product
from pathlib import Path
from .nonlinear import Hold
from .complexity import solve,verify
from .zero_recognition import solve_zero,verify_zero,zero_report,Step,Result

HERE=Path(__file__).resolve().parent

def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def raises(err,fn):
    try:fn()
    except err:return True
    return False

def brute(v,f):
    return sum(all(any(l in s for l in c) for c in f)
               for bits in product((-1,1),repeat=len(v))
               for s in [{x*b for x,b in zip(v,bits,strict=True)}])

def exclude_pattern(v,bits):
    return tuple(-x if z else x for x,z in zip(v,bits,strict=True))

def xor_cnf(v,b):
    return [exclude_pattern(v,z) for z in product((0,1),repeat=len(v)) if sum(z)%2!=b]

def parity_or(v):
    """(x1 XOR x2) OR (x3 XOR x4), nonaffine full hull, truth rank 2."""
    if len(v)!=4:raise ValueError("arity")
    return [exclude_pattern(v,z) for z in product((0,1),repeat=4) if z[0]==z[1] and z[2]==z[3]]

def affine_mixed(n):
    """Four free coordinates and one additional free block per 4 variables
    via equality copies; dense local parity constraints on shared labels."""
    v=tuple(range(1,n+1));f=[]
    # Variables 1..4 are independent. Other variables are XORs of two
    # fixed roots, with a deterministic alternating affine offset.
    for i in range(5,n+1):
        a=(i-5)%4+1;b=(i-3)%4+1
        f.extend(xor_cnf((a,b,i),i%2))
    f.extend(parity_or((1,2,3,4)))
    return v,tuple(f)

def cycle(n,contradict=False):
    v=tuple(range(1,n+1));f=[]
    for x in range(1,n):f.extend(xor_cnf((x,x+1),0))
    f.extend(xor_cnf((n,1),int(contradict)))
    return v,tuple(f)

def pigeonhole(n,m):
    x=lambda i,j:i*m+j+1
    return tuple(range(1,n*m+1)),[tuple(x(i,j) for j in range(m)) for i in range(n)]+[
        (-x(i,j),-x(k,j)) for i in range(n) for k in range(i+1,n) for j in range(m)]

def independent_local_joint_rank(v,f):
    """Independent global truth-signature Fourier-period oracle for small n.
    Exact model's final affine space is reconstructed by full assignment scan
    of its given rows, then all translations are tested on original grouped
    clause functions. This is only a test oracle, not production solver."""
    p=solve_zero(v,f)
    if p.contradiction_factor is not None:return None
    n=len(v)
    space=[x for x in range(1<<n) if all((x&s.row).bit_count()%2==s.rhs for s in p.steps)]
    base=space[0]
    groups={}
    for c in p.clauses:groups.setdefault(frozenset(map(abs,c)),[]).append(c)
    def signature(x):
        a={j if (x>>i)&1 else -j for i,j in enumerate(v)}
        return tuple(all(any(l in a for l in clause) for clause in q) for q in groups.values())
    trans=tuple(x^base for x in space)
    values={x:signature(x) for x in space}
    periods={t for t in trans if all(values[x]==values[x^t] for x in space)}
    return (len(space)//len(periods)).bit_length()-1

def replay():
    counts=dict(count=0,certificate=0,minimal=0,large=0,negative=0,curvature=0,rank=0)
    def check(ok,key):ck(ok,key);counts[key]+=1
    pool=[(1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2)]
    cases=[((1,2),tuple(q for i,q in enumerate(pool) if mask>>i&1)) for mask in range(256)]
    rng=random.Random(261231)
    for _ in range(300):
        n=rng.randrange(1,8);v=tuple(range(1,n+1))
        f=tuple(tuple(rng.choice(v)*rng.choice((-1,1)) for _ in range(rng.randrange(0,5)))
                for _ in range(rng.randrange(0,13)))
        cases.append((v,f))
    cases += [((),()),((),((),)),((9,3,10,2),((9,9,3),(-9,3),(2,-2))),
              ((1,2,3,4),tuple(parity_or((1,2,3,4)))),pigeonhole(3,2)]
    for v,f in cases:
        expected=brute(v,f);p=solve_zero(v,f)
        check(p.count==expected,'count')
        check(verify_zero(v,f,p)==expected,'certificate')
        check(p.curvature_positive==bool(expected),'curvature')
        q=solve(v,f)
        check(verify(v,f,q)==expected,'count')
        if p.contradiction_factor is None:
            check(independent_local_joint_rank(v,f)==p.defect_rank,'minimal')
    # Sample pure affine systems, with globally dependent and inconsistent rows.
    for n in range(3,8):
        v=tuple(range(1,n+1))
        for _ in range(32):
            f=[]
            for j in range(7):
                xs=tuple(sorted(rng.sample(v,rng.randrange(1,min(n,4)+1))))
                f.extend(xor_cnf(xs,rng.randrange(2)))
            p=solve_zero(v,f);expected=brute(v,f)
            check(p.count==expected and verify_zero(v,f,p)==expected,'certificate')
            check(p.defect_rank==0,'rank')
            if expected:check(p.signature_count==1 and p.count==1<<p.free_dimension,'rank')
    # Nonaffine function has ambient four-coordinate full affine hull, but
    # exact period quotient consists of only two parity directions.
    p=solve_zero(tuple(range(1,65)),parity_or((1,2,3,4)))
    check(p.rank==0 and p.free_dimension==64 and p.defect_rank==2 and p.signature_count==4 and p.count==3*(1<<62),'large')
    check(verify_zero(tuple(range(1,65)),parity_or((1,2,3,4)),p)==p.count,'large')
    # A 256-variable source with 252 independent affine constraints plus the
    # same nonlinear two-bit defect. Count=12, only four projected signatures.
    for n in (16,64,128,256):
        v,f=affine_mixed(n);p=solve_zero(v,f)
        check(p.rank==n-4 and p.free_dimension==4 and p.defect_rank==2 and p.signature_count==4 and p.count==12,'large')
        check(verify_zero(v,f,p)==12,'large')
    # All local parity factors satisfiable, one inconsistent seam return.
    for n in (8,32,128,256):
        for flag in (False,True):
            v,f=cycle(n,flag);p=solve_zero(v,f)
            check(p.count==(0 if flag else 2) and p.defect_rank==0,'large')
            check(verify_zero(v,f,p)==p.count,'large')
            if flag:check(p.contradiction_factor is not None,'rank')
    v,f=pigeonhole(3,2);p=solve_zero(v,f)
    check(p.rank==0 and p.defect_rank==6 and p.count==0 and p.contradiction_factor is None,'negative')
    check(raises(Hold,lambda:solve_zero(v,f,max_defect=1)),'negative')
    v,f=affine_mixed(8);p=solve_zero(v,f)
    check(raises(ValueError,lambda:verify_zero(v,f,replace(p,count=p.count+1))),'negative')
    check(raises(ValueError,lambda:verify_zero(v,f,replace(p,steps=(Step(0,1<<63,0),)+p.steps))),'negative')
    check(raises(ValueError,lambda:verify_zero(v,f,replace(p,defect_rows=(),signature_count=1))),'negative')
    check(raises(ValueError,lambda:verify_zero(v,f,replace(p,witness=tuple(v)))),'negative')
    check(raises(Hold,lambda:solve_zero(tuple(range(1,10)),[tuple(range(1,10))])),'negative')
    r=zero_report(v,f)
    check(r['curvature_positive'] and r['prime_label'] is not None and r['model_count']==12,'curvature')
    r=zero_report(*cycle(32,True))
    check(not r['curvature_positive'] and r['status']=='UNSAT','curvature')
    # Frozen portable representative proof, decoded independently of solver.
    frozen=json.loads((HERE/'zero_recognition_example.json').read_text())
    q=Result(tuple(frozen['variables']),tuple(tuple(c) for c in frozen['clauses']),
             tuple(Step(**s) for s in frozen['steps']),frozen['contradiction_factor'],frozen['rank'],
             frozen['free_dimension'],tuple(frozen['defect_rows']),frozen['accepted_signatures'],
             frozen['signature_count'],frozen['count'],tuple(frozen['witness']) if frozen['witness'] is not None else None)
    check(verify_zero(q.variables,q.clauses,q)==12,'certificate')
    return counts

def conventional_xor_count(n,rows):
    """Independent dense GF2 elimination of an *already supplied* parity system.
    Strong specialized baseline; not a general CNF parser."""
    a=[list(x)+[b] for x,b in rows];r=0
    for j in range(n):
        k=next((i for i in range(r,len(a)) if a[i][j]),None)
        if k is None:continue
        a[r],a[k]=a[k],a[r]
        for i in range(r+1,len(a)):
            if a[i][j]:a[i]=[x^y for x,y in zip(a[i],a[r],strict=True)]
        r+=1
    return 0 if any(not any(row[:-1]) and row[-1] for row in a) else 1<<(n-r)

def benchmark(repeats=5,n=16):
    v,f=affine_mixed(n);p=solve_zero(v,f);d=solve(v,f)
    ck(p.count==d.count==12,'benchmark counts')
    def ms(fn,expected):
        ts=[]
        for _ in range(repeats):
            t=time.perf_counter();out=fn();ts.append(1000*(time.perf_counter()-t));ck(out==expected,'benchmark')
        return round(statistics.median(ts),6)
    t=solve_zero(*cycle(n,False));cv,cf=cycle(n,False)
    dense=[]
    for i in range(n):
        row=[0]*n;row[i]=row[(i+1)%n]=1;dense.append((row,0))
    cv2,cf2=affine_mixed(256)
    start=time.perf_counter();big=solve_zero(cv2,cf2);build=1000*(time.perf_counter()-start)
    start=time.perf_counter();value=verify_zero(cv2,cf2,big);checking=1000*(time.perf_counter()-start)
    ck(value==12 and big.rank==252 and big.defect_rank==2,'256 capacity')
    return {'repeats':repeats,'variables':n,
            'mixed_affine_nonlinear':{'count':p.count,'rank':p.rank,'free_dimension':p.free_dimension,'defect_rank':p.defect_rank,
              'signatures':p.signature_count,'dpll_proof_nodes':len(d.nodes),
              'median_ms':{'zero_build':ms(lambda:solve_zero(v,f).count,12),
                           'zero_verify':ms(lambda:verify_zero(v,f,p),12),
                           'RCE_build':ms(lambda:solve(v,f).count,12),
                           'RCE_verify':ms(lambda:verify(v,f,d),12),
                           'truth_table':ms(lambda:brute(v,f),12)}},
            'affine_cycle':{'count':t.count,'defect_rank':t.defect_rank,'median_ms':{
                'zero_CNF_build':ms(lambda:solve_zero(cv,cf).count,2),
                'conventional_given_XOR_dense_count_only':ms(lambda:conventional_xor_count(n,dense),2)}},
            'capacity_256':{'clauses':len(cf2),'rank':big.rank,'free_dimension':big.free_dimension,'defect_rank':big.defect_rank,'signatures':big.signature_count,'count':value,'single_run_build_ms':round(build,6),'single_run_verify_ms':round(checking,6)}}

def certificate():
    c=replay();fs=('nonlinear.py','nonlinear_integer.py','demand_nonlinear.py','compositional.py','complexity.py','prime_curvature.py','zero_recognition.py','zero_recognition_replay.py','zero_recognition_example.json')
    return {'schema':'NZR-1','checks':c,'total':sum(c.values()),'sha256':{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in fs}}

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--benchmark',action='store_true')
    a.add_argument('--repeats',type=int,default=5);a.add_argument('--variables',type=int,default=16);x=a.parse_args()
    if x.benchmark:print(json.dumps(benchmark(x.repeats,x.variables),indent=2))
    else:
        c=certificate()
        if x.verify:ck(c==json.loads((HERE/'zero_recognition_certificate.json').read_text()),'frozen certificate')
        print(json.dumps(c,indent=2,sort_keys=True))
