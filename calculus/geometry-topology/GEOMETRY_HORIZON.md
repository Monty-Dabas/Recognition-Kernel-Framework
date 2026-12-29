# GH-1–4 — EMK geometry to conventional length geometry

29 December 2026 (IST). Exact written continuation of [TH](TOPOLOGY_HORIZON.md), [RHT](../00-recognition-residue/REPRESENTATION_HORIZON.md) and the actual [EMK-G1/G2 declared rotational seam metric](https://github.com/Parveen117/Publications/tree/main/papers/emk-recognition-geometry). Use only its positive symmetric metric domain: X=S¹_L×I with symmetric I about 0, W(v)>0, W(-v)=W(v), g=W(v)du²+dv², A=sqrt(W). In particular the established W_kappa=1+kappa v² on its positive domain qualifies. No metric on an unrelated native carrier is assumed.

## GH-1. Exact local metric preservation and global folding

The inherited reflection j(u,v)=(u,-v) is isometric: its pullback leaves W(v)du²+dv² unchanged. Let r(u,v)=(u,|v|) and Y=S¹_L×I_+, with the induced positive metric on the nonnegative half and mirror boundary at v=0. TH-3 proves the topological orbit correspondence. We now prove the stronger equality of length metrics, including the seam.

For any absolutely continuous path gamma(t)=(u(t),v(t)) (piecewise coordinate charts on the circle), r gamma has normal coordinate |v(t)|, also absolutely continuous. Its derivative has magnitude |v'| almost everywhere: off zero this is the chain rule, and an absolutely continuous scalar function has derivative zero almost everywhere on its zero level set (at differentiability points of accumulation in that level, its difference quotient along those points is zero; isolated level points are countable). Evenness of W gives

    length_Y(r gamma)
      = integral sqrt(W(|v|) u'² + (|v|)'²)
      = integral sqrt(W(v) u'²+v'²)
      = length_X(gamma).

Taking infima over paths yields d_Y(r x,r y)≤d_X(x,y), and also ≤d_X(x,j y). Conversely choose nonnegative representatives x_+,y_+ of the same two orbits. Every Y path between them is an X path of the same length, so d_X(x_+,y_+)≤d_Y(r x,r y). By simultaneous reflection isometry, d_X(x_+,y_+) is either d_X(x,y) or d_X(x,j y). Combining,

    d_Y(r x,r y) = min{d_X(x,y),d_X(x,j y)} = d_X(x_+,y_+).

Thus the exact orbit-metric quotient is the conventional half-cylinder with its intrinsic length metric. This is strictly stronger than finite orbit counts or pointwise matching of metric coefficients, and uses only the given G2 reflection metric. It loses normal side labels off seam, which TH-3 repairs for the target of the original double. Reflected representatives can have identical quotient distance zero while remaining distinct native points.

## GH-2. Actual warped family — completion and a precise finite-distance obstruction

For W_kappa=1+kappa v², kappa≥0, the symmetric positive domain is all real v and W≥1. The length metric on X dominates the flat cylinder distance: integrand ≥sqrt(u'²+v'²). Any metric-Cauchy sequence therefore converges as a sequence of (circle coordinate, real normal coordinate) in the flat product. Around the limit the continuous W is bounded above, so one may connect nearby points within that chart by a normal segment and a shortest small circle arc with metric lengths bounded by a fixed constant times their coordinate differences. Hence convergence is in d_X. This proves completeness of the actual nonnegative family (flat kappa=0 included). By GH-1 the half metric is the restriction of d_X to the closed nonnegative half, which is also complete.

For kappa<0 the positive region is |v|<a=1/sqrt(-kappa). A fixed-u normal segment has length |v_1-v_2|, and any path between its endpoints has length at least that absolute normal difference, so this is their exact intrinsic distance. Take v_n increasing to a with fixed u. Its exact distances make it Cauchy, but there is no point at v=a in the positive metric carrier. Neither the double nor the half is complete in its admitted positive region; the endpoint is at finite normal distance a-v_n. This extends G2's exact finite-distance diagnosis to an explicit conventional metric-completion counterexample. No manifold metric is assigned to the degenerate boundary W=0; adding a metric-completion point and extending a nondegenerate Riemannian tensor there are different questions.

## GH-3. Metric curvature and seam geodesy descend — recognition curvature need not

The G1 coordinate formulas already give K(v)=-A''(v)/A(v) and, in W form,

    K(v)=(W'(v))²/(4 W(v)²)-W''(v)/(2W(v)).

They are even under reflection. In the actual W_kappa family, K(v)=-kappa/(1+kappa v²)², so K factors exactly through r on the positive domain and continuously to the mirror seam. The normal first derivative W'(0)=0, so the established fixed seam is a closed geodesic of length L sqrt(W(0))=L. This uses smooth reflection-compatible warps; G2's odd perturbation already proves that closure of a periodic curve alone does not imply geodesy.

For kappa<0 the absolute curvature grows without bound as v approaches the excluded endpoint because the denominator tends to zero; this is a limit on the represented metric, not a calculation of a distinct native curvature. RHT-4 and G1 T6 distinguish metric curvature from recognition curvature; the conventional metric is invariant under the reflection while full side/transport data are not. Thus a metric-faithful quotient for the specified invariant metric target can still be an unfaithful representation for native orientation, lifted holonomy, or other target memory.

## GH-4. Exact conventional curvature-to-holonomy flux on this chart

Use the actual G2 coframe theta_1=A(v)du, theta_2=dv and its declared connection sign convention omega=A'(v)du. The ordinary exterior derivative gives

    d omega = -A''(v) du wedge dv = K(v) A(v) du wedge dv.

For a positively oriented coordinate rectangle [u0,u1]×[v0,v1], the boundary walk yields

    integral_boundary omega=(u1-u0)(A'(v0)-A'(v1)).

Integrating K A=-A'' across the rectangle gives exactly the same formula by the fundamental theorem of calculus. This proves the continuous conventional flux correspondence on the already admitted smooth chart, not only the polynomial rational controls in G2. For the seam loop v=0 the lift of Levi-Civita circulation is L A'(0)=0 in the declared frame; this exact metric return does not determine the separately declared recognition monodromy (G2 T6 and [HH](HOLONOMY_HORIZON.md)).

GH-1–4 establish a genuine global metric horizon, completeness boundary and exact selected curvature/holonomy correspondence. The native-to-conventional mapping of arbitrary EMK models, unknown physical metric or independent curvature target requires its own compatible source. Existing model and certificate files unchanged; no new executable replay.
