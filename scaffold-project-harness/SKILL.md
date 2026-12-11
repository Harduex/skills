---
name: scaffold-project-harness
description: Scaffolds or retrofits a project's agent harness — the AGENTS.md instruction file plus a standard set of per-domain project skills (coding standards, design system, data layer, db ops, e2e tests, browser-testing wrapper, domain playbooks). Use when setting up agent instructions or skills for a new project, when a project has no harness yet, or when mapping the standard skill taxonomy onto an existing codebase.
---

# Scaffold Project Harness

Set up (or fill gaps in) a project's agent harness: one instruction file the agent always sees, plus per-domain skills it loads on demand. Ask the user where a step says so; derive everything else from the codebase.

## Process

```
Scaffold checklist:
- [ ] Phase 1: Detect what exists
- [ ] Phase 2: Map the stack to skill domains
- [ ] Phase 3: Pick the skills home (default: in the repo)
- [ ] Phase 4: Instruction file (AGENTS.md + CLAUDE.md pointer)
- [ ] Phase 5: Create the applicable skills
- [ ] Phase 6: Verify wiring
```

### Phase 1 — Detect what exists

Look for `AGENTS.md`, `CLAUDE.md`, `.agents/skills/`, `.claude/skills/`, and a skills-manager config (e.g. `agents.toml`). Anything present → retrofit mode: audit it, fill gaps only, never overwrite hand-written content. Report stale facts the audit finds to the user; don't fix them unasked. Nothing present → greenfield mode. In greenfield mode with little or no code yet, ask whether a reference project should set the conventions. If so, extract them first with your set's convention-extraction skill, if one exists, and treat that sheet as the source Phase 5 cites until the code exists.

Check the guards too: a formatter, a linter, a type checker where the language has one, and format-on-save in the editor settings. One missing, or failing on a clean checkout? Propose a fix, and add it only after the user agrees. With a reference project on the same stack, the fix copies its formatter, linter and editor config files, minus entries tied to its own paths or libraries. On a different stack, it maps each sheet rule to the new tools' settings and tells the user which rules have no match. Without a reference project, it uses the stack's usual tool. The fast gate in AGENTS.md quotes their commands. CI is optional: if the project has it, check that it runs the same checks and blocks the merge.

### Phase 2 — Map the stack to skill domains

Read the package manifests and top-level layout. When the product spans several repos, read the siblings too: they often hold the schema, the local stack and the boundaries. Then fill this mapping — one skill per domain that actually exists in the project:

| Domain in the project | Skill to create | Naming rule |
|---|---|---|
| Any code at all | `coding-standards` | fixed name, always created (stack-prefixed on a catalog clash, see Phase 3) |
| UI layer | `ui-design-system` | fixed name |
| Data/API client layer | after the stack, e.g. `graphql-urql`, `trpc-react-query`, `rest-openapi` | technology noun, no project prefix |
| Database & migrations | after the stack, e.g. `hasura-ops`, `prisma-migrations`, `alembic-ops` | technology noun, no project prefix |
| E2E / integration tests | `<project>-<framework>-tests`, e.g. `acme-playwright-tests` | project-prefixed (fixture-bound) |
| Live browser testing | `<project>-<tool>`, e.g. `acme-chrome-devtools` | project-prefixed wrapper over your set's generic browser-driving skill |
| Local dev environment | `local-stack` | fixed name |
| Deploy / release process | `release-ops` | fixed name |
| Code host & review (PRs/MRs, CI logs, what an agent may post) | after the host CLI, e.g. `gh-ops`, `glab-ops` | technology noun, no project prefix |
| Logs, metrics, analytics events | `observability` | fixed name |
| Background jobs / workers | after the stack, e.g. `pubsub-workers`, `celery-jobs` | technology noun, no project prefix |
| Auth model (when not absorbed by the db-ops skill) | `auth-model` | fixed name |
| Localization | `i18n` | fixed name |
| Recurring multi-surface task | verb-named playbook, e.g. `adding-<entity>`, `sync-<thing>` | verb/gerund |

