# Capture Before After: Reference

- [Manifest format](#manifest-format)
- [Going beyond the default page](#going-beyond-the-default-page)
- [Capturing by output type](#capturing-by-output-type)
- [Pitfalls that fake a change](#pitfalls-that-fake-a-change)
- [Mapping changed files (full mode)](#mapping-changed-files-full-mode)
- [Scripts](#scripts)

## Manifest format

One JSON file, saved next to the captured files. Paths are relative to it. `examples/sample.json` is a working text example.

```json
{
 "title": "Save button fix: before and after",
 "subtitle": "Before: main at 1a2b3c4. After: fix-save at 5d6e7f8. Same account, data and 1280x800 window.",
 "before_label": "Before (main)", "after_label": "After (fix-save)",
 "areas": [{"id": "notes", "title": "Notes list"}],
 "items": [
  {"id": "N01", "area": "notes", "title": "List with three notes", "type": "image",
   "before": "before/N01.png", "after": "after/N01.png",
   "caption": "The Save buttons turn dark blue with white text, and read Save instead of Sav."},
  {"id": "N02", "area": "notes", "title": "Empty list, against the design", "type": "image",
   "views": [{"label": "Before (main)", "src": "before/N02.png", "tone": "before"},
             {"label": "After (fix-save)", "src": "after/N02.png", "tone": "after"},
             {"label": "Design", "src": "design/N02.png"}],
   "compare": [0, 1], "caption": "The empty state now matches the design, apart from the icon size."},
  {"id": "A01", "area": "sounds", "title": "Notification chime", "type": "audio",
   "before": "before/A01.wav", "after": "after/A01.wav", "caption": "Lower, softer and quieter."}
 ],
 "odd": [{"id": "O1", "title": "The Discard button also turned blue", "detail": "It shares the Save style.",
          "items": ["N03"], "evidence": [{"label": "Discard button", "type": "image", "before": "evidence/discard-before.png", "after": "evidence/discard-after.png"}]}],
 "coverage": {"method": "…", "groups": [], "not_reached": ["The error dialog: needs a failing server"],
              "dropped": [{"id": "N05", "why": "Both versions show the same sign-in page"}]},
 "warnings": []
}
```

| Field | Meaning |
|---|---|
| `title`, `subtitle` | The page heading, and the line under it that names both versions and the shared conditions. |
| `before_label`, `after_label` | Labels for `before` and `after`. A `views` list carries its own labels instead. |
| `default_view` | `sbs` (the default) shows every version side by side. `flip` shows one version at a time in the same slot, which reveals a shift of a few pixels; `ab` is an older name for it. One at a time opens on the after version, or on the second view `compare` names. |
| `items[].type` | `image`, `audio`, `video` or `text`. Default `image`. |
| `views` | On an item or a piece of evidence, instead of `before` and `after`: a list of any length of `{"label", "src", "tone"}`. Use it for a design reference, a third build, a series of states, or one image on its own. `tone` is `before` or `after` and colours the label. |
| `items[].compare` | The two `views` indexes that `compare.py` measures. Defaults to `[0, 1]` when the item has exactly two views. With any other count and no `compare`, the item shows but is not measured. To measure a second pair, such as after against the design, add a second item. |
| `items[].id` | Unique and stable (`N01`), so the reviewer can reply by ID. |
| `items[].narrow` | Shows the pair at phone width. |
| `scale` | On an item or a piece of evidence: shows images at that many times their size, for small crops. Zoom crops already show at 2x. |
| `lossless` | On an item, a view or a piece of evidence: embeds the image as lossless WebP instead of quality 85, for exact colours. Zooms and evidence are lossless by default. |
| `items[].zooms`, `metrics` | Written by `compare.py`. Leave them out when you write the manifest. |
| `odd` | Optional. Anything that looks wrong or inconsistent. Each entry has an `id`, a `title`, a `detail`, the `items` it shows in, and `evidence`: comparisons with a `label`, shaped like an item. Put hand-made crops outside `zooms/`, which `compare.py` writes. |
| `areas` | Optional. Groups the items into sections, in this order. |
| `coverage` | Optional, full mode only. `groups` comes from `map-changes.py --out`. |
| `warnings` | Optional. Shown at the top, for example "the after build failed to load fonts". |

## Going beyond the default page

The manifest and the bundled page are a starting point. Shape the page around what the reviewer has to judge:

- **More than two versions.** Put the design, a third build, or each step of a flow into `views`. Side by side shows them all in one row; one at a time cycles through them.
- **One image.** Evidence with a single view shows that image alone, for example an annotated crop or a measurement chart.
- **A different layout.** Copy `assets/page.template.html`, change it, and render with `--template your-page.html`. The copy must keep the `/*__PAYLOAD__*/` marker, and it receives the manifest after embedding.
- **A different tool.** When the comparison does not fit a page of images, such as an interactive 3D model or a table of numbers, build what fits. The rule in SKILL.md and "caption only what you saw" still apply.

## Capturing by output type

The renderer does not care how a file was made. Capture each output with whatever produces it in the project.

- **Web pages and app screens.** Script each state once and replay the same script on both versions. Freeze motion (`noMotion()` in `assets/state-prelude.js`), hide toasts and dev overlays, and return the version marker from the script. When you also film the flow, take each still as a screenshot of the same step at a device scale factor of 2. Never cut stills from the recording: screen recorders compress hard, and small text turns to blocks. Use the browser tool's device emulation for phone sizes, not a resized window. A headless browser works for pages that need no sign-in: `google-chrome --headless=new --window-size=1280,800 --screenshot=out.png URL`, and `--dump-dom URL | grep -c '<marker>'` checks which version it served.
- **Native or desktop apps.** Use the platform's screenshot tool on a window of a fixed size, or the app's own test harness.
- **Rendered images, charts, PDFs, documents.** Render both versions with the same input and settings. Turn each PDF page into an image item.
- **Audio.** Render both versions with the same input, seed, sample rate and length. Save WAV, so `compare.py` can measure length, peak and RMS level. Never normalise the loudness: a level change may be the change. If the change targets something `compare.py` does not measure, such as pitch, tempo or attack, measure it with a short script and put the numbers in the caption.
- **Video and animation.** When the project's output is itself a video, use the same input, length and frame rate. Add a few frames at the same timestamps as image items, so the still details can be compared and measured.
- **Command output, logs, generated code or reports.** Run both versions with the same environment (`COLUMNS`, `LANG`, `TZ`, `NO_COLOR`, the same input files) and save the output as text items.

## Pitfalls that fake a change

Each of these produced a false difference in a real run.

- **Persisted view state.** One side was in list view and the other in grid view, because the choice was stored in the browser. Set every view toggle, sort and filter inside the state script.
- **A timed effect after load.** An automatic highlight that runs for a few seconds after the page opens was captured on one side only. Wait until the effect has ended on both sides, for example until the control it disables is enabled again.
- **State lost on navigation.** A cookie was set, then a navigation in the same script dropped it. Read back what you set before you capture.
- **A different user, plan or feature flag.** Pin the account and flags, and prove them on each side, for example from the session or a settings endpoint.
- **A state that does not exist.** A page that returns "not found" for guests by design is not a before/after. Drop the item and list it under `dropped` with the reason.
- **Account-level markers.** "New" badges and unread dots depend on what the account has already seen. Note them as account state, not as part of the change.
- **Lossy colours.** WebP shifts colours slightly. Read colours from the original PNG, and mark colour evidence `lossless`.
- **Unchecked claims from helpers.** A subagent's or tool's list of differences is a lead. Confirm each one in a crop before it goes on the page.

## Mapping changed files (full mode)

```bash
scripts/map-changes.py --repo . --base "$(git merge-base origin/main HEAD)" --list
scripts/map-changes.py --repo . --base "$(git merge-base origin/main HEAD)" --rules rules.json --out coverage.json
```

`rules.json` groups the files by path pattern, and each group says where it shows:

```json
{"groups": [
 {"name": "Lists and cards", "patterns": ["^src/components/(list|card)"], "shown_in": "L01 to L09"},
 {"name": "Styles and tokens", "patterns": ["\\.css$", "^src/theme/"], "shown_in": "Every item"},
 {"name": "Not visible", "patterns": ["^tests/", "\\.md$"], "note": "Tests and docs do not render"}
]}
```

The script exits 1 and lists every file that matches no group or more than one. Fix the rules until it passes, then paste `coverage.json` into the manifest's `coverage.groups` and `method`. Each group whose files no item shows goes into `coverage.not_reached`, with the reason.

## Scripts

All three are Python 3 standard library. Pillow is optional: without it, images are not measured and are embedded unconverted.

| Script | Does | Exit codes |
|---|---|---|
| `scripts/map-changes.py` | Lists changed files, or maps them to groups and fails on gaps | 0 ok, 1 gaps, 2 git or input error |
| `scripts/compare.py` | Changed pixel share, zoom crops (`--zooms N`, default 3, 0 for none), text line counts, audio levels; updates the manifest in place | 0 ok, 1 bad input, 2 missing files |
| `scripts/render-page.py` | Embeds every file and writes one offline page (`--template` for your own layout); warns over 60 MiB | 0 ok, 1 bad input, 2 missing files |

`compare.py` thresholds: a channel difference of up to 8 out of 255 counts as noise, and a pair with fewer than 4 changed pixels shows "No visible change". A larger change keeps its measured share, shown as "Under 0.1% of pixels changed" when it is that small, and gets a zoom crop. A changed region larger than a quarter of the shot gets no crop, because the full shot already shows it. Both measured images must have the same size.
