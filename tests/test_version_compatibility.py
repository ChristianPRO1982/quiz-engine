import pytest

from quiz_engine.preparation.version_compatibility import (
    VersionChange,
    classify_version_change,
    parse_version,
)


@pytest.mark.parametrize(
    ("previous", "installed", "expected"),
    [
        ("1.0.0", "1.0.0", VersionChange.UNCHANGED),
        ("1.9.4", "1.10.0", VersionChange.COMPATIBLE),
        ("1.2.0", "1.2.1", VersionChange.COMPATIBLE),
        ("1.9.0", "2.0.0", VersionChange.BLOCKING),
        ("2.0.0", "1.9.0", VersionChange.BLOCKING),
        ("1.2.1", "1.2.0", VersionChange.BLOCKING),
        ("ancien", "1.0.0", VersionChange.BLOCKING),
        ("01.2.3", "1.2.3", VersionChange.BLOCKING),
    ],
)
def test_classification(previous, installed, expected):
    assert classify_version_change(previous, installed) == expected


@pytest.mark.parametrize("version", ["1", "01.2.3", "1.2.3-rc", "1.2.123456789", ""])
def test_invalid_installed_version(version):
    assert parse_version(version) is None
    with pytest.raises(ValueError):
        classify_version_change("1.0.0", version)


@pytest.mark.parametrize(
    ("change", "pending", "blocking", "expected"),
    [
        (VersionChange.UNCHANGED, False, False, (False, False)),
        (VersionChange.UNCHANGED, True, True, (True, True)),
        (VersionChange.COMPATIBLE, False, False, (True, False)),
        (VersionChange.COMPATIBLE, True, True, (True, True)),
        (VersionChange.BLOCKING, False, False, (True, True)),
    ],
)
def test_pending_compatibility_state(change, pending, blocking, expected):
    from quiz_engine.preparation.version_compatibility import compatibility_after_change

    assert (
        compatibility_after_change(change, pending=pending, blocking=blocking)
        == expected
    )
