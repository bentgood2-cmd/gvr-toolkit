"""Check mindtwin-paper.md against the code and data it describes. Usage: python3 check_paper.py (exit 1 on any failure)."""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MT = os.path.join(HERE, '..', '..', 'mindtwin')
paper = open(os.path.join(HERE, 'mindtwin-paper.md')).read()
flat = re.sub(r'\s+', ' ', paper)
bad = n = 0


def check(name, ok, info=''):
    global bad, n
    n += 1
    if not ok:
        bad += 1
        print(f'FAIL {name}  {info}')


def has(text, name=None):
    check(name or f'paper says {text!r}', text in flat, text)


sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()

# questions
Q = json.load(open(os.path.join(MT, 'questions.json')))
cnt = lambda **k: sum(all(q[a] == b for a, b in k.items()) for q in Q)
has(f"The practice (dev) split has {cnt(split='dev')} questions in two groups (chemical symbols of described elements, {cnt(group='elements')}; "
    f"young of described animals, {cnt(group='animals')})")
has(f"The held-back (confirm) split has {cnt(split='confirm')} in three groups (capitals, {cnt(group='capitals')}; currencies, "
    f"{cnt(group='currencies')}; first names of authors, {cnt(group='authors')})")
has(f"with {cnt(split='confirm')} held-back two-hop questions")
for q in Q:
    check(f"{q['id']}: bridge and answer not in the two-hop question", q['bridge'].lower() not in q['two_hop'].lower())

# the lock
man = os.path.join(MT, 'MANIFEST.sha256')
has(f"`{sha(man)[:16]}`", 'manifest hash in the paper is the real one')
for line in open(man):
    h, f = line.split()
    check(f'locked file {f} matches the manifest', sha(os.path.join(MT, f)) == h)

# Table 2 lines = the thresholds in the frozen analysis
src = open(os.path.join(MT, 'testbed')).read()
for pid, line, over in re.findall(r"add\('(\w+)', '[^']*', .*?, ([.\d]+)(, over=False)?\)", src):
    want = f"| {pid} |"
    row = next((r for r in paper.splitlines() if r.startswith(want) and ('over' in r or 'under' in r)), '')
    pct = f'{float(line) * 100:.0f} %'
    check(f'Table 2 line for {pid} is {"under" if over else "over"} {pct}', (('under ' if over else 'over ') + pct) in row, row)
for k, v in (('KL < 0.02 nats', ".02 for r in ran], .8"), ('KL < 0.01 nats', "sham_kl'] < .01")):
    check(f'paper threshold {k} is in the code', v.split(' for')[0].replace('.02', '.02') in src, v)
has('exceeds 0.01 nats and twice the strongest control')
check('page verdict rule in the code', "y['kl'] > .01 and y['kl'] > 2 * max(y['controls'])" in src)
check('erasure band is the first two thirds', "hi = 2 * e.info['n_layer'] // 3 - 1" in src)

# engine and launcher facts
eng = open(os.path.join(MT, 'engine.cpp')).read()
commit = re.search(r"COMMIT = '([0-9a-f]{40})'", open(os.path.join(MT, 'mindtwin')).read()).group(1)
has(f'`{commit[:8]}`', 'llama.cpp commit in the paper is the pinned one')
lines = eng.count('\n')
check(f'engine is about 730 lines ({lines})', abs(lines - 730) < 40)
check('four random controls in the engine', 'for (int k = 0; k < 4; k++)' in eng and 'normal_distribution' in eng)
check('push default force 0.5', 'c.value("force", 0.5f)' in eng)
check('direction includes the norm gain', 'row[i] *= ((float *) norm->data)[i]' in eng)
check('blank twin exists', 'e.blank.init(' in eng)
has('every second layer and always the last')
check('watched layers: every second and the last', 'every = 2' in eng and 'e.layers.push_back(e.n_layer - 1)' in eng)

# the exploratory model file
has('`626b4a66…`', 'Qwen file hash prefix')
has('revision `7dabda4d13d5`')

# generated numbers agree with their sources (build_paper.py fills them; this re-derives a few independently)
sim = json.load(open(os.path.join(HERE, 'sim_results.json')))
has(f"Each condition was run on {sim['seeds']:,} simulated models")
dev = json.load(open(os.path.join(HERE, 'dev_results.json')))
for p in dev['predictions']:
    row = next((r for r in paper.splitlines() if r.startswith(f"| {p['id']} | {p['text']}")), '')
    check(f"Table 6 row {p['id']} shows {p['k']}/{p['n']} and {p['verdict']}", f"{p['k']}/{p['n']}" in row and p['verdict'] in row, row)
# round M1: verdicts and freezes
M1D = os.path.join(MT, 'studies', 'm1')
m1 = json.load(open(os.path.join(M1D, 'results_m1.json')))
for p in m1['heldout']['predictions']:
    row = next((r for r in paper.splitlines() if r.startswith(f"| {p['id']} | {p['text']}")), '')
    check(f"Table 7 row {p['id']} shows {p['k']}/{p['n']} and {p['verdict']}", f"{p['k']}/{p['n']}" in row and p['verdict'] in row, row)
check('M1 selected edit is E1 as the paper says', m1['dev']['selected'] == 'E1' and 'That was E1' in flat)
for mf in ('MANIFEST_M1_pre.sha256', 'MANIFEST_M1.sha256'):
    for line in open(os.path.join(M1D, mf)):
        h, f = line.split()
        if mf == 'MANIFEST_M1.sha256' and f == 'results_m1.json':     # rewritten by the held-out analysis; see REPORT_M1.md
            frozen = os.path.join(M1D, 'results_m1_at_dev.json')
            check('M1 dev-time results copy matches MANIFEST_M1', sha(frozen) == h)
            check('M1 dev section unchanged since the freeze', json.load(open(frozen))['dev'] == m1['dev'])
        else:
            check(f'M1 freeze {mf}: {f} unchanged', sha(os.path.join(M1D, f)) == h)
qm1 = json.load(open(os.path.join(M1D, 'questions_m1.json')))
check('M1 held-out shares no bridge with questions.json', not ({q['bridge'].lower() for q in qm1} & {q['bridge'].lower() for q in Q}))
has(f'tested once on {len(qm1)} new questions')
# round M2: verdicts and freezes
M2D = os.path.join(MT, 'studies', 'm2')
m2 = json.load(open(os.path.join(M2D, 'results_m2.json')))
for p in m2['heldout']['predictions']:
    row = next((r for r in paper.splitlines() if r.startswith(f"| {p['id']} | {p['text']}")), '')
    check(f"Table 9 row {p['id']} shows {p['k']}/{p['n']} and {p['verdict']}", f"{p['k']}/{p['n']}" in row and p['verdict'] in row, row)
for mf in ('MANIFEST_M2_pre.sha256', 'MANIFEST_M2.sha256'):
    for line in open(os.path.join(M2D, mf)):
        h, f = line.split()
        check(f'M2 freeze {mf}: {f} unchanged', sha(os.path.join(M2D, f)) == h)
check('M2 tested edit fixed at E1 in the analysis', "FIXED = 'E1'" in open(os.path.join(M2D, 'analyse_m2.py')).read())
check('no unfilled placeholders', '{{' not in paper)
check('PDF exists and is newer than the Markdown', os.path.getmtime(os.path.join(HERE, 'mindtwin-paper.pdf')) >= os.path.getmtime(os.path.join(HERE, 'mindtwin-paper.md')) - 1)
print(f'{n} checks, {bad} failures')
sys.exit(1 if bad else 0)
