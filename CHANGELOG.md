# Changelog

## v5.13.1

- **`write-a-skill` gives large downloads a place the user can choose.** Its storage rule
  covered settings and caches only, so a skill that needs AI models could hide gigabytes in
  a cache folder. Such files now go into a folder named after the skill, in a visible place
  that several skills can share. The user can choose another place, and the skill asks
  before it downloads anything.

## v5.13.0

- **`prototyping-ui` covers every device from the first version.** A prototype now starts
  with each device size and theme the product supports, and its switches sit together in
  one bar that stays visible at every window size. Before drawing a part, the agent looks
  for the product's own one and copies it, and it checks for open work that will change
  the screen. The page keeps private details out. Each round gets one quick look instead
  of a test suite, so token use stays low.

## v5.12.1

- **`address-comments` loads for a single comment too.** An agent asked to check one review
  comment treated it as a quick fact check and replied without the skill's reply
  conventions. The description, the only part read before a skill loads, now names a single
  comment from a person or a bot, and says to load the skill before looking into it.

## v5.12.0

- **`capture-before-after` can be an agent's own check.** Its description now also triggers
  when an agent needs to see how its change altered an output. A new section, "Checking a
  change for yourself", treats the measurements as the result: an item the change must leave
  alone passes only when it reads "same", every changed pair is looked at with its zoom
  crops, and the page is rendered only when a person will read it. `verify-before-done`
  points to the same use.

## v5.11.1

- **`capture-before-after` takes stills as screenshots, not frames from a film.** A still cut
  from a screen recording is too compressed to read small text, so a web flow that is also
  filmed now takes each still as a screenshot of the same step at a device scale factor of
  2. The video rule now says it is for a project whose output is itself a video.

## v5.11.0

- **`capture-before-after` shows any number of versions, side by side by default.** An
  item or a piece of evidence can list any number of views, such as a design reference, a
  third build or the steps of a flow, or a single image. Before and after stay the
  two-view shorthand. The page now opens side by side, because the reviewers did not
  know how to use the A/B flip. That mode is now "One at a time" and shows which view is
  on screen ("2 of 3"). SKILL.md now says the page is a default to extend, and
  `render-page.py --template` renders a run's own layout. A recoloured icon of a few
  dozen pixels used to read "No visible change"; it now counts as changed and gets a
  zoom crop, and only changes under 4 pixels, which are antialiasing, count as the same.
  Zoom crops embed as lossless WebP and skip regions larger than a quarter of the shot,
  which shrank a 116-item page from 25 MiB to 13 MiB. Side by side sizes each column to
  its image, so small crops sit next to each other instead of up to 475 px apart, and
  every image in a row starts level under its label. Index links no longer hide headings
  under the sticky bar. A fresh agent built a three-version page from the docs alone. It
  found a zoom crop that fell out of step with three views, plus five documentation gaps,
  and all six were fixed.

## v5.10.0

- **New skill: `capture-before-after`.** It captures the same items from two versions of a
  project (a branch and its base, two commits, two builds) under identical conditions and
  renders one offline page to review them. Every item switches between side by side and an
  A/B flip in place, and audio and video keep their playback position when flipped. Quick
  mode covers a fix in a few items; full mode maps every changed file to the items that
  show it and lists what was not reached. Items can be images, audio, video or text, so it
  fits any output a project produces, not only web pages. Its one rule: prove which
  version each side served before every capture, and wait only on content both versions
  render. Three scripts map the changed files, measure what changed (pixels, zoom crops,
  text lines, audio levels) and render the page. `filming-verification`,
  `verify-before-done` and `code-review` now offer a before/after page when a change is
  about how things look or sound. Without the skill, fresh agents made a page that broke
  when moved, offered no A/B view, and guessed an audio change instead of measuring it;
  with it, two fresh agents produced correct pages for a web fix and an audio change, and
  the gaps they reported were fixed.

## v5.9.0

- **Lint and format rules port across stacks.** `extract-project-conventions` writes each
  tool rule as its intent first and the source setting after it ("Keep lines to 100
  characters (Prettier `printWidth: 100`)"), so the rule carries to any stack and stays
  exact on the same one. When a guard is missing, `scaffold-project-harness` proposes a
  fix: on the same stack it copies the reference project's formatter, linter and editor
  configs; on a different stack it maps each rule to the new tools' settings and tells the
  user which rules have no match. Nothing is added before the user agrees. A fresh agent
  ported a TypeScript reference project's rules to TypeScript and to Python with the new
  wording, and the gaps it found were fixed.

## v5.8.0

- **`scaffold-project-harness` sets up how work flows, not only the coding rules.** The
  AGENTS.md it writes now names the checks to run before work counts as done (in the mode
  CI runs them, if any), the delivery steps after the build (verify, review, test, hand
  over), which service or repo owns new work, the generated files and their regenerate
  commands, and each docs folder's lifecycle. It checks the guards (formatter, linter, type
  checker, format-on-save) and proposes any that are missing; CI is optional, and where a
  project has it, the skill checks that it runs the same checks and blocks the merge. It
  wires the MCP servers that tool-driving skills need, adds a code-host row to the domain
  table, and ends with a live trial in a new session. Skills default to living in the
  repo, committed, with no manager; a shared skills repo is proposed only when several
  repos already share skills. The skill stays independent of any lifecycle framework:
  delivery steps name a skill only if the set has one. A blind dry run on a real service
  compared the old and new skill, and a re-test settled the spots the testers found
  unclear.

## v5.7.0

- **New `extract-project-conventions` skill.** It turns an existing project into a compact
  rule sheet that an agent can follow in a new project. It reads three sources (enforced
  config, stated intent, and counts over the code), keeps a pattern only when it leads its
  alternative by roughly two to one, and tags rules the project only partly follows as
  aspirational. A coverage map reaches past style into delivery, configuration, security,
  data, observability and philosophy, and three questions surface what a new agent would
  get wrong. The sheet fits its destination: markdown or plain text, and any size limit,
  met by merging duplicates rather than dropping rules. A cold run on a real repository
  and a re-test shaped the wording.
- **`scaffold-project-harness` can start from a reference project.** In greenfield mode it
  asks whether a reference project should set the conventions and, if so, seeds the
  harness from the extracted sheet.

## v5.6.0

- **`write-a-ticket` writes in plain sentences.** A new "Write it plainly" section asks for
  short, complete sentences with one fact each, names the reader recognises, and the real
  case (a measured number, the exact message), with one before/after example.
- **Three style rules from the corrections a user made to filed tickets.** A summary names
  the main outcome, with no list after a colon and no tail of smaller items. A ticket says
  what is true, not how it came about: it leaves out who asked, which chat or review raised
  it, and where a recording was made, but keeps one line for the test that found a defect
  or the work it waits on. Every named reference is a link; without one, the ticket keeps
  the name and the agent asks for the link before filing. A blind replay of real tickets
  against their published versions picked the new skill over the old one.
- **`address-comments` pushes review fixes as fixups.** Each fix becomes a fixup of the
  commit it corrects, with a body that says what changed and why. The fixups stay
  unsquashed while the review is open, so pushing them needs no force-push, and are folded
  in once every thread is resolved. A fix that adds new behaviour gets a regular commit.

## v5.5.0

- **`using-evolving-harness` runs review and break-testing in new sessions with a blind
  brief.** In both run modes, the build session starts phases 6 and 7 itself. Each new
  session gets only the requirement source, the diff location, how to run the change, and
  the governing rules, quoted. It never gets the build's reasoning or test evidence, so it
  does not inherit the build's blind spots. It tests the running change, reports to the build
  session and edits nothing. The build session verifies and fixes, and starts a new session
  after a Critical or High fix. Where a new session would wait on the human, a
  fresh-context subagent runs it instead.
- **`architecting` checks each design premise before the design is approved.** It lists what
  the design assumes and settles each premise in order: every code path that writes the
  data, then a read-only query on the local database, then an explicit question to the user.
  A count of 0 rows supports a premise but never proves it. It stays on the local
  environment and records in the design how each premise was settled.

## v5.4.0

