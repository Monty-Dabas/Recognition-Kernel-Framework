# Self-modifying recognition calculus (SMRC-1–8)

30 December 2026 · additive continuation of the frozen RROC chapter.

A recognizer can be recognized, improved and checked without pretending it already knows the missing source value. SMRC develops the exact innovation sequence; a moving-target overlap law; operator-context migration and mixed-context cost; an affine adaptive-acquisition no-go; and a positive low-rank recognition branch with a checkable stopping rule.

- [Written proofs and pinned source audit](THEOREM.md)
- [Executable exact recognizer](self_recognition.py)
- [Deterministic replay](verify.py)
- [Finite certificate](CERTIFICATE.json)

## Exact coordinate-acquisition examples

| Admitted positive Gram fixture | Minimum fixed coordinate bank | Adaptive actual readings |
| --- | ---: | ---: |
| 8×8 rank 1 | 36 | 15 |
| 16×16 rank 2 | 136 | 45 |
| 32×32 rank 4 | 528 | 150 |
| AEG-compatible 16 marked letters, two complementary directions | 136 | 45 |

The proofs establish the fixed lower bound across the rank-capped PSD class and the adaptive Schur upper bound under the same coordinate-probe model. These synthetic rational tests include exact matrix reconstruction. Pivoted Schur recovery is standard; no superiority over conventional adaptive implementations, unrestricted sensing, measured energy or speed is claimed. In a full affine linear source with a fixed target, fixed total linear probes and value-independent costs, adaptive acquisition cannot beat the optimal static bank. That no-go is a separate theorem, not an assumption about the positive rank-constrained class.

Replay from this directory:

    python3 -B verify.py --check
    python3 -O -B verify.py --check

8,046 deterministic exact checks across 28 groups, including 495 rational Gram recoveries and 272 finite-field policy comparisons. No previous certificate was altered or rerun; no actual physical source or RH sign premise was verified by these controls.

## Integration

Propose this chapter immediately after RROC in calculus/00-recognition-residue. The dependency is pinned RROC PR #22 head a91a5099de37325f79e037a24c03cae15ff2167a. Keep the draft stacked on that branch while it is unmerged. Do not change main, the frozen RROC tree or the previous central README. Repository CI and independent review are separate from standalone exact replay. No automatic merge.
