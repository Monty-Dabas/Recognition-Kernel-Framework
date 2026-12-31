"""RIA finite exact integration: ECC trace + DNRC crosscheck + RCE evidence gate.
Advisory only. No autonomous world model, physical certification or ledger commit.
"""
from dataclasses import dataclass
from .nonlinear import q, Hold
from .demand_nonlinear import compile_demand
from .compositional import compile_trace
from .complexity import solve,verify

@dataclass(frozen=True,slots=True)
class Recognition:
    status:str
    compatible:tuple
    count:int
    proof:object
    source:str

def recognize(signatures,observations,*,source):
    """Finite declared candidate catalogue and exact equality observations.
    Every candidate represents ONE discrete alternative, not probability.
    """
    if not isinstance(source,str) or not source:raise ValueError("source label")
    labels=tuple(signatures)
    if not labels or len(labels)>64 or any(type(k) is not str or not k for k in labels):
        raise ValueError("candidate catalogue")
    table=tuple(tuple(map(q,signatures[k])) for k in labels);width=len(table[0])
    if any(len(r)!=width for r in table):raise ValueError("signature width")
    obs=tuple((i,q(x)) for i,x in observations)
    if any(type(i) is not int or not 0<=i<width for i,_ in obs):raise ValueError("observation column")
    v=tuple(range(1,len(labels)+1));clauses=[v]+[(-i,-j) for i in v for j in v if i<j]
    allowed=[]
    for k,row in enumerate(table,1):
        if all(row[i]==x for i,x in obs):allowed.append(labels[k-1])
        else:clauses.append((-k,))
    p=solve(v,clauses)
    n=verify(v,clauses,p)
    if n!=len(allowed):raise ValueError("selector compilation mismatch")
    return Recognition("CONFLICT" if n==0 else "UNIQUE" if n==1 else "AMBIGUOUS",
                       tuple(allowed),n,p,source)

@dataclass(frozen=True,slots=True)
class TraceRecognition:
    recognition:Recognition
    paths:tuple
    dnrc_crosschecked:bool
    circuit_sizes:tuple

def recognize_traces(nodes,edges,start,state,candidates,observations,*,source):
    """Compare externally supplied equal-length legal words through prefix outputs.
    Observations are (step, output_column, value). All candidate outputs are evaluated
    exactly; if ECC exceeds a budget propagate HOLD, never silently remove a path.
    If DNRC cannot compile/evaluate, explicitly label ECC-only result.
    """
    state=tuple(map(q,state));candidates={k:tuple(w) for k,w in candidates.items()}
    if not candidates or len(candidates)>64:raise ValueError("candidate paths")
    h=len(next(iter(candidates.values())))
    if any(len(w)!=h for w in candidates.values()):raise ValueError("equal horizons")
    obs=tuple(observations);signatures={};sizes=[];prefixes={}
    for label,word in candidates.items():
        t=compile_trace(nodes,edges,start,word)
        prefix=t.evaluate(state);prefixes[label]=prefix;sizes.append(t.circuit.size)
        for step,column,_ in obs:
            if type(step) is not int or not 0<=step<len(prefix) or type(column) is not int or not 0<=column<len(prefix[step]):
                raise ValueError("observation port missing on candidate")
        signatures[label]=tuple(prefix[step][column] for step,column,_ in obs)
    try:
        plan=compile_demand(nodes,edges,h,starts=[start])
        b=plan.encode(start,state)
        for label,word in candidates.items():
            z=b;out=[plan.read(z)]
            for action in word:z=plan.advance(z,action);out.append(plan.read(z))
            if tuple(out)!=prefixes[label]:raise ValueError("DNRC/ECC mismatch")
        crosschecked=True
    except Hold:crosschecked=False
    report=recognize(signatures,tuple((i,val) for i,(_,_,val) in enumerate(obs)),source=source)
    return TraceRecognition(report,tuple(candidates.items()),crosschecked,tuple(sizes))