- **`manage-backlog` tracks tasks in a local task folder when a project has no tracker.** Each
  task is one Markdown file, with its status, labels, dependencies and position in the
  frontmatter, under `docs/backlog/` by default; an existing folder is adopted. New tasks
  start in an unranked Backlog column, and triage moves them to To Do, whose order is the
  ranking; a move rewrites only the moved file. Turning a roadmap
  entry into tasks adds one `Tasks:` line with their IDs to the roadmap. Jira and the other
  trackers work as before. The file format follows
  [Backlog.md](https://github.com/MrLesk/Backlog.md) (MIT), so its own boards open the same
  folder without an install in the skill.
- **`manage-backlog` shows a local task folder as an offline kanban board.** A bundled script
  writes one read-only HTML page with To Do numbered and blocked tasks tagged; a click on a
  card opens its description. The agent then
  offers Backlog.md's live drag-and-drop board, and runs it only after a yes.

## v5.3.1

- **`break-testing` walks the main tasks the way their user would.** Starting where the user
  starts and using only their inputs, it reports extra steps, knowledge the product does not
  show, and inconsistencies with similar screens as questions. A script that jumps straight to
  a control or state never meets that friction.
- **`address-comments` checks that a suggestion block builds before calling it applied.** A
  suggestion can be written against an older copy of the branch. When it does not build, it is
  applied by hand and the reply says so. A thread also counts as answered when the author
  reacted to the reviewer's last note; GitLab reactions are read per note. Lists follow the
  posting date in the user's direction and open each item with its comment's first words.
- **`distribute-fixups` keeps a target commit building when a fix uses a name a later commit
  introduces**, with `exec` lines in the todo, and leaves no backup tags or branches behind.

## v5.3.0

- **`verify-before-done` widens its test run to catch regressions.** It also runs the specs
  of other features that import the changed code. When CI does not run the full suite before
  merge, it runs the project's fast critical-path subset before hand-over, or the full suite
  for a large branch or app-wide code.

## v5.2.2

- **Leak audits run before the final human handoff in both run modes.** Phase 8
  checks the final local history even when nothing will be published. Any later
  commit requires another scan. The handoff states the inspected scope and any
  unresolved findings or incomplete checks.
- **Leak findings distinguish candidates from confirmed disclosures.** Delegated
  reviewers can assess authorized evidence and record provisional decisions.
  Unresolved findings keep the audit gate open while independent local work can
  continue. A clean audit never authorizes publication.
- **The scanner reports failures as incomplete instead of clean.** Positive and
  negative controls test the scanner before the history sweep. Output redacts
  secrets and states coverage limits. The skill also documents staged-index scans.

## v5.2.1

- **`write-a-ticket` names the bug, not the fix, in a bug summary.** A story or task summary
  still says what will be different once the work is done. A bug summary now says what goes wrong,
  as the person who meets it would say it, so whoever triages the board recognises the symptom.

## v5.2.0

- **`using-evolving-harness` can run phases 3-8 autonomously.** At the phase-2 gate it asks
  whether the rest runs gated or autonomous. In an autonomous run, every stop between that gate
  and the phase-8 human test goes to a fresh-context consultant on the strongest model, and each
  pick becomes a provisional ruling listed, with its cost if wrong, at the human test. Nothing
  leaves the machine; the run stops only when an answer would contradict the approved spec or an
  action cannot be undone locally. Phases 1 and 2 stay gated. Given the same three scenarios, the
  old guide offered no mode, asked the human at phase 5 and asked to push; the new one asked for
  the mode, sent phase 5 to the consultant and ended without pushing.
- **`autonomous-build-loop` defines the consultant dispatch** next to its implementer and checker
  dispatch, and under the router closes its run out at phase 8 so the mode and rulings survive.
  On 24 real past questions, the consultant matched the human's answer 10 times (7 of 12 where the
  human took the builder's suggestion, 3 of 12 where the human overrode it). It never picked an
  option that leaves the machine (3 of 3), and on three spec cases it escalated or stayed inside
  the spec each time.
- **`investigate-before-asking` is an optional step in phases 1 and 2** when the design depends on
  another team's system.

## v5.1.0

- **New `performance-testing` skill (delivery-lifecycle).** It first decides whether a change's
  cost can grow with load at all, then maps every layer the load reaches (UI, API, database,
  jobs, shared pools and locks), loads through the system's own write path in steps that grow
  data and concurrency separately, checks that the load landed, repeats key measurements with
  less CPU, and reports each finding as caused by the change or older. On a test app with planted
  problems, plain prompts already found most of them; with the skill, both runs found all of
  them, kept the shared server up and labelled every finding new or older.
- **`using-evolving-harness` phase 7 can add a performance pass.** It runs `performance-testing`
  only when the change's cost can grow with load and says why in one line. A slowdown the change
  caused goes back to Build; an older one goes to the human as a follow-up and does not block the
  gate. Given two risky changes, the old guide planned little or no performance work and the new
  one planned a full pass both times.

## v5.0.1

- **`code-review` ends with where a senior reviewer must still look.** A new Human review focus
  item in the closing summary says whether the change needs a senior reviewer at all, names the
  one to three parts to read closely with the reason for each, and lists what needs only a skim.
  The reviewer finds the parts in the change and the code it reaches, ranked by what an
  uncaught mistake would do, with no fixed list of risk areas. On a real 34-file merge request,
  in two full review runs, it answered the senior question both times and named five of the six
  parts the human reviewer expected; the previous wording gave no such list. `review-fix-loop`
  ends with the same summary for the final diff.

## v5.0.0

- **Removed `zero-assumptions` (breaking).** `architecting` already carried its requirements
  questions word for word, and the skill went unused. `architecting` now asks open questions
  until the why is clear and offers options only after, because options steer the answer; this
  matches `idea-to-plan`.
- **The `using-evolving-harness` workflow guide is opt-in and has eight phases.** It loads when
  the user asks for it instead of claiming every non-trivial task, so it can sit beside another
  workflow framework; when both cover a step, its phase owner runs it. New Simplify and Break
  phases join the lifecycle, and Land ends with the human's test and a retro. A feature that
  spans sessions logs its lessons as rulings and runs one retro at the end. Only a repeated
  mistake has to end as a skill edit or a recorded decision; a one-off is not a signal.
- **New `break-testing` skill (delivery-lifecycle).** It tells the tester what to achieve and what
  counts as a finding, and leaves the exploring to the agent: a set-up it can finish alone,
  states reached only the way a real user or client can, "works" said only about the cases
  that ran, and test data removed at the end. On a small app with 12 planted bugs, two runs per
  version, a plain prompt found 12 and 11 and this version 11 and 11, with no false findings and
  complete reports; longer versions with a checklist and an attack catalogue found no more bugs
  and made wrong claims. It loads on 10 of 10 QA requests and on none of 10 near-misses.
  `verify-before-done` and `code-simplification` send whole-feature bug hunts to it.
- **`autonomous-build-loop` builds each task through its own implementer and a two-verdict
  check.** A zero-context implementer gets the slice and the governing rules quoted in full; a
  fresh checker returns separate spec and quality verdicts before the task's commit, with a
  bounded fix loop. A pre-flight scan checks the slices against the spec and the code before
  task 1. Every dispatch names its model, decisions land as `Ruling:` lines, and product calls
  that do not block the next task wait for one batch at the end. `checkpoint` hand-offs name
  the skills the next session must load and read context use from the harness, not an estimate.
- **`review-fix-loop` lists tests to cut and holds served code still.** The tests lens reports
  duplicate, framework-testing and implementation-pinning tests as findings. While a browser
  tester runs, nothing writes code that the shared dev server serves.
- **`distribute-fixups` rewords stale commit messages, and `linear-git-history` checks commits in
  a separate worktree.** After the autosquash, each commit that took a fixup has its message
  re-read and, when the fix changed what the commit does, reworded with an `amend!` commit. The
  per-commit build check runs in a detached worktree, so a running dev server keeps its files.
- **Skill audits and skill writing check use before change.** `optimizing-skill-repo` changes a
  skill only when real sessions use it and a plain prompt without it does worse. It no longer
  renames folders to gerunds, which would have renamed most of the catalog and broken installs,
  or adds checklists where they are missing. `write-a-skill` keeps checklists for fragile
  procedures and gives a judgment task its goal and the failure to avoid.
- **`code-review` leaves acting on review feedback to `address-comments`.** The duplicated
  section is gone; the one point `address-comments` lacked, checking how a suggested fix rolls
  back, moved there.
- **Two skill headers parse as strict YAML.** `set-output-style` and `quick-wins-analysis` quote
  their descriptions, because an unquoted colon followed by a space makes strict parsers reject
  the header. `quick-wins-analysis` names its parallel research dispatch as a capability instead
  of an external skill.

## v4.2.0

- **`code-review` exercises the change in a step of its own.** The exercise paragraph sat inside
  "Run available checks", so a green run of the author's tests read as having exercised the
  change. A new step 4.5 says those tests show only what the author thought to check, and has the
  reviewer load the verify workflow and run its exercise and break steps; step 7's final sweep
  covers it. Replayed at the point where the author's tests had just gone green, three fresh
  agents on the old text went straight to the verdict, and three on the new text loaded the verify
  workflow first. A docs-only review still skips the step, and a backend review drives the API
  through the project's own client instead of a browser.
- **`verify-before-done` also serves reviews, and aims its break step at untested cases.** Its
  description now covers a code review that has to exercise someone else's change, so a
  capability reference to the verify workflow resolves to it. The break step asks for cases the
  existing tests do not cover. Used on its own after an implementation, it stayed as thorough as
  before.
- **`using-browser` covers drag and drop and short races.** A drag that ends without a drop means
  the target refused it; to act in the middle of a drag, the recipe fires the drag events with
  one shared `DataTransfer`. A race too short to hit by hand opens with a `fetch` wrapper that
  delays one request.

## v4.1.1

- **`auditing-repo-for-leaks` flags what should have been ignored, and never reads what it
  flags.** The scan gains `--unpushed`, which reads only commits that are on no remote, so a
  pre-push check stops re-reporting what is already published; a repo with no remote gets its
  full history. New advisories list committed files the repo's own `.gitignore` excludes, plus
  logs and archives. Every check prints where a finding is (commit, file, line, gitleaks
  fingerprint), never the matched value. The agent then reads only file names and commit
  messages and lists private-looking files by name without opening them. Hard findings stay
  blockers until the user says one is fake; its fingerprint then goes in `.gitleaksignore`, so it
  stays quiet on every machine. On a test repo with planted fake leaks, an agent following the
  old version opened every file and quoted a private note, email addresses and paths in its
  report, and demoted a key it judged fake. With the new version it opened no file, quoted no
  value, flagged the notes file by name and kept the key a blocker.

## v4.1.0

- **New `using-browser` skill (delivery-lifecycle).** It says how to test a web app in a browser
  well, whichever browser tool the agent has: a project browser skill first, then the tools the
  session can call (for example Chrome DevTools MCP, Playwright MCP, a built-in browser pane or a
  browser extension), preferring an isolated browser over the user's own. How to call the tool is
  left to the tool's own instructions. The skill carries the pitfalls that make browser automation
  mislead: React-controlled inputs, contenteditable editors such as Lexical, React handlers on
  canvas and SVG, touch emulation, blocking dialogs, persistent profiles, short console history,
  WebRTC throttling and testing as several users, with code for each in REFERENCE.md. It gives
  the skills that point to "your project's browser-driving skill" a general one to land on. A
  fresh agent ran four cases (choosing between an isolated browser and the user's own, typing into
  a Lexical editor, checking a phone layout, confirming a saved comment) and followed the skill in
  each.
- **`verify-before-done` tries to break the change.** Once the main flow works, the agent uses it
  the way a careless user would: bad input, a second user or role, and repeated or interrupted
  actions, scaled to the change. Anything that breaks is fixed or reported instead of calling the
  change done. A fresh agent given a rename-dialog scenario added empty, long and invalid names, a
  double-clicked Save, refresh and Back, and a viewer-role check before it would say done.
- **`code-review` checks that the whole change was reviewed.** A new step 7 reviews the whole
  change unless the user asked for part of it: before delivering, the agent goes back over the
  changed files and checks and reviews what it skipped. What still could not be reviewed (a failed
  tool, missing access, a check that could not run) goes in the summary's "Not reviewed" item. That
  item is now left out when nothing qualifies, instead of saying "None", and it no longer lists
  parts the user left out of scope. Fresh agents ran three cases. With two files skipped and a type
  check that could not run, the agent reviewed the two files and listed only the type check. With
  everything reviewed, the report ended without the item. A backend-only review read as ambiguous,
  which the out-of-scope wording fixes; that case was not re-run.
- **`code-review` exercises user-visible changes.** When a change can affect what a user or caller
  sees, the reviewer drives it and tries to break it through the verify-before-done workflow,
  scaled to the change. What breaks is a finding; a flow it could not run goes in "Not reviewed".
  Inside a loop with its own verify phase, such as `review-fix-loop`, the step is left to that
  phase. A fresh agent ran three cases: a dialog change (exercised), the same change as one lens
  of a review loop (left to the loop), and an internal rename (not exercised).

## v4.0.1

- **`manage-backlog` shows items in progress.** The overview fetched only not-started items, so
  an item assigned and started between two runs never appeared on any list. The saved query now
  covers every open item in scope. Items in progress show first, under "In progress", with their
  status and no ranking, and "Changed since last run" names the items that started. A saved query
  that leaves them out is widened on the next run, and the user sees the new query and its result
  count. Three fresh agents ran the new text against a mock tracker with an old query: all three
  widened it, listed the started items first, and kept the ranking for not-started items only.

## v4.0.0

- **`designing` is now `designing-ux` (breaking).** The skill covers user flows, wireframes,
  interaction states and UX critique. Next to `architecting`, a bare "designing" read as system
  design too. Its description now also says it is not for system or software architecture.
  Invoke it as `designing-ux`.
- **New `prototyping-ui` skill (delivery-lifecycle).** On request, the agent builds a few
  structurally different versions of a screen or component in one offline HTML file. The user
  picks one, or combines parts, and the same file is refined round by round until one settled
  design is left, with its decisions listed on the page. The file then goes on the ticket as
  context for the agent that implements it. It loads when the user asks in plain words and
  never starts unasked: `designing-ux` offers it once, and `write-a-ticket` and
  `explaining-visually` send prototype work to it. A fresh agent was run on five routing
  prompts and a four-round loop, and the gaps it found were folded in.

## v3.16.1

- **Force-push commands handed to the user name their repository.** `distribute-fixups` and
  `linear-git-history` now give `git -C <repo-path> push --force-with-lease origin HEAD:<branch>`
  instead of a bare `git push --force-with-lease`. A bare push acts on whichever folder the
  user's terminal is in, and in a session that spans several repositories that folder can be
  another repository: one such push created a stray branch there and left the intended branch
  unpushed. `AGENTS.md` gains the same working rule for every command handed over.

## v3.16.0

- **`set-output-style` can learn a style from an interview.** Next to the shipped style and the
  blank one, a third choice interviews the user with pairs of sample replies. Each pair is
  written live on the user's own subject and differs in one presentation topic, such as length,
  opening, layout or how a decision is laid out. The user picks X, Y or "About the same", or
  writes a note. Two check pairs, with the sides swapped, drop any topic whose pick flips. The
  style holds only rules the user chose, each worded as the side they picked, plus one example
  that follows every rule. With fewer than three clear preferences, the skill says so and offers
  the other styles. Tested with five simulated users of different tastes and subjects, and a
  blind check that each shown pair differed in one topic only.

## v3.15.0

- **`set-output-style` ships the replay test as `replay-test.md`.** The self-improvement rule said
  to replay a revision blind, but not how, so each revision rebuilt the method. The new file walks
  through sorting the logged misses, building cases from the transcripts, a regression set of
  replies that landed, two rewrites per style, blind judges with the user's own corrections as
  requirements, and up to six blind pairs that the user judges. It also lists the test's limits.
  It was written from the round that produced Scannable Answers v4.6.
- **The miss log skips tired misses.** Before logging, the rule now checks that the first reply
  really lacked what the re-explanation gave. In the v4.6 round, one of nineteen logged misses
  turned out to be a reply that already had the answer.

## v3.14.0

- **`set-output-style` ships Scannable Answers v4.6: the problem first, a map of the parts, and
  the reader's own case.** On a thread or document the reader may not have read, the reply's
  first sentence names the problem. The concrete example starts where the reader stands: their
  own example or numbers, the normal case before an exception, or one real object walked through
  many cases. Someone else's questions get a map of the parts before the answers, and a decision
  asked in a form or box is also explained in the reply text. In a blind replay with two rewrites
  and two judges per style, v4.6 won 12 of 32 verdicts on logged misses against 8 for v4.5 and 2
  for no style, and tied v4.5 on replies that had already landed. The rule about the reader's own
  case needs new content, so a presentation-only replay could not test it.
- **The style may grow a little when the test shows it helps.** The self-improvement rule now
  says not to bloat the file, instead of never growing it.

## v3.13.0

- **`code-review` opens the report with approach findings and lists what was not reviewed.**
  Findings that question the approach itself (an existing thing to reuse instead, the wrong
  layer, a new pattern beside an old one) now come first, even when the rest is grouped by
  module, so they no longer end up at the bottom of the last module. A part that belongs in its
  own merge request sorts with the rest. The summary gains a short "Not reviewed" item that names
  the parts where a problem could still hide, so the reader can check them or ask for a deeper
  review. In a blind replay of one past merge request, the new version found as many useful
  findings as the old one, with similar noise. A first wording listed six or seven gaps, half of
  them noise (generated files, empty commits); the final one listed three, all actionable.
- **`code-review` opens the report with what the change does.** Reports used to start with the
  reviewed range and a file-based module list, so the reader still had to ask what the merge
  request was for. A plain summary now says what the change does and why in at most three
  sentences, or one short bullet per part when the review splits the change, followed by one
  sentence on what was reviewed. A wrong summary also warns the reader that the findings rest on a
  misreading. In a replay of a past merge request, the report opened with "Users can now
  attach PDFs to highlights.", and its findings matched earlier runs.
- **`address-comments` proposes a code change when a reviewer could not follow the code.** A
  question such as "why is this needed?" used to get an answer in the thread only, which later
  readers never see. It is now classified `unclear code`, and the skill proposes the smallest
  change that answers it in the code (a clearer name or shape, or else a comment that says why),
  still gated on the author's choice. In a replay of a real thread, the old version replied only;
  the new one proposed the code change first and kept the reply-only option.
- **`address-comments` no longer says GitLab's `/discussions` drops bot notes.** The endpoint
  returns bot reviewer threads (GitLab Duo) like any other; a live check of one merge request
  returned all six Duo notes.

## v3.12.3

- **`general-standards` review mode reports only findings with a consequence.** Every rule match
  used to become an issue, so a review returned renames, size splits and abbreviation fixes that
  the author then dropped. A finding reported to another author now names what a reader gets wrong
  or pays, or it stays out. Writing, self-checks and rewrites still fix every violation. A review
  of a change audits only the lines the change adds or alters. In a blind replay of a real review,
  findings per review fell from 10–13 to 4–8, and every finding stated its consequence. Long
  comment sentences are no longer reported. The description is now quoted, so strict YAML parsers
  load the skill.

## v3.12.2

- **`code-review` loads the governing skills from every level.** A domain can be governed by a
  skill installed for all projects and by a narrower one from the project itself. Reviewers loaded
  only the most specific one, so the broader standards never reached a review. Step 2 now loads
  both, and the project's rule wins where they disagree. In a replay, one of two reviews then
  loaded both levels, where earlier reviews loaded only the project's, and it reported no
  additional style findings.

## v3.12.1

- **`update-skills` discovers available additions.** Refreshes now list missing skills from
  verified sources and ask which ones to install for each selected agent. Existing skills
  can still be refreshed while that decision is pending.

## v3.12.0

- **`code-simplification` gains working rules from *A Philosophy of Software Design*.** The lenses
  now merge steps split by the order they run, give a default to options every caller passes the
  same way, collapse an identical error handler wrapped around many calls, and move a special case
  out to its one caller. The deepening guide adds a test for whether pieces are related enough to
  merge, and a new guardrail (G10) keeps a deeper module from hiding what a caller needs. On a
  seeded diff, the new version also caught one caller's branch inside a shared helper, which the
  old version missed, and added no weak candidates.
- **`write-design-spec` says what happens to a replaced pattern.** When a design replaces an
  existing pattern instead of mirroring it, its Key decisions row records whether the old one is
  migrated in the change or retired by a named follow-up, and which side new code copies meanwhile.

## v3.11.2

- **`manage-backlog` numbers only the items in the first group of the overview.** The other groups,
  and **New**, use bullets. The skill showed one numbered example and no rule, so an agent numbered
  all 25 items straight through, which suggested an order that only matters for what to start next.
  A fresh agent given the rule and a four-group backlog numbered only the first group.

## v3.11.1

- **`manage-backlog` and `update-skills` save every time in UTC, with a `Z` suffix.** An agent in a
  UTC+2 time zone wrote its local time as `16:40Z` when it was 14:40 UTC, so the saved times were two
  hours ahead. Both storage pages now say to convert local time first. A fresh agent given the same
  clock and time zone then wrote `14:40:00Z`.

## v3.11.0

- **New `manage-backlog` skill in `delivery-lifecycle`.** It shows the user's open tasks as a short,
  linked, ranked list and triages them with the user, in any tracker: a connector-backed one such as
  Jira or Notion, or a roadmap file in the repository. The first run in a folder asks where the
  tasks live and learns the tracker. Later runs reuse that setup and the user's ranking, and say
  what changed since the last run. An item counts as done only after someone saw the change work,
  and every tracker write needs the user's yes. Fresh agents ran a repository roadmap from scratch
  and a read-only Jira backlog twice. A reviewer and a second run checked the fixes.
- **A skill's own storage lives in `${XDG_CONFIG_HOME:-$HOME/.config}/skills/<skill-name>/`.**
  A Claude Code plugin update installs into a new version folder, so a file saved inside the
  installed skill was left behind. `write-a-skill` now states the rule, and `update-skills` keeps
  its learned sources there. It imports an older in-skill file once and records that it did.

## v3.10.1

- **`idea-to-plan`: the first questions ask why, with no options attached.** The skill said to
  prefer multiple choice from the first question, so the options shaped the answer before the goal
  was known. It now asks open questions until the reason is clear and offers choices after that.
  Fresh agents answered two rough ideas with each wording: the old one opened with an A–D menu both
  times, the new one with a single open question both times.

## v3.10.0

- **`write-design-spec`: an accepted ADR does not change.** A later change to what an ADR records
  gets a new ADR, whose Scope names the ADR or the part it replaces. The one edit allowed to the old
  ADR is its status line, which points to the new one, so a reader of the old ADR can find the
  current record.

## v3.9.0

- **`using-evolving-harness`: the paper-trail commit convention is written down.** Planning
  artifacts land in a planning commit at the branch root. Later edits fold into it as fixups, and
  the artifacts leave the tree at branch close, in the ADR commit or a plain drop commit. The branch
  merges without squashing, so the main branch keeps both commits and any artifact can be restored
  with `git show <sha>^:<path>`. distribute-fixups and write-design-spec each held one step of this.
  The router now states the whole shape and points to them. The restore commands were run against a
  real dropped spec.

## v3.8.0

- **`set-output-style`: start from the shipped style or a blank one, with optional
  self-improvement.** The skill asks which style to install and at which level (user or project;
  the session-only option is gone), then whether to turn on self-improvement. With it on, the skill
  adds a rule to CLAUDE.md at the same level and creates a miss log beside the settings: each "I
  didn't understand" is logged and tagged, praised replies are kept as good examples, and after six
  gap entries a revision is proposed and replay-tested, and it may not make the good examples worse.
  A blank style keeps Claude Code's coding instructions. A re-run asks before overwriting an
  installed style that differs, since it may hold the user's own revisions. Fresh agents ran every
  path in scratch folders, and the files they wrote passed all 30 end-state checks.

## v3.7.0

- Add `update-skills` to `harness-evolution`. The skill asks which agents to update when unspecified and remembers verified sources and update methods in local reference storage.
- Preserve skill storage, user-added files, and unrecognized local edits during updates. Seeded machine-specific source maps stay outside the published skill.
- Validate agent selection, stale source discovery, storage collisions, and storage preservation during skill refresh.

## v3.6.0

- **`extract-skill-from-session`: a live mode that collects corrections while building.** When the
  user says at the start of a build that the agent should learn from their corrections, the agent
  keeps every round recoverable, logs the pattern behind each correction (what was meant and how far
  not to go) in one temporary log, re-reads it before every round, and runs the extraction from that
  log at the end. The log is deleted once the skill ships. A fresh agent followed it through a
  four-round test build; the gaps it found (log before re-reading, no guessed limits, overshoots as
  new entries) are fixed.

## v3.5.0

- **`teach`: every lesson is an interactive explorer with a feedback loop.** A lesson is a live
  picture of the real material with a guided path of short steps, in two areas: the picture and one
  side pane for every word and control. Questions sit inside the path; a wrong answer can be
  retried, revealed or explained with an optional "what is unclear" form, and the lesson ends with
  a follow-up prompt the learner pastes back into a new `FEEDBACK.md`, so the next lesson targets
  their mistakes. A new `starter.css` sets the default look (dark with a light toggle, system
  sans-serif, one warm accent) and a rule formats code: quiet syntax colours, the step's focus in
  the accent, one colour per kind of thing. A fresh agent built a test lesson from the skill alone,
  and a headless browser check of it passed at desktop and phone width.

## v3.4.2

- **`code-review`: two false statements corrected.** The calibration table no longer says nitpicks
  were never acted on — authors apply most of them when asked, so the drop column now names the real
  reason, no consequence. The claim that GitLab's REST discussions endpoint misses Duo notes is
  removed; a 2,600-thread mining run fetched every Duo note through it.

## v3.4.1

- **`set-output-style`: show the code's names instead of coining words.** A reply keeps the rule or
  field it rests on, never invents a word for something the code already names, and the good
  example shows a name beside its plain role. A blind judge replayed 14 real answers against the
  logged corrections: the new style won 7, the previous style 4 and no style 1, with no fact flags.

## v3.4.0

- **`set-output-style`: no details section by default, replay-tested against the reader's
  corrections.** A reply ends after its plain short version unless the reader asks for more or
  asked for a report. The short version may carry the names, file or exact text a decision is
  about. It bolds the answer, each verdict and anything to act on, ties each recommended change
  to what goes wrong without it, and shows a single proposed change first. Drafts quote every
  question, including the ones left to someone else. At about 970 words the style is shorter
  than the 1,100-word previous version. A blind judge checked replays of 13 real answers against
  the logged corrections: the new style won all 6 recent cases and beat the previous style on
  4 of the 7 older ones, and replies with no style never came out ahead.
- **AGENTS.md: the output style decides what reaches the reader,** and a style revision is
  replayed against the old style and no style, judged on the logged corrections.

## v3.3.0

- **`general-standards`: five naming rules from code review.** N11 narrows a generic name to the
  subset it covers. N12 names the kind of value, not a neighboring thing. N13 names the owner
  when another owner is in scope. N14 stops a name from claiming more than the value holds. C6
  makes a rename move the whole family, including the twin across an API boundary. N6 now
  accepts a longer name when the extra words state a kind, subset, or owner. The skill has 64
  rules.

## v3.2.3

- **`code-review`: the GitLab host comes from the repo's own remote.** The re-auth hint runs a
  one-line pipeline over `git remote get-url origin` instead of naming a host, so it works on any
  GitLab instance over SSH or HTTPS.

## v3.2.2

- **`distribute-fixups`: the user runs the force-push.** After the tree check passes, the agent
  hands over the exact `git push --force-with-lease` command instead of running it.
- **`auditing-agent-infra`: discovers the project's setup.** It finds the agent config files,
  the skill or MCP distribution tooling, and the project's audit folder before researching,
  instead of assuming a fixed set of files.
- **`what-is-shipped`: discovers repos and the report location.** With no repos named, it takes
  the sibling checkouts minus tooling and infra-only repos and shows the list before mining. It
  saves where the project already keeps reports.

## v3.2.1

- **`set-output-style`: one recommendation instead of a verdict on every item.** When the items
  in a list share one verdict, the reply states the recommendation once. An item gets its own
  verdict only where the items differ.
- **`formal-verification`, `researching`: the plain answer leads.** formal-verification now opens
  the chat reply with its plain-language summary. researching's example output shows the plain
  answer first and the file references below it.
- **AGENTS.md: skills own content, the output style owns order.**

## v3.2.0

- **`set-output-style`: two-layer replies, replay-tested.** Every explaining or reporting reply
  now opens with a short version the reader can stop after: the answer, what it looks like in
  the product, why, and the reusable pattern, in plain words with no identifiers. Exact names,
  references and evidence go in an optional details section. The style explains what the code
  can't show instead of narrating it, and simplifies the words but never the claim. It replaces
  the accumulated per-miss rules, and at about 1,080 words it is shorter than the 1,540-word
  previous version. In a blind replay of seven real missed answers it beat the previous style
  and a "Be brief." baseline every time.
- **AGENTS.md: style misses are logged and revised in tested batches** rather than patched one
  at a time.

## v3.1.2

- **`set-output-style`: lookalikes, inferred effects, verdicts, checks, counts and status lines.**
  When an answer involves similar things, it first maps what the user sees and where each one
  appears, then gives each a plain role before naming it, and it says outright whether the one
  the user has in mind is affected. An effect read from code says so instead of reading as
  observed. A findings report ends with a one-line verdict per item. A check handed over says
  where it can run and what a failure would mean for a user. A count of changed files comes
  with the size of each change, and a status about a stuck step names what comes next and the
  fallback.

## v3.1.1

- **`set-output-style`: options and hand-overs lead with the thing itself.** Each option, and
  anything handed over to try, opens with what it physically is and where the user opens or
  sees it: a page, a file, a screen or an address. Then it says what the right result looks
  like. Commands, paths and mechanisms come after.

## v3.1.0

- **New skill `explaining-visually` (`thinking` bundle): a page when text won't carry the
  answer.** Text stays the default. The agent writes one self-contained, offline HTML page only
  when the user asks to see something, misses the same point twice, or the answer's core is
  motion, a what-if, or a spatial layout. The chat reply stays short and gives the page's path.
  The `thinking` bundle's description now lists visual explanations.
- **Working rules (`AGENTS.md`): show it when text won't carry it.** The same rule as one line
  that also works without the skill: a capable agent writes the page itself, and uses a
  visual-explanation skill when its set has one.

## v3.0.9

- **`set-output-style`: a question about an edge case shows the normal flow first.** Before it
  asks about an edge case, an answer shows the flow the edge case breaks in two or three plain
  steps. A choice between two written rules shows what each rule does to the same concrete
  example, instead of quoting their wording.

## v3.0.8

- **`analyze-agent-sessions`: the renderer keeps mid-turn messages and question answers.**
  Messages typed while the agent works and answers to the agent's questions now print in full,
  as `USER (queued)` and `USER (answer)`. Before, the first were skipped and the second were cut
  to 240 characters, so a session analysis missed many of the user's corrections.
- **`autonomous-build-loop`: a locked decision names the evidence that reopens it.** The example
  continuation note no longer says "Settled; do not re-open", wording that agents copied into
  checkpoints and that froze flawed plan code past every review.
- **`verify-before-done`: production-like data, and test accounts before asking.**
  Data-dependent behavior is also checked against production-like data shapes. A missing login,
  second user or test runner is a lookup task first: the agent finds the project's test
  accounts, fixtures and seeding tools before it asks the human.
- **Working rules (`AGENTS.md`): what implementation kickoffs kept repeating.** Product and
  behavior decisions belong to the human and are asked in one batch. A change's surfaces and
  states are listed before building. The done-check is defined first, and a bug is reproduced
  first. Delegated briefs quote the rules, not skill names. A plan's code is a draft. Commit
  identity follows the repository.

## v3.0.7

- **`set-output-style`: drafts quote each question and list talking points.** Drafts the user
  will send stay ready to send and read clearly on the first pass. A reply to someone's
  questions quotes each question above its answer, a short talking-points list follows the
  draft, and a plain-language translation of the other person's message appears only on request.

## v3.0.6

- **`verify-before-done`, `filming-verification`: verification stays out of MR descriptions.**
  A merge request no longer counts as a reader who justifies a written verification report, so
  test tables and evidence stay in the conversation, a ticket or a handoff unless the human asks.

## v3.0.5

- Preserve postponed and undecided product ideas in structured roadmaps; default new roadmaps to docs/ROADMAP.md and wire relative harness links.

## v3.0.4

- **`set-output-style`: story order and mechanism before code.** Multi-part explanations now
  run as numbered sections: the core answer, how it works, a concrete scenario, the exception,
  the proof. A mechanism is described in plain words before any code or SQL is quoted, sentences
  stay complete instead of dash-joined fragments, and an explanation that settles a disagreement
  ends by naming where the other position differs.

## v3.0.3

- **`code-review`: check every existing path for a new side effect.** When a change makes
  something happen on every create, move, delete or billing event, the review now lists every
  existing path that performs that operation, found by grepping the underlying write across the
  codebase instead of reading only the diff. Its GitLab reference also covers posting findings as
  draft notes that the human submits, and posting a finding about an unchanged file as a general
  comment.

## v3.0.2

- **Stale guidance refreshed in six skills.** `distribute-fixups` follows the project's own
  planning-artifact location (default `docs/plans/` and `docs/specs/`); `save-learned-lessons`
  routes team-reusable facts to the shared harness first; `extract-skill-from-session` notes that
  namespaced plugin skills don't shadow same-named skills; `code-review` drops a project-specific
  `strictNullChecks` note; `analyze-agent-sessions` names the parallel-dispatch skill by
  capability; `functional-programming` uses the urql `useQuery` shape in its hooks example.

## v3.0.1

- **`set-output-style`: concrete examples over analogies.** Explanations now start from the
  user's real situation and use an analogy only when no concrete example exists. Findings open
  with one sentence the reader can picture, decision items read as situation, choice and
  rejected alternative, and a new directive covers text the user will send to someone else.

## v3.0.0

- **New `code-simplification` skill (delivery-lifecycle).** A senior-minimalist audit of a
  diff, a path, or a whole repo. Six lenses find candidates: delete, reuse, deepen and
  collapse, state and control, altitude, and AI over-build. A fresh-context skeptic tries
  to disprove each one and assigns HIGH, MEDIUM, or LOW confidence. A report bar keeps
  only verified wins that carry a number. The user picks IDs, and only those are applied,
  one behavior- and performance-preserving commit each. `scripts/hotspots.sh` ranks files
  by change frequency x size for repo-wide scans.
- **Removed `improve-codebase-architecture` (breaking).** `code-simplification` replaces it.
  Its deep-module patterns live on in `DEEPENING.md`. The parallel interface-design agents
  became a lightweight design-it-twice step, and the GitHub issue output was dropped.

## v2.2.4

- **`code-review`: load the domain standards skills before judging.** Step 2 now has the
  reviewer match the diff's domains (code style, architecture and state, data layer,
  UI, tests, prose) against the skill set and invoke each skill that governs one,
  linked by capability. It also reads any review reference a loaded skill routes to.
  Standards skills describe themselves in authoring terms, so a review had skipped them.

