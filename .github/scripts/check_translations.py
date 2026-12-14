"""Check that every translation file has exactly the keys of strings.json.

Usage:
    check_translations.py INTEGRATION_DIR [LANGUAGE ...]   # default: en fr
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

DEFAULT_LANGUAGES = ("en", "fr")


def flatten(data: object, prefix: str = "") -> set[str]:
    """Return the dotted paths of all the leaves of a JSON object."""
    if isinstance(data, dict):
        keys: set[str] = set()
        for key, value in data.items():
            keys |= flatten(value, f"{prefix}{key}.")
        return keys
    return {prefix.rstrip(".")}


def compare(reference: dict, other: dict) -> tuple[set[str], set[str]]:
    """Return (missing, extra) keys of other compared with reference."""
    ref, oth = flatten(reference), flatten(other)
    return ref - oth, oth - ref


def main(argv: list[str]) -> int:
    """Command line entry point."""
    if not argv:
        print(__doc__)
        return 2
    folder = Path(argv[0])
    languages = argv[1:] or DEFAULT_LANGUAGES
    strings = folder / "strings.json"
    if not strings.exists():
        print(f"No {strings}: nothing to check.")
        return 0
    reference = json.loads(strings.read_text(encoding="utf-8"))
    ok = True
    for language in languages:
        path = folder / "translations" / f"{language}.json"
        if not path.exists():
            print(f"::error file={path}::Missing translation file.")
            ok = False
            continue
        missing, extra = compare(reference, json.loads(path.read_text("utf-8")))
        for key in sorted(missing):
            print(f"::error file={path}::Missing key {key}")
        for key in sorted(extra):
            print(f"::error file={path}::Key {key} is not in strings.json")
        ok = ok and not missing and not extra
    if ok:
        print(f"Translations {', '.join(languages)}: OK")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
