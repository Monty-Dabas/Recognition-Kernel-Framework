# Development 01 — clock-free composition ledger

29 December 2026 (IST) · Exact written development. [Collection](../README.md) · [Core multi-cut law](../00-recognition-residue/MULTICUT_COMPOSITION.md). Prior sources and their claim boundaries are retained; no new certificate replay or physical validation.

For arrows over actual, identified Q-sectors, take the coarse recognition E at a fixed cut depth. MCC-2 gives R(BA)=R(B)R(A)+Delta(B,A). The defect identity for C,B,A gives two equivalent ledgers for the same actual composite, independent of bracket choice. Explicitly the retained correction for three arrows is

    E(CBA)-(EC)(EB)(EA)
      = Delta(C,BA)+(EC)Delta(B,A)
      = Delta(CB,A)+Delta(C,B)(EA).

For an ordered finite sequence A_n...A_1, let R_j=E(A_j...A_1) and R_0=I. Then R_j=(EA_j)R_(j-1)+Delta(A_j,A_(j-1)...A_1). Induction proves the exact sum of transported corrections, with the j-th correction left-multiplied by the later coarse arrows. No external clock is required: j is a position in a declared composable path. A target sensitive to the original path still requires its own SH-1 or MR memory. T24's projector seam differential is not relabelled as Delta.
