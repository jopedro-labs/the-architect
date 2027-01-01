# Skills Mapping, Source Audit & Output Redaction

Audit of the external read-only skills mirror (`<local-skills-checkout>/`),
selective cherry-pick into `the-architect/skills/`, role/task trigger binding,
and canonical `[REDACTED]` output hygiene rules.

## Source Metadata & Attribution

- **Source checkout (read-only):** `<local-skills-checkout>/`
- **Upstream repository:** `https://github.com/mattpocock/skills`
- **Audited commit SHA:** `6634aff3416b6cd9cc6ac825ab68349096ff35eb`
- **Upstream license:** MIT License, Copyright (c) 2026 Matt Pocock
- **Compatibility:** Compatible with `the-architect` root `LICENSE` (MIT).
  Attribution is retained here; only normalized concepts from the selected
  workflows are adapted into `skills/` without copying upstream plugin
  boilerplate or Claude-specific hooks.

## Accepted Skills Summary (4 Normalized Workflows)

- **`skills/spec/SKILL.md`** <- `engineering/to-spec`
  - Removed external tracker publishing and `/setup-matt-pocock-skills`.
  - Bound to `planner` (read-only); added `[REDACTED]` and fail-closed checks.
- **`skills/tdd/SKILL.md`** <- `engineering/tdd` (+ `tests.md`, `mocking.md`)
  - Inlined boundary mocking and anti-pattern checks; removed upstream
    `Skill tool` call and `process.env.STRIPE_KEY` example.
  - Bound to `implementer` (`autonomous-bounded` / `supervised-checkpoints`).
- **`skills/review/SKILL.md`** <- `engineering/code-review`
  - Preserved two-axis Standards/Spec separation and Fowler smell baseline.
  - Removed tracker setup dependency; enforced read-only mode and `[REDACTED]`.
- **`skills/docs/SKILL.md`** <- `in-progress/perfect-docs`
  - Distilled one-home-per-fact, concise English style, and verified examples.
  - Removed docs-site tooling assumptions; enforced `[REDACTED]` and <= 100
    characters per line.

## Resolution of Incomplete Handoff Mapping Item

Prior handoff notes left open whether an additional skill/trigger beyond the
four core workflows (`spec`, `tdd`, `review`, `docs`) should be mapped:

- **`skills/debug/SKILL.md` (`engineering/diagnosing-bugs`):** **Previously
  mapped** in an earlier commit and bound to `debugger` (`investigation-only`
  default vs. `diagnose-and-fix` opt-in). Retained as-is and not re-imported in
  this batch. Follow-up: align its legacy `<REDACTED>` token to `[REDACTED]` in
  a dedicated cleanup pass.
- **`engineering/codebase-design`:** **Deferred.** Essential deep-module and
  seam selection rules are distilled directly into `skills/spec/SKILL.md` and
  `skills/tdd/SKILL.md` to avoid skill sprawl.
- **`productivity/handoff` & `productivity/grill-me`:** **Deferred.** Handoff
  formatting is already standardized in `rules/report-contract.md` and
  `agents/*.md`; interactive grilling is optional and not required for
  autonomous-bounded runs.
- **Decision:** No additional external skill is imported; all other 34 upstream
  skills are explicitly rejected or deferred below.

## Full Source Inventory (39 Upstream Skills)

### `engineering/` (20 skills)

- `engineering/to-spec/SKILL.md` (`to-spec`) — **Accepted:**
  Normalized into `skills/spec/SKILL.md`.
- `engineering/tdd/SKILL.md` (`tdd`) — **Accepted:**
  Normalized into `skills/tdd/SKILL.md`.
- `engineering/code-review/SKILL.md` (`code-review`) — **Accepted:**
  Normalized into `skills/review/SKILL.md`.
- `engineering/diagnosing-bugs/SKILL.md` (`diagnosing-bugs`) —
  **Previously Mapped:** Already adapted as `skills/debug/SKILL.md`.
- `engineering/codebase-design/SKILL.md` (`codebase-design`) — **Deferred:**
  Core seam vocabulary inlined in `spec` and `tdd`.
- `engineering/ask-matt/SKILL.md` (`ask-matt`) — **Rejected:**
  Upstream skill router; conflicts with explicit role dispatch.
- `engineering/domain-modeling/SKILL.md` (`domain-modeling`) — **Deferred:**
  Optional ADR/glossary workflow; not needed in core set.
- `engineering/grill-with-docs/SKILL.md` (`grill-with-docs`) — **Rejected:**
  Interactive interview that mutates docs during planning.
- `engineering/implement/SKILL.md` (`implement`) — **Rejected:**
  Overlaps `agents/implementer.md` and `skills/tdd/SKILL.md`.
