# Documentation layout

The research behind the docs rules of [`ENGINEERING.md`](../ENGINEERING.md), section Docs.
Done on 2026-12-02, before the docs of every repository are rewritten.
Two of its choices were replaced on 2026-12-17 (forja#2128): `CHANGELOG.md` by the versions
published after each deploy, and `docs/state.md` by the `README.md` card of each part
([`ENGINEERING.md`](../ENGINEERING.md), sections 5 and 6). The rest stands.

## Question

Which files a repository keeps, where, and which kind of text goes in each, so that a person or
an agent finds what they need without reading everything, and nothing is written twice.

## Sources

| Source | What it says | Taken |
|---|---|---|
| [Diátaxis](https://diataxis.fr/) (Daniele Procida) | Four kinds of documentation, each for one need: tutorials (learning), how-to guides (a task), reference (facts to look up), explanation (understanding). Mixing them in one page serves none well. Applied iteratively, page by page | Every guide in `docs/` is one kind, said by its title. No four-folder tree until a repository has enough pages to need it |
| [MADR 4.0.0](https://adr.github.io/madr/) | Decisions as numbered Markdown files `NNNN-title-with-dashes.md`; required parts: context and problem, considered options, decision outcome; consequences and the rest optional | ADRs as `docs/adr/<NNNN>-<slug>.md` (Forja already uses `docs/adr/`, so no move); the template is `_templates/adr.md` of the spec templates, which has MADR's parts (context, decision, consequences, alternatives) |
| [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) | A curated file for people, newest first; an `Unreleased` section on top; sections Added, Changed, Deprecated, Removed, Fixed, Security; ISO dates | `CHANGELOG.md` in every repository, in this format, updated in the pull request that makes the change |
| [GitHub Issues and Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects) | Issues track work; a project is a table or board built from issues across repositories, with custom fields | Pending work, bugs and ideas are issues (ideas `status:proposed`); planning across repositories is a GitHub Project. No `TODO.md`, `PLAN.md` or idea lists in a repository |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Specification, plan and tasks as separate documents per feature | Specs in `docs/specs/<domain>/<feature>/` with Bruno's templates (`templates/specs/`) |
| [Google developer documentation style guide](https://developers.google.com/style) | Plain language, second person, active voice, short sentences, tables for comparisons | The writing rules of the Docs section |
| [Make a README](https://www.makeareadme.com/) | A README says what the project is and how to use it; the rest goes elsewhere | README up to 100 lines, linking `docs/` |

## Decision

```
README.md        what it is, run, test, deploy, layout, links (up to 100 lines)
CHANGELOG.md     Keep a Changelog 1.1.0
CLAUDE.md        rules for agents: commands, layout, pitfalls; links this standard
REVIEW.md        what failure looks like here, in a few lines
docs/
  state.md       one short page: what works today, what is in progress, known limits, links
                 to the open issues and the project board; no history (Git and the changelog
                 keep it)
  <topic>.md     one Diátaxis kind per page: how-to (operations.md, release.md), reference
                 (config.md, api.md) or explanation (architecture.md)
  adr/           MADR-style decision records, NNNN-slug.md, never rewritten, only superseded
  specs/         feature specs (spec templates), each kept current while the feature lives
```

- **Tutorials** only where an outside user must learn the product; inside repositories the
  README's run section is the tutorial.
- **Pending work and ideas** never live in files: issues for each item, a GitHub Project to plan
  across repositories. `docs/state.md` links to them instead of listing them.
- **Plans and evaluations** of a feature are its spec (`plan.md`); a lasting choice is an ADR.
  Neither is a free-form `docs/<name>-plan.md`.
- **Migration:** each repository's old docs are rewritten into this layout during its migration
  and deleted at the end of it. No archive folders: Git keeps the history.
