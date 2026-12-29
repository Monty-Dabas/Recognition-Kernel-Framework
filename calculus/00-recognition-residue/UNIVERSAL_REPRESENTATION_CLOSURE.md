# URRC-1–7 — Universal Recognition and Representation Closure

29 December 2026 (IST). Exact written synthesis and extension of the existing native recognition theorems. “Universal” here is a precise universal property relative to a declared source, allowed paths and typed recognition targets. It is not a claim that every physical system has a proven native representation, that distinct paths are equal, or that every mathematical conjecture is decided.

## 0. Inputs — no new closure axiom

Use [T24 clock-free declared transition arrows](../../theorum/24_clock_free_recognition_seam_cut_calculus.md), [T27 recovered middle and completion](../../theorum/27_rsc_primitive_to_completion_hierarchy.md), [MR-01 typed residuals](../../theorum/morphic_recognition/01_typed_residue_non_cancellation.md), [MR-02 target-faithful minimum memory](../../theorum/morphic_recognition/02_path_blindness_minimal_memory_repair.md), [MR-04 finite linear future completion](../../theorum/morphic_recognition/04_future_complete_linear_recognition.md), [MR-05 typed seam gluing](../../theorum/morphic_recognition/05_seam_memory_gluing.md), and [MR-06 deterministic guarded Lopa](../../theorum/morphic_recognition/06_guarded_lopa_future_equivalence.md). The recent [MCC multi-cut composition](MULTICUT_COMPOSITION.md) supplies a concrete obstruction to premature quotienting.

Use their existing declared data, forgetting extra linear or metric structure where it is not needed: a set of typed objects i with source state carriers X_i, declared arrows e:i→j, deterministic partial transition f_e:D_e→X_j, D_e⊆X_i, and declared typed observations o_i:X_i→Y_i. For total arrows D_e=X_i; for guarded arrows definedness is already part of MR-06's target. If observation equality is a specified equivalence, take its equivalence classes as Y_i. All finite composable words, including the empty word, are compared; a word is admitted at x only if every transition is defined along it. If the inherited arrows have relations, use their actual declared path action and do not identify histories that the chosen target distinguishes. This reads the existing MR-05/MR-06 data jointly, not a new assertion that arbitrary processes have these data. The construction uses neither finite dimensionality nor a finite state count. Finiteness was used for their algorithms/rank bounds, not for the behavioral proof below.

## URRC-1. Existence of canonical Recognition closure

For each finite typed path p:i→j let f_p be its partial composition and let

    b_p(x)=o_j(f_p(x)) if p is admissible at x,
           ⊥_j otherwise,

where ⊥_j is a distinct typed refusal label, never an ordinary observation. Define the full finite-future response

    B_i(x)=(b_p(x))_{p starting at i},
    x ~_i y iff B_i(x)=B_i(y),
    Q_i=X_i/~_i,  q_i(x)=[x].

Equivalently Q_i is the actual image B_i(X_i), not the whole product of freely chosen responses. The image definition avoids arbitrary selection of representatives.

Proof: equality of reports is an equivalence. Empty path gives o_i(x)=o_i(y). Length-one paths give identical enabledness for each e. For any enabled e:i→j, the response of f_e(x) at a continuation p equals the response of x at the concatenated path ep, including refusal. Thus B_j(f_e(x))=B_j(f_e(y)), so f_e(x)~_j f_e(y). Consequently

    q_i(D_e) is the exact domain of the induced arrow,
    fhat_e([x])=[f_e(x)] when e is enabled,
    ohat_i([x])=o_i(x).

Each is well defined. By induction on path length, q_j f_p=fhat_p q_i on the exact admitted domains, and ohat_j fhat_p q_i=b_p there. The induced identity and composition are lawful because they are induced by the original identity and composition. No clock, metric, scalar normalization, positivity hypothesis, or equality of different paths has been inserted. This is a representation existence theorem for an admitted deterministic typed source.

## URRC-2. The universal property, not merely existence

A faithful representation of the same declared target is a surjection r_i:X_i→R_i (restrict its codomain to its actual image if necessary), with induced outputs and deterministic partial arrows, preserving outputs, enabledness in both directions, and every elementary transition. This is exactly the MR-06 faithful-quotient condition, typed as in MR-05.

