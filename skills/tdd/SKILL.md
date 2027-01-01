---
name: tdd
description: >
  Drive vertical-slice red-green-refactor testing at pre-agreed seams with
  strict boundary mocking, anti-pattern checks, and redacted outputs.
---

# TDD

Execute vertical-slice test-driven development on the locked target branch: one
failing test, one minimal implementation, one verification pass. Follow
`rules/boot-hook.md`, `rules/guardrails.md`, and `rules/report-contract.md`.

## Scope

- **In scope:** Scoped tests and minimal production changes at pre-agreed public
  seams on the locked target branch.
- **Out of scope:** Unconfirmed seams, speculative refactors, horizontal test
  batches, mutating Git history/branches, or reading real `.env*` files.

## Role & Task Triggers

- **Primary role:** `implementer` (`autonomous-bounded` or
  `supervised-checkpoints`).
- **Secondary / handoff:** `debugger` (in `diagnose-and-fix` mode for regression
  tests), `planner` (when seams are missing or ambiguous), `reviewer` (for
  post-slice refactoring and diff review).
- **Triggers:** Activate only after `rules/boot-hook.md` passes when building a
  feature test-first, fixing a bug with a regression test, or running
  red-green-refactor slices from an approved spec or plan.

## Inputs & Outputs

- **Inputs:** Approved spec/plan with agreed public seams, locked target branch,
  existing test suite, and build/test commands confirmed in the target repo.
- **Output:** Passing vertical-slice tests and minimal implementation at agreed
  seams, plus verification command outputs and numeric exit codes.

## Workflow & Rules

1. **Use agreed seams only:** Test through public interfaces defined in the spec
   or plan, never internal collaborators or private state. If a seam is missing
   or ambiguous, stop and hand off to `planner` rather than guessing.
2. **Prove red before green:** Run the new test and confirm it fails on the
   target behavior/assertion (not a broken import, syntax error, or missing
   fixture) before writing implementation code.
3. **One vertical slice at a time:** Write one failing test, implement only
   enough code to pass it, then verify. Repeat per slice.
4. **Prefer stand-ins over mocks:** Use real local implementations or in-memory
   stand-ins when available. Mock only at external system boundaries (third-party
   APIs, clocks, randomness, unowned I/O) via dependency injection.
5. **Keep refactoring bounded:** Keep cleanup minimal during the loop so the
   slice stays cohesive and lint/type-clean; defer broad structural refactors to
   `reviewer` or `auditor`.
6. **Replace, do not layer:** When deepening a module, remove obsolete
   shallow-module tests that duplicate coverage at the new seam.

## Anti-Patterns to Reject

- **Implementation-coupled tests:** Asserting call counts, invocation order,
  private methods, or side-channel DB/state queries instead of public behavior.
- **Tautological assertions:** Recomputing expected values with the production
  logic instead of using independent known-good literals or spec examples.
- **Mock drift:** Boundary mocks diverging from real contracts, payload shapes,
  or error modes.
- **Horizontal slicing:** Writing bulk tests before any vertical slice passes.

## Output Redaction

- Never embed real secrets, tokens, API keys, or credentialed URIs in tests,
  fixtures, mocks, or logs.
- Mask sensitive values in test output, error traces, and env examples as
  `[REDACTED]` (for example, `API_KEY=[REDACTED]`,
  `Authorization: Bearer [REDACTED]`).
- Inject boundary credentials through explicit parameters/fakes in tests; never
  read or print real `.env` files.

## Failure / Abort Conditions

- Abort fail-closed (exit `2`) if `rules/boot-hook.md` fails (branch mismatch,
  protected branch, RO pin error, or secret pattern detected).
- Stop and hand off to `planner` if no agreed public seam exists or if the spec
  contradicts repository invariants.
- Do not claim green if tests were skipped, xfailed without rationale, or failed
  to run.

## Verification Steps

1. Run the target repository's test suite and quality gates (for example,
   `make check` or `pytest`, `ruff`, `mypy`) and record numeric exit codes.
2. Run `python3 scripts/secret-scan.py --repo <target> --scope pre-report
   --format json` (exit `0`).
3. Emit the mandatory final report per `rules/report-contract.md`.
