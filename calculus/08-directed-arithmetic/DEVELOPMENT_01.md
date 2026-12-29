# Development 01 — certified enclosure of sector-composition defect

29 December 2026 (IST) · Exact written development. [Collection](../README.md) · [Core multi-cut law](../00-recognition-residue/MULTICUT_COMPOSITION.md). Prior sources and their claim boundaries are retained; no new certificate replay or physical validation.

Use the exact defect Delta=sum_{U nonempty} B_U A_U. Suppose provided source-bound enclosures certify ||A_U-a_U||≤r_U and ||B_U-b_U||≤s_U in a compatible submultiplicative norm, where a_U,b_U are known centres. Expansion gives B_U A_U-b_U a_U=b_U(A_U-a_U)+(B_U-b_U)a_U+(B_U-b_U)(A_U-a_U). Hence

    ||Delta - sum_U b_U a_U||
       ≤ sum_U (||b_U|| r_U + s_U ||a_U|| + s_U r_U).

No correlation between errors is assumed. The radius must include any error in evaluating the centre and rounding the bound, under T45/T47; the displayed radius is not automatically a machine-certified enclosure. A result near numerical zero cannot be treated as exact zero or as strict positivity without a justified outward interval. This gives a dedicated proof-bearing numerical adapter for mixed-cut memory while preserving the earlier separation of arithmetic error and analytic tail.
