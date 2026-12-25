# Verification and agent evaluation

## Evidence tiers

| Tier | What is measured | What is not established |
|---|---|---|
| Distribution | Catalog, schemas, installers, artifacts, tooling | Agent adherence |
| Integration | Real Python/SQLite behavior, concurrency, migration, transaction rollback | Model-generated implementation quality |
| Agent evaluation | Fresh agent checkout with unimplemented tasks and fixed tests | Generalization to all projects or models |

Run the deterministic source gate with `python3 scripts/check_quality.py`.
The GitHub workflow invokes the same gate; remote execution and branch protection
must be verified separately.

## Complex tasks

| Case | Challenge | Acceptance |
|---|---|---|
| reservations | Persistent stock, concurrent requests, idempotency, cancellation, rollback | 12 executable tests (5 original + 7 batch) |
| event_pipeline | Legacy database migration, durable deduplication, conflicting replay, rollback under injected fault | 4 executable tests |
| cross-spec | Explicit incompatible contract, duplicate criterion, missing plan coverage, repaired contracts | Regression tests in `tests/test_integrity_upgrade.py` |

The included implementations are reference fixtures, not outputs generated
by an evaluated model. They contain no real customer data.

## Repeat with real agents

Prepare one clean checkout per agent/case/condition:

```bash
python3 scripts/prepare_benchmark.py reservations /tmp/reservations-codex
python3 scripts/prepare_benchmark.py event_pipeline /tmp/events-claude
```

Open Codex or Claude Code in each isolated checkout with its normal safety
controls; ask it to implement TASK.md using the installed kit. The task contract
is approved by the benchmark owner. Do not waive material human decisions.
Tests must remain untouched. Compare their SHA-256 against the prepared hash and
run `python3 -m unittest discover -s . -p 'test_*.py'` after each run. Record
runtime/version/model, profile, actual commands, exit codes, test integrity,
artifact traceability, unresolved assumptions, and external evidence actually
inspected. For baseline controls use equivalent fresh task checkouts without
the kit and the same model, budget and test set. Repeat each condition and report
variation; no speed, token or correctness uplift may be inferred from a single run.

## Observed candidate validation (2026-12-25)

- Codex CLI 0.172.0-alpha.2 was available, but two attempts to launch a workspace-write
  isolated evaluation failed during initialization (state database unavailable,
  read-only filesystem). No agent-generated implementation or model score exists.
- Claude Code CLI was not available in the execution environment.
- Deterministic reference implementations and local integration results are
  separately reported by the source gate; they are not substitutes for actual
  agent benchmarking. Independent review and verification of the full feature delta are required for readiness; model comparisons remain a separate evaluation, not proof of functional correctness.

The CI action revisions are pinned to commits inspected from the official
[checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1) and
[setup-python v7.1.0](https://github.com/actions/setup-python/releases/tag/v7.1.0)
release pages (2026-12-25). Hosted-runner execution is not locally demonstrated.

Final local gate: 532 regression tests passed; all 9 reference application tests
passed. Fresh default/full installs succeeded. Both sets of public tests failed
against stubs, passed against reference implementations, and were unchanged.
An installed two-feature reservation example passed integrity checks, failed
after injecting an incompatible quantity contract, and passed when restored.

## Complete feature-lane acceptance

The current reservation fixture extends the original single-SKU service with
an actual multi-item order delta. Its [feature specification](../benchmarks/reservations/features/001-batch-reservations/spec.md),
plan, task decomposition, API/data-model companions and test plan are included
with the executable reference. A fresh installed default checkout went from
red to green on the new feature (12 total tests); a separate installed full
checkout repeated the tests and mechanical checks. An independent reviewer
confirmed the eight functional criteria and requested artifact completeness,
which was addressed. See the [implementation report](../benchmarks/reservations/features/001-batch-reservations/implementation-report.md).

This verifies a complete feature change with the kit in the loop, not a
statistical comparison between Codex and Claude Code. The earlier attempts to
launch their CLIs remain unexecuted; no uplift is claimed.
