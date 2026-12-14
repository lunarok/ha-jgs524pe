"""Tests for the translation check script."""

import json

import check_translations


def _write(path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def test_same_keys_pass(tmp_path) -> None:
    """Translations with the keys of strings.json pass."""
    strings = {"config": {"step": {"user": {"title": "Add", "data": {"host": "Host"}}}}}
    _write(tmp_path / "strings.json", strings)
    _write(tmp_path / "translations" / "en.json", strings)
    fr = {"config": {"step": {"user": {"title": "Ajouter", "data": {"host": "Hôte"}}}}}
    _write(tmp_path / "translations" / "fr.json", fr)
    assert check_translations.main([str(tmp_path)]) == 0


def test_missing_and_extra_keys_fail(tmp_path) -> None:
    """A missing key, an extra key or a missing file fails."""
    _write(tmp_path / "strings.json", {"a": {"b": "x", "c": "y"}})
    _write(tmp_path / "translations" / "en.json", {"a": {"b": "x", "d": "z"}})
    assert check_translations.compare(
        {"a": {"b": "x", "c": "y"}}, {"a": {"b": "x", "d": "z"}}
    ) == (
        {"a.c"},
        {"a.d"},
    )
    assert check_translations.main([str(tmp_path)]) == 1


def test_no_strings_file(tmp_path) -> None:
    """Nothing to check before the integration has texts."""
    assert check_translations.main([str(tmp_path)]) == 0
