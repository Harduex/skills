#!/usr/bin/env python3
"""Measure what changed in each before/after pair of a manifest, and write it back.

Usage: compare.py MANIFEST.json [--zooms N]

  image  share of pixels that changed, and up to N lossless zoom crops of the changed spots
         (written next to the manifest under zooms/); needs Pillow
  text   lines added and removed
  audio  length, peak and RMS level of each side, measured from PCM WAV files
  video  not measured; compare a few frames as images instead

A pair whose lines are identical, or whose shots differ in fewer than NOISE_PIXELS pixels,
gets "same": true, which the page shows as "No visible change", so nobody has to invent a
caption for it. A pair with more changed pixels stays "changed" and gets a zoom crop, however small its share of the
shot, because a recoloured icon covers only a few dozen pixels.
An item measures its "before" and "after" files, or the two of its "views" that "compare"
names by index ([0, 1] when it has exactly two views).
The manifest is updated in place, because its file paths are relative to where it lives.
Exit codes: 0 done, 1 bad input, 2 files missing.
"""
import argparse
import array
import difflib
import json
import math
import os
import sys
import wave

try:
    from PIL import Image, ImageChops
except ImportError:
    Image = None

# A channel difference of 8/255 or less is compression and anti-aliasing noise nobody can see;
# 9 already catches a real token change such as #EDEDED to #F6F6F6.
PIXEL_NOISE = 8
# One to three changed pixels is antialiasing at an edge, which differs between runs of the
# same build; a recoloured 16 px icon already changes dozens.
NOISE_PIXELS = 4
# A zoom crop of a region larger than a quarter of the shot shows nothing the full shot does
# not, and at twice its size it mostly adds bytes to the page.
ZOOM_MAX_SHARE = 0.25
# Changed spots are found on a 40 px grid; a cell counts when at least 4% of it changed.
CELL = 40
CELL_SHARE = 0.04
PAD = 16


def changed_mask(a, b):
    diff = ImageChops.difference(a, b)
    r, g, bl = diff.split()[:3]
    peak = ImageChops.lighter(ImageChops.lighter(r, g), bl)
    return peak.point(lambda v: 255 if v > PIXEL_NOISE else 0)


