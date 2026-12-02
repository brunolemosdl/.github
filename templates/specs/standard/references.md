# Sources and adopted practices

Reviewed on **2026-10-26**. These references inform this repository guide. They do
not establish a universal mandatory specification format, and using the templates
does not install or configure any of the referenced tools.

| Primary reference | Practice adopted |
| --- | --- |
| [GitHub Spec Kit: specification template](https://github.com/github/spec-kit/blob/main/templates/spec-template.md) | Separate intended behavior, acceptance scenarios, requirements, and success criteria from implementation planning |
| [GitHub Spec Kit: implementation-plan template](https://github.com/github/spec-kit/blob/main/templates/plan-template.md) | Capture technical context and the actual project structure; keep domain-specific design in appropriate companions |
| [GitHub Spec Kit: task template](https://github.com/github/spec-kit/blob/main/templates/tasks-template.md) | Use concrete tasks with requirement references, file paths, dependencies, and explicit parallel work where justified |
| [GitHub Spec Kit: planning workflow](https://github.com/github/spec-kit/blob/main/templates/commands/plan.md) | Describe data entities, fields, relationships, validation, and lifecycle; define interface contracts without embedding complete implementations |
| [GitHub Spec Kit: existing-project guide](https://github.github.com/spec-kit/guides/existing-projects.html) | Ground plans in repository evidence and existing conventions; start with bounded changes instead of inventing a new system-wide process |
| [GitHub Spec Kit: contract-driven development](https://github.github.com/spec-kit/guides/contract-driven-development.html) | Define provider/consumer obligations, compatibility, and verification with one authoritative owner |
| [GitHub Spec Kit: specification persistence models](https://github.github.com/spec-kit/concepts/spec-persistence.html) | Make document maintenance a deliberate team convention; use a living current specification for this repository |
| [GitHub Copilot: best results for coding tasks](https://docs.github.com/en/copilot/tutorials/cloud-agent/get-the-best-results) | State a clear bounded problem, complete acceptance criteria, relevant file guidance, and enough repository context |
| [Microsoft VS Code: configure AI for your codebase](https://code.visualstudio.com/docs/agents/guides/customize-copilot-guide) | Keep shared instructions accurate and project-specific; remove generic, obsolete, conflicting, or duplicated guidance |
| [GDS: documenting architecture decisions](https://gds-way.digital.cabinet-office.gov.uk/standards/architecture-decisions.html) | Reserve ADRs for significant choices and record context, decision, and consequences separately from the feature specification |

## Local application

The reusable core follows the familiar `spec.md` / `plan.md` / `tasks.md` split.
The repository retains its `docs/specs/<domain>/<feature>/` location and adds a short
README for navigation. Domain profiles supply relevant design prompts and companion
templates rather than imposing every document on every feature.

The repository's review labels, profile selection, optional detailed verification,
and naming conventions are local documentation choices. They are not presented as
requirements imposed by GitHub, Microsoft, or an AI model. No claim is made that
writing a specification alone guarantees implementation quality.

The template text is written for this repository; it is not a verbatim copy of
the upstream templates. Revisit the sources when adopting a new tool integration
or changing the documentation workflow.
