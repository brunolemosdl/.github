# Infrastructure design: [Feature name]

<!-- Fill in the actual environment and existing delivery tools. Remove unused
sections and all comments before review. Do not paste secrets, credentials,
private endpoint tokens or unverified execution results. -->

## Scope and ownership

[Describe the operational capability, its consumers, the environment boundary and
the owner of each resource/configuration. Reference spec.md for required behavior
and plan.md for source paths and implementation sequencing.]

| Component / resource | Responsibility | Owner | Existing or new | Configuration source |
| --- | --- | --- | --- | --- |
| [Component] | [Role] | [Module/team] | [Existing/new] | `[repository path or managed reference]` |

## Topology and environments

[Add a compact diagram when connections or deployment boundaries are clearer
visually. Show actual components and protocols, not decorative boxes.]

| Environment | Relevant difference | Deployment boundary | Required prerequisite |
| --- | --- | --- | --- |
| [Environment] | [Configuration/capacity/access difference] | [Target] | [Verified dependency] |

## Configuration and secrets

| Setting | Purpose | Required / default | Source of truth | Reload / restart behavior |
| --- | --- | --- | --- | --- |
| `[setting]` | [Behavior] | [Value shape or safe default] | [Config path or secret reference] | [Actual behavior] |

[Reference secret identifiers and their approved storage mechanism, never secret
values. Describe rotation only when this feature changes or depends on it.]

## Connectivity and access

| Caller | Target / protocol | Identity / permission | Network boundary | Failure behavior |
| --- | --- | --- | --- | --- |
| [Caller] | [Actual target/protocol] | [Existing identity and required privilege] | [Reachability rule] | [Timeout/retry/diagnostic] |

[Describe only permissions and paths needed for this change. Identify runtime and
provisioning identities separately where they have different access.]

## Capacity, health and observability

| Signal / constraint | Required behavior | Measurement | Threshold / response | Owner |
| --- | --- | --- | --- | --- |
| [Health/capacity signal] | [Observable condition] | [Metric/log/check] | [Justified threshold and action] | [Responsible module/team] |

[Use measured requirements or explicitly named assumptions. Do not invent SLOs,
capacity promises or monitoring systems merely to fill this section. State which
existing telemetry or operational procedure is reused.]

## Rollout

| Step | Change | Preconditions | Verification | Continue / stop condition |
| --- | --- | --- | --- | --- |
| [Step] | [Bounded change] | [Required previous state] | [Command or observable check] | [Decision based on result] |

[Explain compatibility while old/new configurations coexist, if applicable.
Describe expected state changes and any environment-specific deployment order.]

## Failure and recovery

| Failure | Detection | Recovery action | Preserved state / limitation | Verification |
| --- | --- | --- | --- | --- |
| [Scenario] | [Named signal] | [Existing tool/procedure] | [Data/configuration impact] | [Restored behavior] |

[State whether recovery means rollback, failover, restore or a forward correction.
Identify a tested boundary rather than assuming a provisioning command reverses
application or data effects. Include cleanup of temporary resources only when
part of the change.]

## Validation evidence

| Environment / revision | Planned check | Actual result | Evidence / limitation |
| --- | --- | --- | --- |
| [Environment] | [Check] | [Populate after execution] | [Report/artifact/reference] |

[Cover the changed connectivity, access, configuration, deployment and failure
behavior. Keep planned checks separate from results and avoid credential output.]
