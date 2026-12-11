---
name: write-a-ticket
description: Write a ticket someone else can act on — a story, a bug report, a sub-task, or a placeholder for work whose scope will drift. Use when asked to write, draft, file or log a ticket, issue, story or bug in Jira, Linear or GitHub, when turning a decision, a review finding or a spec follow-up into tracker work, or when a ticket draft is being reviewed before it is filed. Covers choosing the shape, keeping the ticket minimal, and deciding what belongs in the tracker versus the spec or the merge request.
---

# Writing a tracker ticket

**Minimalist but full.** A ticket earns its length by being complete, never by being thorough. Every section either tells the reader something no other artifact tells them, or it goes.

## The test that settles most arguments

Before writing a section, ask what already owns that detail.

- **A spec, design doc or ADR owns the contract** → state the outcome, link the document, stop. Do not restate the design.
- **A prototype owns the look and the interaction** → attach the page, say in one line what it settles ("Prototype: the settled layout and its states; match its behaviour with the project's components"), and keep the ticket to outcome and acceptance criteria. Do not describe the UI in prose beside it. Your set's UI-prototype skill builds the page.
- **A merge request will own the implementation** → say what to build and how you will know it works, not which functions to touch.
- **Nothing owns it.** A defect found in production, a security hole, a reproduction that took real effort → **the ticket is the record.** Evidence belongs in it: exact endpoints, versions, requests, observed responses, root cause. Density is correct here.

Same principle, opposite outputs. Do not carry "keep tickets plain" into a defect that has no other home; the evidence *is* the ticket's value.

## Pick a shape, do not fill a template

| The ticket is | Shape |
|---|---|
| A feature or change someone will build | user story → what is true today → acceptance criteria |
| A sub-task under a parent that already holds the context | acceptance criteria alone, plus how to see it working and a link to the spec |
| A defect in behaviour | problem → steps to reproduce → expected → actual |
| A defect that is its own only record | summary → reproduction with evidence → root cause → severity and scope → acceptance criteria → affected surface |
| Work whose scope will drift while it is built | one broad paragraph of intent, and a line naming where the real record lives |

A user story is `As a <person>, I want <outcome>, so that <reason>`. It describes someone's goal. A list of tasks with "As a developer" bolted on top is not a user story.

## Write it plainly

Every reader, the implementer included, takes in plain sentences faster than notes.

- Write short, complete sentences with one fact each. Never compress a step into fragments joined by arrows or semicolons.
- Name things the way the reader will recognise them, and quote on-screen labels exactly.
- Give the real case: the measured number, the actual screen, the exact message. "The page takes about 8 seconds to load on a slow 4G connection", not "the page is slow".
- A dense ticket is no exception: its evidence comes in full sentences or a table, never in shorthand.

BAD — notes:
> CSV export drops rows: `limit` hard-coded 1000 → reports >1k truncated silently.

GOOD — plain sentences:
> Exporting a report with more than 1,000 rows to CSV saves only the first 1,000, with no warning. A report with 2,400 rows downloads as a 1,000-row file. The export reads one page of results and stops.

## Style rules

