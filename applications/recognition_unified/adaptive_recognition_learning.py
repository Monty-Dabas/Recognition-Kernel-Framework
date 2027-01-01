"""NRLE v0.2: exact finite nonlinear cut refinement, retained class memory.

The empirical paired space and candidate dictionary are explicit. No physical
curvature, external dynamics, generic generalization, or infinite closure assumed.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from collections import defaultdict
import random
import numpy as np

MAX_ROWS = 2**31-1


def scatter(counts):
    """Unnormalized explained squared class-response norm."""
    n = sum(counts)
    return Q(sum(v*v for v in counts), n) if n else Q(0)


def gain(parent, left, right):
    if any(a < 0 or b < 0 or a+b != p for p,a,b in zip(parent,left,right)) or not (len(parent)==len(left)==len(right)):
        raise ValueError("invalid complementary return")
    return scatter(left)+scatter(right)-scatter(parent)


def probs(counts):
    n=sum(counts)+len(counts)
    return tuple(Q(v+1,n) for v in counts)


def pick(p):
    return max(range(len(p)),key=lambda j:(p[j],-j))


def fit_menu(x, y, fit):
    """Four lower empirical quantiles per raw feature; fit-only nonlinear XOR menu.

    Each XOR combines two training-ranked median-like binary cuts, with explicit
    descriptors; no target/test labels or adaptively chosen test thresholds.
    """
    cuts=[]
    for j in range(x.shape[1]):
        v=sorted(float(x[i,j]) for i in fit)
        ts=sorted(set(v[(len(v)-1)*k//5] for k in (1,2,3,4)))
        for t in ts:
            if t<v[-1]:
                cuts.append((j,t.hex()))
    if not cuts:
        return (),()
    b=np.column_stack([x[:,j]>float.fromhex(t) for j,t in cuts]).astype(np.int64)
    c=max(y[i] for i in fit)+1
    parent=tuple(np.bincount(np.array(y)[fit],minlength=c).tolist())
    # one representative per feature, picked by exact fit-only Brier gain.
    best={}
    for k,(j,t) in enumerate(cuts):
        l=tuple(np.bincount(np.array(y)[fit][b[fit,k]==1],minlength=c).tolist())
        r=tuple(a-z for a,z in zip(parent,l))
        score=gain(parent,l,r)
        if j not in best or (score,-k)>best[j][0]:
            best[j]=((score,-k),k)
    reps=[v[1] for v in sorted(best.values(),key=lambda z:z[0],reverse=True)[:10]]
    pairs=tuple(sorted((min(a,b),max(a,b)) for i,a in enumerate(reps) for b in reps[i+1:]))
    return tuple(cuts),pairs


def encode(x,menu):
    cuts,pairs=menu
    cols=[np.asarray(x[:,j]>float.fromhex(t),dtype=np.int64) for j,t in cuts]
    cols.extend(cols[a]^cols[b] for a,b in pairs)
    return np.column_stack(cols) if cols else np.zeros((len(x),0),dtype=np.int64)


@dataclass
class Node:
    # Only leaves retain class counters; internal parent is not stored.
    cut: int | None = None
    yes: "Node | None" = None
    no: "Node | None" = None
    counts: list[int] | None = None


def leaves(node):
    if node.cut is None:
        return [node]
    return leaves(node.yes)+leaves(node.no)


def signature(node):
    if node.cut is None:
        return tuple(node.counts)
    return (node.cut,signature(node.yes),signature(node.no))


def route(node,bits):
    while node.cut is not None:
        node=node.yes if bits[node.cut] else node.no
    return node


def learn(node,bits,label):
    leaf=route(node,bits)
    if not isinstance(label,int) or not 0<=label<len(leaf.counts):
        raise ValueError("bad class")
    leaf.counts[label]+=1


def merge(a,b):
    """Merge disjoint multisets under exactly the same frozen routing tree."""
    if a.cut!=b.cut:
        raise ValueError("different cut")
    if a.cut is None:
        if len(a.counts)!=len(b.counts):raise ValueError("different class alphabet")
        return Node(counts=[x+y for x,y in zip(a.counts,b.counts)])
    return Node(a.cut,merge(a.yes,b.yes),merge(a.no,b.no))


def return_children(parent,one):
    """Historical one-child vector must be supplied; parent alone cannot recover it."""
    if len(parent)!=len(one) or any(not isinstance(x,int) or not isinstance(y,int) or not 0<=y<=x for x,y in zip(parent,one)):
        raise ValueError("inconsistent supplied return")
    return tuple(one),tuple(x-y for x,y in zip(parent,one))


def fit_tree(b,y,classes,indices,*,seed=1,depth=12,min_leaf=2,mtry=None,direct=False):
    """Exact greedy structure search; candidate subsampling predetermined by seed.

    direct independently counts both children; default reconstructs complement.
    Only structure training sees supplied labels. No historical data stored in Node.
    All score comparisons use Fraction and Python integer arithmetic.
    """
    if not 0<len(indices)<=MAX_ROWS or classes<2 or depth<0 or min_leaf<1 or (mtry is not None and mtry<1):
        raise ValueError("bad finite contract")
    if b.ndim!=2 or len(y)!=len(b) or any(not 0<=int(t)<classes for t in y) or not np.all((b==0)|(b==1)):
        raise ValueError("bad typed feature or label")
    rng=random.Random(seed)
    onehot=np.eye(classes,dtype=np.int64)[np.asarray(y,dtype=np.int64)]
    nodes=0; candidates=0; returned=0; improvements=Q(0)
    def build(idx,level):
        nonlocal nodes,candidates,returned,improvements
        nodes+=1
        parent=tuple(int(x) for x in onehot[idx].sum(axis=0))
        if level>=depth or len(idx)<2*min_leaf or max(parent)==len(idx) or b.shape[1]==0:
            return Node(counts=list(parent))
        cols=list(range(b.shape[1]))
        if mtry is not None and mtry<len(cols):
            cols=sorted(rng.sample(cols,mtry))
        X=b[np.ix_(idx,cols)]
        Y=onehot[idx]
        L=X.T@Y
        R=(1-X).T@Y if direct else None
        best=None
        for row,k in enumerate(cols):
            candidates+=1
            l=tuple(int(t) for t in L[row])
            r=tuple(int(t) for t in R[row]) if direct else return_children(parent,l)[1]
            if not direct:returned+=1
            if min(sum(l),sum(r))<min_leaf:continue
            # Parent term constant; exact positive gain.
            g=gain(parent,l,r)
            if g>0 and (best is None or (g,-k)>(best[0],-best[1])):
                best=(g,k)
        if best is None:return Node(counts=list(parent))
        g,k=best;improvements+=g
        mask=b[idx,k]==1
        return Node(k,build(idx[mask],level+1),build(idx[~mask],level+1))
    root=build(np.array(indices,dtype=np.int64),0)
    return root,{"nodes":nodes,"candidate_checks":candidates,"complement_returns":returned,"gain":str(improvements)}


def tree_predictions(root,b,indices):
    return [probs(route(root,b[i]).counts) for i in indices]


def forest_predictions(trees,b,indices):
    out=[]
    c=len(leaves(trees[0])[0].counts)
    for i in indices:
        total=[Q(0)]*c
        for t in trees:
            for j,p in enumerate(probs(route(t,b[i]).counts)):
                total[j]+=p
        out.append(tuple(z/len(trees) for z in total))
    return out


def atom_bound(b,y,indices,classes):
    """Full dictionary atoms, including composite cuts, exact observed empirical score."""
    hist=defaultdict(lambda:[0]*classes)
    for i in indices:
        hist[tuple(int(v) for v in b[i])][int(y[i])]+=1
    return sum((scatter(v) for v in hist.values()),Q(0)),len(hist)


def defect(root,atom_score):
    """Remaining empirical response energy above a tree's projection."""
    d=atom_score-sum((scatter(n.counts) for n in leaves(root)),Q(0))
    if d<0:raise ValueError("inconsistent reference score")
    return d