- `engineering/implement-spec/SKILL.md` (`implement-spec`) — **Rejected:**
  Couples to `/to-spec`, `/to-tickets`, and subagent spawning.
- `engineering/improve-codebase-architecture/SKILL.md`
  (`improve-codebase-architecture`) — **Rejected:** Overlaps
  `agents/auditor.md`; emits HTML reports and Linear links.
- `engineering/pr/SKILL.md` (`pr`) — **Rejected:**
  PR authoring and lifecycle remain strictly human-owned.
- `engineering/prototype/SKILL.md` (`prototype`) — **Rejected:**
  Throwaway code mutation; references `.env` directly.
- `engineering/research/SKILL.md` (`research`) — **Deferred:**
  Writes Markdown files; overlaps read-only `planner`/`auditor`.
- `engineering/retro/SKILL.md` (`retro`) — **Rejected:**
  Edits `CLAUDE.md`; Claude-specific session retrospective.
- `engineering/setup-matt-pocock-skills/SKILL.md`
  (`setup-matt-pocock-skills`) — **Rejected:** Mutates `CLAUDE.md` and invokes
  `gh issue`/`gh pr` commands.
- `engineering/to-tickets/SKILL.md` (`to-tickets`) — **Rejected:**
  Publishes tickets to external trackers (GitHub/Linear).
- `engineering/triage/SKILL.md` (`triage`) — **Rejected:**
  External issue/PR triage state machine (`gh issue`).
- `engineering/wayfinder/SKILL.md` (`wayfinder`) — **Rejected:**
  Multi-session tracker map; incompatible with bounded runs.
- `engineering/wizard/SKILL.md` (`wizard`) — **Rejected:**
  Generates bash scripts reading `.env*` and running `chmod`.

### `in-progress/` (9 skills)

- `in-progress/perfect-docs/SKILL.md` (`perfect-docs`) — **Accepted:**
  Surgical doc principles distilled into `skills/docs/SKILL.md`.
- `in-progress/claude-handoff/SKILL.md` (`claude-handoff`) — **Rejected:**
  Claude-specific background agent handoff.
- `in-progress/ea/SKILL.md` (`ea`) — **Rejected:**
  General personal assistant; out of engineering scope.
- `in-progress/loop-me/SKILL.md` (`loop-me`) — **Rejected:**
  Experimental interactive workflow griller.
- `in-progress/setup-ts-deep-modules/SKILL.md` (`setup-ts-deep-modules`) —
  **Rejected:** TypeScript/dependency-cruiser specific; edits `CLAUDE.md`.
- `in-progress/software-factory/SKILL.md` (`software-factory`) — **Rejected:**
  External runner/tracker vocabulary; token and Claude assumptions.
- `in-progress/writing-beats/SKILL.md` (`writing-beats`) — **Rejected:**
  Creative/article writing; out of repository scope.
- `in-progress/writing-fragments/SKILL.md` (`writing-fragments`) —
  **Rejected:** Creative/article writing; out of repository scope.
- `in-progress/writing-shape/SKILL.md` (`writing-shape`) — **Rejected:**
  Creative/article writing; out of repository scope.

### `misc/` (3 skills)

- `misc/git-guardrails-claude-code/SKILL.md` (`git-guardrails-claude-code`) —
  **Rejected:** Claude Code `.claude` hook script; duplicates `guardrails.md`.
- `misc/migrate-to-shoehorn/SKILL.md` (`migrate-to-shoehorn`) — **Rejected:**
  TypeScript-specific library migration.
- `misc/scaffold-exercises/SKILL.md` (`scaffold-exercises`) — **Rejected:**
  Course scaffolding; runs `git commit` automatically.

### `productivity/` (7 skills)

- `productivity/grill-me/SKILL.md` (`grill-me`) — **Deferred:**
  Optional interactive planning interview.
- `productivity/grilling/SKILL.md` (`grilling`) — **Rejected:**
  Duplicate variant of `grill-me`.
- `productivity/handoff/SKILL.md` (`handoff`) — **Deferred:**
  Covered by `rules/report-contract.md` and `agents/*.md`.
- `productivity/teach/SKILL.md` (`teach`) — **Rejected:**
  Educational workspace tutoring; out of scope.
- `productivity/to-questionnaire/SKILL.md` (`to-questionnaire`) — **Rejected:**
  General questionnaire drafting; out of scope.
- `productivity/wait-what/SKILL.md` (`wait-what`) — **Rejected:**
  Conversational re-pitching; out of scope.
- `productivity/writing-for-agents/SKILL.md` (`writing-for-agents`) —
  **Rejected:** Targets `CLAUDE.md` and upstream plugin mechanics.

