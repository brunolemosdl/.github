# Changelog

Changes to the engineering standard, in the format of
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/). The standard is not versioned
yet; changes stay under `Unreleased` until it is.

## Unreleased

### Added

- `ENGINEERING.md`: scope per project type, language, layout and naming, code style and tooling,
  README and changelog, docs, specs, tests, review flow, AI budget and cost rule
  ([#15](https://github.com/brunolemosdl/.github/issues/15)).
- Spec templates under `templates/specs/` (guide, review checklist, core templates, profiles,
  ADR) ([#15](https://github.com/brunolemosdl/.github/issues/15)).
- `docs/research.md`: the research behind the docs layout
  ([#15](https://github.com/brunolemosdl/.github/issues/15)).
- `tenebris-forge/infra`, `tenebris-forge/site` and `tenebris-forge/handbook` in `repos.json`
  ([#15](https://github.com/brunolemosdl/.github/issues/15)).
- `policy.yml` takes an input `runner` (default `ubuntu-latest`), so a repository with its own
  runner runs `policy / check` there ([#27](https://github.com/brunolemosdl/.github/issues/27)).

### Changed

- `scripts/apply.py` turns auto-merge off in every repository
  ([#15](https://github.com/brunolemosdl/.github/issues/15)).
