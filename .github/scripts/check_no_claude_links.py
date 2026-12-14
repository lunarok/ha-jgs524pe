"""Fail when text links to a Claude conversation.

Pull request titles and bodies, commit messages and repository files must not
hold a link to the Claude web app nor a session trailer line.

Usage:
    check_no_claude_links.py LABEL=FILE [LABEL=FILE ...]
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

FORBIDDEN = (
    re.compile(r"claude\.ai\b", re.IGNORECASE),
    re.compile(r"^\s*Claude-Session\s*:", re.IGNORECASE | re.MULTILINE),
)


def find(text: str) -> list[tuple[int, str]]:
    """Return (line number, line) of each forbidden match."""
    hits = []
    for number, line in enumerate(text.splitlines(), start=1):
        if any(pattern.search(line) for pattern in FORBIDDEN):
            hits.append((number, line.strip()))
    return hits


def main(argv: list[str]) -> int:
    """Command line entry point."""
    if not argv or any("=" not in arg for arg in argv):
        print(__doc__)
        return 2
    found = False
    for arg in argv:
        label, path = arg.split("=", 1)
        text = Path(path).read_text(encoding="utf-8", errors="replace")
        for number, line in find(text):
            found = True
            print(f"::error title=Claude link::{label}, line {number}: {line[:200]}")
    if found:
        print("Remove every link to a Claude conversation (see CLAUDE.md).")
        return 1
    print("No Claude link: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
