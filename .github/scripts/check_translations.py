"""Check that every translation file has exactly the keys of strings.json.

Each text must also use the same {placeholders} as in strings.json: Home
Assistant fills them by name, so a renamed placeholder shows up raw.

Usage:
    check_translations.py INTEGRATION_DIR [LANGUAGE ...]   # default: en fr
"""

from __future__ import annotations

import json
from pathlib import Path
import re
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


_PLACEHOLDER = re.compile(r"\{(\w+)\}")


def leaves(data: object, prefix: str = "") -> dict[str, str]:
    """Return the text of every leaf of a JSON object, by dotted path."""
    if isinstance(data, dict):
        found: dict[str, str] = {}
        for key, value in data.items():
            found |= leaves(value, f"{prefix}{key}.")
        return found
    return {prefix.rstrip("."): str(data)}


def placeholders(text: str) -> set[str]:
    """Names of the {placeholders} of a text."""
    return set(_PLACEHOLDER.findall(text))


def placeholder_mismatches(reference: dict, other: dict) -> dict[str, tuple[set, set]]:
    """Keys whose placeholders differ: key -> (expected, found)."""
    ref, oth = leaves(reference), leaves(other)
    mismatches: dict[str, tuple[set, set]] = {}
    for key, text in ref.items():
        if key in oth and placeholders(text) != placeholders(oth[key]):
            mismatches[key] = (placeholders(text), placeholders(oth[key]))
    return mismatches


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
        translation = json.loads(path.read_text("utf-8"))
        missing, extra = compare(reference, translation)
        for key in sorted(missing):
            print(f"::error file={path}::Missing key {key}")
        for key in sorted(extra):
            print(f"::error file={path}::Key {key} is not in strings.json")
        mismatches = placeholder_mismatches(reference, translation)
        for key, (expected, found) in sorted(mismatches.items()):
            print(
                f"::error file={path}::Key {key} uses placeholders "
                f"{sorted(found)} instead of {sorted(expected)}"
            )
        ok = ok and not missing and not extra and not mismatches
    if ok:
        print(f"Translations {', '.join(languages)}: OK")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
