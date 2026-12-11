---
name: extract-project-conventions
description: Extracts an existing project's conventions (code style, lint and format setup, structure, patterns, tests, git workflow, build, deployment, configuration, and the engineering philosophy behind them) into a compact, portable rule sheet that another agent can follow. Use when the user wants a new project to follow the same style, rules and guardrails as an existing one, asks to extract, distill, summarize or port a codebase's conventions or how the team does things, wants a rules list or reference sheet for an AI agent, or wants a style guide written from a real codebase.
---

# Extract Project Conventions

Turn a reference project into a rule sheet that a coding agent can follow in a new project: one line per rule, each rule true of the code, portable, and sized for where it will live.

**The failure this prevents:** an extraction that stops at lint and formatting. The rules that shape a project most (how it builds, ships, configures, tests and decides) live outside the style config. An agent that copies only the style builds a project that looks right and runs differently. The second failure is a sheet in the wrong shape for its destination: markdown where plain text was needed, or too long for the note it must fit into.

## 0 · Ask first, in one batched question

- **Destination and format:** an agent instruction file (markdown), a reference pasted into a note or chat (plain text), or a document. Ask for any size limit: note apps often cap a note's length.
- **The new project's stack:** the same, different, or undecided. This decides what gets tagged as stack-specific.
- **Scope:** the default is everything in §2. Ask only whether something is out.

If you cannot ask, infer what you can (a file name, where the user said they will paste it) and state your assumptions at the top of the sheet.

## 1 · Read three sources and reconcile them

| Source | Tells you | Where to look |
|---|---|---|
| Enforced config | What machines guarantee | Formatter, linter, type checker, editor settings, git hooks, CI jobs, build scripts, container files, the code host's branch protection, approval and merge settings |
| Stated intent | What the team decided | Agent instruction files, project skills, contributing guide, ADRs and design docs, PR templates, review threads on the code host |
| The corpus | What is actually true | Counts over the source tree |

- **Count before you claim.** Compare each pattern with its alternative (function declarations vs arrow consts, `interface` vs `type`, `on*` vs `handle*`). A split of roughly two to one or more is a rule; a closer split is not a convention, so drop it unless the team states it. Keep the counts in your notes, not in the sheet.
- **Check the direction.** When recent code differs from old code, the recent pattern is where the team is going: keep it, tagged `[aspirational]` until it is the majority.
- **Reconcile:** intended but mostly not followed → keep it, tagged `[aspirational]`. Followed but stated nowhere → keep it; it is the convention. Contradicted by the corpus and not intended → drop it.
- Exclude vendored code, submodules and generated files from the counts.
- Read the code host's settings and review threads through its CLI or API when you have access; they hold rules the repo never states. Without access, list those settings as unchecked in your report.
- When a doc and the code disagree, the code wins. Drop the doc's claim from the sheet and list the drift in your report.
- On a large repo, split the reading by area (code shape; data layer and tests; build and delivery) across subagents if your harness has them. Give each the same tagging rules, and check their key claims yourself before you use them.

## 2 · Coverage pass: think before you settle the list

Do not stop at the categories you expected. Walk this map and, for each category, find the rule, write "none found", or decide it does not apply:

