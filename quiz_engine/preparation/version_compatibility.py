"""Règles de comparaison des versions déclarées par les plugins."""

from enum import StrEnum

from quiz_engine.contracts.version import parse_version


class VersionChange(StrEnum):
    UNCHANGED = "unchanged"
    COMPATIBLE = "compatible"
    BLOCKING = "blocking"


def classify_version_change(previous: str, installed: str) -> VersionChange:
    current = parse_version(installed)
    if current is None:
        raise ValueError("Installed plugin version must use MAJOR.MINOR.PATCH.")
    old = parse_version(previous)
    if old is None:
        return VersionChange.BLOCKING
    if old == current:
        return VersionChange.UNCHANGED
    if old[0] == current[0] and current > old:
        return VersionChange.COMPATIBLE
    return VersionChange.BLOCKING


def compatibility_after_change(
    change: VersionChange, *, pending: bool, blocking: bool
) -> tuple[bool, bool]:
    """Retourner si une vérification reste attendue et si elle est bloquante."""
    if change == VersionChange.UNCHANGED:
        return pending, blocking
    if change == VersionChange.BLOCKING:
        return True, True
    return True, blocking
