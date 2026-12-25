---
title: Loading recipes — what to load per skill and task type
updated: 2026-11-17
related:
  - ./conventions.md
  - ./frontmatter-schema.md
  - ./runtimes.md
---

# Loading recipes

> [!info] When to load
> Load when starting a skill and deciding which files to pull into context. Prerequisites: `AGENTS.md`.

## Universal context discovery (Zero-Lock-in, 3 levels via `context_search.py`)

The kit never requires a specific `vault/` folder layout. Use `.agents/tools/context_search.py` for local lexical discovery across focused vault summaries and source code. Scores are heuristic, not confidence estimates; a path reported as verified only means a file exists within the selected root. Do not send sensitive search output externally:

```bash
python3 .agents/tools/context_search.py --root . --query "<term1>" --query "<term2>" --scope auto --top-k 5
```

| Level | When used | What to run / read |
|---|---|---|
| **1. Configured context or `vault/` (any layout)** | When `roots.domain_context` is set in `.agents/project.json` or a `vault/` directory exists (`--scope auto` or `--scope vault`) | Run `context_search.py` to get up to 5 ranked candidate cards (prioritize `score >= 0.7` when present), their `selectors`, `wikilinks`, and `verified_code_paths` (existence checked within the selected repository; content and behavior still require inspection). |
| **2. Standard repository (no `vault/` or `--scope code`)** | Default for any repository without a vault, or Pass 2 inside `plan` | Run `context_search.py --scope code` to get up to 5 ranked candidate source files **plus their extracted `symbols` (`class`, `def`, `function`, `@Component`, `@Controller` with exact line numbers `Lxx`) and `matched_lines`**. Start with focused line windows around `Lxx`; read additional relevant context if necessary to establish the behavior. |
| **3. Iterative Retrieval (max 3 cycles)** | Whenever `drill-docs`, `plan`, or `implement` needs to locate existing behavior or components | **Cycle 1 (Dispatch):** Run `context_search.py` with broad domain keywords.<br>**Cycle 2 (Evaluate & Refine):** If `stop_condition_met` is `False` (`< 3` files with `score >= 0.7`), re-run `context_search.py` using its `suggested_refinement_terms` (actual codebase vocabulary).<br>**Cycle 3 (Surgical Read):** Inspect the relevant line windows; when uncertain, broaden focused retrieval or report the gap. |

## Search-First rule (Adopt -> Extend -> Compose -> Build)

Before proposing or writing any new utility, helper, service, or UI component:

1. **Repo & internal catalog first:** Check whether the repository or its installed internal libraries/design system already provide the function or component. Reuse it (**Zero Duplication**).
2. **Governed external search (only if missing internally):** When a capability does not exist in the codebase, apply `research-and-evidence.md` for current version, maintenance, provenance, compatibility and available security evidence (for example OSV.dev advisories, not proof of absence); present justified options and a recommendation when a human decision is needed.

## Reading a big file

Never read a large file (>2 KB) whole to answer one question:

1. List its headings with line numbers (`grep` for `^#`).
2. Read only the section needed using line `offset` and `limit`.
3. Widen to a neighboring section only if the step is still not addressable.
4. Use content-hash (`SHA-256` via `.agents/tools/fingerprint_artifact.py`) to skip re-processing unchanged files during batch or vault updates.

## Context budget

- **One task per session.** Start a new session for an unrelated task, carrying only a short summary.
- **Broad exploration -> read-only subagent** when supported and explicitly requested, keeping only its concise summary.
- **Bulk operations -> deterministic script** in the skill's `scripts/` folder rather than repeated chat turns.

---

## Recipes by skill

### Recipe — `drill-docs`
1. `.agents/conventions/conventions.md` § Artifact categories
2. `.agents/conventions/frontmatter-schema.md` § Type vocabulary
3. `.agents/skills/write-spec/assets/` (candidate templates to recommend a type)
4. **Brownfield L1 check (when modifying an existing product):** 1-cycle Iterative Retrieval over Level 1/2 context to detect existing capabilities or contradictions before asking questions

### Recipe — `write-spec`
1. `.agents/conventions/frontmatter-schema.md` § Shape A for new work; existing classic artifact contract for classic work
2. `.agents/conventions/output-splitting.md` § Rule + § Split form
3. `.agents/conventions/conventions.md` § Slug and path conventions
4. Select the matching `.agents/skills/write-spec/assets/` template: `spec.shape-a.template.md` for Shape A specs, `spec.template.md` for classic specs, or `{type}.template.md` for other supported artifact types.

### Recipe — `judge-spec`
1. The artifact being judged
2. `.agents/skills/judge-spec/rubric-{type}.md` (only the matching rubric)
3. `.agents/conventions/frontmatter-schema.md` § Status vocabulary
4. Optional L1 repo/context summary (Level 1/2 above) + project glossary for advisory grounding and terminology checks

### Recipe — `plan`
1. The approved source intent: selected specification (`features/{NNN}-{slug}/spec.md`, story, or journey), or accepted issue/contract for plan-only work.
2. Select `.agents/skills/plan/assets/plan.shape-a.template.md` for Shape A or `plan.template.md` for classic / plan-only work.
3. `.agents/conventions/conventions.md` § Plan with supporting files
4. Target repo context via Universal Context Discovery (Level 1/2 + Iterative Retrieval max 3 cycles + Search-First)
5. `.agents/skills/judge-spec/rubric-plan.md` for Shape A (to verify before handoff); use the classic verification contract otherwise.

### Recipe — `decompose-tasks`
1. The reviewed plan (`features/{NNN}-{slug}/plan.md` + companions)
2. Select `.agents/skills/decompose-tasks/assets/tasks.shape-a.template.md` for Shape A or `tasks.template.md` for classic work.
3. `.agents/conventions/runtimes.md` for Shape A (to tag `[I]` / `[A]` / `[*]`)
4. `.agents/skills/judge-spec/rubric-tasks.md` for Shape A (to verify bidirectional traceability); use the classic task contract otherwise.

### Recipe — `implement`
1. The `tasks.md` group for the active target repo (`--repo <id>` or selected `T0x`)
2. `features/{NNN}-{slug}/plan.md` + companions (`data-model.md`, `api.md`, `event.md`, `test-plan.md`)
3. `.agents/skills/implement/rubrics/{stack}.md` (only the active stack's juez rubric)
4. Target repo `AGENTS.md` (or Level 1/2 context + cited golden-example file in the codebase)

### Recipe — `close-spec`
1. The source specification (`features/{NNN}-{slug}/spec.md`, story, or journey)
2. `features/{NNN}-{slug}/tasks.md` (confirm all tasks `[x]`)
3. `features/{NNN}-{slug}/plan.md` (§5 coverage spine)

---

## Org-standards trigger policy

If the repository provides organization-wide standards (such as `.agent/reference/org-standards.md` or `.agents/conventions/org-standards.md`), **never preload them by default**. Load only the triggered section when the artifact touches one of these sensitive areas:

| Area | Trigger keywords in the artifact |
|---|---|
| Authentication / authorization | login, JWT, OAuth, Keycloak, session, multi-tenant scope, role, RBAC |
| PII / data privacy | email, DNI, NIF, IBAN, name, address, phone, payment, GDPR, consent, retention |
| AI features | prompt, LLM, eval, scoring, golden dataset, hallucination, PII in prompts |
| Security boundaries | input validation, sanitization, file upload, shell exec, deserialization |
| Persistence / schema | new collection/table, migration, data classification, encryption at rest |
| Observability / errors | error response, stack trace, log content, correlation id |
