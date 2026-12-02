# [Job name] execution contract

<!-- Use only for asynchronous or scheduled work. Replace placeholders, remove
unused sections, and reference the existing worker/queue platform. This template
does not require introducing a queue or a new job framework. -->

## Purpose and ownership

[Describe the requested work, the durable outcome and why execution is asynchronous.]

| Concern | Contract |
| --- | --- |
| Requirements | [Requirement IDs] |
| Submitter | [Caller or schedule owner] |
| Worker | [Existing worker/module] |
| Input contract | [Authoritative input schema and version] |
| Output contract | [Result schema/location and completion signal] |
| Execution platform | [Existing queue, scheduler or worker mechanism] |

## Submission and identity

[Define the job identifier, submission acknowledgement, validation before enqueue,
request ownership and duplicate-submission behavior. Specify which input/configuration
values are pinned so a retry does not silently execute different work.]

## Lifecycle

| State | Meaning | Allowed predecessor | Transition owner | Terminal |
| --- | --- | --- | --- | --- |
| [state] | [durable meaning] | [states] | [submitter/worker/reconciler] | [yes/no] |

[State what completion means, when the result is visible, and which state changes
are atomic. Add a state diagram only when it makes the lifecycle easier to review.]

## Worker ownership and effects

[Describe claim/lease or equivalent ownership rules, when ownership expires, and
what prevents concurrent workers from producing conflicting durable effects.
State the delivery guarantee provided by the actual platform.]

[Define the transaction boundaries for progress, result writes and completion.
For external effects, state the duplicate-detection or reconciliation mechanism
and how an uncertain outcome is recovered. Do not claim exactly-once execution
merely because a queue or database lock is used.]

## Failure and retries

| Failure class | Durable job outcome | Retry owner/policy | Recovery evidence |
| --- | --- | --- | --- |
| [invalid input or permanent failure] | [state/result] | [no retry or explicit repair] | [diagnostic] |
| [transient dependency failure] | [state/progress] | [attempt limit/backoff when applicable] | [attempt/correlation data] |
| [worker crash after a side effect] | [observable state] | [reconcile or replay rule] | [effect identifier] |

[Define attempt limits, retry exhaustion and any existing failed-message handling.
State which component retries; avoid multiplying retries across every layer.]

## Cancellation, time limits and scheduling

<!-- Keep only the concerns that apply. -->

[Define cancellation requested versus confirmed cancellation, effects already
committed, worker shutdown, timeouts and cleanup. For scheduled work, define the
time zone, missed-run/overlap policy and schedule owner.]

## Operations and verification

[List the logs/metrics/status fields needed to distinguish queued, running,
stalled and failed work. Keep credentials and sensitive payloads out of diagnostics.
Reference existing retention and access policies rather than inventing new ones.]

| Scenario | Expected outcome | Check |
| --- | --- | --- |
| [normal execution] | [durable output and terminal state] | [test ID] |
| [duplicate delivery or concurrent claim] | [defined ownership/effect guarantee] | [check] |
| [crash, uncertain effect or retry exhaustion] | [recoverable state without an invented success] | [check] |
| [cancellation or timeout, when supported] | [defined result and cleanup] | [check] |

Record actual results separately from these planned scenarios.
