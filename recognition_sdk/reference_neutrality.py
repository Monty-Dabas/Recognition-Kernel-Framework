"""Exact reference neutrality on a declared, finite, common affine coordinate."""
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class ReferenceNeutralityResult:
    status: str
    common_shift: Fraction | None
    relative_offset_changes: tuple[tuple[str, Fraction], ...]


def _exact(value):
    if type(value) not in (int, str, Fraction):
        raise ValueError("exact integer, rational string or Fraction required")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid exact coordinate") from exc


def check_reference_neutrality(before, after):
    """Check identical participant identities and one common additive shift.

    Coordinates must describe the same scalar quantity in the same units.
    The lexicographically first participant is only a computational anchor.
    This check is about supplied coordinates, not ownership, markets,
    competitive advantage, arbitrary topological maps or real-world truth.
    """
    if not isinstance(before, Mapping) or not isinstance(after, Mapping):
        raise ValueError("participant-to-exact-coordinate mappings required")
    before, after = dict(before), dict(after)
    if (len(before) < 2 or before.keys() != after.keys()
            or any(type(k) is not str or not k.strip() for k in before)):
        raise ValueError("same two or more named participants required")
    names = sorted(before)
    shifts = {k: _exact(after[k]) - _exact(before[k]) for k in names}
    anchor = shifts[names[0]]
    changes = tuple((k, shifts[k] - anchor) for k in names if shifts[k] != anchor)
    return ReferenceNeutralityResult(
        "NONUNIFORM_SHIFT" if changes else "UNIFORM_SHIFT",
        None if changes else anchor,
        changes,
    )
