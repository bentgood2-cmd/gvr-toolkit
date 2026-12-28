"""Check the files returned from the gpt-oss runs (the locked study and round MG), then re-run the frozen analyses on them in a scratch copy.

Usage: check_returned.py SENT_DIR [REPO]
  SENT_DIR  the files as received: dev.jsonl and confirm.jsonl (testbed), results_mg_dev.jsonl,
            results_mg_heldout.jsonl, neighbours_mg.json, results_mg.json (round MG). Any subset.
  REPO      a checkout with mindtwin/ and mindtwin/studies/mg/ (default: the checkout this file is in).
Nothing in REPO or SENT_DIR is written; the analyses run in a fresh folder under /tmp, printed at the end.
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile

SENT = os.path.abspath(sys.argv[1])
REPO = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MT, MG = os.path.join(REPO, 'mindtwin'), os.path.join(REPO, 'mindtwin', 'studies', 'mg')
LOCKED_MANIFEST = '0f4cd30d17792407'          # first 16 hex of the locked study's MANIFEST.sha256, as published
bad = 0


def check(n, ok, info=''):
    global bad; bad += not ok; print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else f'   {info}'))


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def rows(p):
    """The testbed's read_rows, restated so this file depends on nothing it checks."""
    head, got, cut = None, {}, 0
    for line in open(p):
        try:
            d = json.loads(line)
        except ValueError:
            cut += 1; continue
        if 'header' in d:
            head = d['header']
        elif d.get('id') == '_done':
            head = dict(head or {}, complete=True)
        else:
            got[d['id']] = d['m']
    return head or {}, got, cut


have = lambda f: os.path.exists(os.path.join(SENT, f))
qs = json.load(open(os.path.join(MT, 'questions.json')))
ids = {s: {q['id'] for q in qs if q['split'] == s} for s in ('dev', 'confirm')}
commit = next(l.split("'")[1] for l in open(os.path.join(MT, 'mindtwin')) if l.startswith('COMMIT ='))
check('the repo copy of the locked study is the published one', sha(os.path.join(MT, 'MANIFEST.sha256'))[:16] == LOCKED_MANIFEST)
locked = sha(os.path.join(MT, 'MANIFEST.sha256'))

print('\n-- locked study (testbed)')
T = {}
for s in ('dev', 'confirm'):
    if not have(s + '.jsonl'):
        print(f'     ({s}.jsonl not sent)'); continue
    h, r, cut = rows(os.path.join(SENT, s + '.jsonl'))
    T[s] = (h, r)
    check(f'{s}: run under the locked files', h.get('manifest') == locked, h.get('manifest'))
    check(f'{s}: pinned llama.cpp', h.get('llama_cpp') == commit, h.get('llama_cpp'))
    check(f'{s}: complete', bool(h.get('complete')))
    check(f'{s}: only {s} questions', set(r) <= ids[s], sorted(set(r) - ids[s])[:5])
    print(f'     {len(r)} questions answered, {cut} cut-off lines, style {h.get("style")!r}, model {h.get("model")}')
if 'dev' in T and 'confirm' in T:
    (dh, _), (ch, _) = T['dev'], T['confirm']
    check('confirm used the same model, build and files as dev',
          all(dh.get(k) == ch.get(k) for k in ('model', 'model_head_sha256', 'manifest', 'llama_cpp')))
    check('confirm used the style dev chose', dh.get('style') == ch.get('style'), (dh.get('style'), ch.get('style')))

print('\n-- round MG')
pre = os.path.join(MG, 'MANIFEST_MG_pre.sha256')
G = {}
for s in ('dev', 'heldout'):
    f = f'results_mg_{s}.jsonl'
    if not have(f):
        print(f'     ({f} not sent)'); continue
    h, r, cut = rows(os.path.join(SENT, f))
    G[s] = (h, r)
    check(f'{s}: run under the frozen MG files', h.get('manifest_mg_pre') == sha(pre), h.get('manifest_mg_pre'))
    check(f'{s}: pinned llama.cpp', h.get('llama_cpp') == commit, h.get('llama_cpp'))
    check(f'{s}: complete', bool(h.get('complete')))
    if have('neighbours_mg.json'):
        check(f'{s}: used the neighbourhood file that was sent', h.get('neighbours_sha256') == sha(os.path.join(SENT, 'neighbours_mg.json')))
    print(f'     {len(r)} questions, {cut} cut-off lines, model {h.get("model")}, layers {h.get("n_layer")}')
if 'heldout' in G and have('results_mg_dev.jsonl'):
    check('held-out header fixes the practice results that were sent', G['heldout'][0].get('dev_results_sha256') == sha(os.path.join(SENT, 'results_mg_dev.jsonl')))
if G and 'dev' in T:
    g = next(iter(G.values()))[0]
    check('MG ran on the same model file as the locked study', g.get('model_head_sha256') == T['dev'][0].get('model_head_sha256'),
          (g.get('model'), T['dev'][0].get('model')))
if have('neighbours_mg.json'):
    n = json.load(open(os.path.join(SENT, 'neighbours_mg.json')))
    print(f"     neighbourhoods: {len(n['words'])} words, tensor {n.get('tensor')} {n.get('tensor_type')}, token types in file: {n.get('token_types_in_file')}")

work = tempfile.mkdtemp(prefix='returned_')
if T:
    shutil.copytree(MT, os.path.join(work, 'mindtwin'), ignore=shutil.ignore_patterns('studies', '__pycache__'))
    os.makedirs(os.path.join(work, 'home', 'results'))
    for s in T:
        shutil.copy(os.path.join(SENT, s + '.jsonl'), os.path.join(work, 'home', 'results'))
    r = subprocess.run([sys.executable, os.path.join(work, 'mindtwin', 'testbed'), 'report', '--home', os.path.join(work, 'home')], capture_output=True, text=True)
    check('the locked report re-runs on the returned files', r.returncode == 0, r.stderr[-300:])
if G:
    d = os.path.join(work, 'mg', 'mindtwin')
    shutil.copytree(MT, d, ignore=shutil.ignore_patterns('__pycache__', 'results_m*', 'neighbours_m*.json'))
    for f in ('results_mg_dev.jsonl', 'results_mg_heldout.jsonl', 'neighbours_mg.json'):
        if have(f):
            shutil.copy(os.path.join(SENT, f), os.path.join(d, 'studies', 'mg'))
    r = subprocess.run([sys.executable, os.path.join(d, 'studies', 'mg', 'analyse_mg.py')], capture_output=True, text=True)
    check('the frozen MG analysis re-runs on the returned files', r.returncode == 0, r.stderr[-300:])
    print(r.stdout)
    if have('results_mg.json') and r.returncode == 0:
        mine, theirs = json.load(open(os.path.join(d, 'studies', 'mg', 'results_mg.json'))), json.load(open(os.path.join(SENT, 'results_mg.json')))
        check('and gives the same verdicts as the laptop did', mine == theirs)
print(f'\nscratch folder: {work}')
print('ALL PASS' if not bad else f'{bad} FAILED')
sys.exit(1 if bad else 0)
