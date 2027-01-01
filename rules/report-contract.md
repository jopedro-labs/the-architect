# End-of-Run Report Contract

Mandatory end-of-run output format for autonomous agent executions governed by
`the-architect`. Every autonomous run MUST emit a structured final report
containing all required sections below. Missing sections, unverified claims, or
omitted exit codes invalidate the run.

## Required Sections

Every final report must be written in English, contain factual data only, and
include all sections below:

```markdown
## Summary
<1-2 concise sentences describing what changed, the target branch, and status.>

## Branch & Scope Verification
- **Assigned Branch:** `<branch-name>` (verified: `yes|no`)
- **Agent Source:** `the-architect` @ `<pinned-sha>` (read-only: `yes`)
- **Out-of-Scope Files Touched:** `<none or comma-separated paths>`
- **Pre-Existing Dirty Files:** `<none or comma-separated paths>`

## Diff Summary
- **Files Modified / Added:** `<none or paths with brief purpose>`
- **Files Deleted:** `<none or paths>`
- **Scope & Mutation Check:** `<confirmed on assigned branch; no unintended mutations>`
- **Redaction Check:** `passed|warnings|aborted` (no raw secrets or env values)

## Commands & Exit Codes
- `<exact-command-1>` -> exit `<code>`
- `<exact-command-2>` -> exit `<code>`
- **Coverage Scope Note:** <state if checks covered tracked files only (`git ls-files`)>

## Unmitigated Risks & Pending Items
- <Remaining security/lint/test gaps, untracked coverage limits, deferred
  follow-ups, and required human actions; or `None identified.`>
```

## Output Hygiene & Redaction (`[REDACTED]`)

- **Canonical mask:** Replace all secrets, tokens, API keys, Bearer headers,
  credentialed URIs, and sensitive environment values with `[REDACTED]`.
- **Safe command logging:** Record exact commands verbatim, or normalized with
  `[REDACTED]` whenever a command or output would otherwise expose credentials
  (for example, `API_KEY=[REDACTED]`, `Authorization: Bearer [REDACTED]`).
- **Scanner findings format:** Emit secret-scan findings strictly as
  `<path>:<line>:<rule_id>:[REDACTED]`; never print matched secret values.
- **No `.env` disclosure:** Never read, open, quote, or dump `.env` or
  non-template `.env.*` files in reports or artifacts.

## Fail-Closed Verification & Acceptance Rules

- **No unverified claims:** Never mark a check, lint, type-check, security scan,
  or test as passed without executing it in the current session and recording
  its numeric exit code (`0`, `1`, `2`, `127`, etc.).
- **Missing sections or exit codes invalidate the report:** Every executed
  verification command must state its numeric exit code, and all required
  sections must be present.
- **Failure and abort transparency:** Surface non-zero exit codes explicitly
  with the failing scope. If the pre-report secret check triggers an abort after
  an earlier failing command, preserve the original failing exit code and record
  the abort reason separately without overwriting it.
- **Tracked-files coverage transparency:** Note explicitly when a check (such as
  `scripts/secret-scan.py`) only inspects tracked files (`git ls-files`) so
  untracked coverage limits remain visible.
- **Out-of-scope & pre-existing dirt separation:** List paths outside approved
  task scope explicitly (or `none`) and report pre-existing dirty files
  separately rather than conflating them.
- **Read-only roles:** Read-only runs (`planner`, `reviewer`, `auditor`, and
  `debugger` in `investigation-only`) must confirm `Files Modified / Added: none`
  and `Files Deleted: none`.
- **Manual review gate:** A complete report authorizes human review and
  regression cross-checking, never automatic commit, push, merge, or PR creation.
