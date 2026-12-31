"""Format des versions déclarées par les plugins."""

import re

_VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def parse_version(value: str) -> tuple[int, int, int] | None:
    if len(value) > 12 or _VERSION.fullmatch(value) is None:
        return None
    major, minor, patch = (int(part) for part in value.split("."))
    return major, minor, patch
