"""Score Amendment 27 (UQ1–UQ5). usage: analyze_a27.py heldout9|dev — reads results/a7_{split}_u{1..8}.json from the frozen score7."""
import sys, json
ND = '/home/claude/gvr-toolkit/neuralese-translator'; split = sys.argv[1] if len(sys.argv) > 1 else 'heldout9'
TAGS = [f'u{i}' for i in range(1, 9)]; NAMES = {f'u{i}': f'M{i}' for i in range(1, 9)}
RES = dict(split=split, models={})
pool = {v: dict(acc=0, cov_n=0, correct=0, random=[0, 0], obo=[0, 0], clean=[0, 0]) for v in ('uniq', 'new')}
for t in TAGS:
    S = json.load(open(f'{ND}/results/a7_{split}_{t}.json')); o = dict(accuracy=S['model_accuracy'])
    for v in ('uniq', 'new', 'old'):
        V = S[f'verifier_{v}']; a = V['translation_correct_items']['all']; f = V['faults']
        o[v] = dict(coverage=a['coverage'], precision=a['precision'], wrong=a['precision']['n'] - a['precision']['k'],
                    random=f['random'], off_by_one=f['off_by_one'], clean=f['clean'], by_stage=V['accepted_by_stage'])
        if v in pool:
            q = pool[v]; q['acc'] += a['precision']['n']; q['correct'] += a['precision']['k']; q['cov_n'] += a['coverage']['n']
            q['random'][0] += f['random']['k']; q['random'][1] += f['random']['n']; q['obo'][0] += f['off_by_one']['k']; q['obo'][1] += f['off_by_one']['n']
            q['clean'][0] += f['clean']['k']; q['clean'][1] += f['clean']['n']
    RES['models'][NAMES[t]] = o
RES['pooled'] = pool
P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
U, N_ = pool['uniq'], pool['new']; wu, wn = U['acc'] - U['correct'], N_['acc'] - N_['correct']
pred('UQ1', 'Pooled: the uniqueness verifier makes no more wrong acceptances than the transplant verifier', wu <= wn, dict(uniq=wu, transplant=wn))
pred('UQ2', 'Pooled precision of the uniqueness verifier ≥ 99.95%', U['correct'] / U['acc'] >= 0.9995, dict(k=U['correct'], n=U['acc']))
cov = {m: [o['uniq']['coverage']['p'], o['new']['coverage']['p']] for m, o in RES['models'].items()}
pred('UQ3', 'Coverage cost: uniqueness coverage ≥ transplant coverage − 1.0 point on every model', all(c[0] >= c[1] - 0.01 for c in cov.values()), cov)
pred('UQ4', 'Pooled: random and off-by-one wrong glosses rejected ≥ 99.9% (uniqueness verifier)',
     U['random'][0] / U['random'][1] >= 0.999 and U['obo'][0] / U['obo'][1] >= 0.999, dict(random=U['random'], off_by_one=U['obo']))
cl = {m: o['uniq']['clean']['p'] for m, o in RES['models'].items()}
pred('UQ5', 'Correct glosses rejected ≤ 2% on every model (uniqueness verifier)', all(x <= 0.02 for x in cl.values()), cl)
RES['predictions'] = P
json.dump(RES, open(f'/home/claude/a27/a27_{split}_results.json', 'w'), indent=1)
for m, o in RES['models'].items():
    print(m, 'acc', o['accuracy']['p'], {v: (o[v]['coverage']['k'], o[v]['coverage']['n'], o[v]['wrong'], o[v]['off_by_one']['k'], o[v]['clean']['k']) for v in ('uniq', 'new', 'old')})
print('pooled', json.dumps(pool))
for p in P: print(p['id'], p['verdict'], p['observed'])
