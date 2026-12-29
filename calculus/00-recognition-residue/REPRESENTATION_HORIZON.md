# RHT-1–8 — The Representation Horizon: native mathematics and conventional recovery

29 December 2026 (IST). Foundational development independent of any individual open problem. The “horizon” is a mathematical boundary between a native presentation and a declared conventional target. It is a metaphor for a change of representation and possible loss of distinctions, not a claim about astrophysical event horizons, physical consciousness, or an empirical law. The objective is to define and prove a common correspondence contract, not assert that all contemporary mathematics has already been derived from one axiom.

## 0. Sources and intellectual decision

Consume [URRC-1–7](UNIVERSAL_REPRESENTATION_CLOSURE.md), [MCC-1–5](MULTICUT_COMPOSITION.md), [T24](../../theorum/24_clock_free_recognition_seam_cut_calculus.md), [T27](../../theorum/27_rsc_primitive_to_completion_hierarchy.md), [MR-01](../../theorum/morphic_recognition/01_typed_residue_non_cancellation.md), [MR-02](../../theorum/morphic_recognition/02_path_blindness_minimal_memory_repair.md), [MR-05](../../theorum/morphic_recognition/05_seam_memory_gluing.md), [MR-06](../../theorum/morphic_recognition/06_guarded_lopa_future_equivalence.md), [N01–N06](../../operator_foundation/theory/01_NATIVE_ALGEBRA.md), [N07–N11](../../operator_foundation/theory/02_COMPLETION_AND_MEMORY.md), [T48](../../theorum/48_emk_algebra_cut_graded_curvature_theorem.md). Compare the published [REP-0 prepared representations](https://github.com/Parveen117/Publications/tree/main/papers/native-recognition-representations), [EMK-G1–G3](https://github.com/Parveen117/Publications/tree/main/papers/emk-recognition-geometry), [NT-4 Hessian intertwiner](https://github.com/Parveen117/Publications/blob/main/papers/native-thermodynamic-curvature/THEOREM.md), and [seam curvature types](https://github.com/Parveen117/Publications/blob/main/SEAM_CURVATURE.md).

We separate three questions: which operations are native; which are preserved by a representation; and which further structures (topology, norm, completeness, domains, measure, physical observables) that representation additionally preserves. Neither syntax nor a matching scalar reading answers all three. The native operator engine remains in its canonical home; no second engine is proposed.

## RHT-1. Contextual recognition extends URRC to mathematical operations

Use the declared typed carriers X_s, indexed by sorts s. Include their existing observations o_s:X_s→Y_s and admitted partial operations f:D_f→X_t with D_f⊆X_(s1)×...×X_(sk), finite arity k. Unary guarded transitions of URRC are the special case k=1. This is a common interface for declared finite-arity operations, not the axiom that every theory has such a presentation. A named relation can be an admitted predicate operation to a separate observed Boolean sort. Undefinedness is a separate typed label, never a value of the observed output.

A context C with input sort s is a finite lawful expression with one hole of sort s, composed using the declared operations and fixed actual carrier parameters of the other sorts. Its result has a declared sort u. Evaluate it only when all required operations are defined. Include the identity hole, and include every admissible syntactic nesting, recording refusal rather than silently dropping it. For x in X_s write

    b_C(x) = o_u(C(x)) if defined, otherwise typed refusal.

Define x ≡_s y iff b_C(x)=b_C(y) for every such context C. This is URRC future recognition with all one-hole operation contexts, rather than only paths of unary actions; actual fixed parameters are part of the declared comparison. Every sort has an observation (a trivial constant may be used where only definedness is a declared target).

**Theorem.** This equivalence is the coarsest congruence compatible with all designated observations and exact operation definedness. In particular every declared operation descends to Q_s=X_s/≡_s.

Proof. Equality of records is an equivalence; the identity context preserves observations. To prove congruence for f, let x_i≡y_i in its input sorts. Replace the arguments one at a time, holding all other actual arguments fixed. The one-hole context f(...,hole,...) shows that definedness of the whole operation agrees before and after each replacement, since refusal is distinct from an output. If defined, for every result context C the composite C(f(...,hole,...)) is an admitted one-hole context. Equality of every such response proves equivalence of the two result states. Induct over the k replacements. Thus f is defined on a tuple of equivalence classes iff it is defined on their representatives, and its result class is unique. This proves descent without linearity, commutativity, a metric, or a clock.

Conversely, any family of equivalences preserving observations, both directions of operation definedness, and operation outputs is preserved by every finite context, by structural induction on the expression. Therefore it identifies only ≡-equivalent states. This proves coarseness. Multiple occurrences of a variable can be treated by sequential replacement of its occurrences; no independent-sector hypothesis is required. For merely unary operations this reduces to URRC. For a conventional structure involving infinite-arity operations, topology or limiting processes, their additional preservation must be proved separately.

## RHT-2. Universal horizon quotient and necessary complement

Let r_s:X_s→R_s be any surjective representation preserving the same outputs, operation definedness in both directions, and all named operations. By the same contextual induction, r_s(x)=r_s(y) implies x≡_s y. Thus the canonical projection q_s:X_s→Q_s factors uniquely:

    X_s --r_s--> R_s --p_s--> Q_s,   q_s=p_s r_s,
    p_s(r_s(x))=[x].

Well-definedness follows from the implication, surjectivity from that of q_s, preservation of operations and their exact domains from representative calculations, uniqueness from surjectivity of r_s. The canonical horizon quotient is the terminal faithful quotient for its chosen contextual target. If r identifies exactly ≡, p is an isomorphism of the declared operations and observations. For a representation that is not onto an entire conventional carrier, restrict to its actual represented image and do not claim recovery of the rest.

For any two target families on the same native operations, the joint contextual equivalence is their intersection (including refusal and source labels). The joint quotient embeds into the product of the two quotients with image the jointly realized pairs, by URRC-4. An arbitrary compatible-looking pair need not be realized. Thus freedom to choose a representation is not freedom to erase source relations.

On the inherited finite-dimensional linear path setting of MR-02/04/05, the exact remaining linear memory to preserve an additional target is rank of that target restricted to the invisible kernel. For an entire algebra, however, observers must preserve multiplication on both sides, not merely future action on a chosen state. N04–N05 show that the invisible kernel of a dagger-algebra quotient is a two-sided dagger-stable ideal. This is a stricter bridge than an observer kernel. MCC supplies concrete missing product terms when the chosen recognition is not a congruence. Neither an observer scalar nor a numerical fit is a universal certificate.

## RHT-3. Exact criterion for a bridge without assuming its existence

Take native N and conventional C with a common declared typed operation signature and common labelled generators. Form the actual finite term expressions t in this signature. Evaluate structurally in both, writing e_N(t), e_C(t) if all operations admit t. The generated carriers consist of the actually evaluated terms, not all elements of an unrelated claimed theory. Define D_N, D_C as their admitted term sets per sort.

**Recovery criterion.** There is a unique surjective bridge b from the generated N to the generated C that sends every labelled generator to its declared counterpart and preserves all operations and their exact domains iff:

    D_N = D_C,
    e_N(t)=e_N(u)  =>  e_C(t)=e_C(u) for every admitted pair of the same sort.

If observations are part of the signature, include their output sorts and require their specified interpretations to be preserved as well. To preserve a fixed external target, additionally check the stated output identity on each admitted term (not an automatic consequence of equality of internally represented elements). The equality of term domains and the kernel inclusion are **tests** to prove from the actual sources, not assumed facts about native and conventional mathematics.

Proof of sufficiency: set b(e_N(t))=e_C(t). The inclusion gives well-definedness; every generated conventional element is of this form, so b is onto. For a tuple of actual source elements choose representative terms t_i. A partial operation f is enabled in the native tuple exactly when f(t_1,...,t_k) is admitted; D_N=D_C makes the same statement in C on their images. For an admitted tuple,

    b(f_N(e_N(t_1),...,e_N(t_k)))
      =e_C(f(t_1,...,t_k))
      =f_C(b(e_N(t_1)),...,b(e_N(t_k))).

This proves the operation intertwining and exact domains. A bridge compatible with the generators and all operations is forced on every term by induction, hence unique.

Necessity: induction on finite terms, using generator matching and preservation/reflection of each partial-operation domain, gives identical term admission and b(e_N(t))=e_C(t). Equality of native term values then forces equality of conventional values. Therefore the displayed tests are exact, not merely sufficient. Equality of the two equality kernels makes b bijective; its inverse preserves operations and domains by surjectivity and exact domain preservation. Conversely an isomorphism forces equality of both kernels. No map is guaranteed when the tests fail.

This is an algebraic correspondence principle valid for the admitted term-generated sector: a conventional mathematical system may be recovered as a quotient, a strict image, or an isomorphic representation, depending on these source tests. It is not a classification of all conceivable structures. The usual congruence/term-algebra mechanisms are established mathematics; their role here is to make the native-to-conventional horizon test precise.

## RHT-4. Actual EMK algebra bridge and a sharp no-go for invalid compression

Use the already established EMK-1/T48/N01 real or rational primitive block aI+bK+cR+dRK, with K^2=I, R^2=-I, RK=-KR. T48 explicitly binds I to the identity, K=[[0,1],[1,0]], R=[[0,-1],[1,0]], RK=[[-1,0],[0,1]]. On the declared common scalar field,

    B(a,b,c,d) = [[a-d,b-c],[b+c,a+d]].

Then for a conventional matrix [[u,v],[w,z]], the inverse coefficients are

    a=(u+z)/2, d=(z-u)/2,
    b=(v+w)/2, c=(w-v)/2.

This proves a bijective linear representation of the full four-dimensional block. The defining relations give the same multiplication table in the matrices, so expansion on the basis proves B(XY)=B(X)B(Y), with the same unit and cut conjugation. Dagger is the actual admitted transpose on this real block: I,K,RK are self-dagger, R is anti-self-dagger, as their matrices show. Accordingly

    B([X,Y])=[B(X),B(Y)],
    B(KXK)=K B(X) K,
    det B(X)=a²-b²+c²-d².

These are explicit source-verified algebraic correspondences, not merely a similarity of symbols. This recovers the conventional M_2 block and its cut-graded operations. It does not identify every UGD/Morphic construction or establish every physical metric.

Sharp distinction: the determinant readout is a valid multiplicative invariant but not a faithful algebra bridge, since det I=det(-I)=1 and I≠-I; it also does not preserve addition. Let P be projection onto the first conventional coordinate. Then PRP=0, but PR²P=-P. So compression across this declared cut does not preserve products: the hidden term is PR(I-P)RP=-P, exactly N06 returning memory.

Stronger universal obstruction from existing N04: if a nonzero algebra homomorphism from the full M_2 block has a nonzero invisible ideal I0, pick nonzero entry a_ij of A∈I0. Then E_pi A E_jq=a_ij E_pq lies in I0 for all p,q. Since a_ij is invertible in the declared field, every matrix unit lies in I0; hence I0=M_2, forcing the homomorphism zero. Contradiction. Therefore every nonzero algebra homomorphism of this full block is injective. A nonzero coordinate observation cannot be made a smaller faithful algebra quotient simply by forgetting the other coordinates. The full-algebra minimum repair in N05 is different from the minimum state observer. Thus some horizons are true isomorphisms, some are lossy readouts, and not every lossy readout is a lawful algebraic quotient.

## RHT-5. Differential and path/holonomy correspondence

For an already declared linear algebra bridge b:A_N→A_C onto its image, set I=ker b. A native derivation delta_N descends if and only if delta_N(I)⊆I: necessity follows from any intertwining b delta_N=delta_C b; sufficiency defines delta_C(bx)=b(delta_N x), well-defined because representative differences lie in I. Since b preserves products,

    delta_C(bx by)=delta_C(bx) by+bx delta_C(by).

This proves recovery of a derivation on an admitted algebraic horizon. If a conventional derivative is independently specified, its equality to this induced derivative is a separate exact check. The same reasoning applies to typed exterior differentials and wedge products where their operation and domain contracts are admitted. It does not claim every classical derivative follows from algebraic descent or that a distributional seam has become an ordinary smooth point.

For declared path transport, suppose b_y U_N(e)=U_C(e)b_x for each arrow e:x→y. Induction, retaining order and compatible domains, gives b_y U_N(p)=U_C(p)b_x for all finite paths. In particular loops intertwine holonomy. If b_x is invertible, their represented holonomies are conjugate; if only a projection, a conventional identity holonomy says b_x(U_N(loop)-I)=0 rather than U_N(loop)=I. MR-02 and MR-03 specify the target-relevant invisible path memory. Winding and its branch data, phase admissibility, spectral and class holonomy, and curvature channels are not identified merely by this product law.

## RHT-6. Topological horizon: recovered topology, not assumed homeomorphism

If a native carrier already has an admitted topology tau_N and a surjective bridge b:X→Y, the topology of the canonical quotient is defined by

    tau_b={U⊆Y: b^(-1)(U)∈tau_N}.

This is a topology because preimages preserve arbitrary unions and finite intersections; b is continuous. For any map g:Y→Z into a topological target Z, g is continuous in tau_b iff g b is continuous: for every open V⊆Z, apply the defining preimage criterion to g^(-1)(V). This proves the exact universal quotient-topology property without adding a metric. Saturated open sets in X (unions of b-fibres) correspond bijectively to opens in tau_b.

If conventional tau_C has already been independently supplied, recovery of that topology requires tau_C=tau_b. If b is bijective and equality holds, b is a homeomorphism; a bijective algebraic map alone is not. Counterexample: the identity map between the discrete and usual topologies on R is a bijective algebraic presentation of addition/multiplication, but the inverse from usual to discrete is not continuous. Thus RHT-1–4 do not silently prove a topological equivalence. On a native domain without admitted topology one may define the coarsest topology making declared observation tests continuous into supplied topological targets: it is generated by preimages of their open sets. The specified targets/preservation test must then decide whether the resulting topology is the intended conventional one. No topology of physical spacetime is inferred.

## RHT-7. Functional-analysis horizon: completion and exact isometry

Use the already admitted N11/T27/T28 positive pairing or cut-generated positive comparison sector, not a universal assumption of positivity. Let the native linear carrier V have a positive semidefinite Hermitian form h, and define N={x:h(x,x)=0}. Cauchy–Schwarz gives h(N,V)=0, so quotient V/N has a positive inner product. Its Hilbert completion is the existing derived representation construction. If an independently supplied conventional Hilbert carrier H has a linear map T:V→H with

    <Tx,Ty>_H=h(x,y)

for all x,y, then ker T=N and T descends to an isometry V/N→H. By Cauchy extension it extends uniquely to an isometric embedding of the native completion onto closure(T V). Proof: image of a Cauchy sequence is Cauchy; norm equality makes the result independent of sequence, preserves norm, and gives onto the closed image by approximating its points. Completeness and density show uniqueness. If the actual range is dense in the whole conventional carrier, it is unitary onto H. For bounded operators with established intertwining on the dense core, continuity extends the equality to the completions. Unbounded operators need their own domains and closed graph/intertwining results.

There is an equally important negative control already in N07: a two-coordinate finite projection p satisfies p†p=p but cut-entry mass M(p)=2, M(p†p)=2≠M(p)^2=4. Hence native cut-mass completion is not automatically a C*-algebra with that norm. N11 constructs a positive bounded cyclic representation only under its separately established functional and bounded-action conditions; faithfulness is an additional check. RHT never assumes those conditions for all native carriers, and does not substitute a conventional Hilbert norm for native mass without proof. IDRC-style compatible finite records and T28 analysis-completion are likewise distinct until their common-carrier conditions are verified.

**Actual infinite-dimensional application — [MH-1–6 mass-to-Hilbert horizon](MASS_TO_HILBERT_HORIZON.md).** On the existing N07 absolute-entry-mass algebra, an explicit faithful bounded representation into conventional operators has operator-norm closure equal to the scalar unitization of the compact ideal. The native image is proper and the inverse coordinate map is not continuous in operator norm, yet its two-sided summable-kernel property proves inverse-closedness and exact full spectral-set correspondence. This is a genuine bridge on the specified infinite carrier, not a universal identification of native and conventional norms.

**Four branch-specific constructive horizons:** [TH topology](../geometry-topology/TOPOLOGY_HORIZON.md), [CH calculus](../01-recognition-seam/CALCULUS_HORIZON.md), [GH geometry](../geometry-topology/GEOMETRY_HORIZON.md), [HH holonomy](../geometry-topology/HOLONOMY_HORIZON.md). These apply the declared source contracts rather than assert a universal derivation. In particular the actual G3 deck-map sign audit distinguishes the tested positive coordinate shift from the inverse-fibre deck.

## RHT-8. The bridge programme: what is now mathematically fixed

For each calculus/topology/geometry/analysis branch, publish a source-bound correspondence packet containing:

1. Native source, sorts, cut and operations with exact domains.
2. Independently declared conventional target and labelled signature/structure.
3. The actual intertwiner or term-domain and equality-kernel proof; distinguish faithful quotient from observation only and isomorphism.
4. All extra topology, differentiation, metric, measure, branch/holonomy, completeness and unbounded-domain contracts relevant to that branch, checked separately.
5. Required complementary Smriti with a source/target-specific minimum where an existing theorem applies; typed residuals and exact negative control.
6. What is recovered, what is not, and whether the correspondence is reversible.

The theorem establishes the common *criterion and construction*, not that all the packets already pass. EMK's finite algebra bridge is an actual exact example with no-go control; existing N11, NT-4, geometric and topological results have their own declared hypotheses. Conventional mathematics is neither discarded nor automatically labelled a quotient of one big source. This is a rigorous research route independent of RH or any other conjecture.

Status: new written synthesis and proof of contextual closure, correspondence tests, and typed extensions; no new executable certificates, formal verification, external review, physical data, or novelty claim for standard algebraic/topological/functional-analytic constructions. Existing source/evidence pins unchanged.
