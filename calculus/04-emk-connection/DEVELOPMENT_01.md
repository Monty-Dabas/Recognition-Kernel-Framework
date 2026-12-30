# Development 01 — recognition curvature of ordered sector connections

29 December 2026 (IST) · Exact written development. [Collection](../README.md) · [Core multi-cut law](../00-recognition-residue/MULTICUT_COMPOSITION.md). Prior sources and their claim boundaries are retained; no new certificate replay or physical validation.

Take the declared EMK-C1 connection on each genuine sector, with common derivations delta_i and structure functions c_ij^k independent of the forgotten labels. Write A_i(s)=sum_U chi_U(s) a_(i,U). Because finite averaging commutes with the common linear derivations and multiplication by these common structure coefficients,

    E F_ij - F_ij(E A)
      = E[A_i,A_j]-[EA_i,EA_j]
      = sum_{nonempty U} [a_(i,U), a_(j,U)].

Proof: apply MCC-1 separately to both ordered products, subtract, and cancel the common derivative and frame terms. This is a typed curvature correction induced by sector-forgetting; it is not the entire curvature and no positivity is implied. If frame coefficients vary by sector, their own covariance term must be kept; this formula does not apply unchanged.

Control with one side s: constant derivations and c=0, A_1(s)=s X, A_2(s)=s Y, X=[[0,1],[0,0]], Y=[[0,0],[1,0]]. The mean connection is zero, but every curvature is [X,Y]=diag(1,-1). Thus a flat recognized mean does not certify flat original EMK transport. Distinguish this connection curvature from angular winding, positive radial deformation and distributional seam curvature.
