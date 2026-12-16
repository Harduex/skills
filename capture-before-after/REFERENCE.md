# Capture Before After: Reference

- [Manifest format](#manifest-format)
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
 "default_view": "ab",
 "areas": [{"id": "notes", "title": "Notes list"}],
 "items": [
  {"id": "N01", "area": "notes", "title": "List with three notes", "type": "image",
   "before": "before/N01.png", "after": "after/N01.png",
   "caption": "The Save buttons turn dark blue with white text, and read Save instead of Sav."},
  {"id": "A01", "area": "sounds", "title": "Notification chime", "type": "audio",
   "before": "before/A01.wav", "after": "after/A01.wav", "caption": "Lower, softer and quieter."}
 ],
 "odd": [{"id": "O1", "title": "The Discard button also turned blue", "detail": "It shares the Save style.",
          "items": ["N03"], "evidence": [{"label": "Discard button", "type": "image", "before": "zooms/d-b.png", "after": "zooms/d-a.png"}]}],
 "coverage": {"method": "…", "groups": [], "not_reached": ["The error dialog: needs a failing server"],
              "dropped": [{"id": "N05", "why": "Both versions show the same sign-in page"}]},
 "warnings": []
}
```

| Field | Meaning |
|---|---|
| `default_view` | `ab` or `sbs`. Quick mode uses `ab`, full mode `sbs`. |
| `items[].type` | `image`, `audio`, `video` or `text`. Default `image`. |
| `items[].id` | Unique and stable (`N01`), so the reviewer can reply by ID. |
| `items[].narrow` | Shows the pair at phone width. |
| `scale` | On an item or a piece of evidence: shows images at that many times their size, for small crops. Zoom crops already show at 2x. |
| `items[].lossless` | Embeds the image as PNG instead of WebP, for exact colours. Zooms and evidence are lossless by default. |
| `items[].zooms`, `metrics` | Written by `compare.py`. Leave them out when you write the manifest. |
| `odd` | Optional. Anything that looks wrong or inconsistent, each with crops or measurements as evidence. |
| `areas` | Optional. Groups the items into sections, in this order. |
| `coverage` | Optional, full mode only. `groups` comes from `map-changes.py --out`. |
| `warnings` | Optional. Shown at the top, for example "the after build failed to load fonts". |

## Capturing by output type

The renderer does not care how a file was made. Capture each output with whatever produces it in the project.

- **Web pages and app screens.** Script each state once and replay the same script on both versions. Freeze motion (`noMotion()` in `assets/state-prelude.js`), hide toasts and dev overlays, and return the version marker from the script. Use the browser tool's device emulation for phone sizes, not a resized window. A headless browser works for pages that need no sign-in: `google-chrome --headless=new --window-size=1280,800 --screenshot=out.png URL`, and `--dump-dom URL | grep -c '<marker>'` checks which version it served.
- **Native or desktop apps.** Use the platform's screenshot tool on a window of a fixed size, or the app's own test harness.
- **Rendered images, charts, PDFs, documents.** Render both versions with the same input and settings. Turn each PDF page into an image item.
- **Audio.** Render both versions with the same input, seed, sample rate and length. Save WAV, so `compare.py` can measure length, peak and RMS level. Never normalise the loudness: a level change may be the change. If the change targets something `compare.py` does not measure, such as pitch, tempo or attack, measure it with a short script and put the numbers in the caption.
- **Video and animation.** Same input, length and frame rate. Add a few frames at the same timestamps as image items, so the still details can be compared and measured.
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
| `scripts/compare.py` | Changed pixel share, zoom crops, text line counts, audio levels; updates the manifest in place | 0 ok, 1 bad input, 2 missing files |
| `scripts/render-page.py` | Embeds every file and writes one offline page; warns over 60 MiB | 0 ok, 1 bad input, 2 missing files |

`compare.py` thresholds: a channel difference of up to 8 out of 255 counts as noise, and a pair with under 0.1% of its pixels changed shows "No visible change". Both versions of an image must have the same size to be measured.
