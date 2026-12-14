"""Tests for the Claude link check script."""

import check_no_claude_links

# Built at run time so that this file does not trip the check itself.
DOMAIN = "claude" + ".ai"
TRAILER = "Claude" + "-Session:"


def test_link_is_found() -> None:
    """A link to the Claude web app is refused, whatever the case."""
    text = f"Fix\n\nSee https://{DOMAIN.upper()}/code/session_x\n"
    assert check_no_claude_links.find(text) == [
        (3, f"See https://{DOMAIN.upper()}/code/session_x")
    ]


def test_trailer_is_found() -> None:
    """A session trailer line is refused."""
    text = f"Fix\n\nCo-Authored-By: Someone\n{TRAILER} abc\n"
    assert check_no_claude_links.find(text) == [(4, f"{TRAILER} abc")]


def test_clean_text_passes() -> None:
    """Mentions of Claude without a link are fine."""
    text = "Co-Authored-By: Claude <noreply@anthropic.com>\nclaude-ai-tools\n"
    assert check_no_claude_links.find(text) == []


def test_main(tmp_path) -> None:
    """The command fails on a forbidden line and passes otherwise."""
    bad = tmp_path / "bad.txt"
    bad.write_text(f"https://{DOMAIN}/x")
    good = tmp_path / "good.txt"
    good.write_text("nothing here")
    assert check_no_claude_links.main([f"body={bad}", f"title={good}"]) == 1
    assert check_no_claude_links.main([f"title={good}"]) == 0
