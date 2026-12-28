"""Round MG measurements: round M2 on gpt-oss-20b. See PREREG_MG.md.

  run_mg.py all [MODEL.gguf]              everything, in order (the normal way to run it)
  run_mg.py dev      ENGINE MODEL.gguf     the 22 practice questions (../../questions.json); picks the question style
  run_mg.py heldout  ENGINE MODEL.gguf     round M1's held-out questions (../m1/questions_m1.json); runs once

Copied from ../m2/run_m2.py (itself adapted from ../m1/run_m1.py): the question style is chosen on the practice set by testbed's tune() instead of fixed,
and edit E4 (the word's forms, last third of the layers only) is added.

Uses the locked engine through its existing probe command, and testbed's Engine, forms(), plan() and question styles,
loaded read-only; no locked file is changed. Writes results_mg_<split>.jsonl (resumable) next to this file.
"""
import hashlib, importlib.machinery, importlib.util, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
MT = os.path.normpath(os.path.join(HERE, '..', '..'))
l = importlib.machinery.SourceFileLoader('tb', os.path.join(MT, 'testbed'))
tb = importlib.util.module_from_spec(importlib.util.spec_from_loader('tb', l))
l.exec_module(tb)
K = 16                               # neighbours per word, after exclusions
EDITS = ('E0', 'E1', 'E2', 'E3', 'E4')   # E0 = testbed's edit; E1 all layers; E2 neighbourhood; E3 both; E4 last third only


def sha(p, limit=None):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read(limit) if limit else f.read()).hexdigest()


def check_frozen():
    """The pre-registration manifest, checked from this file's folder whatever the working directory."""
    m = os.path.join(HERE, 'MANIFEST_MG_pre.sha256')
    if not os.path.exists(m):
        sys.exit('run_mg: MANIFEST_MG_pre.sha256 is missing; freeze first')
    bad = [f for h, f in (x.split(None, 1) for x in open(m) if x.strip()) if sha(os.path.join(HERE, f.strip())) != h]
    if bad:
        sys.exit('run_mg: changed since the freeze: ' + ', '.join(x.strip() for x in bad))
    return sha(m)


def norm(t):
    t = t.strip()
    while t and not t[0].isalnum():
        t = t[1:]
    while t and not t[-1].isalnum():
        t = t[:-1]
    return t.lower()


def spells_answer(t, answer):
    a = answer.lower()
    return t == a or (len(t) >= 2 and a.startswith(t)) or (len(a) >= 3 and t.startswith(a))


def neighbourhood(N, word, answer, others):
    """The first K stored candidates that neither spell the answer nor name a word it is compared with."""
    block = {norm(o) for o in others} | {norm(o) + 's' for o in others}
    out = []
    for i, text, _ in N['words'][word]['neighbours']:
        t = norm(text)
        if t and not spells_answer(t, answer) and t not in block:
            out.append(i)
        if len(out) == K:
            break
    return out


