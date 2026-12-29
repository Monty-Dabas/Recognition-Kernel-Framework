# Development 01 — iterated jumps and missing mixed channels

29 December 2026 (IST) · Exact written development. [Collection](../README.md) · [Core multi-cut law](../00-recognition-residue/MULTICUT_COMPOSITION.md). Prior sources and their claim boundaries are retained; no new certificate replay or physical validation.

On the actual finite normal-crossing sector carrier of SC-12/SC-16, write alpha(s)=sum_T chi_T(s) a_T. For a subset J of distinct cuts, define Delta_J as the ordered alternating jump across every cut in J, where Delta_i alpha=alpha(s_i=+1)-alpha(s_i=-1). Substitution gives

    Delta_J alpha(s outside J)
      = 2^|J| sum_{T containing J} chi_(T minus J)(s) a_T.

Proof: a term with i outside T is killed by Delta_i; otherwise Delta_i removes chi_i and multiplies by 2. Distinct alternating differences commute on a genuine sector assignment. In particular the full mixed jump is 2^|P| a_P, and averaging over the complementary labels isolates 2^|J| a_J. Hence all face-averaged jumps for nonempty J recover every nonempty mode; first-order averaged jumps alone miss higher interactions. With 2 signs, alpha(s,t)=st has zero averaged first jumps but mixed jump 4. This concerns finite trace coordinates only; it neither changes the stratified differential nor inserts products of delta currents. The original admissibility and distributional hypotheses stay in force.