If r_i(x)=r_i(y), induction on every finite path shows identical enabledness and outputs. Hence the equivalence defined by r_i is contained in ~_i. There is a unique map

    pi_i:R_i→Q_i,  pi_i(r_i(x))=q_i(x),
    q_i=pi_i r_i.

It is well defined by the preceding induction and surjective because q_i is surjective. Output preservation, guard equivalence and arrow intertwining follow on every r_i(x) by the defining identities. Uniqueness follows from surjectivity of r_i. Therefore the canonical Recognition quotient is terminal in the category of faithful quotient representations with arrows commuting with the source maps (and so preserving the structures). A richer faithful representation factors TO the canonical quotient; we do not claim it is reconstructible from the quotient.

If another representation identifies exactly the future-equivalent pairs, pi_i is bijective and preserves all induced data in both directions. This gives uniqueness up to unique source-compatible isomorphism. On finite state sets Q_i has the minimum number of retained states, recovering MR-06; for infinite sets equal cardinality alone does not establish canonicity. Applying the same recognition closure again does nothing: two states of Q_i with equal futures came from equivalent source states and are already equal. Hence the closure construction is idempotent up to its canonical isomorphism.

## URRC-3. Representation independence and typed closure

Suppose two admitted presentations have a specified common typed path/target interface, with identical refusal semantics. If their actual response images coincide at every type, both canonical quotients are that same image, hence have a unique response-preserving isomorphism. The induced actions agree by the prefix-shift identity in URRC-1. If the response images differ, no such identification is inferred. An exact source-preserving change of charts is a sufficient way to establish equality of images; similarity of terminology or scalar traces is not.

In particular a declared residual packet r=(r_1,...,r_k) from MR-01 can be part of the recognized target. Its factorwise closure predicate (every mandated residual is zero in its own type) then descends exactly to Q_i and is preserved along every admitted future. No independent residual is silently canceled. This is the distinction between **closure of the representation calculus** (every lawful composite is represented) and **closure of an actual obligation** (its typed residual is zero). The former is proved by URRC-1; the latter must still be proved for the given source.

For distinct paths p,p' with common start and terminal type, their terminal representatives are identified precisely when they have the same entire declared future response. A shared endpoint reading is insufficient. The theorem creates no path equality, holonomy flatness, unique physical law, or root of a mathematical equation. It establishes uniqueness of minimal representation of a fixed declared behavioral target, not uniqueness or existence of solutions of an arbitrary problem.

## URRC-4. Multiple calculi on the same source: exact joint closure

Take a nonempty family of observation targets on a common declared typed transition system (same guards and finite paths). Let ~^a_i be the full future relation for target a, and let the joint target retain all outputs with their type labels, as in MR-01. A pair of states has equal joint response iff it has equal response in every target:

    ~^joint_i = intersection_a ~^a_i.

Thus Q^joint_i is canonically embedded into prod_a Q^a_i by [x]_joint ↦ ([x]_a)_a. Injectivity follows from the intersection law; its image is exactly the tuples that are jointly realized by a source state. This gives order-independent **joint recognition** of a fixed family of targets, not commutativity of arbitrary transitions. Projection to any constituent is a source-compatible faithful map for that constituent's target. Adding the same target twice leaves the equivalence unchanged. No new closure axiom or assumption of independent sectors is required.

Important no-go: a general joint image is not a freely chosen product. With X={(a,b),(a,c),(d,c)} and only identity action, target 1 reads the first coordinate and target 2 the second. The two marginal canonical representations have two states each; their product has four, but the joint image has only three, missing (d,b). Even though the equivalence relation generated by the union of the two individual equivalences connects all three source states, arbitrary pairs over that common coarser quotient need not be realizable. Thus the framework's flexibility is constrained by shared source compatibility.

## URRC-5. Exact linear gluing and the necessary Smriti dimension

On the already admitted linear MR-04/MR-05 carriers with total linear transitions, equality of observations after every path amounts to x-y in

    N_i^a=intersection_{p:i→j} ker(E_j^a F_p).

Here N_i^a is invariant across the declared arrows, by MR-05 or by prefix composition. The universal quotient is therefore the linear quotient X_i/N_i^a. For two targets set N=N_i^1∩N_i^2, S=N_i^1+N_i^2. Then the canonical joint quotient is isomorphic to the fibre product of the two quotients over their common coarser quotient:

    X_i/N ≅ { (x_1+N_i^1,x_2+N_i^2):
               x_1+S=x_2+S }.

