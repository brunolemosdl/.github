Closes #

## What

<!-- The change in one or two sentences. -->

<!-- Add a `## Wave` section only for a domain pull request (CONTRIBUTING.md, Domain waves),
with the epic's checklist copied ticked, one line per item, each naming the commit that does it.
A task pull request has no such section. -->

## Why

<!-- The reason, with links to the issue, plan or note. -->

## Risk

<!-- Low, or which sensitive path it touches and what could break. -->

## Self-check

<!-- The author's, before the label `test` (CONTRIBUTING.md, Review). The reviewer reads this
instead of the repository's documents.

- Items: each checklist item with its commit (a single task: the one commit).
- Tests: the command and its counts, run per commit for a wave, with the output (not a claim).
- Lint and types of the changed files.
- Selection: the output of `scripts/affected-tests.py` where the repository has it.
- Size: changed lines outside tests, generated files and lockfiles, files and items, against the
  limits printed by `scripts/flow-metrics.py --limits`.
- Not verified: what was not run or not read, and why.
-->

## Undo

<!-- How to revert it; whether data or a deploy is involved. -->

## Needs the owner

<!-- No, or yes and what to look at. -->
