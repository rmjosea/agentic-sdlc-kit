# Harness-v2 integration audit

Date: 2026-12-25. Local integration branch: `feat/003-investigacion-evidencias`.

## Contract

Integrate only the valid capabilities in `origin/spec/harness-v2` (4f3c157) following the maintainer's explicit approval. Preserve `origin/main` (667cf08). Reproduce failures before correcting them. No remote writes, no real agent execution, no provider permission bypass. Review focus: trust boundaries, false-positive verification, measured telemetry and preservation of historical tests. This is implementer evidence, not independent review.

## Observed baseline

- `main`: 516 tests, 515 pass, one error due to missing historical anchor `576cd93`.
- `spec/harness-v2`: 519 tests, 518 pass, same historical error.
- Catalog, enforcement and artifact ID scan passed in both baselines.

## Observed issues and dispositions

| Capability | Reproduced issue | Disposition |
|---|---|---|
| Context search | Sibling path could be classified as verified; configured vault could escape root; explicit vault mode fell back to code; TSX omitted | Confine discovered paths, reject unavailable explicit scope, support TSX/JSX; document heuristic relevance and path-existence limits. |
| Companion scan | Substring matched identifiers, endpoints extracted but not checked, out-of-root feature accepted, examples/test fixtures could masquerade as production selectors | Advisory lexical evidence only; check exact identifiers, method/path tokens, actual selector syntax and exclude common test/harness locations. Require executable contract tests to establish correctness. |
| Telemetry | First-attempt success denominator excluded failed tasks; malformed records silently dropped; missing telemetry reported 0%; claimed savings/stop counts were inferred | Count recorded first attempts, reject malformed observations, indicate unmeasured rates, do not report unobserved savings or stops. |
| Task runner | Bypassed sandbox/approval controls and treated a checkbox as verified success | Live execution not integrated. Keep a read-only `--dry-run` schedule preview. |
| History test | Hardcoded anchor did not exist in reachable repository history | Preserve ancestry check against reachable commit that introduced test; independently verify full reachable commit count as well as previous assertions. |

## Executed evidence

- Eight new regression scenarios initially failed against unmodified harness-v2; two additional scenarios initially failed against the first patched integration.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: 529 tests passed (including 10 new regression scenarios); no skips added.
- `python3 scripts/validate.py`: pass, 20 skills and four modules.
- `python3 .agents/modules/enforcement/check.py --root . --format human`: pass.
- `python3 .agents/tools/check_artifact_ids.py scan --root . --format human`: valid, complete reachable history (11 commits before local changes).
- `bash -n .agents/tools/ralph-loop.sh` and `git diff --check`: pass.
- Full-profile installation in a separate temporary Git repository: pass; search located actual code; companion scan, preview and telemetry report ran from installed paths. No external model invoked.

## Remaining limits

The score is heuristic, companion scanning is not a parser or behavioral proof, and telemetry is a summary of supplied observations, not an independent evaluator. The runner is deliberately preview-only; designing and validating real execution is a later controlled change. No independent reviewer has approved this integration, no actual Claude Code/Codex comparison has run and no remote changes have been published. The research protocol candidate remains in `review` pending explicit acceptance.
