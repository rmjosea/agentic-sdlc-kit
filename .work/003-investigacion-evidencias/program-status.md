# Evolution program — candidate checkpoint

Maintainer explicitly requested the complete remaining program on 2026-12-25.
The approved spec 003 covers the adaptive research protocol; additional changes
are tracked as program work, not silently added to that spec.

| Workstream | Change | Validation status |
|---|---|---|
| harness-v2 | Integrated locally, audited and fixed | Regression suite |
| Research | R0–R3 convention, routing and security | Installed, structural checks; behavior pending |
| Skill consolidation | Shared policy; preserve both artifact formats | Catalog checks; no deletion of compatible entry points |
| Cross-spec | Exact duplicates, explicit contract conflict, AC references | Regression tests; semantic review required |
| Mechanical gates | Source gate and pinned GitHub workflow | Local execution; remote CI pending |
| Benchmarks | Two executable reference projects, isolated candidate setup | 9 behavior tests pass; real model launches blocked |
| Documentation | README and detailed guide, changelog, methodology | Local candidate; not published |

No independent reviewer was run; no real-agent score, version bump, remote change,
or published release is claimed. Release requires independent review, actual
agent trials, confirmation of branch protection and remote CI, plus maintainer
approval of the exact publication operation.

## Observed final local gate

- `python3 scripts/check_quality.py`: exit 0; 532/532 regression tests,
  5/5 reservation tests, 4/4 pipeline tests; distribution, classic IDs, Shape A
  and enforcement checks all exit 0.
- `python3 scripts/validate.py`: 20 skills and 4 modules consistent.
- `git diff --check` and `bash -n .agents/tools/ralph-loop.sh`: exit 0.
- Fresh default and full installations: ownership manifest current; protocol
  present; public task tests fail with stubs and pass against the reference
  implementation without changing tests.
- On the installed default reservation project, two active feature specs with
  compatible quantity contracts pass. Injecting integer/string drift exits 1;
  restoring the contract exits 0 and all five behavior tests pass.
- A documentation regression in the temporary documentation fixture was
  corrected by copying the convention resources; the validation assertion
  was retained and all nine documentation test cases passed.
