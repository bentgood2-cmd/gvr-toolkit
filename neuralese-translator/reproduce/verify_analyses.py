#!/usr/bin/env python3
"""Re-run the frozen held-out analyses on the stored model outputs and compare each result with the published one.

Run setup_workspace.py --data first. The analyses read the model outputs (shards and rows) that the repository stores and
write their results into the rebuilt layout; this script compares every written file with the copy in the repository.
A re-run file that differs is kept beside it as <name>.rerun and the published copy is put back, so the layout stays
a copy of the repository and setup_workspace.py can be run again.
No model is run, so no checkpoint is needed.

  verify_analyses.py              every round below
  verify_analyses.py A29 A31      only these rounds
  verify_analyses.py --paper      also run the paper's own checker (check_paper.py)

Exit status 0 only if every result reproduces exactly, apart from the explained differences listed in EXPECTED.
"""
import argparse, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
NT = os.path.dirname(HERE)
#        round  workspace dir  commands (each run in that dir)                 results file(s) to compare
ROUNDS = [('A7', 'codi_real', [['analyze_a7.py']], ['a7_heldout_results.json']),
          ('A8', 'codi_real', [['analyze_a8.py']], ['a8_heldout_results.json']),
          ('A9', 'codi_real', [['analyze_a9.py']], ['a9_heldout_results.json']),
          ('A10', 'codi_real', [['analyze_a10.py']], ['a10_heldout_results.json']),
          ('A11', 'codi_real', [['analyze_a11.py']], ['a11_heldout_results.json']),
          ('A12', 'codi_real', [['analyze_a12.py']], ['a12_heldout_results.json', 'a12_heldout_route.json']),
          ('A13', 'codi_gpt2', [['analyze_a13.py']], ['a13_heldout_results.json', 'a13_heldout_route.json']),
          ('A14', 'codi_gpt2', [['analyze_a14.py']], ['a14_heldout_results.json', 'a14_heldout_route.json']),
          ('A15', 'codi_gpt2', [['analyze_a15.py']], ['a15_heldout_results.json']),
          ('A16', 'svamp_round', [['analyze_a16.py']], ['a16_heldout_results.json']),
          ('A17', 'a17', [['analyze_a17.py']], ['a17_heldout_results.json']),
          ('A18', 'a18', [['analyze_a18.py']], ['a18_heldout_results.json']),
          ('A19', 'a19', [['analyze_a19.py']], ['a19_heldout_results.json']),
          ('A20', 'a20', [['analyze_a20.py']], ['a20_heldout_results.json']),
          ('A21', 'coconut', [['analyze_a21.py']], ['a21_heldout_results.json', 'a21_heldout_route.json']),
          ('A22', 'coconut', [['analyze_a22.py']], ['a22_heldout_results.json'], 'coconut_ckpt'),
          ('A23', 'a23', [['analyze_a23.py']], ['a23_heldout_results.json'], 'coconut_ckpt'),
          ('A24', 'a24', [['analyze_a24.py']], ['a24_heldout_results.json']),
          ('A25', 'a25', [['analyze_a25.py']], ['a25_heldout_results.json']),
          ('A26', 'a26', [['analyze_a26.py']], ['a26_heldout8_results.json']),
          ('A27', 'a27', [['analyze_a27.py']], ['a27_heldout9_results.json']),
          ('A28', 'colar', [['analyze_a28.py'], ['score_a28.py']], ['a28_heldout_results.json']),
          ('A29', 'a29', [['analyze_a29.py'], ['analyze_a29.py', 'a28']], ['a29_heldout_results.json', 'a29_a28_results.json']),
          ('A30', 'a30', [['analyze_a30.py']], ['a30_heldout_results.json']),
          ('A31', 'a31', [['analyze_a31.py']], ['a31_heldout_results.json'])]


# Differences that are known and explained. Each is printed with its reason; nothing else is tolerated.
EXPECTED = {('A29', 'a29_a28_results.json'): (['/predictions: only in re-run'],
            'development output written at 10:12 UTC, before the freeze at 10:30, by a draft of analyze_a29.py that did '
            'not yet apply predictions; every number in it is reproduced')}


def published(L, w, name):
    r = L['dirs'][w]
    for sub in L['flatten']:
        p = os.path.join(NT, r, sub, name)
        if os.path.isfile(p):
            return p
    return None


