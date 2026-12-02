# AICP 0.5.0 indicator records

Every complete manifest has exactly one `@aicp` and exactly one of each
record below. In a split manifest these counts apply to the assembled
manifest. The Python checker receives complete manifests, one per argument.
All listed fields are required. The indicator records have no positional ID.

Each record needs a nonblank quoted `evidence` string that identifies its
measurement inputs, scope, and reproducible method or report. Identify the
source revision for historical measurements and the tree inspected for
structural measurements when they differ. If evidence is insufficient, use
the atom `unknown`. Use `na` for an inapplicable metric, including an
undefined denominator. Both require a nonblank quoted `reason` identifying
every affected field and why. A known count of zero is written `0`.

Counts are nonnegative integers. Shares and normalized entropies are decimal
values in [0,1]. Use at least three decimal places when rounding and retain
unrounded inputs in the evidence when possible. Use plain decimals without
exponent notation. ACS type prefixes `int:`, `float:`, `date:`, `string:`,
and `enum:` may be used where their types match. Compare measurements using
the same scope and method. There is no universal target or composite score.

## Development and entropy

Use the 30 UTC calendar days ending on `as_of` inclusive. Select reachable
non-merge commits at the stated revision by committer date. In incomplete
history, record values as `unknown` unless the full window is established.
For change entropy, count each touched path once per selected commit, using
the union of added, modified, and deleted paths with rename detection off.
Exclude the AICP manifest files from path touches and record any further
scope exclusions in the evidence.

For the cross-module change share, use the same production source scope and
module mapping as the structural indicators. Apply a single documented
mapping to the window, including historical paths that were renamed or
deleted. Count distinct modules touched by each selected commit. Exclude
commits touching no in-scope source. Report the numerator, denominator,
revision, and mapping in `evidence`. Use `na` when there are no eligible
commits and `unknown` if missing history or unresolved ownership prevents a
reliable count. Read the result alongside `@coupling` to compare historical
co-change with source dependencies.

| Record | Field | Definition |
| --- | --- | --- |
| `@development` | `as_of` | End date of the window in UTC, in YYYY-MM-DD form. |
| | `cross_module_change_share_30d` | Selected commits touching at least two production source modules divided by selected commits touching at least one such module. For example, 8 out of 40 is 0.20. |
| | `line_coverage` | Covered executable production source lines divided by total executable production source lines in a coverage report for the inspected tree. Report the source scope and test command. |
| | `test_construct_validity_share` | Audited test scenarios meeting all criteria below divided by the number of audited scenarios. |
| `@entropy` | `change_entropy_30d` | Normalized Shannon entropy of touches across paths. Each weight is the path's touch count. |
| | `module_size_entropy` | Normalized Shannon entropy of source lines across modules. Each weight is the module's source line count. |

For positive weights, let pᵢ be each weight divided by the total and k be the
number of positive weights. Compute −Σ(pᵢ log₂ pᵢ) / log₂(k). Use 0 for one
positive weight and `na` for no positive weights. Values near 1 describe a
more even distribution. They convey how changes or source lines are spread.

### Test construct validity

Audit the current test suite or a documented sample selected before scoring.
Count each distinct scenario once, including each distinct parameterized
case. Score a scenario as valid when all three conditions hold:

1. It targets an identifiable behavior or invariant, with inputs and setup
   that exercise the relevant condition.
2. It checks an observable outcome of that behavior, such as a returned value,
   an error, or a persisted state change. The code responsible for the
   outcome runs in the test.
3. At least one assertion would fail for a specific plausible regression in
   that behavior. Identify that regression during review or verify detection
   by introducing the fault in an isolated run.

Record the suite or sampled scenarios, selection method, audit method, and
the numerator and denominator in `evidence`. Use `na` for a confirmed empty
suite and `unknown` when a suite has not been audited or evidence is
insufficient. For example, 18 valid scenarios out of 24 audited gives
`0.75`. The result describes the audited tests, so record the sample scope
when comparing reports.

## Coupling and modularity

Map first-party production source files to disjoint architectural modules
backed by `@mod` records. Count nonblank, non-comment source lines using the
same tool and scope for all modules. Exclude tests, generated files, vendored
code, and documentation. Build a directed graph of resolved local source
dependencies. Count one edge per distinct ordered pair of different files.
Aggregate crossing edges to one edge per distinct ordered pair of different
modules. Document the resolver or analyzer and its coverage of dynamic
dependencies. If unresolved dependencies can affect a metric, use `unknown`
or explicitly scope the measurement to a verified subset.

| Record | Field | Definition |
| --- | --- | --- |
| `@coupling` | `module_edges` | Number of directed inter-module edges. |
| | `module_density` | Inter-module edges divided by n(n−1), where n is the number of source modules. |
| | `cyclic_module_share` | Modules in strongly connected components of size at least two divided by n. |
| | `max_fan_out` | Maximum number of distinct outgoing module dependencies of any source module. Use `na` when n is zero. |
| `@modularity` | `modules` | Number of modules owning at least one in-scope source file. |
| | `largest_module_share` | Source lines in the largest module divided by all in-scope source lines. |
| | `boundary_crossing_share` | File dependency edges crossing module boundaries divided by all in-scope file dependency edges. |

Use density and fan-out to assess dependency breadth, cycles to spot mutual
dependencies, and the crossing share to assess how often dependencies stay
inside module boundaries. Size concentration describes a separate dimension
of modularity.

## Deployment and distribution

Inspect runtime entrypoints, deployment definitions, and release procedures.
Count distinct logical components and units. Exclude replica counts, local
development helpers, external services and shared infrastructure not owned
by the project. For libraries without a first-party runtime, use 0 for known
counts and `na` for undefined shares.

| Record | Field | Definition |
| --- | --- | --- |
| `@deployment` | `runtime_components` | Distinct first-party logical application processes or functions, including separately running workers. |
| | `deployable_units` | Distinct groups of runtime components released together in one deployment or distribution action. |
| | `independent_unit_share` | Units whose release can proceed without a coordinated release of another unit, divided by all deployable units. Evaluate the documented compatibility and release procedure. |
| | `cross_process_component_share` | Runtime components that send or receive at least one cross-process interaction with another in-scope runtime component divided by all runtime components. Include network calls and IPC. Count each participating component once. |
| | `ci_cd_unit_share` | Deployable units covered by both CI and CD divided by all in-scope deployable units. Count each unit once. |

For CI, verify that relevant code changes trigger automated checks such as
tests, lint, or a build. For CD, verify that an automated job publishes or
deploys that unit to its intended distribution or runtime target. An approval
gate or manual trigger qualifies when the pipeline executes the delivery
itself. Cite the pipeline definitions or execution records, the units they cover,
and the count of covered and total units. For example, three covered units
out of four gives `0.75`. Use `0` when the audited scope has units but none
meet both criteria, `na` when there are no deployable units, and `unknown`
when the evidence is incomplete. State the audit scope if only repository
configuration was available.

A single deployment unit can contain multiple cooperating processes. A
single-process application can contain many modules. Read deployment
indicators alongside coupling and modularity to describe those cases.

## Lifecycle

When initializing or migrating a manifest, add all five records and set
`@aicp.v` to 0.5.0. When reviewing or validating, check cardinality, required
fields, ranges and reasons, then verify claims against the cited evidence.
Recalculate affected indicators when the source partition, dependencies,
deployment, coverage, or observation window changes. Refresh both 30-day
records together when moving `as_of`. Use the manifest check for schema and
rerun or inspect cited measurements for numerical accuracy.
