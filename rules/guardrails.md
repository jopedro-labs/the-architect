# Guardrails

Normative constraints for all agents, skills, and workflows governed by `the-architect`.

## Git & Repository Mutations

- **No automated Git mutations:** Agents must never run `git checkout`, `git switch`, `git commit`, `git push`, `git merge`, `git rebase`, `git cherry-pick`, `git reset --hard`, or create/update pull requests.
- **Human-owned branch lifecycle:** Branch creation, switching, deletion, and integration remain strictly human-owned. Agents must verify and lock only the branch explicitly named in the task prompt, aborting immediately on mismatch without running `git checkout` or `git switch`.
- **Default branch protection:** Never modify, stage, or leave uncommitted changes on `main` or `master`. Abort immediately (fail-closed) and report if the working tree is on a protected branch.
- **Read-only reference checkouts:** Treat `the-architect` and any external reference clones as read-only inputs. Do not edit source definitions in place during target-repository runs.

## Secrets & Output Hygiene

- **Do not read `.env` files:** Never read, open, source, grep, or print `.env` or non-template `.env.*` files; local gitignored `.env` files may remain on disk for runtime use without triggering a filename-only abort.
- **Audit templates & fail-closed secret abort:** At boot (before edits) and before emitting the final report, scan repository files (plus explicit output/audit directories such as `reports/`, `audits/`, `logs/`, `artifacts/`, `out/`, `coverage/`, `htmlcov/`, `tmp/`, and `.tmp/` during pre-report checks) for secret patterns and audit `.env.example`/`.env.template` for potentially exposed credentials or real tokens. Never read or scan non-template `.env*` files. If secret patterns are detected, report an alert (`path:line:pattern_class`) and abort immediately without modifying or deleting flagged files.
- **Block secret persistence:** Never write secrets into repository files, test fixtures, logs, handoff artifacts, or CI/CD configuration templates.
- **Redact sensitive output:** Mask secrets, tokens, credentials, connection strings, and environment dumps in `stdout`, `stderr`, logs, handoff artifacts, and final reports.
- **Restrict command output:** Avoid commands that dump environment variables or unredacted authorization headers; prefer explicit allow-listed checks.

## Scope & Execution Discipline

- **Deterministic boot sequence:** Read the prompt, verify and lock the assigned branch (fail-closed), run the boot secret check, load local `the-architect` rules, select the target skill/role, and only then execute.
- **Explicit scope boundaries:** Touch only files required by the task. Flag any out-of-scope edits in the final report instead of silently expanding changes.
- **Non-recursive delegation:** Subagents or review passes must be bounded, non-recursive, and run with clean context where required; never re-invoke the same orchestrator skill in a loop.
- **No unverified claims:** Never report a check, test, or audit as passed unless the command actually ran in the current session.