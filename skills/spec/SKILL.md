---
name: spec
description: >
  Synthesize approved requirements and codebase seams into a concise, testable
  specification without mutating target code or publishing to external trackers.
---

# Spec

Turn agreed requirements and codebase seams into a concrete, testable
specification before implementation. Follow `rules/boot-hook.md`,
`rules/guardrails.md`, and `rules/report-contract.md` first.

## Scope

- **In scope:** Read-only analysis of requirements, existing docs, manifests,
  tests, and `.env.example`/`.env.template` (structure only) to draft a spec.
- **Out of scope:** Mutating target repository files, creating or editing
  external tracker issues/PRs, running mutating Git commands, or reading real
  `.env` / non-template `.env.*` files.

## Role & Task Triggers

- **Primary role:** `planner` (read-only).
- **Secondary / handoff:** `implementer` (consumes the approved spec),
  `reviewer` (audits diffs against the spec).
- **Triggers:** Activate only after `rules/boot-hook.md` passes when asked to
  write a spec, formalize requirements, define acceptance criteria, or align
  seams/interfaces before implementation.

## Inputs & Outputs

- **Inputs:** Approved task prompt or discussion notes, locked target branch,
  existing docs/specs, build manifests, tests, and `.env.example`/`.env.template`
  structure.
- **Output:** A structured specification containing:
  - Problem Statement (user/caller perspective)
  - Solution (intended observable behavior)
  - Acceptance Criteria / User Stories (numbered, testable)
  - Target Seams & Interface Notes (prefer existing, high-leverage seams; avoid
    volatile file paths; inline small state/schema shapes only when needed)
  - Implementation Decisions (modules, interfaces, contracts, constraints)
  - Testing Decisions (observable behavior at seams; no real secrets)
  - Out of Scope, Open Questions & Risks

## Workflow

1. Confirm `rules/boot-hook.md` passed (RO checkout, branch lock, boot secret
   scan) before reading target files.
2. Inspect docs, build manifests, tests, and `.env.example`/`.env.template`
   (structure only). Respect existing domain terminology and ADRs.
3. Classify dependencies (`in-process`, `local-substitutable`, `remote-owned`,
   `external`) and select the fewest, highest-leverage seams.
4. Keep interfaces small and deep; do not introduce ports/adapters unless at
   least two concrete implementations are justified.
5. Draft the spec using the Output sections above without mutating target files
   or publishing to external issue trackers.
6. Hand off the spec to `implementer` (or flag blockers to the user).

## Output Redaction

- Mask all tokens, API keys, Bearer headers, credentialed URIs
  (`DATABASE_URL=[REDACTED]` or `scheme://[REDACTED]@host`), and sensitive
  environment values as `[REDACTED]` in all spec examples, templates, schemas,
  and logs.
- Never copy real credentials or raw `.env*` values into specs or examples.

## Failure / Abort Conditions

- Abort fail-closed (exit `2`) if `rules/boot-hook.md` fails (branch mismatch,
  protected branch, RO pin error, or secret pattern detected).
- Stop and flag blockers instead of guessing when requirements are ambiguous,
  conflicting, or missing a testable seam.
- Refuse any request to publish specs to external trackers or mutate target
  code during a `spec` pass.

## Verification Steps

1. Confirm zero target repository files were modified (`git status --short`).
2. Run `python3 scripts/secret-scan.py --repo <target> --scope pre-report
   --format json` (exit `0`) and confirm all sensitive placeholders use
   `[REDACTED]`.
3. Emit the mandatory final report per `rules/report-contract.md` with exact
   commands and numeric exit codes.
