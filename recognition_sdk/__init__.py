"""Recognition Kernel SDK 1.0 release candidate, exact finite public API.

Uses the canonical engines. Only the documented names are the SDK contract.
No inference, approximation, authorization, or certificate generation.
"""
from dataclasses import dataclass
from collections.abc import Mapping
from pathlib import Path
import hashlib
import json
import sys

from applications.recognition_unified import representation as _rep
from applications.recognition_unified import purpose_network as _pn
from applications.recognition_unified.fast import Vector as _Vector
from applications.recognition_spectral import engine as _spectral

from .crypto_continuity import (
    CryptoReferenceContract, CryptoContinuityResult, compare_crypto_reference,
)

from .reference_neutrality import ReferenceNeutralityResult, check_reference_neutrality

from .public_assurance import (
    LedgerReferenceState, shift_ledger_reference, check_ledger_reference,
    generate_public_assurance_certificate, verify_public_assurance_certificate,
)

__version__ = "1.0.0rc2"
Axis = _rep.Axis
Schema = _rep.Schema
View = _rep.View
Encoded = _rep.Encoded
Recipe = _pn.Recipe
Unavailable = _pn.Unavailable
Network = _pn.Network
compile_purpose = _pn.compile_purpose
compile_prepared = _rep.compile_prepared
make_view = _rep.make_view
identity_view = _rep.relational
compile_encoder = _rep.compile_encoder
join = _rep.join
compose = _rep.compose
compile_transfer = _rep.transfer
box_read = _rep.box_read
bound_gate = _rep.bound_gate
Sample = _spectral.Sample
prepare_spectral = _spectral.prepare
compile_spectral_bank = _spectral.compile_bank

__all__ = [
    "__version__", "Axis", "Schema", "View", "Encoded", "Recipe", "Unavailable",
    "Network", "compile_purpose", "compile_prepared", "make_view", "identity_view",
    "compile_encoder", "join", "compose", "compile_transfer", "box_read",
    "bound_gate", "Sample", "prepare_spectral", "compile_spectral_bank",
    "Readout", "compile_readout", "compile_word_readout", "verify_engine_sources",
    "CryptoReferenceContract", "CryptoContinuityResult", "compare_crypto_reference",
    "ReferenceNeutralityResult", "check_reference_neutrality",
    "LedgerReferenceState", "shift_ledger_reference", "check_ledger_reference",
    "generate_public_assurance_certificate", "verify_public_assurance_certificate"
]


@dataclass(frozen=True)
class Readout:
    """Immutable typed, precompiled transfer. Instantiate via compile functions.

    Inputs are actual supplied observation coordinates of source.target, not
    hidden carrier values. Record labels are caller labels, not authentication.
    """
    source: View
    target: View
    _adapter: object

    def read(self, record_id, values, *, units):
        if isinstance(units, (str, bytes)) or tuple(units) != tuple(axis.unit for axis in self.source.target.axes):
            raise ValueError("observation units mismatch")
        if isinstance(values, (str, bytes)):
            raise ValueError("observation values must be an ordered collection")
        value = _Vector.from_values(values)
        # Encoded validates width, nonempty ID and exact typed representation.
        observed = Encoded(self.source, record_id, value)
        return self._adapter.apply(observed)


@dataclass(frozen=True)
class _IdentityAdapter:
    source: View
    encode: object

    def apply(self, observed):
        if type(observed) is not Encoded or observed.view != self.source:
            raise ValueError("incompatible representation")
        # Identity rows admit every coordinate vector. The existing encoder
        # applies the declared target; no dependent consistency rows exist.
        return self.encode(observed.record, observed.value)


def _identity_source(source):
    n = len(source.source.axes)
    return len(source.matrix) == n and all(
        all(v == int(i == j) for j, v in enumerate(row))
        for i, row in enumerate(source.matrix))


def compile_readout(source, target):
    """Compile exact image consistency + target factorization once; fails if blind."""
    if type(source) is not View or type(target) is not View:
        raise ValueError("typed source and target views required")
    if source.source != target.source:
        raise ValueError("source schema mismatch")
    adapter = (_IdentityAdapter(source, _rep.compile_encoder(target))
               if _identity_source(source) else _rep.transfer(source, target))
    return Readout(source, target, adapter)


def _signed_inverse(action):
    """For e_i A = s_i e_j, map each destination column to (i, s_i)."""
    n = len(action.source.axes)
    inv = {}
    for i, row in enumerate(action.matrix):
        nz = [(j, v) for j,v in enumerate(row) if v]
        if len(nz) != 1 or nz[0][1] not in (-1,1) or nz[0][0] in inv:
            return None
        j, sign = nz[0]
        inv[j] = (i, sign)
    return tuple(inv[j] for j in range(n)) if len(inv) == n else None


def _pull_target(target, actions, word):
    maps = {label: _signed_inverse(actions[label]) for label in set(word)}
    if all(maps[label] is not None for label in word):
        rows = target.matrix
        for label in reversed(word):
            permutation = maps[label]
            rows = tuple(tuple(r[i] if sign == 1 else -r[i] for i,sign in permutation)
                         for r in rows)
        return View(target.source, target.target, rows)
    # Every non-monomial (or non-unit-scaled) action keeps the general exact
    # typed composition, for the entire mixed word.
    pulled = target
    for label in reversed(word):
        pulled = _rep.compose(actions[label], pulled)
    return pulled


def compile_word_readout(source, target, actions, word):
    """Opt-in, fixed ordered world-action word: pull back only the requested target.

    The source and target have one declared carrier. Every action must be a
    same-carrier typed View, and all labels (even unused ones) are validated.
    The full declared word is fixed when compiled; a different word recompiles.
    This is not arbitrary all-future closure or state reconstruction.
    """
    if type(source) is not View or type(target) is not View or source.source != target.source:
        raise ValueError("compatible typed source and target required")
    if not isinstance(actions, Mapping):
        raise ValueError("action mapping required")
    actions = dict(actions)
    if len(actions) > 32 or any(
            type(k) is not str or not k or type(v) is not View
            or v.source != source.source or v.target != source.source
            for k, v in actions.items()):
        raise ValueError("same-carrier typed actions required")
    if isinstance(word, (str, bytes)):
        raise ValueError("word must be an ordered collection of labels")
    word = tuple(word)
    if len(word) > 256 or any(type(label) is not str or label not in actions for label in word):
        raise ValueError("declared action word (0..256 labels) required")
    return compile_readout(source, _pull_target(target, actions, word))

def verify_engine_sources():
    """Compare local canonical bytes to the bundled baseline (not a signature)."""
    here = Path(__file__).resolve().parent
    manifest = json.loads((here / "engine_sources.json").read_text(encoding="utf-8"))
    root = here.parent
    for relative, digest in manifest["files"].items():
        path = root / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("pinned engine source missing or changed: " + relative)
        name = relative.removesuffix(".py").replace("/", ".").removesuffix(".__init__")
        module = sys.modules.get(name)
        if module is not None:
            origin = getattr(module, "__file__", None)
            if origin is None or Path(origin).resolve() != path.resolve():
                raise ValueError("different engine module already loaded: " + name)
    return manifest["sdk_baseline"]
