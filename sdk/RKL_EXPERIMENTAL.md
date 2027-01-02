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
- The review wheel staging now includes experimental learning, network and physics adapter modules. Curvature requires optional NumPy. Installed-wheel verification remains required.

## Release gate

Require all RKL tests in both interpreter modes, existing SDK and engine regression tests, installed-wheel verification, explicit packaging decisions for learning dependencies, review of provenance and trust boundaries, and matched performance benchmarks before any speed claim. Do not merge on the strength of this document alone.

## RKL-18–20 closure status

The existing Lorentz and observer-curvature synthetic controls have a scoped adapter. AI and Panini adapters are not yet integrated. The matched residue benchmark is wired into SDK CI; no measured speed claim until the artifact is reviewed. RKL-20 remains a release gate: no stable version or merge until all regression and wheel checks pass, trust boundaries are reviewed, and remaining application integration is explicitly scoped.
