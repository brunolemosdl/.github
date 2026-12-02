# Data model: [Feature name]

<!-- Authoring guidance: fill the dictionary with the actual model. Remove these
comments, sample entities and unused sections before review. Use database types
and conventions already selected by the repository. -->

## Model summary

[Describe what the stored entities represent, who owns their data, and which IDs
remain stable across updates, versions or copies when that distinction exists.]

| Entity / physical name | Responsibility | Owning module | Identifier and lifecycle |
| --- | --- | --- | --- |
| `[entity]` | [Stored fact] | `[module/path]` | [Identity scope; permitted changes] |

## Storage conventions

| Concern | Contract | Existing reference |
| --- | --- | --- |
| Database and namespace | [Engine and existing schema/collection convention] | `[configuration/path]` |
| Identifiers | [Type, allocation and stability] | `[model/path]` |
| Common fields | [Audit/version fields supplied by existing shared model, if any] | `[shared/model/path]` |
| Time and numerical values | [Timezone, date semantics, precision, units and rounding where relevant] | [Contract/reference] |
| Text and absence | [Case, collation, normalization, empty versus null] | [Contract/reference] |

Do not repeat inherited common columns in every table. List the exact shared
contract and any entity-specific exceptions here.

## Entity relationships

[Add the ER diagrams needed to cover every entity and actual FK. Each diagram
must use the physical names below, correct mandatory/optional cardinality, and
real key columns. Explain composite or conditional ownership that notation alone
cannot express. Split large models into readable groups.]

<!-- The following is a notation scaffold, not a proposed model. Replace the
entity names, field types and relationships with the actual design. -->

```mermaid
erDiagram
    direction TB
    ENTITY_A ||..o{ ENTITY_B : a_id
    ENTITY_C |o..o{ ENTITY_B : c_id
    ENTITY_A {
        key id PK
    }
    ENTITY_B {
        key id PK
        key a_id FK
        key c_id FK "nullable"
    }
    ENTITY_C {
        key id PK
    }
```

Dotted relationships are non-identifying: the child has its own primary key.
The scaffold's `key` type must be replaced by the actual field type. If a child
uses an identifying relationship, draw the relationship that matches its keys.

## Entity dictionary

### [Physical table or collection name]

[Explain the entity's purpose, owner, identity and lifecycle. Repeat this section
for every entity. For nonrelational storage, document document shape and validation
in place of relational keys.]

| Field | Stored type / size | Nullable | Default and owner | Key / constraint | Meaning and validation |
| --- | --- | --- | --- | --- | --- |
| `[field]` | [Actual type and precision] | [Yes/No] | [Database/application/none] | [PK/FK/unique/check/none] | [Meaning; valid values; unit or scope] |

### Keys and constraints

| Name | Kind | Columns / scope | Enforced invariant | Timing |
| --- | --- | --- | --- | --- |
| `[constraint]` | [PK/unique/check/exclusion/other] | `[columns]` | [Exact valid/invalid condition, including null behavior] | [Statement/commit/other] |

### References

| Child columns | Parent entity and target key | Requiredness / cardinality | Delete / update action | Scope and validation timing |
| --- | --- | --- | --- | --- |
| `[child columns]` | `[parent] ([target columns])` | [Required/optional; multiplicity] | [Actual action] | [Owner/version/tenant scope only if applicable; timing] |

List the referenced UNIQUE key for a composite FK. Do not draw additional direct
FKs that the schema does not declare. Identify references managed outside this
store and explain their consistency boundary.

### Indexes and query paths

| Index | Columns / ordering / filter | Unique | Supported query or integrity rule | Verification |
| --- | --- | --- | --- | --- |
| `[index]` | `[definition]` | [Yes/No] | [Actual access pattern] | [Constraint test or representative query-plan check] |

Reuse existing constraint indexes before adding overlapping indexes. Explain
material write/storage costs when they affect the design.

## Cross-record integrity

| Rule ID | Invariant | Affected entities | Enforcement boundary | Failure outcome |
| --- | --- | --- | --- | --- |
| `[DB-01]` | [Observable rule] | `[entities]` | [Database/application/external owner] | [Rejected statement/transaction/other] |

Document rules requiring related rows, parent changes, state changes or multiple
writes. A row CHECK cannot stand in for an undeclared cross-record rule. Put
transaction sequencing and concurrency behavior in the
[database contract](contracts/database.md) when that companion is used.

## Initial data and retention

| Data set | Source / authority | Delivery mechanism | Repeat/conflict behavior |
| --- | --- | --- | --- |
| [Required reference data, if any] | [Owner] | [Migration/seed/configuration] | [Stable-key lookup, conflict behavior] |

[State deletion, archival and retention behavior relevant to this feature. Keep
production seeds separate from test fixtures and sample business records. Document
ownership/tenancy rules only if the system has them.]

## Compatibility and validation

[Link the migration approach in plan.md and relevant verification cases. Explain
which current consumers are affected by renamed fields, changed types or key
semantics. Record engine-specific checks and representative data needs without
claiming that planned tests have run.]
