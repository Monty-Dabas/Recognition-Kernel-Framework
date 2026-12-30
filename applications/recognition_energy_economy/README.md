# Recognition Energy Economy (REE)

**Global energy application — recognize only the distinctions that the service actually requires, while preserving trust and necessary memory.**

The programme links adaptive recognition, complementary memory, EMK, C-IEL, Recognition AI, Equilibria and Relational Internet. It proves finite service-equivalence and work/energy accounting conditions, including a strict net-saving gate, shared-event de-duplication and deployment/rebound bounds. It does not equate information with joules or establish measured global energy reduction.

- [REE-1–7 theorem and proofs](https://github.com/Monty-Dabas/Publications/blob/e6b84a7b03d8f3cf1caa839bf8baa9536127b4bc/papers/recognition-energy-economy/THEOREM.md)
- [Immutable upstream sources and evidence ledger](https://github.com/Monty-Dabas/Publications/blob/e6b84a7b03d8f3cf1caa839bf8baa9536127b4bc/papers/recognition-energy-economy/SOURCES.md)
- [Hardware benchmark protocol](HARDWARE.md)
- [Exact Python replay](certificate.py) and [frozen output](CERTIFICATE.json)

From the repository root, run the following:
```sh
python -B -m unittest discover -s applications/recognition_energy_economy -p certificate.py
python -OB -m unittest discover -s applications/recognition_energy_economy -p certificate.py
python -B applications/recognition_energy_economy/certificate.py
```

Exact synthetic replay: 8,192 fixed and 8,192 adaptive oracle comparisons (4,432 infeasible each); 256 box profiles with all 16 cost corners; 896 rank profiles; three multiplexer profiles with matched decision-tree optima. Negative controls include missing evidence, receipt blindness, restricted catalogue, hidden delayed memory, overlapping costs, overhead reversals and rebound. The small two-probe sweep has no strict adaptive advantage; the explicit three-probe multiplexer does versus fixed, ties matched adaptive, and reverses with enough setup overhead. No actual physical energy trials are included.

## Offline paired-cost adapter

Canonical theory and source ledger are pinned above (Publications PR #419). The finite certificate and hardware protocol are mirrored byte-for-byte here for offline replay. `paired_cost.py` conservatively sums operator-supplied matched whole-boundary intervals using exact rationals. It checks unique pair/trace IDs, identical offered/completed counts and declared workload, output, boundary and horizon identifiers. It rejects synthetic joule labels, malformed intervals and mismatched services; it cannot authenticate meter readings or infer service equivalence from identifiers. No live controls, financial actions or production gate changes. See `test_paired_cost.py` for the synthetic fixture and adverse cases. Run `python -B -m unittest discover -s applications/recognition_energy_economy -p test_paired_cost.py`.
