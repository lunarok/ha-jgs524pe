"""Tests for the bilingual release notes script."""

import release_notes

TEMPLATE = """<!-- Describe the change. -->

## English

<!-- Write the release notes in English. -->

### New features

### Fixes

### Breaking changes

## Français

<!-- Rédigez les notes de version en français. -->

### Nouveautés

### Corrections

### Changements cassants
"""

FILLED = TEMPLATE.replace(
    "### New features\n", "### New features\n\n- Port switches.\n"
).replace("### Nouveautés\n", "### Nouveautés\n\n- Interrupteurs de port.\n")


def test_empty_template_is_rejected() -> None:
    """The untouched template has two empty sections."""
    assert release_notes.check(TEMPLATE) == [
        "Section '## English' is empty.",
        "Section '## Français' is empty.",
    ]


def test_missing_section_is_rejected() -> None:
    """A body without the French section fails."""
    body = "## English\n\n- Something.\n"
    assert release_notes.check(body) == ["Missing section '## Français'."]


def test_filled_template_is_accepted() -> None:
    """Both sections with content pass."""
    assert release_notes.check(FILLED) == []


def test_crlf_body_is_accepted() -> None:
    """GitHub may send the body with Windows line endings."""
    assert release_notes.check(FILLED.replace("\n", "\r\n")) == []


def test_extract_drops_comments_and_empty_subsections() -> None:
    """Release notes keep only what was written."""
    assert release_notes.extract(FILLED) == (
        "## English\n\n### New features\n\n- Port switches.\n\n"
        "## Français\n\n### Nouveautés\n\n- Interrupteurs de port.\n"
    )


def test_extract_ignores_text_outside_the_sections() -> None:
    """A summary or a checklist around the notes is not released."""
    body = "Summary\n\n" + FILLED + "\n## Checklist\n\n- [x] Tests\n"
    assert "Checklist" not in release_notes.extract(body)
    assert "Summary" not in release_notes.extract(body)


def test_update_changelog_inserts_newest_first_once() -> None:
    """Each version is added once, at the top."""
    base = "# Changelog\n\n<!-- releases -->\n"
    notes = release_notes.extract(FILLED)
    first = release_notes.update_changelog(base, "0.0.1", "2026-12-14", notes)
    second = release_notes.update_changelog(first, "0.0.2", "2026-12-20", notes)
    assert second.index("## [0.0.2]") < second.index("## [0.0.1]")
    assert "### English\n\n#### New features" in second
    assert release_notes.update_changelog(second, "0.0.2", "x", notes) == second
