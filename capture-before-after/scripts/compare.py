#!/usr/bin/env python3
"""Measure what changed in each before/after pair of a manifest, and write it back.

Usage: compare.py MANIFEST.json [--zooms N]

  image  share of pixels that changed, and up to N lossless zoom crops of the changed spots
         (written next to the manifest under zooms/); needs Pillow
  text   lines added and removed
  audio  length, peak and RMS level of each side, measured from PCM WAV files
  video  not measured; compare a few frames as images instead

A pair whose pixels or lines are identical gets "same": true, which the page shows as
"No visible change", so nobody has to invent a caption for it.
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
# Under 0.1% of pixels changed reads as "no visible change" (a cursor blink or one glyph's edge).
SAME_SHARE = 0.001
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


def compare_image(item, base, zoom_limit):
    if Image is None:
        return {'note': 'not measured: Pillow is not installed'}
    a = Image.open(item['_before']).convert('RGB')
    b = Image.open(item['_after']).convert('RGB')
    if a.size != b.size:
        return {'note': f'sizes differ ({a.size[0]}x{a.size[1]} vs {b.size[0]}x{b.size[1]}), not measured'}
    mask = changed_mask(a, b)
    share = mask.histogram()[255] / (a.size[0] * a.size[1])
    metrics = {'changed': round(share, 5)}
    if share < SAME_SHARE:
        metrics['same'] = True
        item.pop('zooms', None)
        return metrics
    if zoom_limit and share < 0.6:
        boxes = regions(mask, zoom_limit)
        whole = a.size[0] * a.size[1]
        zooms = []
        out_dir = os.path.join(base, 'zooms')
        os.makedirs(out_dir, exist_ok=True)
        for k, box in enumerate(boxes):
            if (box[2] - box[0]) * (box[3] - box[1]) > 0.5 * whole:
                continue
            pair = {}
            for side, img in (('before', a), ('after', b)):
                rel = os.path.join('zooms', f'{item["id"]}-{k + 1}-{side}.png')
                img.crop(box).save(os.path.join(base, rel))
                pair[side] = rel
            zooms.append({'box': box, **pair})
        if zooms:
            item['zooms'] = zooms
        metrics['regions'] = boxes
    return metrics


def compare_text(item):
    def read(p):
        with open(p, encoding='utf-8', errors='replace') as f:
            return f.read().splitlines()
    a, b = read(item['_before']), read(item['_after'])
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


def compare_audio(item):
    if not (item['_before'].lower().endswith('.wav') and item['_after'].lower().endswith('.wav')):
        return {'note': 'not measured: levels are read from WAV files only'}
    try:
        da, pa, ra = wav_levels(item['_before'])
        db_, pb, rb = wav_levels(item['_after'])
    except (wave.Error, ValueError) as e:
        return {'note': f'not measured: {e}'}
    return {'duration_s': [round(da, 3), round(db_, 3)], 'peak_dbfs': [pa, pb], 'rms_dbfs': [ra, rb]}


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
    missing, counts = [], {}
    for it in m.get('items', []):
        for side in ('before', 'after'):
            rel = it.get(side, '')
            p = rel if os.path.isabs(rel) else os.path.join(base, rel)
            if not os.path.isfile(p):
                missing.append(f'{it.get("id")}: {side} {rel}')
            it['_' + side] = p
    if missing:
        print('missing files (nothing written):', file=sys.stderr)
        for line in missing:
            print('  ' + line, file=sys.stderr)
        return 2
    for it in m['items']:
        t = it.get('type', 'image')
        if t == 'image':
            it['metrics'] = compare_image(it, base, args.zooms)
        elif t == 'text':
            it['metrics'] = compare_text(it)
        elif t == 'audio':
            it['metrics'] = compare_audio(it)
        else:
            it['metrics'] = {'note': 'not measured: compare a few frames as images'}
        state = 'same' if it['metrics'].get('same') else 'changed' if 'note' not in it['metrics'] else 'not measured'
        counts[state] = counts.get(state, 0) + 1
        it.pop('_before')
        it.pop('_after')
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
