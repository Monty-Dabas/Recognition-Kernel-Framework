"""Public, offline reference-continuity check; not a cryptographic security audit."""
from dataclasses import dataclass, fields


@dataclass(frozen=True)
class CryptoReferenceContract:
    """Caller-declared public descriptors of the same security experiment.

    Use exact, version-pinned public identifiers for complete specifications;
    never supply private keys, secret state, credentials or live transactions.
    Descriptor equality is not evidence that the implementation obeys them.
    """
    implementation: str
    encoding: str
    key_and_state_model: str
    randomness_model: str
    adversary_model: str
    verification_and_transition_rules: str
    observable_interface: str

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if type(value) is not str or not value.strip():
                raise ValueError("nonempty public descriptor required: " + field.name)


@dataclass(frozen=True)
class CryptoContinuityResult:
    """Only exact equality of supplied public evidence, not a safety verdict."""
    status: str
    differences: tuple[str, ...]


def compare_crypto_reference(before, after, *, before_contract, after_contract):
    """Compare immutable public protected bytes and all declared contract fields.

    DECLARED_MATCH means these inputs match byte-for-byte and field-for-field.
    MISMATCH means the non-interference premise cannot be certified from them.
    Neither result decides actual security, authenticity or transaction validity.
    No hashing, key generation, signing, network access or side effects.
    """
    if type(before) is not bytes or type(after) is not bytes:
        raise ValueError("public protected bytes required")
    if (type(before_contract) is not CryptoReferenceContract
            or type(after_contract) is not CryptoReferenceContract):
        raise ValueError("explicit typed public contracts required")
    differences = []
    if before != after:
        differences.append("protected_bytes")
    for field in fields(CryptoReferenceContract):
        if getattr(before_contract, field.name) != getattr(after_contract, field.name):
            differences.append(field.name)
    return CryptoContinuityResult(
        "MISMATCH" if differences else "DECLARED_MATCH", tuple(differences)
    )
