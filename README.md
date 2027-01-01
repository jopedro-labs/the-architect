# The Architect

# The Architect

![Python 3.14+](https://img.shields.io/badge/python-3.14+-3776AB?style=flat-square&logo=python&logoColor=white)
![Version](https://img.shields.io/badge/version-0.1.0-58a6ff?style=flat-square)
![CI](https://github.com/jopedro-labs/the-architect/actions/workflows/ci.yml/badge.svg?branch=main)
![License](https://img.shields.io/badge/license-MIT-607D8B?style=flat-square)
<br />
![Linter](https://img.shields.io/badge/linter-Ruff-000000?style=flat-square&logo=ruff&logoColor=white)
![Type Check](https://img.shields.io/badge/types-mypy%20strict-2A6DB2?style=flat-square&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![GNU Make](https://img.shields.io/badge/env-GNU%20Make-active?style=flat-square&logo=gnu-make&logoColor=white)
<br />
![Security](https://img.shields.io/badge/security-Bandit-D97706?style=flat-square&logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/deps-pip--audit-2563EB?style=flat-square&logo=pypi&logoColor=white)
![Secrets](https://img.shields.io/badge/secrets-Gitleaks-DC2626?style=flat-square&logo=git&logoColor=white)

Central repository of specifications, skills, and guardrails for autonomous AI agents across
`jopedro-labs` repositories.

## Architecture

`the-architect` decouples agent behavior (instructions, workflows, review rubrics, and reporting
contracts) from target codebases. Target repositories remain free of duplicated agent prompts,
and agents read this repository locally in read-only mode.

- **Single source of truth:** All agent roles, skills, and operational guardrails live here and
  are versioned via Git.
- **Read-only local checkout:** Target executions read a pinned local commit hash to prevent
  silent drift.
- **External local bootstrap:** Runner-level bootstrap instructions live outside this repository
  (`.gemini/AGENTS.md`) and point to
  `${HOME}/.local/share/the-architect-ro/rules/boot-hook.md`.
- **Strict human-in-the-loop Git control:** Branch creation, code review, commits, merges, and
  pushes remain exclusively human-owned.

## Capabilities

- **Deterministic boot sequence:** Enforces branch verification/locking (fail-closed on protected
  or mismatched branches), boot secret scanning, rule/role/skill loading from the read-only
  checkout, scoped execution, pre-report secret scanning, and structured reporting.
- **Reusable skills (`skills/`):** Provides normalized workflows for `spec`, `tdd`, `debug`,
  `review`, and `docs`, bound to explicit role and task triggers.
- **End-of-Run Report Contract (`rules/report-contract.md`):** Standardizes final reports with
  branch/scope verification, diff summary, exact commands and numeric exit codes, `[REDACTED]`
  output hygiene, and unmitigated risks.
- **External validation & cross-audit (`docs/external-validation-cross-audit.md`):** Defines
  human cross-checking of agent reports against regression tests, edge cases, and branch diffs.

## Agents & Execution Modes

Core generic agent roles are kept minimal to avoid context drift and duplicate guardrails:

- **`planner` (read-only):** Aligns requirements, module boundaries (seams), interfaces, and
  vertical slices before implementation without mutating the target repository.
- **`implementer`:** Executes scoped vertical-slice changes on the locked target branch:
  - `autonomous-bounded` (default): Runs the approved scope end-to-end, executes verification
    checks, and emits the final report under all guardrails and fail-closed aborts.
  - `supervised-checkpoints`: Pauses for explicit human confirmation at defined checkpoints
    (new modules, public API changes, dependency updates, or scope deviations).
- **`debugger`:** Isolates defects with deterministic reproduction and ranked hypotheses:
  - `investigation-only` (default): Strictly read-only; identifies root cause and affected
    invariants and emits a handoff block for `implementer`.
  - `diagnose-and-fix` (explicit opt-in): Applies a minimal scoped fix and regression test on the
    locked target branch, removes temporary probes, and verifies the result.
- **`reviewer` (read-only):** Audits branch diffs in clean context across **Standards** and
  **Spec** axes and cross-checks verification commands, numeric exit codes, and redaction.
- **`auditor` (read-only):** Performs broad repository audits to surface duplicated logic,
  structural inconsistencies, logic flaws, security weaknesses, and untested edge cases.

## Local Pinning Setup

The working repository is decoupled from the read-only execution checkout via a global pin:

- **Working checkout (read-write):** `<path-to-the-architect>` (default `$(CURDIR)`)
- **Execution checkout (read-only):** `${HOME}/.local/share/the-architect-ro`
- **Local runner bootstrap (external):** `.gemini/AGENTS.md` (references `rules/boot-hook.md` in
  the read-only checkout; not duplicated in this repository)
- **Pinned commit SHA:** `8f32410cba3ec99cdfe79401d1970761a7742667` (detached `HEAD`; advance
  manually on stable promotions)
- **Filesystem protection:** Write permissions removed via `chmod -R a-w` to prevent in-place
  modifications during agent runs.

### Verification

```bash
make -C <path-to-the-architect> verify-ro SHA=8f32410cba3ec99cdfe79401d1970761a7742667
```

Expected output: `RO_OK: 8f32410cba3ec99cdfe79401d1970761a7742667` with exit code `0`.

### Explicit Update Procedure

When advancing the global pin to a newer commit:

```bash
make -C <path-to-the-architect> pin-ro SHA=<NEW_COMMIT_SHA>
# Or promote the current local HEAD explicitly after review:
make -C <path-to-the-architect> pin-ro-head
```

## Canonical Secret Scanner (`scripts/secret-scan.py`)

Deterministic, read-only secret scanner (Python 3.14 stdlib only) for tracked repository files.

```bash
# Boot scope: enforce tracked .env* policy and validate .env.example / .env.template
python3 scripts/secret-scan.py --repo <path> --scope boot [--format text|json]

# Pre-report scope: scan tracked text files for high-signal secret patterns
python3 scripts/secret-scan.py --repo <path> --scope pre-report [--format text|json]
```

- **Scopes:**
  - `boot`: checks `git ls-files` without opening non-template `.env*` files; fails on tracked
    non-template `.env*` files and validates `.env.example`/`.env.template` keys and patterns.
  - `pre-report`: scans tracked text files for API keys, Bearer tokens, PEM private key headers,
    and credentialed URIs, excluding non-template `.env*` files and rejecting escaping symlinks.
- **Output:** Findings are emitted strictly redacted as `<path>:<line>:<rule_id>:[REDACTED]` (or
  equivalent JSON via `--format json`); operational errors are logged to `stderr`.
- **Exit codes (fail-closed):**
  - `0`: clean (no findings or policy violations)
  - `1`: finding or policy violation detected
  - `2`: invalid arguments, symlink violation, unreadable file, Git error, or internal error

## Development & Quality Gates

Runtime tooling (`scripts/secret-scan.py`) uses Python 3.14 standard library only. Development
dependencies and tool settings (`ruff`, `mypy`, `bandit`, `pip-audit`, `pytest`) are defined in
`pyproject.toml`, and the repository-specific `the-sentinel` baseline lives in
`sentinel-baseline.toml`.

```bash
# Install isolated tooling into .venv
make install-dev

# Auto-fix lint and formatting issues
make fix

# Run quality gates (ruff, mypy, bandit, pip-audit, pytest)
make check

# Run canonical secret scans directly via Makefile
make secret-scan-boot
make secret-scan-pre-report

# Run the-sentinel audit using sentinel-baseline.toml
make audit

# Run audit and write verified non-empty JSON + Markdown reports to .artifacts/sentinel/
make audit-with-report

# Remove local caches and .artifacts/sentinel/ reports
make clean
```

`make audit` and `make audit-with-report` resolve `SENTINEL` in order: explicit `SENTINEL`
override, `$(VENV_DIR)/bin/the-sentinel`,
`$(CURDIR)/../the-sentinel/.venv/bin/the-sentinel`, and `PATH` (failing closed with
exit `2` if missing). `audit-with-report` writes `.artifacts/sentinel/audit-report.json` and
`.artifacts/sentinel/audit-report.md` (override directory via `AUDIT_OUT_DIR`) and verifies both
outputs exist and are non-empty.

## Core Guardrails

- **No automated Git mutations:** Agents must never run `git checkout`/`switch`, `git commit`,
  `git push`, `git merge`, `git rebase`, `cherry-pick`, `reset --hard`, or create pull requests.
- **Least privilege & secrets isolation:** Credentials and `.env` files must stay outside target
  repositories; `make` targets must not leak environment variables to `stdout`.
- **Mandatory agent selection:** Every autonomous action must be governed by an explicit
  agent/skill definition from this repository.
- **Objective verification:** Self-generated tests are not sufficient proof of correctness; every
  run requires deterministic checks and human cross-audit against the final report.

---

## License

Distributed under the MIT License.

Developed and maintained by **João Pedro** ([@JoPedro15](https://github.com/JoPedro15)).

> *Fueled by Espresso, CrossFit WODs, and powered by Gemini AI.* ☕🏋️‍♂️🤖
