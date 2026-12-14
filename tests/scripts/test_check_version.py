"""Tests for the version check script."""

import json

import check_version
import pytest


@pytest.mark.parametrize(
    ("lower", "higher"),
    [
        ("0.0.1", "0.0.2"),
        ("0.1.0", "0.10.0"),
        ("0.9.9", "1.0.0"),
        ("1.0.0-beta.1", "1.0.0"),
        ("1.0.0-alpha", "1.0.0-beta"),
        ("1.0.0-beta.2", "1.0.0-beta.11"),
    ],
)
def test_ordering(lower: str, higher: str) -> None:
    """SemVer precedence is respected."""
    assert check_version.parse(lower) < check_version.parse(higher)


@pytest.mark.parametrize("version", ["1.0", "v1.0.0", "01.0.0", "1.0.0.0", ""])
def test_invalid(version: str) -> None:
    """Non-SemVer strings are refused."""
    assert check_version.parse(version) is None


def test_latest_tag() -> None:
    """The highest SemVer tag wins; other tags are ignored."""
    tags = ["v0.0.9", "v0.0.10", "test", "v1.0.0-beta.1", "vX"]
    assert check_version.latest_tag(tags) == "v1.0.0-beta.1"
    assert check_version.latest_tag([]) is None


def _manifest(tmp_path, version: str) -> str:
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps({"version": version}))
    return str(path)


def test_bump_required(tmp_path, monkeypatch) -> None:
    """The manifest version must be above the latest tag."""
    monkeypatch.setattr(check_version, "git_tags", lambda: ["v0.0.1"])
    assert check_version.main([_manifest(tmp_path, "0.0.1")]) == 1
    assert check_version.main([_manifest(tmp_path, "0.0.2")]) == 0


def test_first_release(tmp_path, monkeypatch) -> None:
    """Without any tag, a valid version passes."""
    monkeypatch.setattr(check_version, "git_tags", list)
    assert check_version.main([_manifest(tmp_path, "0.0.1")]) == 0


def test_tag_must_match(tmp_path) -> None:
    """The release tag must be v + the manifest version."""
    manifest = _manifest(tmp_path, "0.2.0")
    assert check_version.main([manifest, "--tag", "v0.2.0"]) == 0
    assert check_version.main([manifest, "--tag", "v0.2.1"]) == 1