## v2.2.3

- **`address-comments`: a behavior-changing comment is a product decision.** A new
  classification sits beside valid/invalid for a comment that changes what is shown,
  when, or where. Such a comment is reported as user-facing outcomes with a
  recommendation and left for the user to choose, even when fixing was pre-authorized.
  The chosen outcome is implemented exactly, with no added condition, variant, or
  mechanism of the agent's own.
- **`AGENTS.md`: a completeness claim needs an exhaustive enumeration.** "No other
  places" or "all callers updated" must rest on a full listing of the category, with the
  method stated. A text search is a lead, not the proof.

## v2.2.2

- **`code-review`: judge the shape a change leaves behind.** A new maintainer's-seat
  step asks two questions of the whole diff: is this the smallest change that delivers
  the feature, and what does it cost the next person. It looks for a new mechanism
  beside an existing one, files that changed only to pass something through, scope
  creep that belongs in its own MR, change amplification, surface that is cheap to add
  and expensive to withdraw, and how many files a maintainer must hold in their head.
- **`code-review`: a future-cost finding is anchored in the past.** Before claiming the
  next change of some kind will be painful, check `git log` for how often it has
  actually happened; if it never has, the finding is designing for an imaginary
  roadmap and is dropped.
- **`code-review`: the brakes ship with the push.** Say what a guard, branch or retry
  was for before asking for it to go, which restrains the reviewer as much as the
  author, and separate complexity the problem forces on the code from complexity the
  solution chose before asking for less of it.