def everything():
    """Build the engine, find the model, compute neighbourhoods, run dev, then held-out, then the analysis. No pause between."""
    import subprocess
    check_frozen()
    mt = tb.load('mindtwin')
    home = mt.default_home()
    os.makedirs(home, exist_ok=True)
    exe = mt.build(home)
    model = sys.argv[2] if len(sys.argv) > 2 else mt.find_model(home)
    step = lambda *a: subprocess.run([sys.executable, '-I', *a], check=True)
    if not os.path.exists(os.path.join(HERE, 'neighbours_mg.json')):
        print('Computing neighbourhoods...', flush=True)
        step(os.path.join(HERE, 'neighbours_mg.py'), exe, model)
    for split in ('dev', 'heldout'):
        h, _ = tb.read_rows(os.path.join(HERE, f'results_mg_{split}.jsonl'))
        if not (h and h.get('complete')):
            print(f'Running the {split} questions...', flush=True)
            step(os.path.abspath(__file__), split, exe, model)
    step(os.path.join(HERE, 'analyse_mg.py'))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'all':
        return everything()
    split, exe, model = sys.argv[1:4]
    manifest = check_frozen()
    N = json.load(open(os.path.join(HERE, 'neighbours_mg.json')))
    if split == 'dev':
        items = [q for q in json.load(open(os.path.join(MT, 'questions.json'))) if q['split'] == 'dev']
    elif split == 'heldout':
        items = json.load(open(os.path.join(HERE, '..', 'm1', 'questions_m1.json')))
    else:
        sys.exit('run_mg: split is dev or heldout')
    path = os.path.join(HERE, f'results_mg_{split}.jsonl')
    head, rows = tb.read_rows(path)
    if head and head.get('complete') and split == 'heldout':
        sys.exit('run_mg: the held-out run is complete and runs once')
    dh = None
    if split == 'heldout':
        dh, _ = tb.read_rows(os.path.join(HERE, 'results_mg_dev.jsonl'))
        if not dh or not dh.get('complete'):
            sys.exit('run_mg: run dev to the end first')
    e = tb.Engine(exe, model, 2)
    L = e.info['n_layer']
    H = 2 * L // 3 - 1
    words = sorted({q['bridge'] for q in items})
    forms = dict(zip(words, e.forms(words)))
    assert all(forms[w] == N['words'][w]['forms'] for w in words), 'engine forms differ from the frozen neighbourhood file'
    now = {'split': split, 'model': os.path.basename(model) + f' ({os.path.getsize(model)} bytes)', 'model_head_sha256': sha(model, 64 << 20),
           'manifest_mg_pre': manifest, 'llama_cpp': tb.load('mindtwin').COMMIT, 'n_layer': L, 'band_hi': H, 'k': K,
           'neighbours_sha256': sha(os.path.join(HERE, 'neighbours_mg.json'))}
    if head and any(head.get(k) != v for k, v in now.items() if k != 'split'):
        sys.exit(f'run_mg: {path} was started with a different model or version')
    if dh and any(dh.get(k) != v for k, v in now.items() if k != 'split'):
        sys.exit('run_mg: the dev run used a different model or version')
    if split == 'heldout':                # the practice results are fixed before the first held-out question
        now['dev_results_sha256'] = sha(os.path.join(HERE, 'results_mg_dev.jsonl'))
        if head and head.get('dev_results_sha256') != now['dev_results_sha256']:
            sys.exit('run_mg: the practice results changed after the held-out run started')
    todo = tb.plan(items, forms)
    if head:
        style = head['style']
    elif split == 'dev':                 # testbed's own rule: the style with the most practice answers right, ties to the earlier
        print('Choosing how to put the questions...', flush=True)
        style, share, now['tuning'] = tb.tune(e, todo)
        print(f"Using '{style}' ({share:.0%} right)", flush=True)
    else:
        style = dh['style']
    now['style'] = style
    head_t, tail_t = tb.STYLES[style]

    def probe(text, want, runs, **kw):
        r = e.ask('probe', cmd='probe', rid='mg', q=text, head=head_t, tail=tail_t, want=want, track=[], runs=runs, **kw)
        for u, y in zip(runs, r['runs']):
            if u['kind'] == 'erase':
                q_n = r['n'] - r['q_from']          # at the last layer llama.cpp computes only the final token's row
                want = q_n * (u['hi'] - u['lo'] + 1) if u['hi'] < L - 1 else q_n * (u['hi'] - u['lo']) + 1
                if y['rows'] != want:
                    sys.exit(f"run_mg: an erasure reached {y['rows']} rows, not {want}")
        return r

    with open(path, 'a') as f:
        def put(o):
            f.write(json.dumps(o) + '\n'); f.flush(); os.fsync(f.fileno())
        if not head:
            head = now
            put({'header': dict(now, started=time.strftime('%Y-%m-%dT%H:%M:%S%z'))})
        t0 = time.time()
        left = [x for x in todo if x[0]['id'] not in rows]
        for k, (q, dec) in enumerate(left):
            S = [q] + dec
            sets = {}
            for x in S:
                others = [y['bridge'] for y in S if y is not x]
                nb = neighbourhood(N, x['bridge'], q['answer'], others)
                fx = forms[x['bridge']]
                sets[x['id']] = {'E0': (fx, 0, H), 'E1': (fx, 0, L - 1), 'E2': (fx + nb, 0, H), 'E3': (fx + nb, 0, L - 1), 'E4': (fx, H + 1, L - 1)}
            erase = lambda x, E: {'kind': 'erase', 'words': sets[x['id']][E][0], 'lo': sets[x['id']][E][1], 'hi': sets[x['id']][E][2]}
            m = {'decoys': [d['id'] for d in dec], 'nb_size': {x['id']: len(sets[x['id']]['E2'][0]) for x in S}}
            for task, text in (('two', q['two_hop']), ('one', q['one_hop']), ('copy', q['copy'])):
                pre = probe(text, q['answer'], [])
                rec = {'right': pre['right'], 'said': pre['said'].strip()[:24], 'pieces': pre['pieces']}
                if pre['right']:
                    who = S if task != 'copy' else [q]
                    runs = ([{'kind': 'sham'}] if task == 'two' else []) + [erase(x, E) for E in EDITS for x in who]
                    r = probe(text, q['answer'], runs)
                    ys = r['runs'][1:] if task == 'two' else r['runs']
                    if task == 'two':
                        rec.update(lens_kl=r['kl_check'], sham_kl=r['runs'][0]['kl'])
                    rec['base'] = r['ans']
                    rec['harm'] = {E: [r['ans'] - ys[i * len(who) + j]['ans'] for j in range(len(who))] for i, E in enumerate(EDITS)}
                    rec['kl'] = {E: [ys[i * len(who) + j]['kl'] for j in range(len(who))] for i, E in enumerate(EDITS)}
                m[task] = rec
            put({'id': q['id'], 'm': m})
            eta = (time.time() - t0) / (k + 1) * (len(left) - k - 1)
            print(f"[{k + 1}/{len(left)}] {q['id']:<16} two {'ok' if m['two']['right'] else 'x '} one {'ok' if m['one']['right'] else 'x '} "
                  f"copy {'ok' if m['copy']['right'] else 'x '}  about {eta / 60:.0f} min left", flush=True)
        put({'id': '_done', 'm': True})
    e.p.kill()


if __name__ == '__main__':
    main()
