---
name: capture-before-after
description: Captures the same things from two versions of a project (a branch and its base, two commits, two builds) and renders one offline HTML page to review them, each item switchable between side by side and an A/B flip in place. Use when asked to show a before/after of a fix or a change, compare a branch with main, review a redesign or every changed screen in a branch, make a visual diff or regression comparison, or when a review, verification or hand-over needs before/after evidence. Works for any output a project produces (screens, images, rendered audio, video, generated text or reports), not only web pages.
---

# Capture Before After

Capture each item from the **before** version and the **after** version under identical conditions, then render one self-contained page from a manifest. The page lets the reviewer switch every item between side by side and A/B (one slot that swaps in place, and for audio or video keeps the playback position), with one global switch and keyboard flipping.

## The rule that matters

**Before every capture, prove which version each side is serving, and wait only on content that both versions render.** A shot of the wrong build, a stale cache or another user looks exactly like a real change. Record the check per item: the commit or build id read from the running output, or a value only one version has (in the page, the output file or the exported source), plus the user, flags, data and viewport. A wait on an element only the after version has makes the before side time out or capture a half-loaded state.

## Pick the mode

- **Quick** ("show me the before/after of my fix"): one to five items reached from the diff. No coverage section. Default view: A/B.
- **Full** ("compare the whole redesign", "everything this branch changed"): map every changed file to the items that show it, capture all of them, and list what you could not reach. Default view: side by side.

## Workflow

1. **Pin the two versions.** Before is usually the merge base with the default branch; after is the working tree or the branch head. Write both commit ids into the page subtitle. If the user named something else, use that.
2. **Choose the items.** Read the diff. Quick: the outputs the fix changes, plus one nearby output it must leave alone. Full: run `scripts/map-changes.py --list`, write a rules file that groups the files by area, and run it with `--rules` until every file maps to exactly one group. Each group names the item IDs that show it, or why none can.
3. **Make the conditions identical.** Same data, account, flags, locale, window size or device, fonts, sample rate, seed. Freeze motion, clocks and random values. Switch versions without disturbing the user's checkout where you can: export each commit (`git archive <commit> | tar -x -C <dir>`) or use a separate worktree. When the app must run from the checkout, check out the commit and rebuild or restart only what the project needs, then return to the starting branch.
4. **Capture each item from both versions,** with the tool the output needs. Before each capture, run the version check from the rule above. For web states, script each state once and replay it on both versions (`assets/state-prelude.js`). Name files `before/<ID>.<ext>` and `after/<ID>.<ext>`.
5. **Write the manifest** next to the files, without captions yet ([REFERENCE.md](REFERENCE.md) has the format). Then run `scripts/compare.py manifest.json`: it marks identical pairs "No visible change", adds zoom crops of the changed spots, and measures audio levels.
6. **Caption only what you saw.** Look at every pair, and at its zoom crops, before writing its caption. Write a caption that names the visible difference in the user's words. Never describe a difference you only expect from the diff. For audio or anything else you cannot see, caption only the measured values, and say what was not measured. Put anything that looks wrong or inconsistent under "Looks odd", with a crop or a measurement as evidence.
7. **Render and check.** Run `scripts/render-page.py manifest.json page.html`. Open the page in a browser: every item loads, the A/B flip works, and the counts match the manifest. If you can only take a headless screenshot of it, say that the flip was not exercised. Save the page where the project keeps reports that are not committed (ask if there is none), and give the user the path.

## Hand-offs

- Driving a browser: use your set's browser-testing skill and any project wrapper it points to (accounts, sign-in, feature flags, a build marker).
- A change that only shows in motion or over a sequence of steps: a screen recording fits better. If your set has a skill for filming a verification, use it instead of this page.
- This skill makes evidence, not a verdict. A verification or review step that asked for the comparison decides what it proves.

## Revisit when

Only image, audio, video and text items render. Add a new type to the renderer when a real comparison needs one, for example a 3D model or a table of numbers, rather than adding knobs in advance.