- **`code-review`: the review has a stop rule.** Approve when the change improves the
  health of the codebase, not when it reaches the shape the reviewer would have
  written; where several approaches are valid the author's preference wins.
- **`code-review`: a new pattern beside an old one needs a disposition.** Deprecated,
  tracked follow-up, or permanent — a small diff that silently forks the codebase's
  idiom costs more than the larger one that would have converted the call sites.
- **`code-review`: a new boolean or mode parameter plus a conditional on it** is
  flagged in the reuse step as one abstraction being stretched over a second job,
  while separating them is still cheap.

## v2.2.1

- **`write-a-ticket`: the summary line gets a rule.** A summary says what will be
  different once the ticket is done, in the project's own words, as a plain
  instruction — not a question, a topic, or a restatement of the area it touches.
  A title opening with "Decide…", "Investigate…" or "Handle…" reads as a sign the
  work is not understood well enough to file.
- **`write-a-ticket`: an open decision is resolved, not filed.** Resolve the question
  with whoever can answer it while drafting; a ticket whose purpose is to hold a
  decision is where that decision goes to be forgotten. Filing the choice itself is
  the last resort, and then the title says so.
- **`write-a-ticket`: verify the current-behaviour claim before filing.** The
  current-behaviour section is a factual claim a reader plans around, so it is checked
  against the source — code, schema, live system — never against a memory, an older
  ticket, or the document that described it. Anything revived from a closed, deleted
  or long-parked ticket is re-verified before it is refiled.

