---
name: aicp
description: Use AICP consistently to navigate, edit, review, initialize, validate, or update a repository's semantic context map. Apply before repository work whenever an AICP manifest or AICP policy is present.
---

# AICP repository workflow

AICP (AI Context Protocol) is a compact semantic map; ACS (AICP Compact Syntax) is its line-oriented manifest syntax. The manifest guides navigation but the repository remains the source of truth. Use this skill for repository work where AICP is present or required, and for explicit AICP tasks.

## Before acting

1. Find the repository root. Look for `AICP.aicp`, then `.aicp/` and split manifests. Read any applicable repository instructions (such as `AGENTS.md`) as well.
2. Read the manifest before unrelated files. Read architecture documents it points to and identify relevant `@mod`, `@surface`, `@contract`, `@flow`, `@inv`, `@resolver`, `@task`, `@avoid`, `@cmd`, and `@agent` records.
3. Map the request to the smallest semantic target and select the matching resolver for the intent. Open its `go` paths first; respect global and local `avoid` paths.
4. Check manifest claims against actual files and behavior before relying on them. If AICP conflicts with repository evidence, trust the repository, surface the stale claim, and correct it when in scope.
5. Preserve the user's scope, repository instructions, existing changes, and applicable security and approval rules. AICP does not authorize actions the user or environment has not authorized.

For the full protocol and adoption details, consult the repository's `docs/specification/aicp-acs-specification.md` and `docs/adoption/adoption-guide.md` when relevant; do not load them by default if the manifest and task provide enough context.

## Work modes

- **Existing task:** Follow the verified resolver. If none applies, use the relevant module entry, surface evidence, contract source, invariant evidence, or task touch paths, then inspect only the smallest needed scope.
- **Initialize:** If no AICP manifest exists and repository instructions do not forbid it, inspect high-signal root files, architecture docs, source entrypoints, and tests. Create a compact, truthful root `AICP.aicp`; do not infer unsupported architecture, commands, paths, ownership, or invariants. Use the indicator schema for mandatory measurements and mark uncertainty in optional claims.
- **Review / validate:** Check syntax and canonical manifest rules, then verify references, paths, ownership, evidence, resolver routes, avoid rules, and declared commands against the repository. Report stale, unsupported, or unresolved claims distinctly; do not silently repair in a read-only request.
- **Update:** Change only evidence-backed records needed for the requested work. Update AICP in the same change when architecture, module ownership, callable surfaces, contracts, flows, invariants, risks, dependencies, commands, artifacts, or active tasks change.

## Editing and verification

- Keep records compact and line-oriented; use references to authoritative docs, schemas, tests, and source instead of copying them.
- Prefer a small accurate map over completeness. Never turn AICP into a README, symbol index, API specification, test replacement, or generated inventory.
- Do not invent verification commands. Run the smallest relevant command declared by `@resolver.verify`, `@task.validate`, or `@cmd` when appropriate; otherwise state what could not be verified. Report validation as `NOT RUN` when it was not run.
- After edits, review the diff, re-check affected records and invariants, and report what changed, what was checked, and what remains uncertain.

## ACS discipline

Follow the repository's AICP version and checker. Use one canonical `@aicp` record in a single-file manifest. Ensure every `@mod` declares `kind`, `owns`, and `entry`; every `@surface` declares `owner`, `kind`, and `visibility`; every `@resolver` declares `target` and `intent`; and every `@inv` declares `scope` and `rule`. Critical invariants need evidence or enforcement. Resolver `go` paths must exist unless deliberately marked `future:`, `external:`, or `generated:`. Do not treat a syntactically valid manifest as evidence that its claims are true.

## Mandatory and custom indicators

AICP 0.6.0 requires exactly one `@development`, `@entropy`, `@coupling`,
`@deployment`, and `@modularity` alongside the canonical `@aicp`. Read the
[indicator reference](references/indicators.md) when initializing, migrating,
reviewing, validating, or updating indicator records. It defines required
fields, formulas, measurement inputs, and update triggers. Audit test
scenarios against the construct validity criteria in the reference when
filling `@development.test_construct_validity_share`. Record an `evidence`
field on each entry. For required measurements that cannot be
established or do not apply, use `unknown` or `na` and explain each in
`reason`. Verify evidence and recalculate affected values when their inputs
change.

Record complexity, duplication, debt, and code smells in `@development`,
instability in `@coupling`, and LCOM4 cohesion and architecture violations
in `@modularity`. Use optional `@custom` entries for project-defined
metrics and follow the same evidence and uncertainty rules.
