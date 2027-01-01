## Mandatory Boot Hook & Architecture Sync

Before reading target code, running commands, or answering implementation requests in any
`jopedro-labs` repository, follow `${HOME}/.local/share/the-architect-ro/rules/boot-hook.md`
(fail-closed):
- First-line confirmation requirement: start the first response with
  `read=AGENTS.md | pin=<SHA> | branch=<branch> | role=<role>` only after resolving the values
  below.
- Verify the read-only checkout exists and resolve the active pinned SHA dynamically
  (`git -C "${HOME}/.local/share/the-architect-ro" rev-parse HEAD` and detached `HEAD` check);
  never hardcode SHAs in rule files.
- Verify and lock the assigned target branch; abort immediately on `main`/`master` or branch mismatch, and never run `git checkout` or `git switch`.
- Run the boot secret check before reading target files: do not print or source raw `.env` values; audit `.env.example`/`.env.template` for exposed credentials; and abort immediately (fail-closed) if secret patterns are detected in tracked or untracked workspace files.
- Load `rules/guardrails.md`, `rules/report-contract.md`, the explicitly requested `agents/<role>.md` (`planner`, `implementer`, `debugger`, `reviewer`, or `auditor`), and any applicable `skills/`.
- If the runner cannot verify `git`/branch state before the first turn, stop and ask for explicit human confirmation instead of proceeding unverified.

### Boot Secret Scan (Tracked + Non-Ignored Workspace)
1. **Tracked env policy:** Fail-closed if any tracked file matches `(^|/)\.env($|\.)` except `.env.example` and `.env.template`.
2. **Content scan scope:** Collect candidate paths from `git ls-files` and `git ls-files --others --exclude-standard` (deduplicated), excluding `.git/`, `.env`, `.env.*` (except `.env.example`/`.env.template` structural audit), and scan including intent-to-add (`git add -N`) files. Local gitignored `.env*` files must never be read, opened, sourced, grepped, or printed.
3. **High-signal patterns & redaction:** Scan for:
   - Cloud, VCS, and chat tokens: `AKIA[0-9A-Z]{16}`, `AIza[0-9A-Za-z_-]{35}`, `gh[pousr]_[A-Za-z0-9]{36,}`, `github_pat_[A-Za-z0-9_]{22,}`, `glpat-[A-Za-z0-9_-]{20,}`, `xox[baprs]-[A-Za-z0-9-]{10,}`
   - Private key blocks: `-----BEGIN [A-Z ]*PRIVATE KEY-----`
   - API keys: provider-prefixed keys (`sk-[A-Za-z0-9_-]{20,}`, `sk_live_[0-9A-Za-z]{24,}`, `rk_live_[0-9A-Za-z]{24,}`) and high-signal secret assignments (`(?i)(api[_-]?key|secret[_-]?key|access[_-]?token)\s*[:=]\s*["']?[A-Za-z0-9._-]{16,}["']?`)
   - Bearer tokens: `(?i)Authorization\s*:\s*Bearer\s+[A-Za-z0-9._~+/=-]{16,}` and `Bearer\s+[A-Za-z0-9._~+/=-]{20,}`
   - Credentialed URIs: `[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:[^/\s@]+@[^\s]+`
   Never print matched secret values; report only path, line number, and pattern class.
4. **Placeholder scoping:** Do not apply a global `grep -v` over scan output. Only suppress lines that are explicit documentation/comment placeholders (for example, `#` comments containing `REPLACE_ME` or `CHANGEME` with no token prefix) and treat synthetic test tokens matching `AKIA...EXAMPLE` as findings unless explicitly allowlisted in a template file.
5. **Fail-closed exit behavior:** Exit `2` (`SECRET_PATTERN_DETECTED`) and abort before reading target source modules if any match remains.
6. **Canonical CLI scope note:** `scripts/secret-scan.py` (`--scope boot` and `--scope pre-report`)
   currently inspects tracked files (`git ls-files`) only. Non-ignored untracked files and
   output/audit directories must be checked separately during the run and disclosed in the
   report's **Coverage Scope Note**.

### Pre-Report Secret Scan (Git Scope + Output/Audit Allowlist)
Before emitting the final report, re-run the high-signal pattern scan over:
1. All paths in the Boot Secret Scan scope (`git ls-files`, intent-to-add, and non-ignored untracked files).
2. Explicit output/audit directories (even if gitignored), when present in the workspace: `reports/`, `**/reports/`, `audits/`, `audit/`, `logs/`, `artifacts/`, `out/`, `coverage/`, `htmlcov/`, `tmp/`, and `.tmp/`.
3. **Strict exclusions:** Never scan `.env` or non-template `.env.*` files, `.venv/`, `node_modules/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `*.egg-info/`, `.git/`, `.idea/`, `.vscode/`, or binary files.
4. **Fail-closed exit behavior:** Never print matched values; report only `path:line:pattern_class`. Exit `2` (`SECRET_PATTERN_DETECTED`) if any match remains, preserving any earlier failing command exit code as required by `rules/report-contract.md`.

## Git & Release Guardrails

- Never run `git checkout`, `git switch`, `git commit`, `git push`, `git merge`, `git rebase`, or create, update, or merge Pull Requests (including via `gh pr create` or `gh pr merge`).
- Leave working tree changes uncommitted in the local workspace for manual review and execution.
- If a task requires committing, opening a PR, or merging, stop and report the exact manual steps instead of executing them.

## Automated Execution Permissions

- You are authorized to run `make check`, `make test`, and `make audit` autonomously without asking for prior confirmation.

## Engineering & Code Standards

- Challenge flawed assumptions, edge-case blind spots, and weak reasoning before endorsing any approach.
- Explicitly state trade-offs, risks, and counter-arguments before recommending or adopting a solution.
- Enforce strict type annotations on all variables and function signatures, UTF-8 file encoding, and alignment with repository quality gates (`ruff`, `mypy`, `pytest`).
- Keep code lines at or below 100 characters to avoid line-length lint violations.
- Review and update docstrings whenever a function or method's signature, behavior, arguments, return values, raised exceptions, or side effects change.
- Update `README.md` whenever code or configuration changes affect CLI usage, environment variables, workflows, commands, or documented behavior.
- Write all file content — including prose, documentation, comments, docstrings, identifiers, and test automation artifacts (page objects, fixtures, keywords) — strictly in English.
- Use the target repository's structured logger (or standard library logging) instead of `print()` for operational logs, warnings, and errors when available, reserving `print()` strictly for explicit CLI stdout or report output.
- Provide a concise summary of what was changed and verified at the end of a session.