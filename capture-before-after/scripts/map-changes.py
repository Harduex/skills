#!/usr/bin/env python3
"""Map every file a change touches to the screens or outputs that show it.

Usage:
  map-changes.py --repo DIR --base REF [--head REF] [--paths P ...] --list
  map-changes.py --repo DIR --base REF [--head REF] [--paths P ...] --rules RULES.json [--out COVERAGE.json]

--list prints the changed files, to draft the rules from. RULES.json:
  {"groups": [{"name": "Lists and cards", "patterns": ["^src/components/(card|row)"],
               "shown_in": "L01 to L09", "note": "what was not reached, and why"}]}
Patterns are Python regular expressions matched against each path (re.search).

Every changed file must match exactly one group. The script exits 1 and lists the files
that match no group or several, so a coverage claim is never quietly incomplete. The output
is the manifest's "coverage" block (method, groups with their files).
Exit codes: 0 every file mapped once, 1 unmapped or doubly mapped files, 2 git or input error.
"""
import argparse
import json
import re
import subprocess
import sys


def changed_files(repo, base, head, paths):
    cmd = ['git', '-C', repo, 'diff', '--name-only', f'{base}...{head}']
    if paths:
        cmd += ['--', *paths]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode:
        raise RuntimeError(res.stderr.strip() or f'git exited {res.returncode}')
    return [l for l in res.stdout.splitlines() if l.strip()], ' '.join(cmd[3:])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--repo', default='.')
    ap.add_argument('--base', required=True, help='usually the merge base with the default branch')
    ap.add_argument('--head', default='HEAD')
    ap.add_argument('--paths', nargs='*', default=[], help='limit to these paths (for example the UI sources)')
    ap.add_argument('--list', action='store_true', help='only print the changed files')
    ap.add_argument('--rules')
    ap.add_argument('--out')
    args = ap.parse_args()

    try:
        files, diff_cmd = changed_files(args.repo, args.base, args.head, args.paths)
    except RuntimeError as e:
        print(f'git failed: {e}', file=sys.stderr)
        return 2
    if args.list or not args.rules:
        print('\n'.join(files))
        print(f'{len(files)} files ({diff_cmd})', file=sys.stderr)
        return 0

    try:
        with open(args.rules, encoding='utf-8') as f:
            rules = json.load(f)
        groups = [dict(g, _re=[re.compile(p) for p in g['patterns']]) for g in rules['groups']]
    except (OSError, json.JSONDecodeError, KeyError, re.error) as e:
        print(f'bad rules file: {e}', file=sys.stderr)
        return 2

    by_group = {g['name']: [] for g in groups}
    unmatched, doubled = [], []
    for path in files:
        hits = [g['name'] for g in groups if any(r.search(path) for r in g['_re'])]
        if not hits:
            unmatched.append(path)
        elif len(hits) > 1:
            doubled.append((path, hits))
        else:
            by_group[hits[0]].append(path)

    for name, fs in by_group.items():
        print(f'{len(fs):4d}  {name}')
    if unmatched or doubled:
        for p in unmatched:
            print(f'NO GROUP   {p}', file=sys.stderr)
        for p, hits in doubled:
            print(f'SEVERAL    {p}  ->  {", ".join(hits)}', file=sys.stderr)
        print(f'{len(unmatched)} unmapped and {len(doubled)} doubly mapped of {len(files)} files', file=sys.stderr)
        return 1

    coverage = {
        'method': f'Changed files from `git {diff_cmd}`: {len(files)} files. Each file was placed in exactly one group by its path, '
                  'and each group was traced to the screens or outputs that show it.',
        'groups': [{'name': g['name'], 'shown_in': g.get('shown_in', ''), 'note': g.get('note', ''), 'files': by_group[g['name']]} for g in groups],
    }
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            json.dump(coverage, f, indent=1, ensure_ascii=False)
        print(f'{args.out}: all {len(files)} files mapped once')
    else:
        print(json.dumps(coverage, indent=1, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
