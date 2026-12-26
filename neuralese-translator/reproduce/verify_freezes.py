#!/usr/bin/env python3
"""Check every round's freeze (MANIFEST_A*.sha256, A7–A31) against the rebuilt layout.

Run setup_workspace.py first (with --data, and with --models --merge to cover the checkpoints too). Each manifest is read
from the layout, where it was frozen; relative paths in it are relative to its own folder there.

A file that is present with another SHA-256 is a failure. A missing file is a failure too, except files of the checkpoint
folders and merged weights in layout.json when --models/--merge were not run (listed as "not downloaded"). Exit 0 only if
nothing failed.
"""
import glob, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    L = json.load(open(os.path.join(HERE, 'layout.json')))
    root, cache = L['root'], {}
    later_ok = {os.path.join(root, a['to']) for a in L['assets'] if a['group'] == 'models'}
    later_ok |= {os.path.join(root, m['dir'], f) for m in L['merges'] for f in m['outputs']}

    def sha(p):
        if p not in cache:
            h = hashlib.sha256()
            with open(p, 'rb') as f:
                for b in iter(lambda: f.read(1 << 24), b''):
                    h.update(b)
            cache[p] = h.hexdigest()
        return cache[p]

    mans = [m for w in L['dirs'] for m in glob.glob(os.path.join(root, w, 'MANIFEST_A*.sha256'))]
    if not mans:
        sys.exit(f'no manifests under {root}; run setup_workspace.py first')
    mans.sort(key=lambda m: (int(re.search(r'_A(\d+)', m).group(1)), m))
    failed = files = 0
    skipped = set()
    for m in mans:
        ok, changed, missing, later = 0, [], [], []
        for line in open(m):
            if not line.strip():
                continue
            digest, p = line.split(None, 1)
            p = p.strip().lstrip('*')
            p = p if os.path.isabs(p) else os.path.join(os.path.dirname(m), p)
            files += 1
            if not os.path.exists(p):
                (later if os.path.normpath(p) in later_ok else missing).append(p)
            elif sha(p) == digest:
                ok += 1
            else:
                changed.append(p)
        skipped.update(later)
        bad = changed or missing
        failed += bool(bad)
        tail = ''.join([f'  CHANGED {" ".join(changed)}' if changed else '', f'  MISSING {" ".join(missing)}' if missing else '',
                        f'  ({len(later)} checkpoint files not downloaded)' if later else ''])
        print(f"{'FAILED' if bad else 'ok':<7}{os.path.relpath(m, root):42} {ok:3} match{tail}")
    print(f'{len(mans) - failed} of {len(mans)} manifests verified ({files} entries)'
          + (f'; {len(skipped)} checkpoint files not downloaded (setup_workspace.py --models --merge checks them)' if skipped else ''))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
