# RKL experimental integration

RKL-0–14 are experimental source-tree components. RKL-15 defines the release gate, not a release certificate.

## Reproduction

From the repository root, using Python 3.12:

```sh
python -m pip install -r applications/recognition_unified/learning_requirements.txt
python -B -m unittest discover -s sdk -p 'test_rkl*.py'
python -OB -m unittest discover -s sdk -p 'test_rkl*.py'
```

## Boundaries

- Canonical SDK/RIP performs exact typed linear factorization. No inferred cross-domain semantics.
- Recognition Ledger updates require supplied labels. Curvature recognition is a finite comparison, not proof of label truth.
- Evidence sharing is bounded, local and caller-authorized; no cryptographic identity or network transport.
- Route costs are declared or supplied by an authorized caller, not measured performance.
- Audit hashes are not signatures.
- Only the base RKL compiler is currently staged in the wheel; the learning and network modules are source-tree experiments.

## Release gate

Require all RKL tests in both interpreter modes, existing SDK and engine regression tests, installed-wheel verification, explicit packaging decisions for learning dependencies, review of provenance and trust boundaries, and matched performance benchmarks before any speed claim. Do not merge on the strength of this document alone.
