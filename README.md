# .github

The engineering standard shared by the repositories of `brunolemosdl` and `tenebris-forge`:

| File | What |
|---|---|
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | The standard: issues, branches, commits, pull requests, review, versions |
| [`ENGINEERING.md`](ENGINEERING.md), [`templates/`](templates) | Scope per project type, language, layout and naming, code style and tooling, README and versions, docs and cards, specs, tests, review flow, AI budget, cost; the spec, ADR and card templates |
| [`docs/research.md`](docs/research.md) | The research behind the docs layout, with its sources |
| [`METADATA.md`](METADATA.md), [`scripts/metadata.py`](scripts/metadata.py) | Titles, descriptions, link previews, manifests and search rules of every web page, and their check |
| [`SECRETS.md`](SECRETS.md), [`scripts/secret.py`](scripts/secret.py) | How every server keeps its secrets (SOPS with age in Git), and the one tool that sets, lists and checks them |
| [`pull_request_template.md`](pull_request_template.md), [`ISSUE_TEMPLATE/`](ISSUE_TEMPLATE) | Default templates for every repository without its own |
| [`.github/workflows/policy.yml`](.github/workflows/policy.yml), [`scripts/policy.py`](scripts/policy.py), [`scripts/lint.py`](scripts/lint.py) | Reusable check of a pull request against the standard (`policy / check`), with the ADR rule, and of its changed YAML, JSON and TOML files (`policy / config`) |
| [`lint/`](lint) | The standard's Prettier and Taplo configs |
| [`.github/workflows/version.yml`](.github/workflows/version.yml), [`scripts/version.py`](scripts/version.py) | Reusable publication of a version after a successful deploy |
| [`renovate-preset.json`](renovate-preset.json) | The Renovate preset every repository's `renovate.json` extends |
| [`labels.json`](labels.json), [`repos.json`](repos.json) | Labels every repository gets, and the repositories in scope |
| [`scripts/apply.py`](scripts/apply.py) | Applies merge settings, labels, the branch ruleset and the `versions` tag ruleset to a repository |

Test: `python3 -m unittest discover -s tests` (what the standard's own check runs), with
`npx --yes markdownlint-cli2 "**/*.md"` and `actionlint .github/workflows/*.yml`.

A repository joins the standard with the layout of [`ENGINEERING.md`](ENGINEERING.md) (a
`README.md`, `CLAUDE.md`, `CODEOWNERS`, a short `REVIEW.md`, `docs/`, a card per part), a
`renovate.json` that extends the preset, the caller workflow below, and
`python3 scripts/apply.py <owner>/<repo> --apply`.

```yaml
# .github/workflows/standard.yml
name: standard
on:
  pull_request:
    types: [opened, edited, synchronize, reopened]
permissions:
  contents: read
jobs:
  policy:
    uses: brunolemosdl/.github/.github/workflows/policy.yml@main
    # with: {config_lint: enforce}   after the repository's one-time formatting commit
```

```json
{
  "$schema": "https://docs.renovatebot.com/renovate-schema.json",
  "extends": ["github>brunolemosdl/.github:renovate-preset"]
}
```

A repository that deploys also sets `"versions": "deploy"` in [`repos.json`](repos.json) and
calls [`version.yml`](.github/workflows/version.yml) from its signal of a successful deploy (the
caller is in that file's header; [`CONTRIBUTING.md`](CONTRIBUTING.md), *Versions*).
