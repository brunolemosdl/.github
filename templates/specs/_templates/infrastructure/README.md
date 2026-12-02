# Infrastructure specification profile

Use this profile for an infrastructure, deployment, runtime configuration or
operational-capability change. It extends the shared feature documents with the
system-specific topology and rollout information needed to implement and operate
that change. It does not prescribe a cloud provider, provisioning tool or new
approval process.

## Files to copy

The destination is `docs/specs/[domain]/[feature]/`.

| Source relative to this directory | Destination | Use |
| --- | --- | --- |
| `../core/README.md` | `README.md` | Navigation and current review status |
| `../core/spec.md` | `spec.md` | Required operational behavior and acceptance outcomes |
| `../core/plan.md` | `plan.md` | Existing environment/tooling integration and implementation approach |
| `../core/tasks.md` | `tasks.md` | Provisioning/configuration, rollout and verification work |
| `infrastructure.md` | `infrastructure.md` | Topology, environment configuration, access and recovery details |
| `../core/verification.md` | `verification.md` | Use when validation needs a detailed environment/failure matrix |

Do not copy this guidance README into the feature. Use only sections describing
the actual change and link to existing platform standards instead of recreating
them.

## Content to add

| Document | Infrastructure-specific content |
| --- | --- |
| `spec.md` | Consumers, availability/capacity behavior, failure outcomes, and observable rollout success |
| `plan.md` | Real configuration/provisioning paths, existing runtime dependencies, deployment order, environment differences and operational ownership |
| `tasks.md` | Concrete resources/configuration changes, integration points, rollout checks and cleanup; identify shared state that prevents parallel work |
| `infrastructure.md` | Component/connection ownership, configuration and secret references, network/permission boundaries, health signals, rollout and recovery |

## Acceptance examples

- The intended workload can reach its dependency using the declared identity and
  network path, while an excluded caller remains unable to use that path.
- A failed rollout is detected by named health signals and follows a verified
  recovery procedure without an assumed “automatic rollback” guarantee.
- Environment-specific configuration is reproducible through the existing
  configuration/deployment mechanism; secret values are not committed to the spec.

Example scope: add a managed runtime dependency and update one workload to use it.
The specification identifies the dependency owner, access path, configuration
reference and rollout checks. It need not introduce a new deployment framework.

[Core templates](../core/README.md) · [Template selection](../README.md)
