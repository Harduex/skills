#!/usr/bin/env python3
"""Render a before/after manifest into one self-contained, offline HTML page.

Usage: render-page.py MANIFEST.json OUT.html [--max-mib N] [--template PAGE.html]

Every file the manifest names is embedded as a data URI, so the page works when moved,
mailed or opened without a network. Paths in the manifest are relative to the manifest.
A comparison names its files as "before" and "after", or as a "views" list of any length
(a design reference, a third build, one annotated crop).
Images are re-encoded as WebP (quality 85) when Pillow is installed, which keeps a page of
a hundred full-screen pairs near 13 MiB. Zooms and evidence, and any unit marked
"lossless": true, are embedded as lossless WebP, so their pixels stay exact.
Without Pillow the original bytes are embedded.
Exit codes: 0 rendered, 1 bad input, 2 files missing.
"""
import argparse
import base64
import difflib
import io
import json
import mimetypes
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', 'assets', 'page.template.html')
TYPES = {'image', 'audio', 'video', 'text'}
# Quality 85 keeps UI text and thin borders crisp while cutting full-screen PNGs to ~25 KiB.
WEBP_QUALITY = 85

try:
    from PIL import Image
except ImportError:
    Image = None

for ext, mime in (('.webp', 'image/webp'), ('.flac', 'audio/flac'), ('.m4a', 'audio/mp4'), ('.opus', 'audio/ogg'), ('.webm', 'video/webm')):
    mimetypes.add_type(mime, ext)


def data_uri(path, lossless):
    mime = mimetypes.guess_type(path)[0] or 'application/octet-stream'
    if Image is not None and mime.startswith('image/') and mime != 'image/svg+xml':
        img = Image.open(path)
        img = img.convert('RGBA' if img.mode in ('RGBA', 'LA', 'P') else 'RGB')
        buf = io.BytesIO()
        if lossless:
            img.save(buf, 'WEBP', lossless=True, method=6)
        else:
            img.save(buf, 'WEBP', quality=WEBP_QUALITY, method=6)
        mime = 'image/webp'
        raw = buf.getvalue()
    else:
        with open(path, 'rb') as f:
            raw = f.read()
    return f'data:{mime};base64,{base64.b64encode(raw).decode()}'


def read_lines(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        return f.read().splitlines()


def text_sides(before_path, after_path):
    """Return per-side line lists marked ' ', '-' or '+', so the page can shade changed lines."""
    a, b = read_lines(before_path), read_lines(after_path)
    left, right = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal':
            left += [[' ', l] for l in a[i1:i2]]
            right += [[' ', l] for l in b[j1:j2]]
        else:
            left += [['-', l] for l in a[i1:i2]]
            right += [['+', l] for l in b[j1:j2]]
    return left, right


class Embedder:
    def __init__(self, base_dir):
        self.base = base_dir
        self.missing = []

    def path(self, rel):
        p = rel if os.path.isabs(rel) else os.path.join(self.base, rel)
        if not os.path.isfile(p):
            self.missing.append(rel)
            return None
        return p

    def unit(self, unit, where):
        """Embed one comparison in place: {type, before, after} or {type, views: [{label, src}]}.

        Returns False when a file is missing.
        """
        t = unit.get('type', 'image')
        if t not in TYPES:
            raise ValueError(f'{where}: type must be one of {sorted(TYPES)}, got {t!r}')
        unit['type'] = t
        lossless = bool(unit.get('lossless'))
        views = unit.get('views')
        if views is None:
            b, a = self.path(unit.get('before', '')), self.path(unit.get('after', ''))
            if not (b and a):
                return False
            if t == 'text':
                unit['before'], unit['after'] = text_sides(b, a)
            else:
                unit['before'], unit['after'] = data_uri(b, lossless), data_uri(a, lossless)
            return True
        if not isinstance(views, list) or not views or not all(isinstance(v, dict) and v.get('src') for v in views):
            raise ValueError(f'{where}: "views" must be a non-empty list of {{"label", "src"}} objects')
        paths = [self.path(v['src']) for v in views]
        if not all(paths):
            return False
        if t == 'text':
            pick = unit.get('compare', [0, 1] if len(views) == 2 else None)
            if pick is not None and (len(pick) != 2 or not all(isinstance(i, int) and 0 <= i < len(views) for i in pick)):
                raise ValueError(f'{where}: "compare" must name two view indexes, got {pick!r}')
            for v, p in zip(views, paths):
                v['src'] = [[' ', line] for line in read_lines(p)]
            # Only the two compared views get their changed lines shaded.
            if pick:
                views[pick[0]]['src'], views[pick[1]]['src'] = text_sides(paths[pick[0]], paths[pick[1]])
        else:
            for v, p in zip(views, paths):
                v['src'] = data_uri(p, lossless or bool(v.get('lossless')))
        return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('manifest')
    ap.add_argument('out')
    ap.add_argument('--max-mib', type=float, default=60, help='warn when the page is larger than this (default 60)')
    ap.add_argument('--template', default=TEMPLATE,
                    help='page to fill instead of the bundled one; it must contain /*__PAYLOAD__*/')
    args = ap.parse_args()

    try:
        with open(args.manifest, encoding='utf-8') as f:
            m = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f'cannot read manifest: {e}', file=sys.stderr)
        return 1
    if not isinstance(m.get('items'), list) or not m['items']:
        print('manifest needs a non-empty "items" list', file=sys.stderr)
        return 1

    emb = Embedder(os.path.dirname(os.path.abspath(args.manifest)))
    seen = set()
    try:
        for it in m['items']:
            iid = it.get('id')
            if not iid or iid in seen:
                raise ValueError(f'every item needs a unique "id" (problem at {iid!r})')
            seen.add(iid)
            emb.unit(it, iid)
            for k, z in enumerate(it.get('zooms', [])):
                z['type'] = 'image'
                z.setdefault('lossless', True)
                emb.unit(z, f'{iid} zoom {k}')
        for o in m.get('odd', []):
            for k, ev in enumerate(o.get('evidence', [])):
                ev.setdefault('lossless', True)
                emb.unit(ev, f'{o.get("id")} evidence {k}')
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    if emb.missing:
        print('missing files (nothing written):', file=sys.stderr)
        for p in emb.missing:
            print('  ' + p, file=sys.stderr)
        return 2

    try:
        with open(args.template, encoding='utf-8') as f:
            template = f.read()
    except OSError as e:
        print(f'cannot read template: {e}', file=sys.stderr)
        return 1
    if '/*__PAYLOAD__*/' not in template:
        print(f'{args.template} has no /*__PAYLOAD__*/ marker, so the manifest has nowhere to go', file=sys.stderr)
        return 1
    # "</" inside the JSON would end the script element early.
    payload = json.dumps(m, ensure_ascii=False).replace('</', '<\\/')
    page = template.replace('/*__PAYLOAD__*/', payload, 1)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, 'w', encoding='utf-8') as f:
        f.write(page)
    mib = len(page.encode()) / 1024 / 1024
    print(f'{args.out}: {len(m["items"])} items, {mib:.1f} MiB')
    if Image is None:
        print('note: Pillow is not installed, so images were embedded as they are (larger page)')
    if mib > args.max_mib:
        print(f'warning: page is over {args.max_mib} MiB; crop, scale or split the items')
    return 0


if __name__ == '__main__':
    sys.exit(main())