def atom_return(root,b,y,indices,classes):
    """One exact witness of residual blindness, or CLOSED on the observed bank.

    Returns a leaf path and a full dictionary atom whose class rate differs
    from that leaf. The leaf's historical class count must match the supplied
    rows; otherwise refuse. It is a diagnostic, not a universal generalization
    certificate nor a promise to recover discarded source rows.
    """
    groups=defaultdict(lambda:defaultdict(lambda:[0]*classes))
    counts=defaultdict(lambda:[0]*classes)
    leafmap={}
    for i in indices:
        node=root; path=[]
        while node.cut is not None:
            bit=int(b[i,node.cut]);path.append(bit)
            node=node.yes if bit else node.no
        path=tuple(path);leafmap[path]=node
        counts[path][int(y[i])]+=1
        groups[path][tuple(int(z) for z in b[i])][int(y[i])]+=1
    if len(leafmap)!=len(leaves(root)) or any(counts[p]!=n.counts for p,n in leafmap.items()):
        raise ValueError("inconsistent historical replay")
    for path in sorted(groups):
        parent=counts[path]
        for atom,L in sorted(groups[path].items()):
            R=return_children(parent,L)[1]
            if sum(R) and gain(parent,L,R)>0:
                return {"status":"HOLD","path":list(path),"atom":list(atom),"left":L,"right":list(R),
                        "gain":str(gain(parent,L,R))}
    return {"status":"CLOSED"}


def close_atoms(root,b,y,indices,classes,max_additions=32):
    """Budgeted exact empirical closure via atom cuts and complementary returns.

    New atoms are conjunctions of ORIGINAL menu bits (including nonlinear bits).
    Returns copied tree, extended encoded rows, new original-atom descriptors,
    and exact status. Test rows may be encoded but their labels must not be in
    indices. Historical source evidence is mandatory. HOLD never means closed.
    """
    from copy import deepcopy
    if max_additions<0:raise ValueError("negative budget")
    tree=deepcopy(root);base=b;extended=b;added=[]
    bound,_=atom_bound(base,y,indices,classes)
    previous=defect(tree,bound)
    for _ in range(max_additions+1):
        w=atom_return(tree,extended,y,indices,classes)
        if w["status"]=="CLOSED":
            if previous:raise ValueError("false closure")
            return tree,extended,tuple(added),{"status":"CLOSED","defect":"0","additions":len(added)}
        if len(added)==max_additions:
            return tree,extended,tuple(added),{"status":"HOLD","defect":str(previous),"additions":len(added),"witness":w}
        atom=tuple(w["atom"][:base.shape[1]])
        col=np.all(base==np.asarray(atom,dtype=np.int64),axis=1).astype(np.int64)
        n=tree
        for bit in w["path"]:n=n.yes if bit else n.no
        left,right=return_children(n.counts,w["left"])
        if list(right)!=w["right"]:raise ValueError("invalid witness")
        k=extended.shape[1]
        n.cut=k;n.yes=Node(counts=list(left));n.no=Node(counts=list(right));n.counts=None
        extended=np.column_stack((extended,col));added.append(atom)
        now=defect(tree,bound)
        if previous-now!=Q(w["gain"]) or not now<previous:raise ValueError("inconsistent defect descent")
        previous=now
    raise AssertionError("unreachable")
