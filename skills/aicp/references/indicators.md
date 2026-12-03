# AICP 0.6.0 indicator records

Every complete manifest has exactly one `@aicp` and exactly one of each
record below. In a split manifest these counts apply to the assembled
manifest. The Python checker receives complete manifests, one per argument.
All listed fields of the five built-in records are required. These records
have no positional ID. Add zero or more [custom metrics](#custom-metrics).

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
| | `cyclomatic_complexity_p95` | 95th percentile of cyclomatic complexity per production function or method. Each score starts at 1 and increases for control-flow decisions under the analyzer's language rules. |
| | `cognitive_complexity_p95` | 95th percentile of cognitive complexity per production function or method, using Sonar's scoring model for control-flow breaks and nesting. Include eligible functions scoring zero. |
| | `code_duplication_share` | Distinct in-scope source lines marked as duplicated divided by all lines in the same duplication report. Count overlapping clone matches once per file and line. Convert percentages to fractions. |
| | `technical_debt_minutes` | Total estimated remediation effort in minutes for open maintainability findings with remediation costs. Count each issue once. |
| | `code_smell_density` | Open code smell findings per 1,000 nonblank, non-comment production lines. Multiply the count by 1,000 and divide by those lines in the same scope. |
| `@entropy` | `change_entropy_30d` | Normalized Shannon entropy of touches across paths. Each weight is the path's touch count. |
| | `module_size_entropy` | Normalized Shannon entropy of source lines across modules. Each weight is the module's source line count. |

For positive weights, let pᵢ be each weight divided by the total and k be the
number of positive weights. Compute −Σ(pᵢ log₂ pᵢ) / log₂(k). Use 0 for one
positive weight and `na` for no positive weights. Values near 1 describe a
more even distribution. They convey how changes or source lines are spread.

Use the source scope from [Coupling and modularity](#coupling-and-modularity)
for production code measurements. For every P95, sort eligible values and
take the value at one-based rank ceil(0.95 × n). Record the eligible count
and analyzer version. Use `na` when there is no eligible population.

For duplication, record the detector settings and minimum clone threshold.
For smells and debt, record the ruleset, issue filters, and configured effort
model or estimate source. Use `unknown` if a necessary scan or remediation
estimate is missing. See [Sonar's metric definitions](https://docs.sonarsource.com/sonarqube-server/user-guide/code-metrics/metrics-definition)
for the underlying code-quality concepts.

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
| | `instability_index_p95` | 95th percentile of Ce/(Ca+Ce) across modules with at least one dependency edge. Ca is the number of distinct in-scope incoming modules and Ce the number of distinct outgoing modules in the same directed graph. Use `na` if all modules are isolated. |
| `@modularity` | `modules` | Number of modules owning at least one in-scope source file. |
| | `largest_module_share` | Source lines in the largest module divided by all in-scope source lines. |
| | `boundary_crossing_share` | File dependency edges crossing module boundaries divided by all in-scope file dependency edges. |
| | `lcom4_mean` | Mean number of connected components in the per-class LCOM4 method graph, over production classes with at least two eligible methods. |
| | `architecture_violations` | Count of distinct active violations of documented architectural rules. Count each rule and its distinct offending dependency, symbol, or source location once. |

For LCOM4, use locally implemented instance methods other than constructors
as vertices. Link methods when either calls the other directly or both access
the same instance field. Record the analyzer and which classes it could
resolve. Use `na` when no class is eligible. See [Hitz and Montazeri's cohesion paper](https://www.isys.uni-klu.ac.at/PDF/1995-0043-MHBM.pdf)
and [Martin's definition of instability](https://labs.cs.upt.ro/labs/ip2/html/lectures/2/res/Martin-PrinciplesAndPatterns.PDF).

Architecture violation evidence identifies the rule set, checked scope, and
scan or review. Examples include forbidden dependencies and bypassed layer
boundaries. Use `0` for a completed check with no findings, `na` when no
architectural rules apply, and `unknown` when applicable rules have not been
checked.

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

## Custom metrics

Use an optional, repeatable `@custom <id>` to define a project-specific
numeric metric. Each ID is unique within the directive. Start with a lowercase
ASCII letter and use lowercase letters, digits, hyphens, or underscores.
Supply a signed decimal or integer `value`, a quoted `unit`, a quoted
`definition` with the formula or measurement method, and quoted `evidence`
with the scope and measurement inputs or report. The same `unknown` and
`na` rules apply to `value`. Required built-in fields remain mandatory.

```aicp
@custom cold-start-p95 value=180 unit="ms" definition="P95 time from launch to ready across 100 cold runs" evidence="Benchmark report for the release build"
```

## Lifecycle

When initializing or migrating a manifest, add all five records and set
`@aicp.v` to 0.6.0. When reviewing or validating, check cardinality, required
fields, ranges and reasons, then verify claims against the cited evidence.
Recalculate affected indicators when the source partition, dependencies,
deployment, coverage, analysis rules, test suite, or observation window changes. Refresh both 30-day
records together when moving `as_of`. Use the manifest check for schema and
rerun or inspect cited measurements for numerical accuracy.