- **A story or task summary says what will be different once the ticket is done**, in the project's own words, as a plain instruction: "Update the saved settings when a comment is edited". Not a question, not a topic, not a restatement of the area it touches. A summary starting "Decide…", "Investigate…" or "Handle…" usually means the work is not yet understood well enough to file.
- **A bug summary names the bug, not the fix**: what goes wrong, as the person who meets it would say it. "Saved filters reset after a page reload", not "Keep filters across reloads". The fix belongs to the merge request, and whoever triages the board has to recognise the symptom.
- **A summary names the main outcome, short enough to read on a board.** No list after a colon, and no tail naming the smaller items: they belong in the description. Use the feature's own name, not the library or vendor behind it: "Add an icon library to hotspots", not "Pick hotspot icons from the Phosphor library: search, categories and recently used".
- **Self-contained.** Never point at a sibling draft — "same as the other one", "same fix shape". Filed tickets are read alone, so inline the whole root cause and fix even when that repeats a neighbouring ticket.
- **Use the vocabulary the project already uses.** Never substitute a synonym for a named concept. If the domain calls them comments, never write feedback; if it calls them image attachments, never write photos. A synonym reads as a different thing and sends people looking for it.
- **An open question is agreed, never merely left.** Surface every unresolved point while drafting and get a decision on it. A `TBD` survives into the filed ticket only because someone chose to leave it open, and then it is named as one line inside the criteria it affects. A leftover "decisions to make" section means the drafting stopped early. Resolve the question with whoever can answer it, there and then; a ticket whose purpose is to hold a decision is where that decision goes to be forgotten. Filing the choice itself is the last resort, and then the title says so.
- **Sections earn their place.** "Out of scope" is worth writing when it stops someone building the wrong thing, and worth deleting when it lists what nobody would have done anyway. Same for notes, context and background.
- **Say what is true, not how the ticket came about.** Leave out who asked for it, which chat, review or meeting raised it, where a recording was made, and a list of the ticket's own merge requests. Keep one short line only for the test that found a defect or the work this ticket waits on, with its numbers: "Found while testing PROJ-123", "Starts after PROJ-120 (!42) merges". A defect's evidence stays.
- **Every named reference is a link.** A design, a recording, a document or the file that triggers a bug is linked or attached, never named in plain text. If you don't have the link, keep the name and ask for the link before filing.
- **Acceptance criteria are observable.** A reader must be able to say whether each one happened. "Works correctly" is not a criterion; "opening it as someone with only a link shows no list" is.
- **Match density to the reader, not to what you know.** A story or bug report that a designer, tester or product owner opens carries no file paths, function names, schema keys, migration names or timestamps — however well you know them. Strip them and leave a single pointer line in their place ("Spec: …", "Reference implementation: …"). A sub-task under an epic, or a defect that is its own only record, is opened by the implementer and keeps the detail. When unsure, ask who opens this ticket first.
- **Prose and bullets by default; a table only for evidence.** A table earns its place in a defect that is its own record — a matrix of affected surfaces, a request-and-result repro log. In a story it turns a decision into a spreadsheet; write the same content as bullets.

## Link by capability, not by name

This skill writes the ticket. It does not know your tracker, your forge, or your domain. Invoke whatever skill in your current set provides:

- **the tracker's mechanics** — issue types, required custom fields, boards, sprints, estimates, and who may file
- **the forge workflow**, when the ticket comes out of a merge or pull request review, so the ticket and the review thread stay consistent
- **the domain workflow** for the area the ticket touches, when the acceptance criteria have to name real behaviour

Discover them from the available skill descriptions and invoke them by their real names. Where no such skill exists, the project's own agent instructions usually carry the field ids and board rules.

## Before filing

Show the draft as **rendered markdown, never wrapped in a code fence** — the reader is judging the ticket, not copying it, and raw headings and tables are unreadable. **Show the full draft text and get an explicit go-ahead, every time** — including when an earlier draft of the same ticket was already approved, and including when only a field is changing. Filing is outward-facing and awkward to undo.

Mirror the nearest existing ticket in the same epic or project instead of rebuilding the shape. Tracker mechanics — issue types, required custom fields, boards, sprints, team fields — belong in the project's own agent instructions, not here; read them there and follow them.

**Verify what the ticket claims is true today.** The current-behaviour section is a factual claim, and a reader plans around it. Check it against the source — the code, the schema, the live system — rather than against a memory, an older ticket or a document that described it. Anything revived from a closed, deleted or long-parked ticket is verified before it is refiled: the behaviour may already have changed.

**After creating a ticket through an API, read it back.** Create calls routinely accept sprint, estimate and team fields and silently drop them, and the response often does not echo what landed.

## Do not

- Do not expand a small ticket to fill the shape. A one-line bug gets a sentence.
- Do not paste a spec section into a ticket. Link it.
- Do not invent acceptance criteria to reach a tidy number.
- Do not run past what the shape needs. A bug report lands near 15 lines, a story between 25 and 50. When a draft runs much longer, the excess is almost always implementation detail the spec or the merge request already owns.
- Do not file anything without the go-ahead, however obvious the ticket seems.