Proof: send x+N to (x+N_i^1,x+N_i^2); kernel exactly N, so injective, and images agree modulo S. Conversely, if x_1-x_2=n_1+n_2 with n_a∈N_i^a, the shared representative x=x_1-n_1=x_2+n_2 realizes both components. All maps are linear and compatible with arrows because F_e preserves both N_i^a and therefore their intersections and sums. This is a genuine exact gluing theorem for the existing linear setting. It does not extend the set example of URRC-4 to an arbitrary product.

For finite-dimensional X_i, with an already declared current observation R_i which is part of the target, N_i⊆ker R_i. By MR-02/MR-04 the exact minimum additional scalar Smriti channels for all declared futures is

    dim ker R_i - dim N_i
      = codim N_i - rank R_i.

Necessity: any faithful linear representation refining R_i must be injective on ker R_i/N_i. Achievability: choose a basis of that quotient and a linear coordinate complement to the rows of R_i in N_i's annihilator; the retained rows can leave the original observation unchanged and supply exactly that many channels. This is the algebraic answer to “can flexibility coexist with minimal closure?”: the carrier may change representation while its minimum target-relevant distinctions are fixed. Nonlinear or full path-history memory has a different minimization theorem; finite state cardinality and scalar linear channel rank are not interchangeable.

## URRC-6. The exact limit boundary: no hidden completion axiom

URRC-1–5 do not rely on a topology or norm. If one transports a directed family of declared target sets increasing to their union, its future kernels decrease, and the common representation injects into the inverse system of compatible quotient records. The kernel of all projections is the intersection of the kernels, so this is exactly the joint law in URRC-4/5. There is no general surjectivity onto all compatible infinite records.

Counterexample (linear, exact): X is the vector space of real sequences of finite support, identity transitions, target at depth n is the first n coordinates. Each finite quotient is R^n and the quotient maps forget later coordinates. The compatible sequence of records (1), (1,1), (1,1,1), ... has no representative in X. Thus exact finite recognition closure does not alone prove all-depth realization, analytic convergence, or source completeness.

Where the inherited [T28](../../theorum/28_recognition_complete_finite_to_infinite_cut_theorem.md) hypotheses already hold — recovered common carrier, recognition-Cauchy bounds on both channels, transported Smriti tails and vanishing faithfulness residual — its conclusions supply norm convergence and target-faithful memory completion on that declared carrier. We invoke those existing theorems only with their hypotheses checked. URRC does not derive those estimates merely from existence of a quotient. Even operator convergence cannot alone preserve the canonical null space: on R with identity action, E_n(x)=x/n has N_n={0} for every n, whereas the norm limit E=0 has N=R. Thus limit recognition can lose a distinction unless the actual target and faithfulness are preserved. No new uniform estimate is assumed here.

## URRC-7. Compatibility test for the developed calculus and actual prime arithmetic

MCC shows that discarding nonempty cut modes may not be stable under composition: two sector arrow families A(s)=s and B(s)=s have means zero but E(BA)=1. If the future target includes this product, premature mean recognition is not an URRC faithful representation. The repair is constrained by the actual future target, not an arbitrary added channel. This is the connection between the universal property and the multi-cut compositional calculus.

The [prime causal innovation](../12-prime-change/CAUSAL_INNOVATION.md) proves that actual raw signed sector memory and its new causal innovation are nonzero in general, while the actual spectral radial defect remains a distinct target. To use URRC for RH one must establish a common source, a faithful target-preserving interface between the actual arithmetic and radial carriers, and the requisite all-depth analytic estimates (or another complete proof). URRC tells exactly what a lawful representation must preserve, but it neither constructs that interface automatically nor proves radial neutrality. No RH closure follows from this universal property.

## Summary and status

The proved common mechanism is canonical behavior/recognition closure: existence, coarsest stable equivalence, unique factorization, idempotence, exact joint source compatibility, finite linear minimum Smriti and an explicit boundary for infinite completion. It synthesizes known quotient, behavioral minimization and linear gluing mechanisms in the native declared-cut/recognition language. Do not claim historical novelty of these general mathematical constructions. “Universal” denotes the terminal quotient for the given target interface; it does not mean all possible mathematics or physical reality has been derived without specifying and verifying its source and lawful actions.

Exact written proofs with counterexamples only. Prior theorem source, certificates and claims unchanged; no new executable replay, independent review, formalization or physical verification is claimed.
