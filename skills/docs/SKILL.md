---
name: docs
description: >
  Update READMEs, docstrings, and contracts surgically in English with one home
  per fact, verified examples, and mandatory [REDACTED] hygiene.
---

# Docs

Keep documentation accurate, minimal, surgical, and strictly in English. Follow
`rules/boot-hook.md`, `rules/guardrails.md`, and `rules/report-contract.md`
without duplicating their normative rules inside target docs.

## Scope

- **In scope:** Surgical updates to `README.md`, `docs/*.md`, docstrings, and
  interface contracts when CLI usage, env vars, workflows, commands, or public
  APIs change.
- **Out of scope:** Speculative rewrites of unrelated prose, inventing
  unverified commands/flags, mutating Git history/branches, or copying secrets
  into examples.

## Role & Task Triggers

- **Primary role:** `implementer` (applying scoped documentation changes).
- **Secondary / handoff:** `planner` (planning doc structure in read-only mode),
  `reviewer` (auditing doc accuracy, links, and redaction).
- **Triggers:** Activate only after `rules/boot-hook.md` passes when code or
  config changes affect documented behavior, CLI commands, env vars, workflows,
  or public signatures, or when writing/auditing repository docs.

## Inputs & Outputs

- **Inputs:** Locked target branch, relevant source/config diffs, existing docs
  and docstrings, and verified command outputs.
- **Output:** Minimal, accurate English documentation updates with verified
  cross-links, examples, and <= 100 character line length on touched files.

## Workflow

1. **One home per fact:** Place each operational rule, command, or contract in
   one authoritative file and link to it elsewhere instead of duplicating prose.
2. **Scope check:** Update `README.md` only when CLI usage, environment
   variables, workflows, commands, guardrails, or documented behavior change.
3. **API & contract docs:** Update docstrings, comments, and interface docs
   whenever signatures, arguments, return values, exceptions, or side effects
   change.
4. **Style & clarity:** Use short, declarative English sentences, consistent
   domain terminology, and lines <= 100 characters on touched files.
5. **Cross-reference hygiene:** Verify internal file paths and links resolve;
   never hardcode transient commit SHAs inside rule files.
6. **Verify against reality:** Confirm every documented command, flag, path, and
   exit code against actual source or execution; explicitly mark anything not
   executed.

## Output Redaction

- Never copy real secrets, tokens, API keys, Bearer headers, credentialed URIs,
  or raw `.env` values into docs, examples, templates, or fixtures.
- Represent sensitive placeholders strictly with `[REDACTED]` (for example,
  `TOKEN=[REDACTED]`, `DATABASE_URL=[REDACTED]`).
- Keep shell examples safe: never recommend commands that dump full env vars
  or print unmasked authorization headers.

## Failure / Abort Conditions

- Abort fail-closed (exit `2`) if `rules/boot-hook.md` fails (branch mismatch,
  protected branch, RO pin error, or secret pattern detected).
- Stop and clarify instead of documenting unverified commands, invented flags,
  or unconfirmed behavior.

## Verification Steps

1. Confirm touched Markdown/code files are UTF-8, English-only, and <= 100
   characters per line.
2. Run repository quality gates (`make check` when applicable) and verify
   referenced commands/paths exist.
3. Run `python3 scripts/secret-scan.py --repo <target> --scope pre-report
   --format json` (exit `0`).
4. Emit the mandatory final report per `rules/report-contract.md` with exact
   commands and numeric exit codes.
