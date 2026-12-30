import re
from pathlib import Path


_SEMVER_PATTERN = re.compile(
    r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
)


def parse_version(version: str) -> tuple[int, int, int]:
    match = _SEMVER_PATTERN.fullmatch(version)
    if match is None:
        raise ValueError(f"Invalid semantic version: {version!r}")

    prerelease = match.group(4)
    if prerelease and any(
        identifier.isdigit()
        and len(identifier) > 1
        and identifier.startswith("0")
        for identifier in prerelease.split(".")
    ):
        raise ValueError(f"Invalid semantic version: {version!r}")

    return (
        int(match.group(1)),
        int(match.group(2)),
        int(match.group(3)),
    )


VERSION = Path(__file__).with_name("VERSION").read_text(encoding="ascii").strip()
VERSION_TUPLE = parse_version(VERSION)
