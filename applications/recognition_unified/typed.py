"""Finite MR-05 typed linear graph and MR-06 guarded deterministic quotient.
Not a ledger consensus, cryptographic verification or transaction authority.
"""
from fractions import Fraction as F
from collections import deque
from .engine import rows,basis,decoder,mv,dot
from applications.recognition_spectral.engine import rational
from .fast import Kernel,Vector

def pull(r,A,n):
    return tuple(sum((r[i]*A[i][j] for i in range(len(r))),F(0)) for j in range(n))
def compile_graph(dimensions,observations,edges):
    """edges: label -> (source node, target node, rectangular matrix)."""
    if not dimensions or len(dimensions)>32 or set(dimensions)!=set(observations):
        raise ValueError("declared graph nodes")
    if any(not isinstance(k,str) or not k or type(n) is not int or not 0<=n<=32 for k,n in dimensions.items()):
        raise ValueError("node or dimension")
    E={k:rows(observations[k],n) for k,n in dimensions.items()}
    A={}
    for label,(i,j,M) in edges.items():
        if not isinstance(label,str) or not label or i not in E or j not in E:raise ValueError("edge labels")
        M=rows(M,dimensions[i])
        if len(M)!=dimensions[j]:raise ValueError("edge height")
        A[label]=(i,j,M)
    B={k:basis(E[k],n) for k,n in dimensions.items()};history=[{k:len(v) for k,v in B.items()}]
    while True:
        bank={k:list(B[k]) for k in B}
        for i,j,M in A.values():bank[i].extend(pull(r,M,dimensions[i]) for r in B[j])
        new={k:basis(bank[k],dimensions[k]) for k in B}
        history.append({k:len(v) for k,v in new.items()})
        if history[-1]==history[-2]:break
        B=new
    bound=sum(dimensions[k]-len(basis(E[k],dimensions[k])) for k in E)
    if len(history)-2>bound:raise RuntimeError("closure bound violated")
    return {"basis":B,"history":history,"extra":{k:len(B[k])-len(basis(E[k],dimensions[k])) for k in B},
            "encoder":{k:Kernel.compile(B[k],dimensions[k]) for k in B},
            "read":{k:Kernel.compile(decoder(B[k],E[k],dimensions[k]),len(B[k])) for k in B},
            "edges":{label:(i,j,Kernel.compile(decoder(B[i],tuple(pull(r,M,dimensions[i]) for r in B[j]),dimensions[i]),len(B[i]))) for label,(i,j,M) in A.items()}}
def encode_node(g,node,x):
    if node not in g["encoder"]:raise ValueError("unknown node")
    return node,g["encoder"][node].apply(Vector.from_values(x))
def read_node(g,state):
    node,z=state
    if node not in g["read"]:raise ValueError("unknown node")
    return g["read"][node].apply(z).fractions()
def step_node(g,state,label):
    if label not in g["edges"]:raise ValueError("unknown edge")
    i,j,M=g["edges"][label]
    if state[0]!=i:raise ValueError("edge source mismatch")
    return j,M.apply(state[1])

def compile_guarded(outputs,actions):
    """Finite states named by unique strings; actions are partial maps.
    Outputs are exact immutable strings; action disabled != invisible identity."""
    if not outputs or len(outputs)>4096 or any(type(k) is not str or not k or type(v) is not str for k,v in outputs.items()):
        raise ValueError("finite labeled states and string outputs")
    if any(type(k) is not str or not k or any(s not in outputs or t not in outputs for s,t in a.items()) for k,a in actions.items()):
        raise ValueError("invalid partial action")
    states=sorted(outputs);labels=sorted(actions)
    def partition(keys):
        bank={};return {s:bank.setdefault(keys[s],len(bank)) for s in states}
    P=partition({s:(outputs[s],tuple(a for a in labels if s in actions[a])) for s in states});history=[len(set(P.values()))]
    while True:
        Q=partition({s:(P[s],tuple(P[actions[a][s]] if s in actions[a] else None for a in labels)) for s in states})
        history.append(len(set(Q.values())))
        if history[-1]==history[-2]:break
        P=Q
    out={P[s]:outputs[s] for s in states}
    trans={a:{P[s]:P[t] for s,t in actions[a].items()} for a in labels}
    return {"class":P,"outputs":out,"actions":trans,"history":history}
def guarded_step(g,state,action):
    if state not in g["outputs"] or action not in g["actions"] or state not in g["actions"][action]:
        raise ValueError("disabled or unknown action")
    return g["actions"][action][state]
def witness(outputs,actions,x,y):
    """Independent paired-state BFS, None iff equivalent; empty tuple is an output mismatch."""
    if x not in outputs or y not in outputs:raise ValueError("unknown state")
    q=deque([(x,y,())]);seen=set()
    while q:
        a,b,w=q.popleft()
        if a is None or b is None:return w
        if (a,b) in seen:continue
        seen.add((a,b))
        if outputs[a]!=outputs[b]:return w
        for k,f in sorted(actions.items()):
            if (a in f)!=(b in f):q.append((f.get(a),f.get(b),w+(k,)))
            elif a in f:q.append((f[a],f[b],w+(k,)))
    return None
