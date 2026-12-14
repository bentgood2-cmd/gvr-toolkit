"""Check every round's manifest and report, per manifest, which files still match their frozen SHA-256.
Exit 1 if the final manifest (highest-numbered) has any mismatch or missing file. Earlier manifests may legitimately
report files that a later, documented amendment changed (see docs/REPRODUCIBILITY.md)."""
import hashlib, glob, os, re, sys

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()

def order(m):
    n = re.search(r'MANIFEST(?:_A(\d+))?\.sha256$', m)
    return -1 if n is None or n.group(1) is None else int(n.group(1))

mans = sorted([m for m in glob.glob('MANIFEST*.sha256') if not m.endswith('_pre.sha256')], key=order)
final_bad = 0
for m in mans:
    ok, changed, missing = 0, [], []
    for line in open(m):
        digest, path = line.split(None, 1); path = path.strip().lstrip('*')
        if not os.path.exists(path): missing.append(path)
        elif sha(path) == digest: ok += 1
        else: changed.append(path)
    print(f'{m}: {ok} match, {len(changed)} changed {changed or ""}, {len(missing)} missing {missing or ""}')
    if m == mans[-1]: final_bad = len(changed) + len(missing)
pre = sorted(glob.glob('MANIFEST*_pre.sha256'))
for m in pre:
    bad = [l.split(None, 1)[1].strip() for l in open(m) if sha(l.split(None, 1)[1].strip()) != l.split()[0]]
    print(f'{m} (pre-registration freeze): {"all match" if not bad else "changed: " + str(bad)}')
sys.exit(1 if final_bad else 0)