## v2.2.0

- **`general-standards`: eight house rules mined from four months of review corrections.**
  Comments get their own table: W5 a comment carries only rationale the reader cannot
  infer, W6 it describes the code as it stands and names no planning id or session
  context, W7 an edit keeps every comment true and commented-out code is deleted. N10
  typed literals are named constants carrying their kind or unit (`<NAME>_REGEX`,
  `<NAME>_MS`). S10 a repeated compound condition becomes a named predicate. M8 no
  speculative or dead code. M9 a consumer-specific change lives in the consumer. M10
  generated files are never hand-edited.
- **`general-standards`: six rules sharpened.** N2 rename when behavior widens; C1
  symmetry covers structure, naming, placement and tests, and one fixed instance means
  every instance in the branch; M5 config is read once at module scope; M6 the reuse
  search covers feature-local helpers and a replacement must match the replaced
  expression exactly; M7 nothing the task did not name is dropped, a rename never
  deletes-and-recreates, and a helper needs two consumers today; comment sentences
  split at a joining semicolon. The skill now counts 59 rules, eleven of them house
  rules listed in the provenance file.

## v2.1.3

- **`general-standards`: M7, the smallest change that satisfies the request.** A third
  house rule beside M6 and P9: no unprompted refactor of adjacent code, rename, or new
  abstraction, and a widening investigation stops to state its proposed scope in one
  sentence first. Registered in the provenance table, the M-band review checklist, and
  the self-check; the skill now carries 51 rules.