## Guardrail & Security Conflict Findings

Upstream instructions flagged for weakening read-only boundaries, secret
isolation, or human-in-the-loop Git control:

1. **Automated Git / PR / Issue mutations:**
   - `engineering/setup-matt-pocock-skills/issue-tracker-github.md` (`L7-L12`):
     runs `gh issue create`, `gh issue edit`, and `gh pr edit`.
   - `engineering/to-spec/SKILL.md` (`L3`, `L19`): publishes specs directly to
     external issue trackers.
   - `misc/scaffold-exercises/SKILL.md` (`L8`): runs `git commit` automatically.
   - `engineering/diagnosing-bugs/SKILL.md` (`L33`, `L138`): suggests
     `git bisect run` (mutates `HEAD`) and commit/PR message updates.
2. **Secret isolation & `.env` exposure:**
   - `engineering/wizard/SKILL.md` (`L20`): inspects `.env` and `.env.*`
     directly and recommends `chmod` on generated scripts.
   - `engineering/prototype/SKILL.md`: references `.env` directly.
   - `engineering/tdd/mocking.md` (`L32`): uses `process.env.STRIPE_KEY` in an
     example without a redaction warning.
   - `engineering/diagnosing-bugs/SKILL.md` (`L14`): uses `<REDACTED>` rather
     than the canonical `[REDACTED]` token.
3. **Read-only / runner boundary violations:**
   - `engineering/code-review/SKILL.md` (`L11`, `L13`): assumes
     `/setup-matt-pocock-skills` and spawns parallel sub-agents without
     non-recursive or secret-redaction guardrails.
   - `engineering/setup-matt-pocock-skills/SKILL.md` (`L24`),
     `engineering/retro/SKILL.md`, and `misc/git-guardrails-claude-code/`:
     assume mutable `CLAUDE.md` / `.claude` files and Claude Code hooks.

## Trigger & Role Binding Matrix

All skills activate **strictly after** `rules/boot-hook.md` completes (RO pin
check, branch lock, and boot secret scan). Skills never override boot-hook
precedence or `rules/guardrails.md`.

| Skill | Primary Role | Mode | Secondary / Handoff |
| --- | --- | --- | --- |
| `spec` | `planner` | Read-only | `implementer`, `reviewer` |
| `tdd` | `implementer` | Scoped write | `debugger`, `planner`, `reviewer` |
| `review` | `reviewer` | Read-only | `implementer`, `auditor` |
| `docs` | `implementer` | Scoped write | `planner`, `reviewer` |
| `debug` *(existing)* | `debugger` | Read-only default | `implementer`, `reviewer` |

Explicit task triggers (evaluated only after boot-hook succeeds):

- **`spec`:** Formalize requirements, define seams/contracts, or draft
  acceptance criteria before coding.
- **`tdd`:** Build features test-first, add regression tests (also in
  `debugger` `diagnose-and-fix`), or run vertical red-green-refactor slices.
- **`review`:** Audit a diff since `<ref>` across Standards and Spec axes or
  verify a run report.
- **`docs`:** Update `README.md`, `docs/*.md`, docstrings, or contracts when
  interfaces, commands, env vars, or workflows change.
- **`debug` *(existing)*:** Reproduce defects/regressions with a tight
  red-capable loop and ranked hypotheses (`investigation-only` default or
  explicit `diagnose-and-fix` opt-in).

## Output Redaction Standard (`[REDACTED]`)

All skills, examples, templates, logs, and final reports must align with
`scripts/secret-scan.py` (`REDACTED_TOKEN = "[REDACTED]"`):

- **Canonical mask:** Use `[REDACTED]` everywhere a secret, token, API key,
  Bearer header, credentialed URI, or sensitive env value would appear.
- **Required masking patterns:**
  - Environment values: `API_KEY=[REDACTED]`, `DATABASE_URL=[REDACTED]`
  - Auth headers: `Authorization: Bearer [REDACTED]`
  - Scanner findings: `<path>:<line>:<rule_id>:[REDACTED]`
  - Quoted diff hunks or logs: replace matched values with `[REDACTED]` before
    emitting output.
- **Forbidden practices:**
  - Never read, open, source, grep, or print `.env` or non-template `.env.*`.
  - Never run `env`, `printenv`, or unmasked `curl -v` dumps in skill workflows.
  - Never commit real credentials or unredacted fixtures into docs or tests.
- **Deterministic verification:**
  - Boot: `python3 scripts/secret-scan.py --repo . --scope boot --format json`
  - Pre-report:
    `python3 scripts/secret-scan.py --repo . --scope pre-report --format json`
