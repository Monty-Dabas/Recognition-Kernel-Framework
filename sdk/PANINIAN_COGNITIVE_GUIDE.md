# Pāṇinian cognitive SDK

One interface over the existing Recognition Kernel, not a separate engine.

## Reproduce locally

Python 3.12, setuptools >=77 and wheel are required for the offline build.
From the repository root:

```sh
python sdk/build_sdk.py --dist /tmp/paninian-dist
python -m venv /tmp/paninian-venv
/tmp/paninian-venv/bin/python -m pip install --no-index --no-deps /tmp/paninian-dist/*.whl
cd /tmp
/tmp/paninian-venv/bin/python -I -m sdk.paninian_sdk_example
/tmp/paninian-venv/bin/python -I -O -m sdk.paninian_sdk_example
```

See [the executable example](paninian_sdk_example.py) and [installed-wheel CI](../.github/workflows/paninian-sdk-wheel.yml).
For curvature prediction install the optional rkl-curvature dependency (NumPy).

## Interface

| Capability | Entry point |
|---|---|
| Grammar and typed semantic comparison | PaninianCognitive.inspect |
| Context memory | admit_claim |
| Grammar, semantic and context evidence | observe / receive / predict |
| Adaptive numeric execution | execute |
| IEL execution receipts | export_execution_memory / restore_execution_memory |

The three learning domains use distinct evidence contracts. Labels and authorization are supplied by callers. Typed claims are not unrestricted natural-language parsing. The execution adapter operates on a scoped numeric grammar feature. IEL receipt functions are supplied by the caller.

## Existing foundations

- [Grammar research corpus](../research/panini_grammar/)
- [Compiled instruction format](../proof_lab/paninian_instruction_format.py)
- [Seam calculus](../proof_lab/paninian_seam_calculus.py)
- [Typed semantic normalizer](../proof_lab/semantic_paninian_normalizer.py)
- [Native operator foundation](../operator_foundation/)
- [Historical Paninic CCR work](https://github.com/Monty-Dabas/Publications/tree/main/papers/native-paninic-ccr-return)

These are entry points, not a complete historical integration inventory. The installed wheel stages a scoped dependency closure; it does not package the entire research corpus. No separate HDK repository is assumed.
