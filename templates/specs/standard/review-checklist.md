# Specification review checklist

Use the relevant items to assess a feature's documentation. This checklist records
review considerations, not proof that implementation or tests have completed.

## Intent and scope

- [ ] The purpose, intended outcome, and delivery boundary are clear.
- [ ] Requirements have stable identifiers and observable acceptance outcomes.
- [ ] Scenarios cover the main behavior and material edge/error cases.
- [ ] Relevant compatibility, security, data, and operating constraints are explicit.
- [ ] Blocking unknowns are resolved or clearly identified with their impact.

## Technical design

- [ ] The plan fits actual repository architecture, dependencies, and file paths.
- [ ] Existing files and planned new files are distinguishable.
- [ ] Each interface has one authoritative contract and clear ownership.
- [ ] Required entities, types, nullability, defaults, keys, validation, and relationships are specified where applicable.
- [ ] Diagrams match the text, names, relationships, optionality, and lifecycle rules.
- [ ] Migration, rollout, failure, retry, and rollback behavior is described where relevant.
- [ ] Implementation detail appears once in its authoritative document and is linked elsewhere.

## Work and verification

- [ ] Tasks define concrete results, files, requirement coverage, and dependencies.
- [ ] Parallel markers have independent contracts and nonconflicting editing boundaries.
- [ ] Checks exercise meaningful behavior at the appropriate layer and use suitable environments.
- [ ] Planned verification is distinct from recorded execution evidence.
- [ ] Commands and environment prerequisites are accurate and contain no secrets.

## Editorial consistency

- [ ] The README provides clear navigation and the single feature review status.
- [ ] Relative links and document anchors resolve.
- [ ] Counts, identifiers, field names, and status terminology agree across documents.
- [ ] No unused placeholders, authoring instructions, interview transcripts, prompts, or obsolete design comparisons remain.
- [ ] Necessary rationale is concise; any ADR records one architectural choice rather than the whole feature.
- [ ] The current design is understandable without chat history or undocumented source material.
