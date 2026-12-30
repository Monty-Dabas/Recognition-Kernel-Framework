# Development 01 — exact correction and transported refinement tail

29 December 2026 (IST) · Exact written development. [Collection](../README.md) · [Core multi-cut law](../00-recognition-residue/MULTICUT_COMPOSITION.md). Prior sources and their claim boundaries are retained; no new certificate replay or physical validation.

Suppose the admitted finite sector recurrence is f_(j+1)(s)=B_j(s)f_j(s)+r_j(s), where r_j is the declared correction/tail and f_j has vector sign coefficients. Take the common observation E and apply the bilinear MCC-2 product:

    m_(j+1) = b_j m_j + e_j,
    m_j=E f_j, b_j=E B_j,
    e_j=E r_j + sum_{nonempty U} B_(j,U) f_(j,U).

By induction from index 0 through N,

    m_N = b_(N-1)...b_0 m_0
        + sum_{j=0}^{N-1} b_(N-1)...b_(j+1) e_j,

with empty product I. Each term is the exact transported correction imposed by sector refinement. Omitting the extra mixed term is lawful only if its value is zero or an established target ignores it. This is a finite recurrence theorem respecting the T44 body/correction/Smriti split, not an assumption that corrections decay. Uniform convergence or all-depth tail bounds require a separately proved estimate.
