"""Bilingual release notes: check a pull request body, extract notes, update the changelog.

The pull request body must hold a non-empty ``## English`` section and a
non-empty ``## Français`` section (see .github/pull_request_template.md).
HTML comments and headings alone do not count as content.

Usage:
    release_notes.py check                 # body read from $PR_BODY
    release_notes.py extract OUTPUT        # body read from $PR_BODY
    release_notes.py changelog CHANGELOG VERSION DATE NOTES_FILE
"""

from __future__ import annotations

import os
from pathlib import Path
import re
import sys

LANGUAGES = ("English", "Français")
CHANGELOG_MARKER = "<!-- releases -->"

_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_H2 = re.compile(r"^##\s+(.+?)\s*#*\s*$")
_HEADING = re.compile(r"^#{1,6}\s")


def strip_comments(text: str) -> str:
    """Remove HTML comments."""
    return _COMMENT.sub("", text)


def split_sections(body: str) -> dict[str, list[str]]:
    """Return the lines of each level-2 section, keyed by its title."""
    sections: dict[str, list[str]] = {}
    current: list[str] | None = None
    for line in strip_comments(body).replace("\r\n", "\n").split("\n"):
        if match := _H2.match(line):
            current = sections.setdefault(match.group(1).strip(), [])
            continue
        if current is not None:
            current.append(line)
    return sections


def has_content(lines: list[str]) -> bool:
    """Tell whether a section holds anything besides headings and blanks."""
    return any(line.strip() and not _HEADING.match(line) for line in lines)


def clean_section(lines: list[str]) -> str:
    """Drop empty sub-sections and surrounding blank lines."""
    blocks: list[list[str]] = [[]]
    for line in lines:
        if _HEADING.match(line):
            blocks.append([line])
        else:
            blocks[-1].append(line)
    kept: list[str] = []
    for block in blocks:
        heading = block[0] if block and _HEADING.match(block[0]) else None
        content = block[1:] if heading else block
        if not has_content(content):
            continue
        if kept:
            kept.append("")
        if heading:
            kept.extend([heading, ""])
        kept.extend(_trim(content))
    return "\n".join(kept)


def _trim(lines: list[str]) -> list[str]:
    start, end = 0, len(lines)
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return [line.rstrip() for line in lines[start:end]]


def check(body: str) -> list[str]:
    """Return the problems found in a pull request body."""
    sections = split_sections(body)
    errors = []
    for language in LANGUAGES:
        if language not in sections:
            errors.append(f"Missing section '## {language}'.")
        elif not has_content(sections[language]):
            errors.append(f"Section '## {language}' is empty.")
    return errors


def extract(body: str) -> str:
    """Build the release notes from a pull request body."""
    sections = split_sections(body)
    parts = []
    for language in LANGUAGES:
        content = clean_section(sections.get(language, []))
        parts.append(f"## {language}\n\n{content}".rstrip())
    return "\n\n".join(parts) + "\n"


def changelog_entry(version: str, date: str, notes: str) -> str:
    """Turn release notes into a changelog entry (headings one level down)."""
    lines = [f"## [{version}] - {date}", ""]
    for line in notes.strip().split("\n"):
        lines.append("#" + line if _HEADING.match(line) else line)
    return "\n".join(lines).rstrip() + "\n"


def update_changelog(changelog: str, version: str, date: str, notes: str) -> str:
    """Insert the entry of a version at the top of the changelog, once."""
    if re.search(rf"^## \[{re.escape(version)}\]", changelog, re.MULTILINE):
        return changelog
    entry = changelog_entry(version, date, notes)
    if CHANGELOG_MARKER in changelog:
        head, tail = changelog.split(CHANGELOG_MARKER, 1)
        return f"{head}{CHANGELOG_MARKER}\n\n{entry}\n{tail.lstrip()}".rstrip() + "\n"
    return f"{changelog.rstrip()}\n\n{CHANGELOG_MARKER}\n\n{entry}"


def main(argv: list[str]) -> int:
    """Command line entry point."""
    if len(argv) >= 1 and argv[0] in ("check", "extract"):
        body = os.environ.get("PR_BODY", "")
        if errors := check(body):
            for error in errors:
                print(f"::error title=Release notes::{error}")
            print(
                "Fill in both the '## English' and the '## Français' sections "
                "of the pull request description (see the template)."
            )
            return 1
        if argv[0] == "extract":
            Path(argv[1]).write_text(extract(body), encoding="utf-8")
        print("Release notes: OK")
        return 0
    if len(argv) == 5 and argv[0] == "changelog":
        path, version, date, notes_file = argv[1:]
        changelog = Path(path)
        current = changelog.read_text(encoding="utf-8") if changelog.exists() else ""
        notes = Path(notes_file).read_text(encoding="utf-8")
        changelog.write_text(
            update_changelog(current, version, date, notes), encoding="utf-8"
        )
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
