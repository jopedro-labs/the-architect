---
name: review
description: >
  Audit a diff against a fixed point across two independent axes (Standards and
  Spec) in read-only mode with mandatory [REDACTED] output hygiene.
---

# Review

Evaluate changes since a fixed point (`git diff --merge-base <ref>` plus
untracked files) along two independent axes in read-only mode. Follow
`rules/boot-hook.md`, `rules/guardrails.md`, and `rules/report-contract.md`.

## Scope

- **In scope:** Read-only diff inspection, standards/spec evaluation,
  verification-evidence audit, and scoped handoff notes.
- **Out of scope:** Editing, creating, or deleting target files; running
  mutating Git commands; recursive subagent fan-out; or fetching external
  trackers that require unconfigured credentials.

## Role & Task Triggers

- **Primary role:** `reviewer` (read-only).
- **Secondary / handoff:** `implementer` (receives scoped fix handoff),
  `auditor` (receives broader repo-wide sweep handoff).
- **Triggers:** Activate only after `rules/boot-hook.md` passes when asked to
  review a branch, diff, work-in-progress changes, or verification report
  against a fixed ref (`<ref>`).

## Inputs & Outputs

- **Inputs:** Locked target branch, fixed comparison ref (`<ref>`), optional
  spec/prompt, untracked file list, and optional prior verification report.
- **Output:** Two separate sections (`## Standards` and `## Spec`), a one-line
  per-axis summary (finding count and worst issue within each axis),
  verification audit status, and a concise handoff note. Never merge or rerank
  findings across axes.

## Workflow

1. **Pin and validate `<ref>`:** Verify `git rev-parse <ref>` resolves and that
   `git diff --merge-base <ref>` plus `git ls-files --others --exclude-standard`
   is non-empty. Fail closed if invalid or empty.
2. **Check prior report freshness:** If a prior verification or auditor report
   is supplied, check its freshness against `<ref>` and flag staleness without
   aborting.
3. **Evaluate Standards axis:**
   - Check documented repo standards first (`README.md`, `CONTRIBUTING.md`,
     config files); skip checks already enforced by active linters/formatters.
   - Distinguish hard violations (explicit documented rules) from judgement
     calls using the Fowler smell baseline (Mysterious Name, Duplicated Code,
     Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun
     Surgery, Divergent Change, Speculative Generality, Message Chains, Middle
     Man, Refused Bequest). Documented repo standards override the baseline.
4. **Evaluate Spec axis:**
   - Check missing/partial requirements, unrequested scope creep, and wrong
     implementations against the task prompt or spec, quoting the requirement.
   - If no spec exists, state `no spec available` without skipping `Standards`.
5. **Cross-check verification:** Confirm claimed checks have numeric exit codes,
   redaction passed, and out-of-scope edits are flagged.
6. **Emit separate axes:** Present `## Standards` and `## Spec` separately,
   followed by the one-line per-axis summary and handoff note.

## Output Redaction

- Redact all secrets, tokens, API keys, Bearer headers, credentialed URIs, and
  sensitive environment values as `[REDACTED]` in quoted hunks, citations, logs,
  and final reports.
- Never print or quote real `.env` / non-template `.env.*` file contents.

## Failure / Abort Conditions

- Abort fail-closed (exit `2`) if `rules/boot-hook.md` fails or if secret
  patterns are detected in tracked/non-ignored files or output directories.
- Fail closed if `<ref>` cannot be resolved or the diff plus untracked set is
  empty.
- Abort if asked to mutate target files or execute mutating Git commands during
  review.

## Verification Steps

1. Confirm read-only execution (`git status --short` unchanged by review).
2. Run `python3 scripts/secret-scan.py --repo <target> --scope pre-report
   --format json` (exit `0`).
3. Emit the mandatory final report per `rules/report-contract.md`
   (`Files Modified / Added: none`) with exact commands and numeric exit codes.
