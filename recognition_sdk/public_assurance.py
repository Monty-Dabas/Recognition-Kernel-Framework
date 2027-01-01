"""Offline synthetic verification certificate for public reference continuity.

Not a signature, attestation of production state, security audit or investment advice.
"""
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import hmac
import json
from pathlib import Path

from .crypto_continuity import CryptoReferenceContract, compare_crypto_reference
from .reference_neutrality import check_reference_neutrality


def _reference(value):
    if type(value) not in (int, str, Fraction):
        raise ValueError("exact reference required")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid reference") from exc


@dataclass(frozen=True)
class LedgerReferenceState:
    """Synthetic/public immutable ledger bytes and separate exact reference."""
    ledger_bytes: bytes
    reference: Fraction

    def __post_init__(self):
        if type(self.ledger_bytes) is not bytes:
            raise ValueError("immutable public ledger bytes required")
        object.__setattr__(self, "reference", _reference(self.reference))


def shift_ledger_reference(state, shift):
    """LNI-1 construction: preserve ledger bytes; change only reference."""
    if type(state) is not LedgerReferenceState:
        raise ValueError("typed ledger state required")
    return LedgerReferenceState(state.ledger_bytes, state.reference + _reference(shift))


def check_ledger_reference(before, after):
    """Conservative byte-equality check, not authentication or ledger validation."""
    if type(before) is not LedgerReferenceState or type(after) is not LedgerReferenceState:
        raise ValueError("typed ledger states required")
    return "LEDGER_UNCHANGED" if before.ledger_bytes == after.ledger_bytes else "LEDGER_CHANGED"


def _canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def generate_public_assurance_certificate():
    """Recompute fixed public synthetic cases; fail closed on any unexpected result."""
    from . import verify_engine_sources
    baseline = verify_engine_sources()
    checks = []
    def check(name, actual, expected):
        if actual != expected:
            raise ValueError("assurance replay mismatch: " + name)
        checks.append({"id": name, "result": actual, "expected": expected})

    before = {"A": Fraction(1, 3), "B": 10, "C": 10}
    after = {k: v + Fraction(7, 5) for k, v in before.items()}
    n = check_reference_neutrality(before, after)
    check("URNP-1/common-rational-shift", n.status, "UNIFORM_SHIFT")
    check("URNP-1/common-shift-value", str(n.common_shift), "7/5")
    check("URNP-1/pairwise-independent-oracle",
          all(after[i]-after[j] == before[i]-before[j] for i in before for j in before), True)
    altered = dict(after, C=after["C"]+1)
    check("URNP-1/differential-shift-negative",
          check_reference_neutrality(before, altered).status, "NONUNIFORM_SHIFT")
    check("URNP-1/non-unit-scale-negative",
          check_reference_neutrality(before, {k: 2*v for k, v in before.items()}).status,
          "NONUNIFORM_SHIFT")

    from dataclasses import replace, fields
    contract = CryptoReferenceContract(
        "public synthetic HMAC-SHA256 fixture v1", "ASCII relative integer",
        "public demo key only", "deterministic fixture", "offline fixture",
        "HMAC equality", "public tag",
    )
    x = str(107-100).encode("ascii")
    y = str(157-150).encode("ascii")
    def compare(a, b, c=contract):
        return compare_crypto_reference(a, b, before_contract=contract, after_contract=c)
    check("CRNI-1/public-boundary-match", compare(x,y).status, "DECLARED_MATCH")
    check("CRNI-1/synthetic-HMAC-match",
          hmac.digest(b"public demo key", x, "sha256") ==
          hmac.digest(b"public demo key", y, "sha256"), True)
    check("CRNI-1/changed-protected-bytes-negative", compare(x,b"8").status, "MISMATCH")
    for f in fields(contract):
        changed = replace(contract, **{f.name: "changed descriptor"})
        check("CRNI-1/changed-" + f.name + "-negative",
              compare(x,y,changed).status, "MISMATCH")

    fixture = {"balances": {"A": 100, "B": 10}, "owners": {"asset-1": "A"}}
    ledger = LedgerReferenceState(_canonical(fixture).encode("ascii"), Fraction(1,3))
    shifted = shift_ledger_reference(ledger, Fraction(7,5))
    check("LNI-1/reference-shift-value", str(shifted.reference-ledger.reference), "7/5")
    check("LNI-1/ledger-byte-projection", check_ledger_reference(ledger, shifted), "LEDGER_UNCHANGED")
    check("LNI-1/decoded-balance-ownership-independent-oracle",
          json.loads(shifted.ledger_bytes) == fixture, True)
    for label, modified in (
        ("balance", {"balances": {"A": 99, "B": 11}, "owners": fixture["owners"]}),
        ("ownership", {"balances": fixture["balances"], "owners": {"asset-1": "B"}}),
    ):
        changed = LedgerReferenceState(_canonical(modified).encode("ascii"), shifted.reference)
        check("LNI-1/changed-" + label + "-negative",
              check_ledger_reference(ledger, changed), "LEDGER_CHANGED")

    here = Path(__file__).resolve().parent
    files = ("__init__.py", "crypto_continuity.py", "reference_neutrality.py",
             "public_assurance.py", "engine_sources.json")
    result = {
        "schema": "recognition-public-assurance-replay-v1",
        "scope": "public synthetic exact replay; not security, ownership, or market certification",
        "engine_baseline": baseline,
        "sdk_source_sha256": {name: hashlib.sha256((here/name).read_bytes()).hexdigest()
                              for name in files},
        "checks": checks,
        "check_count": len(checks),
        "status": "PASS",
    }
    result["content_sha256"] = hashlib.sha256(_canonical(result).encode("ascii")).hexdigest()
    return result


def verify_public_assurance_certificate(certificate):
    """Recompute all checks/source digests; exact canonical equality or refusal."""
    expected = generate_public_assurance_certificate()
    if type(certificate) is not dict or _canonical(certificate) != _canonical(expected):
        raise ValueError("public assurance certificate does not match replay")
    return expected["content_sha256"]
