"""Check that the manifest version is valid SemVer and above the latest release tag.

Usage:
    check_version.py MANIFEST              # compare with the latest v* git tag
    check_version.py MANIFEST --tag TAG    # check that TAG matches the manifest
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

SEMVER = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*)?$"
)


def parse(version: str) -> tuple[tuple[int, int, int], tuple] | None:
    """Return a sortable key for a SemVer string, or None if invalid."""
    match = SEMVER.match(version)
    if not match:
        return None
    core = (int(match.group(1)), int(match.group(2)), int(match.group(3)))
    if match.group(4) is None:
        # A release ranks above all of its pre-releases.
        return core, (1,)
    identifiers = tuple(
        (0, int(part), "") if part.isdigit() else (1, 0, part)
        for part in match.group(4).split(".")
    )
    return core, (0, identifiers)


def latest_tag(tags: list[str]) -> str | None:
    """Return the highest SemVer tag (``v`` prefix) among tags."""
    valid = [tag for tag in tags if tag.startswith("v") and parse(tag[1:])]
    return max(valid, key=lambda tag: parse(tag[1:]), default=None)


def git_tags() -> list[str]:
    """List the v* tags of the repository."""
    result = subprocess.run(
        ["git", "tag", "--list", "v*"], capture_output=True, text=True, check=True
    )
    return result.stdout.split()


def read_version(manifest: str) -> str:
    """Read the version of an integration manifest."""
    return json.loads(Path(manifest).read_text(encoding="utf-8")).get("version", "")


def main(argv: list[str]) -> int:
    """Command line entry point."""
    if len(argv) not in (1, 3) or (len(argv) == 3 and argv[1] != "--tag"):
        print(__doc__)
        return 2
    version = read_version(argv[0])
    if not parse(version):
        print(f"::error title=Version::'{version}' in {argv[0]} is not SemVer.")
        return 1
    if len(argv) == 3:
        if argv[2] != f"v{version}":
            print(
                f"::error title=Version::Tag {argv[2]} does not match "
                f"the manifest version {version}."
            )
            return 1
        print(f"Tag {argv[2]} matches the manifest.")
        return 0
    latest = latest_tag(git_tags())
    if latest and parse(version) <= parse(latest[1:]):
        print(
            f"::error title=Version::Bump the version in {argv[0]}: "
            f"{version} must be greater than the latest release {latest}."
        )
        return 1
    print(f"Version {version} > {latest or 'no release yet'}: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