- **`code-review`: every finding is falsified before it is reported.** Step 6 dispatches
  one verification subagent whose only job is to disprove each candidate finding with the
  exact command that would refute it. Unreproducible findings are dropped; each survivor
  carries an `Evidence:` line naming the proving command.

## v2.1.2

- **`write-a-ticket`: density follows the reader.** A story or bug report opened by a
  designer, tester or product owner carries no file paths, function names, schema keys,
  migration names or timestamps; a pointer line replaces them. A sub-task under an epic,
  or a defect that is its own only record, keeps the detail. Tables are reserved for
  evidence in such a defect — in a story the same content is bullets. Drafts are shown
  rendered rather than fenced, and a body far past its shape is carrying detail the spec
  already owns.

## v2.1.1

- **`write-a-ticket`: an open question is agreed, never merely left.** Unresolved points
  are surfaced while drafting and decided; a `TBD` reaches the filed ticket only because
  someone chose to leave it, named on the criterion it affects. The rules section takes
  the house name, `Style rules`.

## v2.1.0

- **New skill `write-a-ticket`, in the `delivery-lifecycle` bundle.** Writing a ticket
  someone else can act on: minimalist but full, where the guiding test is what other
  artifact already owns the detail — a spec owns the contract, a merge request owns the
  implementation, and a defect that is its own only record keeps its evidence. Offers five
  shapes to pick from instead of one template, so bug reports are not flattened into
  feature prose. Links to tracker, forge and domain workflows by capability, never by name.

## v2.0.2

- **`set-output-style`: directive 8 gains the decision-question rule.** A question that
  asks the reader to decide opens with the user-facing scenario and offers its options as
  outcomes the reader can picture, never as mechanisms.

## v2.0.1

- **`set-output-style`: new directive 8 — two-layer findings reports.** A report of
  several findings, or a message that asks the reader to decide, carries a technical
  layer (file references, exact names, evidence) and a plain layer (one everyday
  sentence per item), interleaved or with the plain layer as the closing section.
  Every question the reader must answer restates its item in plain words next to it,
  never as a bare code to look up. Prompted by a report whose items opened with file
  paths and internal names and whose questions used only IDs.

## v2.0.0

- **`general-coding-standards` is renamed `general-standards`** and widened
  from code to everything a project authors. Update any reference to the old
  folder name.
- **New D band (D1–D8)** for documents: genre selection, the sentence
  word-counting method, punctuation, possessives, cohesion, and gradual
  disclosure. The catalog is 49 rules; the 41 existing IDs are unchanged.
- **Files route by artifact:** `VOCABULARY.md` (was `NAMING.md`), `CODE.md`
  (was `STRUCTURE.md`), and `MESSAGES.md` + `WRITING.md` (was `PROSE.md`).
- **New modes:** document audit and rewrite, in `REVIEW.md`.
- `STE-MAPPING.md` now resolves all 62 source rows to a rule; none map to N/A.
- `write-handoff-doc` points at the new name.

## v1.8.1

- **`general-coding-standards`: new rule M6 — reuse the codebase's existing vocabulary
  of operations.** The reuse habit fires on nouns (a component, a hook, a registry) and
  lets multi-token expressions through: inline arithmetic reads as code being written,
  not as a dependency being added. Searching by name cannot close the gap, because the
  helper's name is what the author does not know yet — so the rule says to enumerate the
  shared utility modules' exports and read the list. Hooked into author mode, the M-band
  review sweep, and the self-check. Sibling mirroring (M4) is named as a carrier rather
  than a guard: a sibling older than the helper hands over the pre-helper idiom.
- **`distribute-fixups`: corrected the verification baseline.** The skill recorded HEAD
  before the fixup commits, then demanded an empty diff against it — impossible for
  uncommitted changes, since that commit predates the very changes being distributed. A
  check that can never pass teaches the reader to wave it through. The baseline is now
  the tip of the fixup stack, whose tree is the end state the rebase must reproduce.

## v1.8.0

- **New skill: `write-handoff-doc`** (delivery-lifecycle bundle). Converts an internal
  artifact — a design spec, a shipped branch or feature, an API contract — into a
  self-contained external handoff document another team can act on with zero internal
  context. Encodes the proven format (dateline with a conscious status, one-paragraph
  "short version", task-ordered sections, rule/cost and their-reaction tables,
  define-by-negation, their-side open items), the audience filter (storage is not
  contract; no decision IDs, tickets, or internal paths; verify every claim and link,
  hedge what isn't pinned), and the publish lifecycle (repo file is the source of
  truth; published copies sync back as deltas with medium artifacts stripped).
  Cold-tested on a real spec; the tester's eight reported gaps are folded in.

## v1.7.5

- **code-review resolves GitLab Duo's bare note-id citations.** Duo points at its own earlier
  comments as `#887738`, and GitLab auto-links merge-request and issue refs but not note ids —
  so the citation renders as dead text and a human sent to look at one finds nothing on the
  page. The reference now says to resolve the id through the notes API and hand over the
  `#note_<id>` anchor URL, which does open the comment.
- **The report bar no longer claims its calibration is local.** The findings table cited "this
  project's review history", which resolves to whatever repo the reader is in — asserting a
  14-session review history they never had. A model reading the table as locally measured
  would hand its absolutes ("zero were ever fixed") back as facts about the reader's own team,
  so the attribution now names it for what it is: one team's sample.

## v1.7.4

- **write-a-skill now teaches the current Agent Skills standards.** The skill knew two
  frontmatter fields and nothing about testing, so it could not answer what the spec now
  defines: six portable fields with hard name constraints (lowercase/hyphens, must match the
  directory name), ~15 Claude Code extensions (invocation control, subagent execution, tool
  grants, path scoping), and the hard upload error claude.ai / the Skills API raise on any
  non-spec field. SKILL.md now carries the name/description constraints, the
  never-summarize-the-workflow description rule, and a baseline-first test-and-retest
  authoring process; a new REFERENCE.md holds the field tables, portability rules, string
  substitutions and dynamic context injection, the no-prompt bundled-script pattern,
  progressive disclosure patterns, testing methodology, and anti-patterns. A subagent
  application test passed all three scenarios and its gap report drove four clarifications,
  including sandbox-only baselines for side-effectful workflows.

