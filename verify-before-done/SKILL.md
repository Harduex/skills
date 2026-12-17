---
name: verify-before-done
description: Use before claiming any implementation is done, fixed, complete, or passing, before committing or handing work over for testing, and when a code review has to exercise someone else's change and probe its edge cases. Green typecheck/lint is not verification; the changed behavior must be exercised and the evidence shown.
---

# Verify Before Done

A change is "done" only when you have watched it work. Static gates (typecheck, lint, even a green unrelated test run) prove the code compiles — not that the feature behaves.

## The gate

Before saying done / fixed / implemented / passing, or committing a nontrivial change:

1. **Run the affected tests** — the specs that cover the changed behavior, not just the suite that happened to be open. If none cover it, say so. A regression shows up where nothing changed, so widen the run:
   - Changed code that other features import → find those features and run their specs too
   - CI does not run the full suite before merge → before hand-over, run the project's fast critical-path subset, or the full suite for a large branch or app-wide code
2. **Exercise the changed behavior itself** — drive the real flow, not a proxy:
   - UI → your project's browser-driving skill (navigate, click, observe the actual result)
   - API/backend → the real request (curl, spec, or console) against a running stack
   - CLI/script → run the real command on real input
   - Behavior that depends on stored data → also check production-like data shapes (a read-only query on a shared environment), not only local fixtures
   - A missing login, second user or test runner is a lookup task first: find the project's test accounts, fixtures and seeding tools before you ask the human
3. **Then try to break it** — once the main flow works, use it the way a careless user would, with cases the existing tests do not cover: empty, oversized or invalid input; a second user or another role; repeating or interrupting the action (double click, refresh, back, a retried request). Scale the effort to the change. Anything that breaks is a finding: fix it, or report it instead of calling the change done. A whole feature, or a request for a full QA pass, gets your set's break-testing workflow instead.
4. **Show the evidence** — paste the test output, the observed behavior, the response body. A claim without its evidence is a hypothesis.

## Where the evidence goes

Default to **chat prose with stable IDs** (`TC-3`, `F2`) so the human can answer "about F2…".
That is the form they actually engage with.

- **A file only when it has a reader who is not in this conversation** — a ticket, a handoff — or when they asked for a file. Verification reports written for the person you're talking to get deleted; don't produce them by reflex.
- **User-visible behavior that prose can't settle** → offer to film it, via your set's verification-filming workflow if it has one. A film replaces the written report and its screenshots; never both.
- **A change in how something looks or sounds, where the difference is the point** → offer a before/after page, via your set's before/after comparison workflow if it has one. One artifact: a page or a film, never both. To see such a change yourself while verifying, run that workflow's measurements without the page.
- Keep any such artifact untracked unless asked, and if it vanishes mid-session assume the human removed it — say so in one line, don't recreate it, don't investigate your tooling.

## If you cannot verify

Say so explicitly: "implemented, NOT verified — needs X" beats a false "done". Never let a handoff imply verification that didn't happen; the human testing your unverified work is the failure mode this skill exists to prevent.

## Claims about cause

"X broke because Y" and "this fix resolves it" need the same bar: reproduce the failure, apply the change, observe the failure gone. Correlation with your last edit is not causation — environment flakiness confounds it.
