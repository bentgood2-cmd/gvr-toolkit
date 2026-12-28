#!/usr/bin/env python3
"""Rebuild the workspace layout that the neuralese-translator scripts were run in.

The round scripts were frozen (hashed) with absolute paths under /home/claude, so they are not edited. Instead this script
recreates that layout from the repository, as copies, so that re-running an analysis can never overwrite a published result.

  setup_workspace.py                 copy the repository's round folders into the layout (no downloads)
  setup_workspace.py --data          also download the datasets the analyses read (about 63 MB)
  setup_workspace.py --models        also download the checkpoints needed to re-run the models (about 9.3 GB)
  setup_workspace.py --models coconut_ckpt   only that checkpoint (0.5 GB; the A22 and A23 analyses need it)
  setup_workspace.py --merge         also download every checkpoint and merge both CODI models (checks the merged hashes)
  setup_workspace.py --merge codi_gpt2   only that merge, downloading only what it needs (0.4 GB, all public)

The repository must already be at <root>/gvr-toolkit. Every download is pinned to a Hugging Face revision and checked
against the SHA-256 in layout.json. Existing files are left alone if identical; a differing file stops the run unless
--overwrite is given. See REPRODUCE.md.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
NT = os.path.dirname(HERE)                                         # neuralese-translator/


def die(m):
    sys.exit('setup_workspace: ' + m)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''):
            h.update(b)
    return h.hexdigest()


def place(src, dst, overwrite, n):
    """Copy src to dst unless an identical file is already there. Counts into n."""
    if os.path.exists(dst):
        if os.path.getsize(dst) == os.path.getsize(src) and sha(dst) == sha(src):
            n['same'] += 1
            return
        if not overwrite:
            die(f'{dst} exists and differs from {src}. Move it away, or pass --overwrite to restore the published copy.')
        n['replaced'] += 1
    else:
        n['copied'] += 1
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def copy_rounds(L, root, overwrite):
    n = dict(copied=0, same=0, replaced=0)
    for w, r in L['dirs'].items():
        seen = {}
        for sub in L['flatten']:
            d = os.path.join(NT, r, sub)
            if not os.path.isdir(d):
                continue
            for f in sorted(os.listdir(d)):
                p = os.path.join(d, f)
                if not os.path.isfile(p):
                    continue
                if f in seen:
                    die(f'{r}: {f} is in both {seen[f]!r} and {sub!r}; flattening would lose one')
                seen[f] = sub
                place(p, os.path.join(root, w, f), overwrite, n)
    for e in L['extra']:
        place(os.path.join(NT, e['from']), os.path.join(root, e['to']), overwrite, n)
    print(f"Round folders: {n['copied']} files copied, {n['same']} already identical, {n['replaced']} replaced.")


def download(L, root, group, overwrite, only=None):
    os.environ.setdefault('HF_HUB_DISABLE_XET', '1')                # plain HTTP; the Xet path fails behind some proxies
    try:
        from huggingface_hub import hf_hub_download
    except ImportError:
        die('pip install huggingface_hub   (needed for --data and --models)')
    todo = [a for a in L['assets'] if a['group'] == group and (not only or a['to'].split('/')[0] in only)]
    if only and not todo:
        die('no checkpoint folder named ' + ', '.join(only) + '; choose from ' + ', '.join(sorted({a['to'].split('/')[0] for a in L['assets'] if a['group'] == group})))
    for a in todo:
        dst = os.path.join(root, a['to'])
        if os.path.exists(dst) and sha(dst) == a['sha256']:
            print(f"  ok    {a['to']}")
            continue
        if os.path.exists(dst) and not overwrite:
            die(f'{dst} exists with the wrong SHA-256. Move it away or pass --overwrite.')
        print(f"  get   {a['to']}  ({a['size'] / 1e6:.1f} MB, {a['repo']}@{a['revision'][:10]})", flush=True)
        with tempfile.TemporaryDirectory(dir=root) as t:
            try:
                p = hf_hub_download(a['repo'], a['file'], revision=a['revision'], repo_type=a['repo_type'], local_dir=t)
            except Exception as e:                                    # gated repo without a token, network, ...
                hint = ' Accept the licence on Hugging Face and set HF_TOKEN.' if 'meta-llama' in a['repo'] else ''
                die(f"could not download {a['repo']}/{a['file']}: {type(e).__name__}: {str(e)[:200]}.{hint}")
            got = sha(p)
            if got != a['sha256']:
                die(f"{a['repo']}/{a['file']} has SHA-256 {got}, expected {a['sha256']}. Nothing was written.")
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(p, dst)
    print(f'{group}: {len(todo)} files present and verified.')


def merge(L, root, only=None):
    for m in L['merges']:
        if only and m['dir'] not in only:
            continue
        d = os.path.join(root, m['dir'])
        missing = [x for x in m['needs'] if not os.path.exists(os.path.join(root, x))]
        if missing:
            die(f"merging {m['dir']} needs {', '.join(missing)}; run with --models first")
        if all(os.path.exists(os.path.join(d, f)) and sha(os.path.join(d, f)) == h for f, h in m['outputs'].items()):
            print(f"  ok    {m['dir']} (merged files already verified)")
            continue
        print(f"  merge {m['dir']}/{m['script']}", flush=True)
        if subprocess.run([sys.executable, m['script']], cwd=d).returncode:
            die(f"{m['dir']}/{m['script']} failed")
        for f, h in m['outputs'].items():
            got = sha(os.path.join(d, f))
            if got != h:
                die(f"{m['dir']}/{f} has SHA-256 {got}, expected {h}")
    print('merges: verified.')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', help='where the layout goes (default: from layout.json, /home/claude)')
    ap.add_argument('--data', action='store_true')
    ap.add_argument('--models', nargs='*', metavar='FOLDER', help='all checkpoints, or only these folders')
    ap.add_argument('--merge', nargs='*', metavar='DIR', help='both CODI merges, or only these (codi_real, codi_gpt2)')
    ap.add_argument('--overwrite', action='store_true')
    a = ap.parse_args()
    L = json.load(open(os.path.join(HERE, 'layout.json')))
    root = os.path.abspath(a.root or L['root'])
    want_repo = os.path.join(root, L['repo_at'], 'neuralese-translator')
    if os.path.realpath(want_repo) != os.path.realpath(NT):
        die(f'the scripts expect this repository at {os.path.dirname(want_repo)}, but it is at {os.path.dirname(NT)}.\n'
            f'  Clone it there, or see REPRODUCE.md for running in a private mount namespace.')
    if root != L['root']:
        print(f"note: the scripts read {L['root']}; a layout under {root} is only useful if {root} is seen as {L['root']}.")
    copy_rounds(L, root, a.overwrite)
    if a.data:
        download(L, root, 'data', a.overwrite)
    known = [m['dir'] for m in L['merges']]
    if a.merge and set(a.merge) - set(known):
        die(f"unknown merge {', '.join(sorted(set(a.merge) - set(known)))}; the merges are {', '.join(known)}")
    if a.merge == []:                                              # plain --merge: every checkpoint, both merges
        download(L, root, 'models', a.overwrite)
    else:
        need = {x.split('/')[0] for m in L['merges'] if a.merge and m['dir'] in a.merge for x in m['needs']}
        if a.models is not None or need:
            download(L, root, 'models', a.overwrite, (a.models or []) + sorted(need) if (a.models or need) else None)
    if a.merge is not None:
        merge(L, root, a.merge)


if __name__ == '__main__':
    main()
