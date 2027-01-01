---
name: debug
description: Isolate bugs or regressions using a tight red-capable feedback loop, falsifiable hypotheses, tagged probes, and mandatory cleanup.
---

# Debug

Do not guess before establishing a deterministic reproduction loop. Strictly honor `investigation-only` (default, read-only on target repo) vs `diagnose-and-fix` (explicit opt-in) from `agents/debugger.md`.

## Workflow
1. **Redact first:** Mask secrets, tokens, credentials, and auth headers as `<REDACTED>` before emitting commands, logs, or reports.
2. **Feedback loop:** Build the tightest deterministic command or test that fails on the exact symptom. If no reproducible loop is possible, stop and report missing artifacts/access instead of guessing.
3. **Reproduce & minimize:** Shrink to the smallest load-bearing repro while recording the exact failure signal.
4. **Rank hypotheses:** Form 3-5 falsifiable hypotheses with explicit predictions before instrumenting.
5. **Instrument:** In `investigation-only` mode, remain strictly read-only on the target repository—do not edit, create, or revert files inside the target repo (rely on read-only commands, existing logs, or ephemeral external invocations). In `diagnose-and-fix` mode, use targeted probes tagged with a unique prefix (e.g., `[DEBUG-xxxx]`), changing one variable at a time.
6. **Fix & verify:** In `diagnose-and-fix` mode only, add a regression test at the right seam (or document why no seam exists), apply the minimal fix, and re-run the original repro plus verification gates.
7. **Cleanup & handoff:** In `diagnose-and-fix` mode, remove all `[DEBUG-...]` probes and temporary harnesses; in all modes, verify zero stray artifacts and emit a handoff block containing:
   - Confirmed bugs list (ID/summary, affected seam, exact symptom, reproduction status, and verified root cause or hypothesis rank)
   - Target handoff (`implementer` in `investigation-only`, or `reviewer` in `diagnose-and-fix`)