def differences(a, b, path='', out=None, limit=8):
    """Paths where two JSON values differ (exactly; a float must match to the last digit)."""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if type(a) is not type(b):
        out.append(f'{path or "/"}: {type(a).__name__} vs {type(b).__name__}')
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append(f'{path}/{k}: only in {"published" if k in b else "re-run"}')
            else:
                differences(a[k], b[k], f'{path}/{k}', out, limit)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append(f'{path}: {len(a)} vs {len(b)} items')
        for i, (x, y) in enumerate(zip(a, b)):
            differences(x, y, f'{path}/{i}', out, limit)
    elif a != b:
        out.append(f'{path}: re-run {a!r} vs published {b!r}')
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('rounds', nargs='*')
    ap.add_argument('--paper', action='store_true')
    ap.add_argument('--timeout', type=int, default=3600, help='seconds per command')
    a = ap.parse_args()
    L = json.load(open(os.path.join(HERE, 'layout.json')))
    root = L['root']
    pick = [r for r in ROUNDS if not a.rounds or r[0] in a.rounds]
    if a.rounds and len(pick) != len(a.rounds):
        sys.exit('unknown round in: ' + ' '.join(a.rounds))
    bad, rows = 0, []
    for rid, w, cmds, files, *need in pick:
        d = os.path.join(root, w)
        if need and not os.path.exists(os.path.join(root, need[0], 'model.safetensors')):
            bad += 1; rows.append((rid, False, 0, 'needs checkpoint', []))
            print(f'{rid:<4} {"NOT RUN":<11}    -      its frozen analysis builds the model: setup_workspace.py --models {need[0]}', flush=True)
            continue
        if not os.path.isdir(d):
            sys.exit(f'{d} is missing; run setup_workspace.py --data first')
        t0, err = time.time(), ''
        for f in files:                                   # a stale copy must not pass for a fresh result
            p = os.path.join(d, f)
            if os.path.exists(p):
                os.remove(p)
        for c in cmds:
            r = subprocess.run([sys.executable, '-B'] + c, cwd=d, capture_output=True, text=True, timeout=a.timeout)
            if r.returncode:
                err = (r.stderr or r.stdout).strip().splitlines()[-1:] or ['exit %d' % r.returncode]
                err = f"{' '.join(c)}: {err[0][:160]}"
                break
        verdict = []
        for f in files:
            pub, new = published(L, w, f), os.path.join(d, f)
            if err:
                verdict.append(f'{f}: not produced')
            elif not pub:
                verdict.append(f'{f}: no published copy')
            elif not os.path.exists(new):
                verdict.append(f'{f}: not written')
            else:
                diff = differences(json.load(open(new)), json.load(open(pub)))
                known, why = EXPECTED.get((rid, f), (None, ''))
                if diff and diff == known:
                    verdict.append(f'{f}: identical except {"; ".join(diff)} (expected: {why})')
                else:
                    verdict.append(f'{f}: ' + ('identical' if not diff else 'DIFFERS ' + '; '.join(diff)))
                if diff:                                  # keep the re-run for inspection; the layout keeps the published copy
                    shutil.move(new, new + '.rerun')
                    shutil.copy2(pub, new)
        ok = not err and all(v.endswith(': identical') or '(expected: ' in v for v in verdict)
        bad += not ok
        rows.append((rid, ok, time.time() - t0, err, verdict))
        print(f"{rid:<4} {'reproduced' if ok else 'FAILED':<11} {time.time() - t0:7.1f} s  " + (err or '; '.join(verdict)), flush=True)
    if a.paper:
        r = subprocess.run([sys.executable, '-B', os.path.join(NT, '..', 'papers', 'neuralese-translator', 'check_paper.py')],
                           capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or ['no output'])[-1]
        bad += r.returncode != 0
        print(f"paper {'checked' if r.returncode == 0 else 'FAILED':<11} {last}")
    known = sum(r[1] and any('(expected: ' in v for v in r[4]) for r in rows)
    print(f'{sum(r[1] for r in rows)} of {len(pick)} rounds reproduced' + (f' ({known} with an explained difference)' if known else '')
          + ('' if not bad else f'; {bad} failed'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
