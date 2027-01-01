# External Validation & Cross-Audit Protocol

Independent human and read-only `reviewer` verification protocol for validating
autonomous agent runs before human commit, pull request merge, or read-only pin
promotion. Aligned with `rules/report-contract.md`, `rules/guardrails.md`,
`agents/reviewer.md`, and `skills/review/SKILL.md`.

## Purpose & Roles

Self-generated tests and agent-authored summaries are never sufficient proof of
correctness. Before integrating any autonomous change, an independent human
reviewer (optionally assisted by a clean-context, read-only `reviewer` pass)
must cross-audit the final report against actual repository state, deterministic
quality gates, and security invariants.

- **Read-only boundary:** Cross-audit runs must never edit target files or run
  mutating Git commands (`checkout`, `switch`, `commit`, `push`, `merge`,
  `rebase`, `cherry-pick`, `reset --hard`, or PR creation).
- **Independent review axes:** Evaluate **Standards** and **Spec** separately
  per `agents/reviewer.md` and `skills/review/SKILL.md`; never merge or rerank
  findings across axes.

## 1. Report-to-Diff Reconciliation

Cross-check every claim in the agent's final report against live Git state on
the assigned branch:

1. **Branch and RO pin identity:**
   - Confirm `Assigned Branch` matches `git rev-parse --abbrev-ref HEAD` and is
     not `main` or `master`.
   - Confirm `Agent Source` matches the active detached `HEAD` of the read-only
     checkout (`git -C "${HOME}/.local/share/the-architect-ro" rev-parse HEAD`).
2. **File paths and diff stats:**
   - Run `git status --short --branch`, `git diff --stat`, and
     `git diff --merge-base <ref>` to verify every path listed under
     `Files Modified / Added` and `Files Deleted`.
   - Confirm no unlisted files were modified, added, or deleted.
3. **Out-of-scope and pre-existing dirty files:**
   - Verify `Out-of-Scope Files Touched` is `none` or explicitly justifies
     every path outside the approved task scope.
   - Verify `Pre-Existing Dirty Files` are reported separately and were not
     silently altered or bundled into scope.
4. **Read-only role integrity:**
   - For `planner`, `reviewer`, `auditor`, and `debugger` (`investigation-only`),
     confirm `git status --short` is unchanged and the report states
     `Files Modified / Added: none` and `Files Deleted: none`.

## 2. Regression, Branch & Error Coverage

Verify that automated checks and tests prove behavior across both nominal and
failure paths rather than only happy-path assertions:

1. **Independent gate execution:**
   - Re-run applicable deterministic checks directly (for `the-architect`,
     `make check` covering `ruff`, `mypy`, `bandit`, `pip-audit`, and `pytest`,
     plus `scripts/secret-scan.py` in `boot` and `pre-report` scopes).
   - Confirm every command reported by the agent has a recorded numeric exit
     code; treat missing exit codes or unexecuted claims as invalid.
2. **Happy-path and regression coverage:**
   - Confirm changed behavior includes targeted regression tests covering the
     new or fixed contract without weakening existing assertions.
3. **Failure and exit-code branch coverage (`0`, `1`, `2`, `127`):**
   - Verify CLI, script, and guardrail changes exercise and assert exact exit
     codes:
     - `0`: clean pass / expected nominal completion.
     - `1`: assertion failure, lint/type error, or policy/finding violation.
     - `2`: fail-closed abort (invalid arguments, branch mismatch, symlink
       escape, unreadable input, Git error, or secret-scan abort).
     - `127`: missing binary or command-not-found handling where applicable.
4. **Non-zero gate transparency:**
   - Confirm non-zero exit codes are surfaced verbatim with their failing scope.
   - Confirm that if a pre-report secret scan aborts after an earlier failing
     command, the report preserves the original failing exit code and records
     the abort separately without overwriting it.

## 3. Edge Cases & Security Hygiene

Audit high-risk security boundaries and scanner blind spots before sign-off:

1. **Symlink escapes:**
   - Confirm file-scanning and path-handling code rejects symlinks that resolve
     outside the repository root (`--repo`) fail-closed with exit `2`.
2. **Tracked non-template `.env*` policy:**
   - Confirm `python3 scripts/secret-scan.py --repo . --scope boot --format
     json` exits `0`, no tracked non-template `.env*` file exists, and
     `.env.example`/`.env.template` contain placeholders only.
   - Confirm non-template `.env*` files were never read, opened, sourced,
     grepped, or printed.
3. **Untracked file scan blind spots:**
   - `scripts/secret-scan.py` inspects tracked files only (`git ls-files`).
   - Confirm the report's **Coverage Scope Note** explicitly discloses this
     limit.
   - Inspect `git ls-files --others --exclude-standard` and any present
     output/audit directories (`reports/`, `audits/`, `logs/`, `artifacts/`,
     `out/`, `coverage/`, `htmlcov/`, `tmp/`, `.tmp/`) to ensure no secrets or
     unredacted dumps sit outside tracked scanner coverage.
4. **Justified `# nosec` rules:**
   - Audit every `# nosec` annotation introduced or touched in the diff.
   - Require a specific Bandit rule ID (for example, `# nosec B603`) and a
     concise inline rationale; reject blanket `# nosec` suppressions or masks
     over unvalidated input/shell execution.
5. **`[REDACTED]` output hygiene:**
   - Confirm all secrets, tokens, API keys, Bearer headers, credentialed URIs,
     and sensitive environment values in diffs, command logs, examples, and
     reports are masked strictly as `[REDACTED]`.
   - Confirm secret-scan findings use `<path>:<line>:<rule_id>:[REDACTED]` and
     never expose raw matched values.

## 4. Manual Review Sign-Off & Reject Criteria

### Pass Criteria (All Required)

- Report conforms to every section and acceptance rule in
  `rules/report-contract.md` (including numeric exit codes and Coverage Scope
  Note).
- Live `git status` and `git diff` reconcile 1:1 with the report; no
  unexplained out-of-scope edits or unintended mutations exist.
- Independent re-execution of applicable quality gates and both secret scans
  (`boot` and `pre-report`) returns exit `0`.
- **Standards** and **Spec** review axes pass with no unresolved blockers.
- All security hygiene checks pass (no symlink escapes, no tracked non-template
  `.env*`, untracked blind spots checked, `# nosec` justified, `[REDACTED]`
  hygiene intact).

### Immediate Reject Criteria (Block Integration)

- Missing required report section, omitted or invented numeric exit code, or a
  stale report that no longer matches the current diff.
- Unreported out-of-scope file edits, modifications on `main`/`master`, or any
  unauthorized Git mutation by an agent.
- Any unredacted secret, token, credentialed URI, raw `.env` disclosure, or
  blanket/unjustified `# nosec` suppression.
- Missing failure/exit-code branch coverage (`0`, `1`, `2`, `127`) for changed
  fail-closed paths, or a masked/overwritten non-zero gate failure.

### Human-Owned Integration & Pin Promotion

Only after all pass criteria are satisfied:

1. Review the uncommitted working tree (`git status`, `git diff`) and commit
   manually on the assigned branch.
2. Push the branch, open the pull request, and merge into `main` after review.
3. Promote and verify the local read-only checkout from updated `main`:
   - `make -C <path-to-the-architect> pin-ro-head`
   - `make -C <path-to-the-architect> verify-ro SHA=<MAIN_SHA>`
4. Mark the `README.md` implementation checklist item complete (`[x]`) only
   after merge and pin promotion are verified.
