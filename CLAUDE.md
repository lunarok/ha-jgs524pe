# CLAUDE.md

Rules and commands for working on this repository (Home Assistant custom
integration `jgs524pe` for the Netgear JGS524PE switch, distributed with HACS).

## Non-negotiable rules

- **No link to a Claude conversation, anywhere.** No session trailer line in
  commit messages (`Co-Authored-By` without a URL is fine), no URL of the Claude
  web app in commits, pull request titles or bodies, releases, documentation or
  code. The `PR checks / No Claude link` job enforces it on the title, the body,
  every commit message and every tracked file.
- **Public repository: no personal context.** No real IP address, person name,
  real entity id, password or key, in code, tests, fixtures, screenshots, docs
  or release notes. Use neutral values: `192.0.2.10`, `example.com`,
  "Bedroom", "Living room". Recorded fixtures are anonymised.
- **One pull request = one release.** Every PR into `main` must:
  - bump `version` in `custom_components/jgs524pe/manifest.json` (SemVer) above
    the latest `v*` tag (`PR checks / Version bump`);
  - fill in both `## English` and `## Français` sections of the PR template
    (`PR checks / Release notes`). They become the GitHub release notes and the
    `CHANGELOG.md` entry, so write them for users.
- Code, identifiers and comments in English. UI texts, documentation and release
  notes in **English and French**: `strings.json`, `translations/en.json` and
  `translations/fr.json` must have exactly the same keys (CI checks it).
- The project context (spec, roadmap, decisions) lives outside the repository.

## Integration guidelines

- Config flow only (no YAML), data update coordinator, stable `unique_id`
  (switch MAC), `has_entity_name` and `translation_key` on every entity,
  diagnostics with redacted secrets, repairs for issues the user must fix,
  `HomeAssistantError` with `translation_domain`. Target the Silver tier of the
  Integration Quality Scale.
- Async HTTP with Home Assistant's `aiohttp` session, never `requests`.
- The switch accepts **one admin session at a time**: every access (polling and
  commands) goes through one asyncio lock, always logs out, and backs off for one
  hour after a refused login. Never log the password.

## Commands

```bash
python3.14 -m venv .venv && . .venv/bin/activate
pip install -r requirements_test.txt
ruff check . && ruff format --check .
python -m pytest -q
python .github/scripts/check_translations.py custom_components/jgs524pe en fr
```

## CI and releases

- `ci.yml`: ruff, pytest (with `pytest-homeassistant-custom-component`),
  translations, hassfest, HACS validation, card build and tests (once
  `frontend/package.json` exists).
- `pr-checks.yml`: version bump, bilingual release notes, no Claude link.
- `release-on-merge.yml`: on a merged PR, tags `v<version>`, drafts the release
  with the PR notes and calls `release.yml`.
- `release.yml` (reusable, also runs on a release published by hand): checks
  that the tag matches the manifest, builds the card, attaches `jgs524pe.zip`
  (HACS `zip_release`), publishes the release and commits the `CHANGELOG.md`
  entry to `main`. A release created with `GITHUB_TOKEN` does not trigger
  `on: release`, which is why it is called directly. No PAT.
- Actions run on Node.js 24 versions (`actions/checkout@v7`, ...); Dependabot
  keeps actions and test requirements up to date.