Naming rules in one line: convention skills are technology nouns (they trigger on natural vocabulary); a project prefix is reserved for skills inseparable from project fixtures (test accounts, seeded data, dev URLs); workflows and playbooks get verb names. The table is a starting set, not a closed list: a core domain with no row (an imaging library, a pricing engine) gets its own skill, named after its technology.

### Phase 3 — Pick the skills home

- Exactly one of `.agents/skills/` / `.claude/skills/` exists → use it. Both → ask the user which one is the source.
- Neither → the skills live in this repo, committed, under `.claude/skills/`, with no skills manager. If the team also uses other agent tools, put them in `.agents/skills/` and link `.claude/skills` to it.
- A shared skills repo pulled in by a manager pays off only when several repos already share skills. Propose it then, and set it up only after the user agrees. Installed copies are then throwaway, edits go to the source repo, and AGENTS.md must say so. Install only what this repo uses (its domains, plus the process skills its delivery steps name), not the whole catalog: each installed description costs context and can trigger on the wrong task. A fixed name that clashes with the catalog's skill for another stack gets the stack as a prefix (`python-coding-standards`).

### Phase 4 — Instruction file

`AGENTS.md` at repo root; `CLAUDE.md` contains only `@AGENTS.md`. Sections (skeleton in REFERENCE.md): orientation, non-negotiables checklist, domain→skill routing table, checks before done, delivery steps, pinned dependencies, critical constraints/gotchas, architecture boundaries (when the product spans several services or repos), generated files, agent-environment quirks, docs map with each folder's lifecycle. Constraints you can't derive from the code get a `TODO(owner)` marker, not an invention. If an existing `CLAUDE.md` holds the real content, propose merging it into `AGENTS.md` and keeping only the pointer; move nothing before the user agrees.

#### Product roadmap wiring

If the project adopts a roadmap convention, reuse an existing roadmap in retrofit mode and retain its IDs and decisions. When creating one, use `docs/ROADMAP.md` by default. Link it from the root harness and documentation index with paths relative to each linking file. Discover product-planning guidance for an outcome-based structure: themes, relative horizons, priority, decision status, dependencies and source links. Add a concise harness rule to capture explicitly postponed ideas and undecided proposals at scope decisions, update statuses after verified delivery, and keep detailed research in its existing documents. A roadmap entry is not implementation approval; do not invent dates or promote proposals to commitments.

### Phase 5 — Create the skills

For each mapped domain, create `<skill>/SKILL.md` using the content checklists in REFERENCE.md. Hard rules:

- The frontmatter description is the router: first sentence = what it does; second = "Use when …" with generous, concrete triggers (keywords, file types, symptoms).
- SKILL.md body under ~100 lines; depth (token tables, exhaustive gotchas) goes to `REFERENCE.md`; `scripts/` only for deterministic helpers.
- Every rule must cite something real in the repo — a file, a command that runs, an existing sibling to mirror. Derive conventions by reading the closest existing code; never invent a convention the codebase doesn't show. What can't be derived: `TODO(owner)`.
- A skill that drives a tool (a browser, a database client) needs that tool wired for the project. Add its server to the project's MCP config, or to the skills manager's config when that generates the MCP file, after the user agrees.

### Phase 6 — Verify

- [ ] Every created skill's description has "Use when" triggers.
- [ ] The routing table in AGENTS.md lists exactly the skills that exist.
- [ ] All commands quoted in skills actually run in this repo; record the exit codes. Mark heavy or outward ones (deploys, image builds) as not run.
- [ ] Live trial: once the skills are installed (pushed and reinstalled, for a shared catalog), start a new session so it loads them. Give it 2–3 realistic tasks from different domains. It must load the right skill from the descriptions alone; fix any description it misses.
- [ ] Retrofit mode: nothing hand-written was overwritten; report what was added vs skipped.

## Templates

See [REFERENCE.md](REFERENCE.md) for the AGENTS.md skeleton and per-skill content checklists.
