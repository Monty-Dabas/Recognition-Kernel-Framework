# PNP Algebra — Adaptive Nonlinear Recognition v0.4, RCE v0.1, and RIA v0.1
**Author: Monty.** Source base [merged v0.3 PR #41](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/f0929886a90fed493fb6f45f826271664d35878e). This is an additive finite exact engineering slice. Existing certificates and operational admission gates are frozen. It is not a proof of P=NP or P≠NP, a universal circuit identity tester, a quantum speedup or an AGI claim.

## ECC-1 — Exact Compositional Recognition Compression (v0.4)

The prior [DNRC-1/SINE-1](DEMAND_NONLINEAR.md) proves a minimum **linear** feature rank for all legal words through a finite horizon on declared polynomial maps. Polynomial expansion can nevertheless exceed term, product, or degree budgets. The new complementary compiler handles a **requested legal word**, rather than the all-word bank, using a shared arithmetic DAG over Q. The expression vertices are rational constants, named input coordinates, binary addition and multiplication. Each child precedes its parent. Integer powers are formed by squaring; signed powers with negative exponent are not admitted.

### Theorem ECC-1 (exact syntax sharing and composition)
An arithmetic expression over these operations denotes a unique polynomial in the input variables. Interning equal node descriptors (constant value, variable index, or operation and ordered pair of child IDs), and sorting the children of commutative operations, preserve this polynomial. The explicit local rules 0+a=a, 0a=0, 1a=a, a+a=2a and exact constant folding preserve it as well. Equal roots in **one** arena certify universal equality over Q and R.

**Proof.** Induct over the topological order. Constants and variables have their given semantics. Addition or multiplication computes the indicated operation on its already-established child polynomials. Sorting children is commutativity; the listed identities follow directly from ring axioms. Interning refers to precisely the same operation with the same child polynomials; replacing repeated copies by a reference cannot change the parent value. A nonnegative integer power is exact by induction on its binary exponent: each squaring doubles the accumulated power, and each selected bit multiplies the corresponding power. Thus all vertices have their declared polynomial semantics.

For a typed polynomial edge F:i→j, replace its formal input coordinates by the existing roots for the current state. By structural induction on each coordinate polynomial, the resulting roots denote F composed with the preceding state polynomial. Initially the roots are original coordinates, so induction over the actual word proves that every stored state/output root represents the exact physical state/output of that prefix as a polynomial of the initial state. Evaluation in topological order visits each needed node once and gives its exact rational value. No polynomial coefficient expansion is necessary. QED.

If the total input formula description of the visited edge maps/output polynomials is S, and powers are encoded by exponent bit length, each syntactic occurrence can be translated with at most O(log(k+1)) multiplications for exponent k, so the constructed DAG has size O(S) in that description (sum over visited prefixes, before cache savings). The bound is on expression nodes, not evaluation bit complexity. Memoized roots can share internal structure of distinct outputs. It is not a minimum arithmetic circuit theorem, and the syntactic identity rules are not complete.

For F(x)=x²−2, each step needs at most two new arithmetic operation nodes (square and add −2), with reuse of the old root. The degree doubles by induction, since a nonzero leading coefficient squared cannot cancel against a constant. A tree without sharing duplicates the preceding expression at each step; the DAG uses linear nodes in h. At h=20 actual compiler size is **44 nodes**, including arena constants and an input node, and degree is 1,048,576. All 21 prefix readouts at initial x=2 are exactly 2; at x=−2 the first is −2, then all 2. At x=3 a 20-step read refuses by the value-bit budget. For shorter h=7 benchmark x=3 is actually evaluated. The dense expansion control refuses at a declared low degree cap. No assumption of global finite closure is needed.

### Exact equivalence, not a heuristic equality test

Given two roots in one arena:
1. Identical root: EQUAL by ECC-1.
2. Exact evaluation at any supplied rational input differing: DISTINCT by a witness to polynomial inequality.
3. If both exact sparse expansions fit the term, product, coefficient and degree budgets, equality of their rational coefficient maps is necessary and sufficient for equality as polynomial functions on an infinite field. A different coefficient proves distinctness.
4. Otherwise HOLD. Agreeing at finitely many probes alone proves nothing about universal equality.

These branches prove every EQUAL or DISTINCT result without a false algebraic identity; incompleteness (HOLD or conservative resource refusal) is intentional. In particular a nonzero polynomial can vanish at every finite set of samples in one dimension by multiplying the corresponding linear factors. No unrestricted deterministic polynomial-time arithmetic circuit identity test is claimed. DNRC remains the certified all-word minimum linear carrier when applicable. ECC is not a proof of minimum rank or renewed horizon. Exact values at requested prefixes remain independent of how the DAG is shared.

## RCE-1 — Recognition Complexity Engine v0.1 (PNP algebra)

Input: finite declared Boolean variables V in a supplied order and CNF clauses F, including unused variables in the model-count contract. Tautological clauses may be discarded, duplicate literals/clauses removed, and an empty clause collapses to false. These operations preserve satisfiability and model counts. Canonical residual syntax is sorted literal tuples and sorted distinct clauses; it retains variable identities. The solver never merges different scopes on the strength of a hash alone: tuple key equality includes the entire residual and remaining variable scope. It counts #SAT exactly, hence decides SAT by a nonzero count and supplies a satisfying assignment if one exists.

### RCE-1a — Residual recognition and counting algebra

For any partial assignment a on a subset of variables, the residual F|a is obtained by deleting satisfied clauses and falsified literals in other clauses. For every completion b on the remaining variables,
F(a∪b)=F|a(b). This follows clause by clause: a satisfied clause contributes true regardless of b, and a clause not yet satisfied can be satisfied only by its remaining literals. Consequently equal canonical residuals on the **same remaining scope** have exactly equal continuation functions and counts. The identity holds under every later common restriction; it is a sufficient future-equivalence certificate. Different canonical syntax is not a proof of semantic inequivalence.

Let N(S,F) count completions over S. The following closed rules are exact:
* N(S,true)=2^|S|; N(S,false)=0.
* For x∈S, N(S,F)=N(S\{x},F|x=0)+N(S\{x},F|x=1). Both cases partition all assignments.
* For a unit literal l, the satisfying assignments must set l true; restrict it and delete its variable, with no multiplier.
* If U⊂S is the set of variables actually used in F, each completion on U has exactly 2^(|S|−|U|) free extensions, so multiply by that factor.
* If F is a conjunction of components on pairwise disjoint scopes partitioning S, its satisfying assignments are their Cartesian product; multiply counts.

Every nonterminal child has strictly smaller scope, so recursing terminates. Induct on remaining scope to establish the count at each node. Memoization replaces a repeated exact residual and scope by its already established child; no satisfying assignment is lost because each parent branch still contributes its separate count, including two equal children. Thus the resulting proof is a finite DAG. Conversely dropping a duplicate child without adding its multiplicity would undercount. A positive count permits a witness by choosing a positive branch, including forced units, arbitrary free values and the product of disjoint component assignments. A zero count with a valid proof is an exact UNSAT certificate, not necessarily a short certificate.

The independent checker verifies the canonical root, topological references, every restriction using separately written filtering code, partition/disjointness and all integer count identities; checks the full witness against the original normalized CNF; rejects unreachable nodes. The stored examples contain actual 29-node counting proof and a contradictory-unit UNSAT proof, not just a score. No model count or SAT answer is returned on proof-node budget exhaustion. Solver and checker are trusted local code, not a cryptographic serialization/authentication boundary.

### RCE-1b — Intrinsic boundary-width conditional complexity theorem

Fix a variable order v1,…,vn. At position k let A be the first k assigned variables, B their complement, and
D_k = the set of variables in A occurring in any original clause that contains a variable in B.
Let w=max_k |D_k| (assigned-side crossing-clause boundary width of this order).

If a partial assignment has falsified any wholly past clause its continuation is identically false. Otherwise each wholly past clause is already satisfied; wholly future clauses are unchanged. Every crossing clause's assigned literals depend only on the bits on D_k. Two nonrejected partial assignments agreeing on D_k therefore have identical canonical residuals after restriction to B. Hence at level k there are at most 2^|D_k| nonreject residuals plus the absorbing false state. This also covers true as a possible nonreject residual.

The ordered solver branches only on the next variable of the chosen order, with absorbing terminal states and exact state memoization. By the preceding argument its number of states is at most sum_{k=0}^n (2^|D_k|+1) ≤ (n+1)(2^w+1). Each transition can be computed by scanning, filtering and canonicalizing at most the original input literal count L; tuple construction/key comparison, sorting and arithmetic on counts of at most n+1 bits cost polynomial in L+n. Two outgoing transitions per nonterminal node yield a time and space bound O(n 2^w poly(L+n)) for this fixed-order dynamic programme (up to polynomial overhead, including exact arithmetic). For logarithmically bounded w in input size, this is a polynomial bound for **that declared order and instance class**. No theorem here supplies such an order for every CNF, or proves finding one efficiently, or proves a bound on adaptive DPLL. This is a concrete parameterized tractability result, not a solution to the general P vs NP question.

### RCE-1c — Exact exponential obstruction and P vs NP boundary

Consider F_m = ∧_{i=1}^m (¬a_i ∨ b_i). For the order a1,…,am,b1,…,bm, boundary width at the midpoint is m. Setting a_i=true leaves required unit b_i, and setting a_i=false drops the clause. Each subset T of true a's yields residual ∧_{i∈T} b_i. For T≠U choose i in their symmetric difference, set b_i=false and every other b=true. One of the two residual functions is false and the other true. Thus there are exactly 2^m pairwise **semantically** distinct midpoint residual functions, even allowing perfect semantic equivalence recognition. This proves an exponential obstruction for that particular ordered residual-state representation; it is not a lower bound on general SAT algorithms. The same easy formula with interleaved order a1,b1,…,am,bm has width 1 and model count 3^m by independent two-variable components. It admits a small ordered DAG and a simple direct formula. In actual replay m=1,…,8 midpoint banks are enumerated exactly and the width-1 certificates checked.

Further, complete universal Boolean residual equivalence cannot just be assumed cheap: for any CNF F, comparing F with the always-false residual on the same scope is equivalent to deciding UNSAT(F). Conversely inequivalence has a polynomially checkable distinguishing assignment. Thus general Boolean function equivalence for CNF inputs is coNP-complete (UNSAT reduces directly, and the complement has a polynomial witness); if such an equivalence oracle ran in polynomial time on arbitrary CNF then SAT would also be in P by complementing its result. This explains why RCE uses sufficient syntactic recognition and tractable structured decomposition rather than an unproved universal equality oracle. An exact #SAT solver is at least as demanding as SAT decision; these restricted algorithms do **not** settle either P=NP or P≠NP. A genuine general advance would require a new, proved polynomial resource bound for all instances or a lower bound in the appropriate general computational model, not benchmark extrapolation.

### RCE-1d — Order-uniform residual compression barrier (all variable orders)

A fixed bad order is not a convincing obstruction by itself. We therefore construct an explicit family for which **every** variable order has superpolynomially many semantic residual classes, even though the SAT decision problem on the family is trivial.

For every even m≥2, let G be the m×m nearest-neighbor square grid, n=m², maximum degree Δ=4. Assign one Boolean x_u to each vertex and define the positive 2-CNF F_G=∧_{uv∈E(G)}(x_u∨x_v). Its size is O(n) clauses (O(n log n) bits with ordinary binary variable names). For ANY variable order, let A be its first n/2 vertices and B the rest.

**Balanced cut lemma.** If at least m/2 rows contain both A and B vertices, each such row has one horizontal crossing edge. Otherwise fewer than m/2 rows are mixed. If there were no all-A row, A would lie entirely in fewer than m/2 mixed rows, implying |A|<m²/2, a contradiction. The same reasoning forces an all-B row. Every column then has a vertical crossing between these rows. In either case at least m/2 edges cross the cut. This proof uses no expansion assumption.

**Induced matching lemma.** Greedily select a crossing edge uv and discard all remaining crossing edges with either endpoint in the closed neighborhoods of u or v. The union of those neighborhoods has at most 2(Δ+1) vertices and each meets at most Δ edges. Thus at most 2Δ(Δ+1)=40 crossing edges are removed per selection (including the selected edge). Subsequent selected endpoints are distinct and there are no extra grid edges connecting endpoints of distinct selected edges. The selected crossing edges form an induced matching M={(a_i,b_i): a_i∈A, b_i∈B}, with r=|M|≥|E(A,B)|/40≥m/80.

**Semantic separation theorem.** For each subset T⊆{1,…,r}, give the prefix assignment setting a_i=false precisely when i∈T and all other A variables=true. No wholly past clause is falsified because the false assigned vertices are independent (induced matching). For any j, let the remaining assignment set b_j=false and every other B variable=true. Every B-only clause is satisfied, and every crossing clause is satisfied except possibly a_j∨b_j; no other false a_i is adjacent to b_j. Therefore F_G of this complete assignment is true exactly when j∉T. For two distinct subsets, choose j in their symmetric difference. The same future completion distinguishes their residual Boolean functions. Hence at least 2^r≥2^(m/80)=2^(sqrt(n)/80) pairwise semantically distinct residuals occur at the midpoint of **every** variable order. QED.

Any exact fixed-order residual carrier that identifies states only when all future Boolean completions agree consequently needs at least this many state classes at that cut. An ordered decision diagram preserving the residual function must represent these different functions by different nodes or terminals (with possible skipped variables); the explicitly built layered ordered residual DAG cannot merge them. Even perfect semantic recognition cannot give a universal polynomial state-count bound in this model. Since the grid formula has polynomial input size, the estimate is superpolynomial. A variable-order optimization alone cannot remove this obstruction for that family. This is **not a lower bound on arbitrary algorithms, arbitrary nonlinear encodings, adaptive decomposition, or SAT decision**: indeed all-true satisfies this positive 2-CNF immediately. It is a rigorous obstruction to a specific proposed P=NP proof route (universal polynomial fixed-order exact continuation compression), not a proof of P≠NP. The open research target is whether different algebraic operations can decide satisfiability without enumerating all continuation functions, or whether stronger general computational lower bounds can be derived.

The Python executable checks every balanced cut of the 2×2 and 4×4 grids (6 and 12,870 cuts), plus 48 deterministic sampled cuts of each of 6×6 and 8×8, checking crossing edges, the induced matching, size bound and direct separating completions. Every balanced cut is a midpoint of some order, so this is an exhaustive finite small-grid control for the all-orders lemma; the written proof establishes the unbounded mathematical family. This does not claim explicit enumeration at unbounded n.

## RIA v0.1 — runnable integration and source-bound evidence

[ria.py](ria.py) connects finite exact candidate signatures, ECC traces, DNRC crosschecks and RCE proof verification. One Boolean selector per declared alternative, one at-least-one clause and pairwise at-most-one clauses encode exactly one candidate. Add unit ¬selector for every exact observation mismatch. A satisfying assignment selects precisely one compatible alternative and every compatible alternative has one satisfying assignment; model count is their number. Therefore CONFLICT, UNIQUE or AMBIGUOUS follows from the checked count (0,1,>1). The direct compatibility list is independently counted and checked against the solver output. For this simple one-hot task conventional direct filtering is cheaper and already sufficient; the selector adapter is a composable proof interface, not a speed claim.

The trace adapter evaluates all supplied equal-length legal words via ECC, then uses v0.3 DNRC to crosscheck every read when available. A declared DNRC budget HOLD gives a marked ECC-only result; disagreement is an error. An ECC failure propagates HOLD for the whole catalogue rather than silently excluding a candidate. Every requested observation port must exist for every candidate. A finite list of candidate words is **not** all possible words or an inferred world model. No probability, calibrated uncertainty, equipment control or release authorization is invented.

Source-bound input snapshots:
* [Quantum Calculator Bell certificate, pinned 5da38f1](https://github.com/Monty-Dabas/quantum-classical-provisional/blob/5da38f11394fc2bae0f677d6fea1604e259bde41/native_relational_qc/bell_memory_certificate.json), Git blob 1456189d52c432108df42aeef2a8338cee44753c, verbatim [ria_bell_source.json](ria_bell_source.json). Replay checks all 24 actual ideal Clifford signatures using ZZ alone and all nine correlations; all-nine unique vs ambiguous ZZ groups and a conflict control. This consumes the calculator's existing exact ideal-model output, **does not rerun the external quantum simulator or use hardware**.
* [AI ORQ examples, pinned af6f3c2](https://github.com/Monty-Dabas/Artificial-intelligence/blob/af6f3c223881b799f9e7582520ddff882555cac4/ai_trust_enablement/law_discovery/relations/EXAMPLES.json), Git blob cb945d0e7f67b91c488e8375bb40328e6356d6a4, verbatim [ria_orq_source.json](ria_orq_source.json). Exact candidate circle signatures derived by x²+y² from controlled records, matches/conflict/ambiguity checks. This is source-bound signature consumption, **not autonomous law discovery or a new physical-law result**.
* Typed nonlinear trace fixture integrates ECC→DNRC→RCE; separate high-degree composition forces the DNRC resource boundary and uses exact ECC-only path. The report contains proof, compatible alternatives and crosscheck status. IEL ledger verification and open-world learned model selection remain future integrations, not implemented transactions or commitments.

## Matched local benchmarks and controls

[Machine-readable frozen benchmark](pnp_algebra_benchmark.json), one local Python 3.12 run, median of five repetitions. Output equality checked every repeat. Timing is not a CI threshold or hardware-independent guarantee.

| 7-step F(x)=x²−2; initial x=3, all exact prefix outputs | ms |
|---|---:|
| v0.3 finite bank compile + acquisition + read | 122.695 |
| v0.4 DAG compile + evaluate (18 nodes; degree 128) | 0.178 |
| v0.4 warm DAG evaluation | 0.021 |
| Conventional direct specialized recurrence | 0.010 |

The roughly 689× compile+evaluate improvement over v0.3 is for one requested word, not a generic all-word minimum bank speedup. v0.3 additionally prepares a linear feature contract; direct recurrence is faster than both here. We include no claim for arbitrary circuits or trace lengths.

| 14 variables, seven independent implications; exact count = 2,187 | Proof nodes | Build median ms | Verify median ms |
|---|---:|---:|---:|
| Ordered recognition DAG | 29 | 0.609 | 0.486 |
| Same ordered algorithm, cache disabled (matched proof contract) | 5,101 | 50.770 | 32.354 |
| Adaptive unit/free/component proof DAG | 23 | 0.190 | — |
| Conventional cached DPLL with components, count only | — | 0.079 | — |
| Brute truth table, count only | — | 83.147 | — |

29 vs 5,101 nodes is 175.9× smaller proof node count on this particular structured fixture (not RAM or serialized byte measurement). The same ordered search with memoization is a conventional dynamic programme too. Proof build about 83× faster than uncached proof build, but the stronger conventional cached count-only implementation is faster than adaptive proof build. On connected 12-variable 47-clause fixture, count=4, adaptive proof build 1.750 ms vs conventional count 1.723 ms; on five-pigeons/four-holes 20-variable UNSAT, 13.014 ms vs 8.281 ms. Both equal exact counts. No external CDCL/SAT solver timing, no random-large-instance generalization, no universal advantage. The proof checker time is separately measured in JSON.

## Verify and resource limits

Python 3.12 standard library. Normal and optimized modes use explicit exceptions, not disabled asserts.

```sh
python -Bm applications.recognition_unified.pnp_algebra_replay --verify
python -OBm applications.recognition_unified.pnp_algebra_replay --verify
python -Bm applications.recognition_unified.pnp_algebra_replay --benchmark --repeats 5 --pairs 7 --horizon 7
```

Frozen [SHA-256 certificate](pnp_algebra_certificate.json), [actual example proof DAGs](pnp_example_proofs.json), exhaustive 256 two-variable CNFs plus 300 seeded bounded random formulas vs independent enumeration / conventional cached component DPLL, typed direct trace comparisons, unknown equality/HOLD, wrong/tampered proof controls and source-bound recognition checks. This is a finite code replay, not a proof assistant verification of a general complexity conjecture. Written proofs have explicit finite-model scope.

ECC: at most 64 input variables, 32 steps, 64 nodes/128 edges in the declared graph, 50,000 arithmetic arena nodes, input exponent/degree gate 2^40, explicit coefficient/value 200,000-bit gate and existing sparse expansion degree/term/product gates. Structural IDs are local to one trusted arena; no external object-forgery or authenticated serialization claim. The DAG's resulting degree may exceed input exponent limits. Arithmetic sizes, possible conservative HOLD before canceling expressions, recursion/total resource budgets and finite candidate lists remain. RCE: at most 256 declared variables, 8,192 clauses, 100,000 visited proof states; no proof of general polynomial run time. Scope is finite CNF, not arbitrary learned logic. RIA: at most 64 explicitly declared alternatives, equal-length trace catalogue. Unknown model completeness, noise, model/source provenance and real-world decisions remain unresolved. These implementation gates do not assume P=NP or exclude a counterexample to the research conjecture.
