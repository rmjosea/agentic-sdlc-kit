<div align="center">
  <img src="docs/assets/hero-banner.svg" width="100%" alt="Agentic SDLC Kit — Build with agents. Ship with evidence." />

[![Version](https://img.shields.io/badge/version-3.0.0-7089ee?style=flat-square)](CHANGELOG.md)
[![MIT license](https://img.shields.io/badge/license-MIT-58d9ba?style=flat-square)](LICENSE)
[![Quality gates](https://github.com/rmjosea/agentic-sdlc-kit/actions/workflows/quality.yml/badge.svg)](https://github.com/rmjosea/agentic-sdlc-kit/actions/workflows/quality.yml)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-open%20standard-7089ee?style=flat-square)](https://agentskills.io/)

**A code-first engineering harness for AI coding agents.**

[Quick start](#quick-start) · [Workflow](#the-workflow) · [Skills](#skills) · [Portability](#portability) · [Developer guide](docs/usage-guide.md)

</div>

Coding agents can implement a feature in minutes. Keeping changes grounded in real code, preserving existing behavior, and proving acceptance is the harder part.

Agentic SDLC Kit installs a portable engineering contract and a focused set of skills into your Git repository. It helps agents choose the smallest safe workflow, find existing capabilities before building new ones, research uncertain decisions, and verify changes with executable evidence.

## Quick start

Requirements: Git and Python 3. No extra Python dependencies.

```bash
git clone https://github.com/rmjosea/agentic-sdlc-kit.git
python3 agentic-sdlc-kit/scripts/install.py /path/to/your-repo --profile default --dry-run
python3 agentic-sdlc-kit/scripts/install.py /path/to/your-repo --profile default
```

Open your project in a coding agent and start with:

> Read AGENTS.md. I want to add a new feature to this project. Inspect the existing code, recommend the minimum safe workflow, and explain what will prove the change works.

The default profile includes the core workflow and utilities. Add selected capabilities with `--with domain-model`, or choose `--profile full` for all skills and governance modules. [Installation and profiles](docs/usage-guide.md#catalog-and-profiles).

## The workflow

<img src="docs/assets/workflow-lanes.svg" width="100%" alt="Direct and structured change lanes converge on implementation and executable verification." />

The lightweight route is for bounded, reversible, low-risk changes. Structured work uses one approved delta, a plan and atomic tasks only when they add value. Risk overrides size.

### What makes the kit different

| Principle | How it works |
| --- | --- |
| Code as Source of Truth, Spec as Delta | Inspect executable code, configuration and observed behavior; specifications preserve accepted intent, not a second model of the system. |
| Universal Context Discovery | Locate relevant code and tests with bounded lexical discovery; validate actual candidates before drawing conclusions. |
| Search-first | Adopt, extend, compose, then build. Reuse verified capabilities instead of inventing duplicate abstractions. |
| Adaptive research | Investigate material gaps with primary sources, independent counterevidence and explicit uncertainty. |
| Zero-Invention Companions | Define new interfaces field-by-field before implementation; avoid guessed payloads and contracts. |
| 3-Ring Verification | Task/contract tests, focused feature E2E and full-app regression when risk warrants it. |

[Engineering contract](AGENTS.md) · [Conventions](.agents/conventions/) · [Research protocol](.agents/conventions/research-and-evidence.md)

## Skills

Sixteen available skills, with thirteen in the default profile. One entry point per responsibility; existing versioned artifact formats remain supported.

| Skill | Responsibility | Output |
| --- | --- | --- |
| `drill-docs` | Explore intent and resolve material ambiguity | Shared understanding |
| `write-spec` | Persist an accepted delta or structured draft | Specification or definition artifact |
| `judge-spec` | Score, clarify and approve definition artifacts | Reviewed acceptance contract |
| `plan` | Ground technical design in real code and evidence | Plan and interface companions |
| `decompose-tasks` | Derive atomic, verifiable tasks and dependencies | Task graph |
| `implement` | Implement test-first within the accepted scope | Code and executed checks |
| `close-spec` | Notarize completed Shape A work after merge | Historical completion record |
| `ask-kit` | Recommend the minimum safe route | Next gate |
| `setup` | Configure repository choices | Project configuration |
| `git-conventions` | Guide branch and commit discipline | Traceable contribution |
| `contribute` | Prepare local contribution and PR checks | Contribution readiness |
| `create-skill` | Create or improve an Agent Skill | Skill definition |
| `agents-creator` | Author repository engineering guidance | AGENTS.md |
| `review` *(optional)* | Assess the actual scoped diff and evidence | Review findings |
| `domain-model` *(optional)* | Define domain terminology and decisions | Domain artifacts |
| `estimate-effort` *(optional)* | Estimate effort and delivery complexity | Estimate |

Optional governance modules: evidence, enforcement, multi-repo and compliance.

## See it work

The repository includes executable reference projects for concurrent inventory reservations, atomic multi-item orders, database migrations, durable deduplication and rollback under injected failure. See the [benchmark methodology](docs/benchmarking.md) for what is measured and what is not.

```bash
python3 scripts/check_quality.py
python3 scripts/prepare_benchmark.py reservations /path/to/fresh-checkout
```

The source gate runs distribution validation, regression tests, artifact checks and complex reference applications. Reference implementations are not a statistical comparison of coding models. No unmeasured improvement in time, cost or correctness is claimed.

## Portability

Plain repository files and the open Agent Skills standard. Designed for coding agents such as Codex, Claude Code, Cursor and GitHub Copilot that can load repository instructions and skills; adapter or discovery configuration may be needed for individual runtimes. No external daemon or provider-specific API is required by the kit.

Existing projects keep their artifact format and stable IDs. Version 3.0.0 consolidates four deprecated entrypoints; see the [migration guide](docs/usage-guide.md#upgrade-from-duplicated-skill-versions). On upgrade, the installer retires only unchanged, kit-managed redundant skills; customized or unknown copies and conflicting retained successors stop the upgrade with instructions to preserve them. Preview changes with `--dry-run`.

## Get involved

Try the kit on a real feature or bug fix, then share a reproducible success, failure, or improvement in [GitHub issues](https://github.com/rmjosea/agentic-sdlc-kit/issues). Useful feedback includes the agent/runtime, selected workflow, exact reproduction and observed checks.

- [Developer guide](docs/usage-guide.md) — setup, examples and advanced workflows.
- [Benchmarking](docs/benchmarking.md) — evidence and evaluation limitations.
- [Changelog](CHANGELOG.md) — changes and migration notes.

MIT licensed. If the kit is useful, a star helps others discover it.
