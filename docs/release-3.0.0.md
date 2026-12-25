# Release 3.0.0 — launch checklist

Status: release candidate. Do not tag or announce availability until the
release PR is merged and CI passes against the merged commit.

## GitHub release notes

**Agentic SDLC Kit 3.0.0 — Build with agents. Ship with evidence.**

A code-first engineering harness for coding agents, with one entry point per
responsibility and risk-proportionate delivery. Existing artifact schemas and
IDs remain supported.

- One unified workflow: 16 skills, 13 in the default profile, 4 governance modules.
- Adaptive research and evidence, code-first discovery, cross-spec integrity
  and executable quality gates.
- Transactional migration of redundant managed skills; customized copies and
  conflicting successors are protected.
- New quick start, original workflow diagram, and repository social preview.

### Breaking change and migration

| Previous invocation | Use now |
| --- | --- |
| shape-idea | drill-docs |
| save-output | write-spec |
| plan-feature | plan |
| breakdown-tasks | decompose-tasks |

Review the installer preview before updating. See the [upgrade guide](usage-guide.md#upgrade-from-duplicated-skill-versions).
No benchmark claims about relative model performance are made.

## Repository metadata

Description: A code-first engineering harness for AI coding agents. Spec-driven
development, adaptive research, zero duplication and executable verification.

Topics: harness-engineering, agentic-ai, agent-skills, ai-agents, claude-code,
codex, spec-driven-development, software-engineering, agentic-coding,
developer-tools, llm, context-engineering.

Social preview: upload [social-preview.png](assets/social-preview.png)
(1280 × 640) in Settings → Social preview.

## Launch sequence

- [ ] Review and merge the release PR; confirm quality workflow on main.
- [ ] Create GitHub release `v3.0.0` pointing to the verified main commit.
- [ ] Configure repository description, topics and social preview if not yet set.
- [ ] Record an independently reproducible development demo; publish test results
  and limitations (not a claim of model uplift).
- [ ] Share the release and demo on LinkedIn, X and Show HN; follow
  community-specific participation and submission rules.
- [ ] Propose the project to relevant curated Agent Skills lists.
- [ ] Record GitHub Insights unique views, clones, stars, issues and adoption
  feedback weekly; use findings to prioritize improvements.

Publishing npm packages, externally posting announcements or creating the
release tag are separate actions; this checklist does not execute them.
