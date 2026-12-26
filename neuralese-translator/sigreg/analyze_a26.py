"""Score Amendment 26 (SG1–SG8) on heldout8. usage: analyze_a26.py heldout8|dev
Reads the frozen A6 scorer's outputs (results/a6_{split}_m7.json, _m8.json) and measures geometric readability with readability.py
(probes and class means fit on dev, scored on the split; dev mode fits and scores on dev and heldout, as in development)."""
import sys, json
sys.path.insert(0, '/home/claude/a26'); import readability as RB
split = sys.argv[1] if len(sys.argv) > 1 else 'heldout8'
ND = '/home/claude/gvr-toolkit/neuralese-translator'
ev = split if split != 'dev' else 'heldout'
MOD = dict(M1='model.pt', M2='model_obf.pt', M7='model_sig.pt', M8='model_sigobf.pt')
RES = dict(split=split, readability={k: RB.report(f'{ND}/results/{v}', 'dev', ev) for k, v in MOD.items()})
for tag in ('m7', 'm8'):
    S = json.load(open(f'{ND}/results/a6_{split}_{tag}.json')); V = S['verifier_new']
    RES[tag] = dict(model_accuracy=S['model_accuracy'], coverage=V['translation_correct_items']['all']['coverage'],
                    precision=V['translation_correct_items']['all']['precision'],
                    faults={c: {k: V['faults'][c][k] for k in ('k', 'n', 'p')} for c in ('clean', 'off_by_one', 'random')},
                    vocabulary={k: (None if v is None else v['E']) for k, v in S['vocabulary'].items()})
rd = RES['readability']; P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('SG1', 'Isotropy: Epps–Pulley statistic of M7 ≤ 0.1 × M1 and of M8 ≤ 0.1 × M2, every latent',
     all(rd['M7']['ep'][k] <= 0.1 * rd['M1']['ep'][k] and rd['M8']['ep'][k] <= 0.1 * rd['M2']['ep'][k] for k in range(3)),
     {m: rd[m]['ep'] for m in MOD})
pred('SG2', 'Logit lens: M8 ≤ 1% top-1 and M7 ≥ 95% top-1, every latent',
     all(rd['M8']['lens_top1'][k] <= 0.01 and rd['M7']['lens_top1'][k] >= 0.95 for k in range(3)), {m: rd[m]['lens_top1'] for m in ('M7', 'M8')})
pred('SG3', 'Linear probe (fit on dev) ≥ 95% accuracy, every latent, M7 and M8',
     all(rd[m]['probe'][k] >= 0.95 for m in ('M7', 'M8') for k in range(3)), {m: rd[m]['probe'] for m in ('M7', 'M8')})
pred('SG4', 'Model accuracy ≥ 95%, M7 and M8', all(RES[t]['model_accuracy']['p'] >= 0.95 for t in ('m7', 'm8')), {t: RES[t]['model_accuracy'] for t in ('m7', 'm8')})
pred('SG5', 'Translation precision ≥ 99.5%, M7 and M8', all(RES[t]['precision']['p'] >= 0.995 for t in ('m7', 'm8')), {t: RES[t]['precision'] for t in ('m7', 'm8')})
pred('SG6', 'Translation coverage ≥ 95%, M7 and M8', all(RES[t]['coverage']['p'] >= 0.95 for t in ('m7', 'm8')), {t: RES[t]['coverage'] for t in ('m7', 'm8')})
pred('SG7', 'Random and off-by-one wrong glosses rejected ≥ 99%, M7 and M8',
     all(RES[t]['faults'][c]['p'] >= 0.99 for t in ('m7', 'm8') for c in ('random', 'off_by_one')),
     {t: {c: RES[t]['faults'][c] for c in ('random', 'off_by_one')} for t in ('m7', 'm8')})
pred('SG8', 'Correct glosses rejected ≤ 2%, M7 and M8', all(RES[t]['faults']['clean']['p'] <= 0.02 for t in ('m7', 'm8')), {t: RES[t]['faults']['clean'] for t in ('m7', 'm8')})
RES['predictions'] = P
json.dump(RES, open(f'/home/claude/a26/a26_{split}_results.json', 'w'), indent=1)
for m in MOD: print(m, json.dumps(rd[m]))
for t in ('m7', 'm8'): print(t, json.dumps({k: v for k, v in RES[t].items() if k != 'vocabulary'}))
for p in P: print(p['id'], p['verdict'])
