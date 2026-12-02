# .github

The engineering standard shared by the repositories of `brunolemosdl` and `tenebris-forge`:

| File | What |
|---|---|
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | The standard: issues, branches, commits, pull requests, review, tags |
| [`ENGINEERING.md`](ENGINEERING.md), [`templates/`](templates) | Scope per project type, language, layout and naming, code style and tooling, README and changelog, docs, specs, tests, review flow, AI budget, cost; the spec templates (Spec Kit based) and the ADR template |
| [`docs/research.md`](docs/research.md) | The research behind the docs layout, with its sources |
| [`CHANGELOG.md`](CHANGELOG.md) | Changes to the standard |
| [`METADATA.md`](METADATA.md), [`scripts/metadata.py`](scripts/metadata.py) | Titles, descriptions, link previews, manifests and search rules of every web page, and their check |
| [`SECRETS.md`](SECRETS.md), [`scripts/secret.py`](scripts/secret.py) | How every server keeps its secrets (SOPS with age in Git), and the one tool that sets, lists and checks them |
| [`pull_request_template.md`](pull_request_template.md), [`ISSUE_TEMPLATE/`](ISSUE_TEMPLATE) | Default templates for every repository without its own |
| [`.github/workflows/policy.yml`](.github/workflows/policy.yml) | Reusable check of a pull request against the standard |
| [`labels.json`](labels.json), [`repos.json`](repos.json) | Labels every repository gets, and the repositories in scope |
| [`scripts/apply.py`](scripts/apply.py) | Applies merge settings, labels and the branch ruleset to a repository |

A repository joins the standard with the layout of [`ENGINEERING.md`](ENGINEERING.md) (a
`README.md`, `CHANGELOG.md`, `CLAUDE.md`, `CODEOWNERS`, a short `REVIEW.md`, `docs/`), the
caller workflow below, and `python3 scripts/apply.py <owner>/<repo> --apply`.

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
```