- **Philosophy:** what the team optimizes for, what it refuses, and how it decides when docs and code disagree.
- **Agent setup:** how agents are expected to work (reuse, verification, approvals) and how the harness is wired (instruction files, skills manager, MCP config).
- **Tooling:** formatter, every linter rule set to error, type-checker strictness, editor settings and recommended extensions, git hooks, formatters for other file types (SQL, GraphQL, SVG).
- **Language and naming:** type style, imports, constants, units, env access; names for files, symbols, handlers, booleans, and the domain vocabulary.
- **Structure:** folder layout, module boundaries, import direction, export style.
- **UI:** components, state management, styling and tokens, theming, responsive layout, accessibility, i18n, icons, loading and error states.
- **Logic and server:** purity, side-effect placement, error handling and error shapes, API routes, auth guards, validation, logging.
- **Data layer:** API client, queries, cache, subscriptions, generated types.
- **Security:** secret handling, input sanitization, the authorization model, headers, dependency scanning.
- **Performance:** bundle analysis, image handling, lazy loading, budgets.
- **Tests:** layers, fixtures, selectors, test data, tags, and what runs where.
- **Comments, docs, git and review:** comment rules, doc lifecycle, branches, commit messages, history shape, merge gates, templates, ownership.
- **Dependencies and runtime:** package manager, lockfile, version pins and why, overrides, runtime version.
- **Delivery:** container images, the local dev stack, build-time vs runtime config, secrets, CI/CD stages, deploy method, manual gates, smoke tests, rollback.
- **Database:** migrations, reversibility, compatibility across releases, permissions, codegen, schema docs.
- **Observability:** log format, redaction, tracing, metrics, analytics events, health checks.
- **Architecture:** what runs where, and which service owns new work.

Then answer three questions and add what they surface:

1. What would a capable agent that is new to this codebase most likely do differently on day one?
2. Which choices look arbitrary but are deliberate (a pin, a disabled rule, an odd pattern with a comment)? Find the reason.
3. What do reviewers keep correcting? Look in review threads, the "never" lines of instruction files, and fixup history.

Keep a rule only if it passes all three tests: a fresh agent would plausibly do otherwise (tool defaults and universal practice add nothing); it is stated, enforced, the clear corpus majority, or the recent direction (then tagged `[aspirational]`); and it transfers to the new project, or can be generalized so it does.

Finally, list what the source lacks that a new project should have from day one (for example, a non-root container user, an ignore file for the build context, a merge gate that blocks). These become an "Improve on the source" section. The three tests above apply to rules, not to this list: an item belongs here when a new project should have it. A category marked "none found" reaches the sheet only this way; otherwise it stays in your notes.

## 3 · Write the sheet

- One imperative line per rule, with a tiny inline example where it removes doubt (`use<Component>Styles`, `ms('10m')`).
- Write a tool rule as its intent first and the source setting after it: "Keep lines to 100 characters (Prettier `printWidth: 100`)". The intent carries to any stack; the setting keeps it exact for the same stack.
- Order: philosophy, then code shape, then delivery, then "Improve on the source".
- Tag `(stack)` on sections tied to the source's framework or vendors, and `[aspirational]` on rules the source only partly follows. Explain both tags in one line at the top.
- Generalize project nouns. A domain entity becomes its role, and product, employer and team names disappear. Keep public tool names, and keep file and folder names that express a layout rule (`app/lib`).
- Never copy secret values, internal hostnames, registry addresses, people's names or personal paths. Name the mechanism ("secrets come from the orchestrator at runtime"), never the value. Read env files by variable name and comment only, never printing the values.

## 4 · Fit the destination

- Markdown for an instruction file. Plain text for a note or chat paste: capital headings, `•` bullets, no markup, and code written inline without backticks unless a backtick is part of the code.
- Without a size limit, still merge duplicates: the length follows the rules, not a target.
- Over a size limit: first merge duplicates (the same rule often appears under naming, components and styling), then tighten the wording. Never drop a rule to make it fit. If it still does not fit, split it into numbered parts and say so.
- Measure the final length with a script and leave headroom: some apps count a line break as two characters.

## 5 · Verify before you hand it over

- Every rule maps to a config line, a stated rule, or a count. Remove any rule you cannot back.
- Re-read the sheet for leaks: secrets, internal hosts, people, personal paths, and organization or product names.
- Report where the sheet is, its length, which rules are `[aspirational]`, what the coverage pass found missing from the source, which docs contradict the code, and which rules rest on config you could not run.

To turn the sheet into a new project's instruction file and per-domain skills, hand it to your set's harness-scaffolding skill, if one exists.