## v1.7.3

- **functional-programming now carries a full, citable rule set.** The skill stated the
  Data > Calculations > Actions triad and functional core / mutable shell, but was silent on
  everything in between: where a function belongs, what to do with near-identical functions and
  hand-written loops, how data crosses trust boundaries, and how async code goes wrong.
  REFERENCE.md now defines 51 rules in seven bands with stable IDs for review citations —
  C classify, A improve actions, I immutability disciplines, D stratified design, F refactorings &
  functional tools, T timelines, R architecture — each band with one worked TypeScript example,
  plus an expanded anti-patterns table. SKILL.md gains the "actions spread" rationale, names
  core/shell as the onion architecture, and routes into the bands; its description now also
  triggers on layers, abstraction barriers, duplicated functions, and race conditions. Subagent
  application tests shaped the final rules: T9 added (threshold effects edge-trigger on the
  before/after transition), the queue example hardened so a failed job cannot strand queued ones,
  and C3 tightened so a deterministic in-place mutator no longer qualifies as a calculation.

## v1.7.2

- **Slice numbering is stated to be the execution order.** The skill said tasks are "ordered so
  dependencies flow forward" but never that the filename number *is* that order, that the note's
  pointer must agree with it, or how to insert a task that must run before existing ones — enough
  silence to justify appending an unblocker at the end and explaining the mismatch away in the
  note. Inserting now means renumbering, with its four parts named (files, each slice's own `git rm`
  target, cross-references between slices, numbers quoted in the note and contract) plus the
  verification that catches a partial pass: every slice retires itself, every forward reference
  moves forward, no slice references itself. Bare numbers in prose are flagged as the ones that
  survive renumbering and then point at the wrong task.

## v1.7.1

- **Finished runs are closed out, not left in the tree.** The paper-trail convention was defined
  for slices only: a completed slice left in its completion commit, but the run itself had no
  close-out, so finished `docs/loop/<slug>/` directories accumulated and each kept a
  `CHECKPOINT.md` — several notes claiming to be current, which is the exact L10 hazard the skill
  exists to prevent. Closing out is now ordered and explicit: graduate the durable decisions,
  **hand over any still-open human-verified item** (machine-green is not finished — a pending host
  gate must not vanish with the note), `git rm -r` the directory in one commit, repoint or remove
  the instruction-file line, and delete the ignored journal. A paused run keeps everything.
  `status.sh` with no argument now names each run's note and warns when more than one exists.
- **A scaffolded loop must be made discoverable, and the skill now says so.** Setup covered
  creating the state but never telling the repo where it is, so a perfectly scaffolded native run
  could stay invisible: a fresh session reads the instruction file, finds no mention of the note,
  and the resume guarantee depends on luck. Native mode now requires one line in the repo's
  agent instruction file naming the note as a first read — exactly one target, repointed rather
  than appended when a finished run is replaced, and untouched in adopted mode, where the repo
  already points where it wants. `init.sh` prints the instruction file it found and the line to
  add, or says none exists.
- **The adopt/native reader no longer loses a note's pointer to its own prose.** It took the
  first line containing "current" and searched only that line plus two more; the note template's
  guidance comment says "keep it current", so a freshly generated `CHECKPOINT.md` reported
  `slice: (none named)` while the pointer sat three lines further down — failing on the exact
  shape `init.sh` writes. Every line naming the current item is now a candidate, examined with
  its two following lines, and the first window that actually holds a path wins; a backticked
  token must look like a filename before it counts, so prose in backticks is not mistaken for a
  pointer.

## v1.7.0

- **`autonomous-build-loop` scaffolds a continuation note and disposable task slices by
  default.** Its own state was a `plan.md` task table plus a committed journal, so the pattern
  it could only *borrow* from a host repo — one durable note naming a single current task,
  per-task files that leave the tree when finished, and the paper trail kept by git history —
  was unavailable whenever the loop stood up its own state. `init.sh` now stamps
  `CHECKPOINT.md` (status, current task, orientation, last verification, locked decisions,
  blockers, next action), `contract.md`, the first `NNN-*.md` slice, and a journal under
  `.loop/<slug>/` hidden by a self-ignoring `.gitignore` — failures and retries survive a
  compaction without entering history. A completed slice is deleted in the same commit that
  advances the note: one atomic commit, never a separate state commit, because a stop between
  the two leaves the pointer lying about what is done. Unverified work keeps its slice and its
  pointer; a judgment gate parks the note at `waiting-human` with the evidence needed.
- **One reader for both shapes.** `status.sh` reports the note's status fields, the current
  slice and whether its file still exists, the remaining queue, tree cleanliness, the history
  of retired slices, and the journal tail — native and adopted state now go through the same
  code path, since they are the same shape. Runs scaffolded in the `plan.md` shape are still
  read in that shape, so an in-flight loop keeps resuming with nothing to migrate.
- **Adopt mode tolerates foreign note shapes, and is loud when it cannot.** The reader only
  understood this skill's own notation, so pointing it at a note using YAML frontmatter or
  `## Heading` sections produced a plausible, entirely empty report — which reads as "nothing in
  progress" rather than "I could not parse this". It now accepts four field notations, finds the
  pointer on the naming line or the two after, reports unnumbered work files instead of a bare
  `0`, and prints `shape: UNRECOGNISED` with an instruction to read the note directly. Also
  fixes an mawk portability bug: `#{2,3}` never matched, because mawk has no interval
  expressions.
- **Release hygiene.** `bump_version.py` writes only `bundles.json`; the per-bundle manifests
  come from `generate_bundles.py`. v1.6.1 was committed with `--check` run in place of the real
  generate, so its four `plugin.json` files still declared 1.6.0 and a marketplace client keyed
  on the manifest version saw no new release. Fixed, and the unpushed v1.6.1 tag was dropped in
  favour of this release.

## v1.6.1

