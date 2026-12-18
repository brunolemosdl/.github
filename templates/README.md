# Templates

[`specs/`](specs) is the specification guide and templates every repository with features keeps
under `docs/specs/`. When the rules for specs are needed is in
[`ENGINEERING.md`](../ENGINEERING.md), section Specs.

| Path | What | Copy to |
|---|---|---|
| [`specs/README.md`](specs/README.md) | Index of the repository's specs: guide, domains, feature documents | `docs/specs/README.md`, with the repository's domains |
| [`specs/TEMPLATE.md`](specs/TEMPLATE.md) | Pointer to the core templates and profiles | `docs/specs/TEMPLATE.md` |
| [`specs/standard/`](specs/standard) | Writing guide, review checklist, references | `docs/specs/standard/` |
| [`specs/_templates/`](specs/_templates) | Core `README.md`, `spec.md`, `plan.md`, `tasks.md`, `verification.md`; profiles (database, backend, frontend, integration, full stack, data migration, infrastructure, bug fix); `adr.md` | `docs/specs/_templates/` |

Adopt them in a repository from its root:

```bash
mkdir -p docs/specs
cp -r <path-to-.github>/templates/specs/. docs/specs/
```

Then replace the example row of the domain table in `docs/specs/README.md` with the
repository's domains. A feature starts by copying `_templates/core/` into
`docs/specs/<domain>/<feature>/` and adding the companions of its profiles
([`_templates/README.md`](specs/_templates/README.md)). An ADR copies `_templates/adr.md` to
`docs/adr/<NNNN>-<slug>.md`.

[`card.md`](card.md) is the `README.md` card of a domain or deployable folder (purpose, entry
points, rules, state, links; [`ENGINEERING.md`](../ENGINEERING.md), section 6).

The templates are ordinary Markdown based on the structure of GitHub Spec Kit
([`standard/references.md`](specs/standard/references.md)); they install no tool.
