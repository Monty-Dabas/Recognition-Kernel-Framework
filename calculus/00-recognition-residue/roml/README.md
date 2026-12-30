# Recognition Observation-Model Learning (ROML-1–9)

30 December 2026 · additive continuation of SMRC and RROC.

**The learner is not supplied the recognition operator, sensor matrix, hidden states, or operator algebra.** It sees executable raw token labels and exact repeatable word reports. From these it derives the minimum behavioral state space, observation, unknown transformations, and complete finite operator-relations presentation where the declared rank cap is valid. A separate adapter learns unknown deterministic guarded transitions from symbolic reports.

- [Complete proofs and pinned source audit](THEOREM.md)
- [Raw-trace learner](LEARNER.py)
- [Exact replay](verify.py)
- [Deterministic certificate](CERTIFICATE.json)

## Concrete raw-source recoveries

| Hidden source (synthetic) | Recovered minimum state dimension | Actual distinct word queries | Exhaustive rank-cap horizon bank |
| --- | ---: | ---: | ---: |
| EMK rational two-token block (rotation/swap unknown to learner) | 2 | 8 | 15 |
| Rational three-dimensional two-token source | 3 | 15 | 63 |
| Rational four-dimensional two-token source | 4 | 24 | 255 |
| Five hidden directions with only one reachable mode | 1 | 6 | 10 |
| Positive scalar moment source of rank 8 | 8 | 16 | 16 |

The exhaustive bank is a valid reference construction, not a lower bound on the number of queries or an optimized conventional learner. The exact adaptive update derives a nonzero Schur complement for a new Hankel direction on every counterexample. It recovers EMK's four-dimensional observed algebra including the signed rotation, swap and anticommuting relations without supplying those relations as inputs. An additional manifest-extension control learns a new interaction, raises the state rank from one to two, and detects the failure of an old operator identity while preserving and reusing all old raw records. The ideal rank-cap horizon is sharp at 2R−1 even among normalized positive finite moment responses. Without any verified cap or equivalent evidence, finite-data global certification is impossible; the learner returns provisional or unresolved status. It cannot invent raw access, authenticate the manifest or source contract, or identify invisible physical states.

Replay from this directory (the unchanged adjacent SMRC field adapter is required):

    python3 -B verify.py --check
    python3 -O -B verify.py --check

2,774 deterministic exact checks across 34 groups. The certificate retains the learned EMK matrices, discovered right-relations table, raw readings, representative positive-source depth examples, and negative controls. All synthetic oracle comparisons are exact; no source measurements or framework-wide physical claims.

## Integration

Add after SMRC under calculus/00-recognition-residue/roml. Dependency: SMRC draft PR #23 head c3e4459c886f3bd489bc3e8f1a28b0f7a7c45fcf. Stacked draft while SMRC is unmerged; preserve every previous source and certificate. Private local replay does not replace repository CI and independent review; no automatic merge.