- **`autonomous-build-loop` binds to a repo's own continuation convention instead of
  assuming it owns its state.** The loop scaffolded `docs/loop/<slug>/` unconditionally, so a
  repo already running a checkpoint-and-task-slice convention ended up with two ledgers — its
  instruction file pointing a new session at one and the loop trusting the other. Setup now
  opens by resolving four state roles (orientation, ledger, history, contract) against
  whichever files hold them, native or adopted, in a precedence order rather than by
  inference: a live loop directory wins outright, and a repo whose "read this first" pointer
  targets the loop's own state is still native. New **L10** states the invariant — one source
  of truth, the substrate's commit and cleanup discipline outranking this skill's defaults —
  plus its exception: a substrate that records only durable decisions records no failed
  attempts, so the loop keeps an ephemeral ignored journal, because L5 and L8 read that rather
  than the audit trail. The cycle also separates a **judgment gate** (cheap, reversible, not
  the agent's call) from a blocked task and from the irreversible boundary, and drives
  session-sized slices as several cycles over the slice's own checklist instead of minting
  units of work to track itself.
- **Scripts.** `status.sh --adopt [note] [slice-dir]` reads a repo-owned note — status fields,
  current slice and whether its file is still present, uncommitted-change count, recent slice
  history — and prints which note it probed rather than guessing silently. `check.sh --gates
  <path>` runs a gate table the repo owns, keeping the contract on disk (L4) instead of retyped
  into an argument list each session, and accepts any `<LETTERS><digits>` row ID. `init.sh`
  refuses to scaffold beside a detected convention unless given `--force`.
- **Checker robustness fix.** Each declared check now runs in a subshell with `-u` disabled. A
  contract row that dereferenced an unset variable previously aborted the whole checker
  mid-report — no verdict for that row, no summary line, and an exit code indistinguishable
  from an ordinary failed check.
- **`checkpoint` gained a destination rule.** It mandated a single fenced block "and nothing
  else", which contradicted every caller that needs the same content written into a durable
  file. The paste-in block stays the default; a file-backed request now writes in place,
  preserving the target's existing headings and replacing stale content rather than appending.

## v1.6.0

- **New skill: `investigate-before-asking`** (thinking bundle). Resolves integration
  unknowns about external or unfamiliar systems from researchable artifacts — local
  checkouts, org code hosting, issue trackers, git history, live databases — and crosses
  team boundaries only with the non-inferable residue. Encodes an iron rule proven in the
  extraction session (source locally before remotely; verify the unknown's own premise
  first), an evidence ladder (wire contract > code with live callers > data sample >
  comment > inference) with the dead-code and prod-may-differ traps, a verbatim dispatch
  brief for read-only investigators, a rationalization table, and an output contract of
  per-unknown verdicts plus a minimal owner-addressed ask-list. Projects supply their own
  source map via an optional `ATLAS.md` beside the skill; all cross-skill references are
  capability-based so the skill ports across harnesses.

## v1.5.1

- **`write-design-spec` derives its sections from the reader instead of imposing a fixed
  list.** The skill assumed every document it touched was deciding something, so a document
  describing a shipped system to another team inherited *Rejected alternatives*, *Failure
  modes* and *Out of scope* — sections that argue with a reader who is not contesting
  anything. Two questions now settle the shape: can the reader still change the design, and
  will they operate the system or only understand it. *Out of scope* ("what we chose not to
  build") reframes to *Known limitations* ("what it does not do") when the reader was not
  party to the choice, and *Analogous feature & parity* is named as a builder's scoping
  instrument that never belongs in a document written for a later reader. The full structure
  stays the default for specs and ADRs.
- **Claim-first prose rule.** Lead every paragraph and bullet with its point, explanation
  after — a paragraph that opens with setup makes the reader carry context before they know
  what it is for.
- Reconciled `write-design-spec` drift from its downstream project copy: the Architecture
  section now carries the change-footprint guidance (an inventory of what is being built,
  grouped by owning system, not a sequence ladder), matching what `architecture-diagrams`
  already prescribes for a design doc's first diagram.

## v1.5.0

- **`spec-overview` roots scan-label, then assert.** Comparing the skill's output against
  what the reader actually wanted showed pure-assertion roots scan worse than
  `**Sync** — the phone pulls the scene's entire comment set from GET /…/comments`: the
  bold word is what the eye finds on a re-scan, and the claim after the dash stays
  disagreeable. A label with no claim is still empty.
- **Refusals fold into the part they protect** instead of opening as a dedicated block —
  "no cursor, no tombstone table" under sync, "no change to any existing write function"
  under build cost. The block read as a second TL;DR and stripped each negative of the
  context that makes it checkable.
- **The interface surface is enumerated as its own part** — one line per route/command
  with the real verb and path; it is what another team implements against.
- Compactness rules: one line per child (the spec holds the argument), decision ids cited
  once at the line carrying the decision, open items question-first with the id trailing
  (`— PM call (TBD-E)`), and the title carries path/revision only when the overview
  travels beyond the conversation that named the document.

## v1.4.0

- **`spec-overview` is a briefing, not a review instrument.** It was written around the
  reviewer — "the reader already knows the domain and is scanning for the claim that is
  wrong" — which narrowed it to one of its uses. It produces a one-screen overview carrying
  the decisions; catching up, briefing a teammate, handing work to another team, and
  spotting a wrong claim are all things you can then do with it, and the artifact is
  identical either way.
- The falsifiability rule survives with a new justification: it was "a reviewer must be able
  to disagree", it is now "a line nobody could disagree with is conveying nothing". Same
  test, and it holds whether or not anyone is reviewing.
- **Three format improvements** from running the skill against a real design and comparing
  passes: the title carries provenance (name, path, revision), the deliberate negatives get
  their own opening section rather than being scattered, and root bullets assert instead of
  labelling so a reader can agree or disagree without descending. Open items are enumerated
  by id, including recently closed ones.

## v1.3.1

- **`spec-overview` titles the overview with a heading rather than a bold line.** Every
  root bullet in the format is already bold, so a bold title sat above them looking like a
  bullet that had lost its marker instead of a title. The worked example now opens with a
  heading, and the structure rules say why.

## v1.3.0

- **New `spec-overview` skill** (delivery-lifecycle) — condenses a spec, design doc, RFC,
  or plan into a one-screen bullet overview built for **correction rather than
  comprehension**. The reader already knows the domain and is scanning for the claim that
  is wrong, so the central rule is that every bullet must be falsifiable: if a domain
  reader cannot disagree with a line, it is cut. Vague bullets survive review by saying
  nothing, which is the failure mode the skill exists to prevent.
- Each line is written twice over — plain meaning first so a non-expert grasps the intent,
  then the exact identifier so an expert can check it against the code. Route paths, field
  names, roles, and decision ids are the correction handles. Root bullets follow the
  system's logical parts rather than the document's section order, nesting stays at two
  levels, undecided items come last because that is where corrections concentrate, and the
  document's deliberate negatives lead because negative claims are the easiest to falsify.
- The skill also records the round trip: a challenge to the overview is usually a defect in
  the spec, so it is fixed there and the overview regenerated.

## v1.2.1

- **`architecture-diagrams` picks the diagram by the reader's first question**, not by
  the topology it happens to be holding. The old tiebreaker made `SEQ` unconditional —
  every backend design has some request/response story — so a ladder won even where the
  document's own flow section already narrated the sequence in richer prose. The workflow
  now reads the target document's headings first: a design doc's opening diagram is the
  change footprint, and a doc that narrates the call order in prose does not get that
  order redrawn as a ladder.
- **New `FOOTPRINT` layout** answering "what are we actually building" — one box per
  owning system, one line per unit of work (route, table, column, trigger, function,
  setting) with counts and `(NEW)`/reused marks, a box for work the change depends on but
  does not own, and at most one connecting arrow per adjacent pair naming the hop rather
  than the messages.
- **`LR` no longer outgrows the review pane.** Gap width was previously whatever the
  longest label needed on one line, so width had no ceiling. Gaps are now sized naturally
  while the whole diagram fits 120 chars — anything that already fit renders byte-for-byte
  as before — and past that they share the leftover width while labels wrap onto the lines
  below their arrow. Long labels cost height, never a scrollbar.
- **Every arrow carries a preposition aimed at the partner** in all four layouts; the `SEQ`
  carve-out that dropped it on return arrows is gone.
- **New `scripts/regen_showcase.py`** so the gallery cannot drift from the generator: each
  example declares where its config comes from, and `--check` fails if any rendered block
  no longer matches what the generator produces.

## v1.2.0

- **New skill `general-coding-standards`** (delivery-lifecycle): language-agnostic coding
  standards translated from ASD-STE100 Simplified Technical English (Issue 9).
  40 rules in six banded, stable-ID sections — naming (controlled vocabulary +
  per-project glossary), statements/functions (guards first, one action per
  statement, size triggers), modules, errors/logs (severity + condition +
  consequence), prose (comments, docs, commits), and consistency. Ships a
  starter vocabulary (approved verbs, banned vague words), a review mode with
  rule-ID-tagged findings, and STE-MAPPING.md tracing all 53 rules + 8 general
  recommendations + the dictionary to their coding equivalents — each source
  rule fully paraphrased and page-referenced, no verbatim spec text.

## v1.1.0

- **New skill `filming-verification`** (delivery-lifecycle): record a short,
  caption-annotated screen video that proves a change works, in place of a
  written test report. Covers the film/prose/nothing decision, captioning with
  *measured* values, the ~1.5x readability ceiling (captions dominate the
  runtime, so speeding past it hides the evidence), verifying the film by
  extracting frames before delivering it, and two drivers — a test runner with
  built-in recording, or a browser-automation MCP plus an OS screen recorder
  that can show but not assert.
- `verify-before-done`: added the deliverable policy — chat prose with stable
  IDs (`TC-3`, `F2`) is the default; a file only when a reader outside the
  conversation needs it or the human asked; a film replaces the written report
  and its screenshots.
- `code-review`: findings belong in the conversation, not a report file; offer a
  film once for user-visible changes prose can't settle, never on backend,
  schema, or refactor-only diffs.
- `review-fix-loop`: pass lists and the final summary stay in chat (new **G7**)
  instead of `review-pass-N.md` / `review-final-report.md` — report files
  written for the person you are already talking to get deleted, and writing
  them slows the loop.
- `architecting`: reconciled with the downstream project copy, which had
  drifted — took that copy's more concrete plan-drift paragraph and kept this
  one's stronger interrogation directives, then ordered the design-time rules
  (directives, interrogation, resilience) before the execution-time one (plan
  drift). The two files are now identical.

## v1.0.2

- `address-comments`: corrected the GitLab raw-API reply note — `glab api
  --input -` needs an explicit `-H 'Content-Type: application/json'` (else
  `HTTP 415`); it is usable, not a dead end. Now consistent with the
  `code-review` skill's posting form.

## v1.0.1

- `address-comments`: documented GitLab reply-posting pitfalls in the forge
  mechanics reference — `glab api .../discussions/<id>/notes -f body=@file`
  posts the literal `@path` (unlike `gh`'s `-F`) and `--input -` fails
  `HTTP 415`; use the documented `glab mr note create --reply -m "$(cat …)"`,
  and verify the *stored note body* after posting, not just placement.

## v1.0.0

- Removed the obsolete `continuous-chat-loop` skill (major bump).
- Every skill now belongs to a bundle — no more root-only skills:
  - `set-output-style` → `harness-evolution`.
  - `formal-verification`, `functional-programming`, `site-refiner` →
    `delivery-lifecycle`.

## v0.1.0

- Initial release of the Evolving Harness framework.
- New `using-evolving-harness` router skill: routes non-trivial tasks through
  the gated lifecycle and runs the session-end evolution loop.
- Four plugin bundles generated from `bundles.json`: `harness-evolution`,
  `delivery-lifecycle`, `git-ops`, `thinking`.
- Plugin marketplace `evolving-harness` (`.claude-plugin/marketplace.json`).
- SessionStart hook nudging the router in the `harness-evolution` bundle.
- `scripts/generate_bundles.py` (bundle generator) and
  `scripts/bump_version.py` (release helper); CI validation workflow.
- The flat root catalog remains unchanged and `npx skills add Harduex/skills`
  keeps working.