def regions(mask, limit):
    w, h = mask.size
    cells = set()
    for y in range(0, h, CELL):
        for x in range(0, w, CELL):
            box = mask.crop((x, y, min(x + CELL, w), min(y + CELL, h)))
            area = box.size[0] * box.size[1]
            if area and box.histogram()[255] / area >= CELL_SHARE:
                cells.add((x // CELL, y // CELL))
    groups, todo = [], set(cells)
    while todo:
        stack = [todo.pop()]
        group = []
        while stack:
            cx, cy = stack.pop()
            group.append((cx, cy))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (cx + dx, cy + dy)
                    if n in todo:
                        todo.remove(n)
                        stack.append(n)
        groups.append(group)
    boxes = []
    # Keep the largest spots, then list them in reading order (top to bottom, left to right).
    for g in sorted(sorted(groups, key=len, reverse=True)[:limit], key=lambda g: (min(c[1] for c in g), min(c[0] for c in g))):
        xs = [c[0] for c in g]
        ys = [c[1] for c in g]
        boxes.append([max(0, min(xs) * CELL - PAD), max(0, min(ys) * CELL - PAD),
                      min(w, (max(xs) + 1) * CELL + PAD), min(h, (max(ys) + 1) * CELL + PAD)])
    return boxes


def padded_bbox(mask):
    x0, y0, x1, y1 = mask.getbbox()
    w, h = mask.size
    return [max(0, x0 - PAD), max(0, y0 - PAD), min(w, x1 + PAD), min(h, y1 + PAD)]


def zoom_unit(item, k, box, sides):
    """Crop both compared sides to box, in the same shape as the item: before/after or views."""
    cropped = []
    for key, label, img in sides:
        rel = os.path.join('zooms', f'{item["id"]}-{k + 1}-{key}.png')
        img.crop(box).save(os.path.join(item['_base'], rel))
        cropped.append((key, label, rel))
    if 'views' in item:
        # A view key is "v<index>"; the crop keeps that view's label and tone.
        return {'box': box, 'views': [{**item['views'][int(key[1:])], 'src': rel} for key, _, rel in cropped]}
    return {'box': box, **{key: rel for key, _, rel in cropped}}


def compare_image(item, sides, zoom_limit):
    if Image is None:
        return {'note': 'not measured: Pillow is not installed'}
    (ka, la, pa), (kb, lb, pb) = sides
    a = Image.open(pa).convert('RGB')
    b = Image.open(pb).convert('RGB')
    if a.size != b.size:
        return {'note': f'sizes differ ({a.size[0]}x{a.size[1]} vs {b.size[0]}x{b.size[1]}), not measured'}
    mask = changed_mask(a, b)
    whole = a.size[0] * a.size[1]
    changed_pixels = mask.histogram()[255]
    share = changed_pixels / whole
    metrics = {'changed': round(share, 6)}
    item.pop('zooms', None)
    if changed_pixels < NOISE_PIXELS:
        metrics['same'] = True
        return metrics
    if zoom_limit and share < 0.6:
        boxes = regions(mask, zoom_limit) or [padded_bbox(mask)]
        boxes = [bx for bx in boxes if (bx[2] - bx[0]) * (bx[3] - bx[1]) <= ZOOM_MAX_SHARE * whole]
        os.makedirs(os.path.join(item['_base'], 'zooms'), exist_ok=True)
        zooms = [zoom_unit(item, k, box, ((ka, la, a), (kb, lb, b))) for k, box in enumerate(boxes)]
        if zooms:
            item['zooms'] = zooms
        metrics['regions'] = boxes
    return metrics


def compare_text(sides):
    def read(p):
        with open(p, encoding='utf-8', errors='replace') as f:
            return f.read().splitlines()
    a, b = read(sides[0][2]), read(sides[1][2])
    added = removed = 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != 'equal':
            removed += i2 - i1
            added += j2 - j1
    metrics = {'added': added, 'removed': removed}
    if not (added or removed):
        metrics['same'] = True
    return metrics


def wav_levels(path):
    with wave.open(path, 'rb') as w:
        width, channels, rate, n = w.getsampwidth(), w.getnchannels(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if width == 1:
        samples = [s - 128 for s in raw]
        full = 128
    elif width in (2, 4):
        samples = array.array('h' if width == 2 else 'i', raw)
        if sys.byteorder == 'big':
            samples.byteswap()
        full = 2 ** (8 * width - 1)
    elif width == 3:
        samples = [int.from_bytes(raw[i:i + 3], 'little', signed=True) for i in range(0, len(raw), 3)]
        full = 2 ** 23
    else:
        raise ValueError(f'unsupported sample width {width}')
    peak = max((abs(s) for s in samples), default=0) / full
    rms = math.sqrt(sum(s * s for s in samples) / max(len(samples), 1)) / full

    def db(v):
        return round(20 * math.log10(v), 2) if v > 0 else -120.0
    return n / rate, db(peak), db(rms)


def compare_audio(sides):
    pa_, pb_ = sides[0][2], sides[1][2]
    if not (pa_.lower().endswith('.wav') and pb_.lower().endswith('.wav')):
        return {'note': 'not measured: levels are read from WAV files only'}
    try:
        da, pa, ra = wav_levels(pa_)
        db_, pb, rb = wav_levels(pb_)
    except (wave.Error, ValueError) as e:
        return {'note': f'not measured: {e}'}
    return {'duration_s': [round(da, 3), round(db_, 3)], 'peak_dbfs': [pa, pb], 'rms_dbfs': [ra, rb]}


def compared_sides(item):
    """Return the two sides to measure as [(key, label, path), (key, label, path)], or None.

    None means the item has a "views" list with more or fewer than two entries and no "compare".
    """
    views = item.get('views')
    if views is None:
        return [('before', 'before', item.get('before', '')), ('after', 'after', item.get('after', ''))]
    pick = item.get('compare', [0, 1] if len(views) == 2 else None)
    if pick is None:
        return None
    if len(pick) != 2 or not all(isinstance(i, int) and 0 <= i < len(views) for i in pick):
        raise ValueError(f'{item.get("id")}: "compare" must name two view indexes, got {pick!r}')
    return [(f'v{i}', views[i].get('label', f'view {i}'), views[i].get('src', '')) for i in pick]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('manifest')
    ap.add_argument('--zooms', type=int, default=3, help='zoom crops per image pair (default 3, 0 for none)')
    args = ap.parse_args()
    try:
        with open(args.manifest, encoding='utf-8') as f:
            m = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f'cannot read manifest: {e}', file=sys.stderr)
        return 1
    base = os.path.dirname(os.path.abspath(args.manifest))
    missing, counts, plans = [], {}, []
    for it in m.get('items', []):
        try:
            sides = compared_sides(it)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1
        resolved = []
        for key, label, rel in sides or []:
            p = rel if os.path.isabs(rel) else os.path.join(base, rel)
            if not os.path.isfile(p):
                missing.append(f'{it.get("id")}: {key} {rel}')
            resolved.append((key, label, p))
        plans.append((it, resolved if sides else None))
    if missing:
        print('missing files (nothing written):', file=sys.stderr)
        for line in missing:
            print('  ' + line, file=sys.stderr)
        return 2
    for it, sides in plans:
        t = it.get('type', 'image')
        it['_base'] = base
        if sides is None:
            it['metrics'] = {'note': 'not measured: set "compare" to the two views to measure'}
        elif t == 'image':
            it['metrics'] = compare_image(it, sides, args.zooms)
        elif t == 'text':
            it['metrics'] = compare_text(sides)
        elif t == 'audio':
            it['metrics'] = compare_audio(sides)
        else:
            it['metrics'] = {'note': 'not measured: compare a few frames as images'}
        it.pop('_base')
        state = 'same' if it['metrics'].get('same') else 'changed' if 'note' not in it['metrics'] else 'not measured'
        counts[state] = counts.get(state, 0) + 1
    out = args.manifest
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(m, f, indent=1, ensure_ascii=False)
    print(f'{out}: ' + ', '.join(f'{v} {k}' for k, v in sorted(counts.items())))
    for it in m['items']:
        if it['metrics'].get('same'):
            print(f'  {it["id"]}: no visible change')
    return 0


if __name__ == '__main__':
    sys.exit(main())
