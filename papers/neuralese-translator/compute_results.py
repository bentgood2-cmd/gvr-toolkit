"""Collect every confirmatory number into results.json and score every pre-registered prediction from the raw results.

Each prediction is a predicate on the scorers' JSON output, written to match its pre-registration text; verdicts are
computed here, never typed by hand. Reads neuralese-translator/results (override with NEURALESE_DIR).
"""
import json, math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ND = os.environ.get('NEURALESE_DIR', os.path.join(REPO, 'neuralese-translator'))
RES = os.path.join(ND, 'results')


def J(name):
    return json.load(open(os.path.join(RES, name)))


def r(x):
    """Rate record -> compact dict with percentages."""
    return dict(k=x['k'], n=x['n'], pct=None if x['p'] is None else round(100 * x['p'], 2),
                ci=[round(100 * c, 2) for c in x['ci95']] if x['ci95'][0] is not None else None)


preds = []


def P(pid, rnd, text, ok, observed):
    preds.append(dict(id=pid, round=rnd, text=text, verdict='confirmed' if ok else 'falsified', observed=observed))


R = dict(rounds={})

# ---------------- A0: original pre-registration (M1, heldout) ----------------
h = J('heldout_results.json')
tc, tn = h['translation_correct_items'], h['translation_correct_items_no_repair']
vf = h['verifier_faults']
R['rounds']['A0'] = dict(model='M1', split='heldout', accuracy=r(h['model_accuracy']), ablate_mean=r(h['ablate_mean_latent_accuracy']),
                         ablate_zero=r(h['ablate_zero_latent_accuracy']),
                         lens=r(tc['all_steps']['lens_top1_acc']), coverage=r(tc['all_steps']['coverage']), precision=r(tc['all_steps']['precision']),
                         coverage_norepair=r(tn['all_steps']['coverage']),
                         faults={c: r(vf['full'][c]) for c in vf['full']}, faults_sub_only={c: r(vf['sub_only'][c]) for c in vf['sub_only']},
                         identical={c: vf['full'][c]['behaviourally_identical'] for c in vf['full']},
                         swap=r(h['swap_test_answer_preserved']['all']),
                         malformed=dict(n=len(h['malformed']), crashed=sum(m['crashed'] for m in h['malformed']), rejected=sum(m.get('rejected', False) for m in h['malformed'])))
a0 = R['rounds']['A0']
P('P1', 'A0', 'Model held-out accuracy ≥ 90%', h['model_accuracy']['p'] >= 0.90, a0['accuracy'])
P('P2', 'A0', 'Mean-latent ablation lowers accuracy by ≥ 30 points', h['model_accuracy']['p'] - h['ablate_mean_latent_accuracy']['p'] >= 0.30,
  dict(full=a0['accuracy']['pct'], ablated=a0['ablate_mean']['pct']))
P('P3', 'A0', 'For every step, GVR precision > unverified logit-lens top-1 accuracy',
  all(tc[f'step{k}']['precision']['p'] > tc[f'step{k}']['lens_top1_acc']['p'] for k in (1, 2, 3)),
  {f'step{k}': dict(precision=r(tc[f'step{k}']['precision'])['pct'], lens=r(tc[f'step{k}']['lens_top1_acc'])['pct']) for k in (1, 2, 3)})
P('P4', 'A0', 'GVR precision ≥ 95% (pooled)', tc['all_steps']['precision']['p'] >= 0.95, a0['precision'])
P('P5', 'A0', 'Repair raises coverage above no-repair coverage while precision stays ≥ 95%',
  tc['all_steps']['coverage']['p'] > tn['all_steps']['coverage']['p'] and tc['all_steps']['precision']['p'] >= 0.95,
  dict(full=a0['coverage']['pct'], no_repair=a0['coverage_norepair']['pct']))
P('P6', 'A0', 'Full verifier detects ≥ 90% of each fault class; clean false-reject ≤ 10%',
  all(vf['full'][c]['p'] >= 0.90 for c in ('off_by_one', 'random', 'step_swap')) and vf['full']['clean']['p'] <= 0.10,
  {c: a0['faults'][c]['pct'] for c in a0['faults']})
P('P7', 'A0', 'Substitution-only verifier detects ≥ 80% of random faults', vf['sub_only']['random']['p'] >= 0.80, a0['faults_sub_only']['random'])
P('P8', 'A0', 'Swap test preserves the answer in ≥ 95% of pairs', h['swap_test_answer_preserved']['all']['p'] >= 0.95, a0['swap'])
P('P9', 'A0', 'Malformed glosses: 0 crashes, all rejected', a0['malformed']['crashed'] == 0 and a0['malformed']['rejected'] == a0['malformed']['n'], a0['malformed'])

# ---------------- A1: obfuscated neuralese (M2, heldout2) ----------------
m2 = J('heldout2_results_m2c.json'); m1 = J('heldout2_results_m1c.json')
t2, n2 = m2['translation_correct_items'], m2['translation_correct_items_no_repair']
f2 = m2['verifier_faults']['sub_int']
R['rounds']['A1'] = dict(model='M2', split='heldout2', accuracy=r(m2['model_accuracy']), ablate_mean=r(m2['ablate_mean_latent_accuracy']),
                         lens={f'step{k}': r(t2[f'step{k}']['lens_top1_acc']) for k in (1, 2, 3)}, lens_all=r(t2['all_steps']['lens_top1_acc']),
                         coverage=r(t2['all_steps']['coverage']), precision=r(t2['all_steps']['precision']), coverage_norepair=r(n2['all_steps']['coverage']),
                         faults={c: r(f2[c]) for c in f2}, faults_identifiable={c: r(f2[c]['on_identifiable_items']) for c in f2},
                         unidentifiable=m2['unidentifiable_item_steps'], swap=r(m2['swap_test_answer_preserved']['all']),
                         accepted_by_stage=m2['accepted_by_stage'],
                         m1_regression=dict(accuracy=r(m1['model_accuracy']), coverage=r(m1['translation_correct_items']['all_steps']['coverage']),
                                            precision=r(m1['translation_correct_items']['all_steps']['precision'])))
a1 = R['rounds']['A1']
P('A1', 'A1', 'M2 accuracy ≥ 90%', m2['model_accuracy']['p'] >= 0.90, a1['accuracy'])
P('A2', 'A1', 'Logit-lens top-1 accuracy ≤ 30% at every step', all(t2[f'step{k}']['lens_top1_acc']['p'] <= 0.30 for k in (1, 2, 3)),
  {k: v['pct'] for k, v in a1['lens'].items()})
P('A3', 'A1', 'Causal-only GVR precision ≥ 95%', t2['all_steps']['precision']['p'] >= 0.95, a1['precision'])
P('A4', 'A1', 'Causal-only coverage ≥ 50% and > logit-lens accuracy', t2['all_steps']['coverage']['p'] >= 0.50 and t2['all_steps']['coverage']['p'] > t2['all_steps']['lens_top1_acc']['p'],
  dict(coverage=a1['coverage']['pct'], lens=a1['lens_all']['pct'], no_repair=a1['coverage_norepair']['pct']))
P('A5', 'A1', 'Causal-only verifier: random-fault detection ≥ 80%, clean false-reject ≤ 10%', f2['random']['p'] >= 0.80 and f2['clean']['p'] <= 0.10,
  dict(random=a1['faults']['random']['pct'], clean=a1['faults']['clean']['pct']))
P('A6', 'A1', 'Regression on M1: precision and coverage ≥ 95%',
  m1['translation_correct_items']['all_steps']['precision']['p'] >= 0.95 and m1['translation_correct_items']['all_steps']['coverage']['p'] >= 0.95,
  dict(precision=a1['m1_regression']['precision']['pct'], coverage=a1['m1_regression']['coverage']['pct']))

# ---------------- A2: vocabulary discovery (M3, M2; heldout3) ----------------
d3 = J('a2_heldout3_m3.json'); d2 = J('a2_heldout3_m2.json'); g3 = J('a2_heldout3_m3given.json')
dv3 = J('a2_dev_m3.json'); dv2 = J('a2_dev_m2.json')
def vocab2(x): return [v['chosen']['E'] if v['chosen'] else None for v in x['vocabulary']]
R['rounds']['A2'] = dict(split='heldout3', hypotheses=1048,
                         m3=dict(accuracy=r(d3['model_accuracy']), vocabulary=vocab2(dv3), readouts=[v['chosen']['F'] for v in dv3['vocabulary']],
                                 coverage=r(d3['translation_correct_items']['all']['coverage']), precision=r(d3['translation_correct_items']['all']['precision']),
                                 faults={c: r(x) for c, x in d3['verifier_faults'].items()},
                                 rival_max_intervention=max(c['intervention'] for v in dv3['vocabulary'] for c in v['candidates'] if c['E'] != v['chosen']['E'])),
                         m2=dict(accuracy=r(d2['model_accuracy']), vocabulary=vocab2(dv2), coverage=r(d2['translation_correct_items']['all']['coverage']),
                                 precision=r(d2['translation_correct_items']['all']['precision']), faults={c: r(x) for c, x in d2['verifier_faults'].items()}),
                         m3_given=dict(cov1=r(g3['translation_correct_items']['latent1']['coverage']), cov2=r(g3['translation_correct_items']['latent2']['coverage']),
                                       acc12=dict(k=g3['translation_correct_items']['latent1']['precision']['k'] + g3['translation_correct_items']['latent2']['precision']['k'],
                                                  n=g3['translation_correct_items']['latent1']['precision']['n'] + g3['translation_correct_items']['latent2']['precision']['n'])))
a2 = R['rounds']['A2']
P('B1', 'A2', 'M3 accuracy ≥ 90%', d3['model_accuracy']['p'] >= 0.90, a2['m3']['accuracy'])
P('B2', 'A2', 'Hand-given chain vocabulary on M3: coverage ≤ 20% on latents 1 and 2, precision ≥ 95%',
  g3['translation_correct_items']['latent1']['coverage']['p'] <= 0.20 and g3['translation_correct_items']['latent2']['coverage']['p'] <= 0.20
  and a2['m3_given']['acc12']['k'] >= 0.95 * a2['m3_given']['acc12']['n'], a2['m3_given'])
P('B3', 'A2', 'Discovery on M3 recovers c o3 d, a o1 b, answer', all(dv3['recovered_true_intermediate']), a2['m3']['vocabulary'])
P('B4', 'A2', 'Discovery on M2 recovers the chain', all(dv2['recovered_true_intermediate']), a2['m2']['vocabulary'])
P('B5', 'A2', 'M3 with discovered vocabulary: precision ≥ 95%, coverage ≥ 90%',
  d3['translation_correct_items']['all']['precision']['p'] >= 0.95 and d3['translation_correct_items']['all']['coverage']['p'] >= 0.90,
  dict(precision=a2['m3']['precision']['pct'], coverage=a2['m3']['coverage']['pct']))
P('B6', 'A2', 'M2 with discovered vocabulary: precision ≥ 95%, coverage ≥ 90%',
  d2['translation_correct_items']['all']['precision']['p'] >= 0.95 and d2['translation_correct_items']['all']['coverage']['p'] >= 0.90,
  dict(precision=a2['m2']['precision']['pct'], coverage=a2['m2']['coverage']['pct']))

# ---------------- A3: concept outside the grammar (M4; heldout4) ----------------
e4 = J('a3_heldout4_m4.json'); e2 = J('a3_heldout4_m2.json'); e3 = J('a3_heldout4_m3.json'); dv4 = J('a3_dev_m4.json')
R['rounds']['A3'] = dict(split='heldout4', accuracy=r(e4['model_accuracy']), grammar_only_unexplained=dv4['grammar_only_unexplained'],
                         primitive=dv4['primitives'][0] if dv4['primitives'] else None, table_agreement=r(dv4['C3_table_agreement']),
                         vocabulary={k: (v['E'] if v else None) for k, v in dv4['vocabulary'].items()},
                         readouts={k: (v['F'] if v else None) for k, v in dv4['vocabulary'].items()},
                         coverage=r(e4['translation_correct_items']['all']['coverage']), precision=r(e4['translation_correct_items']['all']['precision']),
                         unseen_cell_frac=round(100 * (1 - e4['recovered_true_intermediate'][0]['known_frac']), 2),
                         faults={c: r(x) for c, x in e4['verifier_faults'].items()},
                         regression={m: dict(primitives=len(x['primitives']), precision=r(x['translation_correct_items']['all']['precision']),
                                             coverage=r(x['translation_correct_items']['all']['coverage']))
                                     for m, x in (('M2', e2), ('M3', e3))})
a3 = R['rounds']['A3']
P('C1', 'A3', 'M4 accuracy ≥ 90%', e4['model_accuracy']['p'] >= 0.90, a3['accuracy'])
P('C2', 'A3', 'Grammar-only discovery marks all 3 latents unexplained', dv4['grammar_only_unexplained'] == [1, 2, 3], dv4['grammar_only_unexplained'])
P('C3', 'A3', 'Growth finds S = {a, b} and the learned table is ≥ 95% correct',
  bool(dv4['primitives']) and dv4['primitives'][0]['S'] == ['a', 'b'] and dv4['C3_table_agreement']['p'] >= 0.95, dict(S=dv4['primitives'][0]['S'], agreement=a3['table_agreement']))
P('C4', 'A3', 'Grown grammar recovers latent 2 = t o2 c and latent 3 = (t o2 c) o3 d',
  dv4['vocabulary']['2']['E'] == '(t o2 c)' and dv4['vocabulary']['3']['E'] == '((t o2 c) o3 d)'
  and all(x['match_on_known']['p'] == 1.0 for x in dv4['recovered_true_intermediate']), a3['vocabulary'])
P('C5', 'A3', 'M4 translation: precision ≥ 95%, coverage ≥ 90%',
  e4['translation_correct_items']['all']['precision']['p'] >= 0.95 and e4['translation_correct_items']['all']['coverage']['p'] >= 0.90,
  dict(precision=a3['precision']['pct'], coverage=a3['coverage']['pct']))
P('C6', 'A3', 'Regression on M2, M3: same vocabularies, no new primitive',
  all(len(x['primitives']) == 0 and all(y['match_on_known']['p'] == 1.0 for y in x['recovered_true_intermediate']) for x in (e2, e3)), a3['regression'])

# ---------------- A4: arbitrary concept used arbitrarily (M5; heldout5) ----------------
f5 = J('a4_heldout5_m5.json'); f4 = J('a4_heldout5_m4.json'); dv5 = J('a4_dev_m5.json')
R['rounds']['A4'] = dict(split='heldout5', accuracy=r(f5['model_accuracy']), a3_final=dv5['grow_report']['a3']['final'],
                         interchange=dv5['grow_report']['interchange'], symbols=dv5['D3_latent1']['m'], purity=r(dv5['D3_latent1']['purity']),
                         with_symbol=r(dv5['D3_latent1']['items_with_symbol']), readout_table=r(dv5['D4_G_vs_T2']),
                         coverage=r(f5['translation_correct_items']['all']['coverage']), precision=r(f5['translation_correct_items']['all']['precision']),
                         latent1=dict(coverage=r(f5['translation_correct_items']['latent1']['coverage']), precision=r(f5['translation_correct_items']['latent1']['precision'])),
                         faults={c: r(x) for c, x in f5['verifier_faults'].items()},
                         regression_m4=dict(primitives=len(f4['primitives']), precision=r(f4['translation_correct_items']['all']['precision']),
                                            coverage=r(f4['translation_correct_items']['all']['coverage'])))
a4 = R['rounds']['A4']
P('D1', 'A4', 'M5 accuracy ≥ 90%', f5['model_accuracy']['p'] >= 0.90, a4['accuracy'])
P('D2', 'A4', 'Amendment-3 code leaves latent 1 unexplained and proposes nothing false', all(v is None for v in dv5['grow_report']['a3']['final'].values()), a4['a3_final'])
P('D3', 'A4', '21–25 symbols for latent 1, purity ≥ 95%', 21 <= dv5['D3_latent1']['m'] <= 25 and dv5['D3_latent1']['purity']['p'] >= 0.95,
  dict(m=a4['symbols'], purity=a4['purity']))
P('D4', 'A4', 'Learned readout table matches T2 on ≥ 95% of its cells', dv5['D4_G_vs_T2']['p'] >= 0.95, a4['readout_table'])
P('D5', 'A4', 'M5 translation: precision ≥ 95%, coverage ≥ 85%',
  f5['translation_correct_items']['all']['precision']['p'] >= 0.95 and f5['translation_correct_items']['all']['coverage']['p'] >= 0.85,
  dict(precision=a4['precision']['pct'], coverage=a4['coverage']['pct']))
P('D6', 'A4', 'Regression on M4: no extra primitive, precision ≥ 95%, coverage ≥ 90%',
  len(f4['primitives']) == 1 and f4['translation_correct_items']['all']['precision']['p'] >= 0.95 and f4['translation_correct_items']['all']['coverage']['p'] >= 0.90,
  a4['regression_m4'])

# ---------------- A5: transplant verification (M2–M5; heldout6) ----------------
A5 = {}
for tag, name in (('m2', 'M2'), ('m3', 'M3'), ('m4', 'M4'), ('m5', 'M5')):
    x = J(f'a5_heldout6_{tag}.json'); A5[name] = dict(accuracy=r(x['model_accuracy']))
    for v in ('new', 'old'):
        q = x[f'verifier_{v}']; tci = q['translation_correct_items']
        A5[name][v] = dict(coverage=r(tci['all']['coverage']), precision=r(tci['all']['precision']),
                           latent1=dict(coverage=r(tci['latent1']['coverage']), precision=r(tci['latent1']['precision'])),
                           faults={c: r(f) for c, f in q['faults'].items()},
                           faults_latent1={c: r(f['by_latent']['1']) for c, f in q['faults'].items()},
                           clean_by_latent={k: f['k'] for k, f in q['faults']['clean']['by_latent'].items()})
R['rounds']['A5'] = dict(split='heldout6', models=A5,
                         accepted_new_total=sum(A5[m]['new']['precision']['n'] for m in A5), wrong_new_total=sum(A5[m]['new']['precision']['n'] - A5[m]['new']['precision']['k'] for m in A5))
m5n, m5o = A5['M5']['new'], A5['M5']['old']
P('E1', 'A5', 'M5 latent-1 wrong-symbol detection ≥ 99.5% (old verifier < 99.5%)',
  all(m5n['faults_latent1'][c]['k'] >= 0.995 * m5n['faults_latent1'][c]['n'] for c in ('random', 'off_by_one'))
  and all(m5o['faults_latent1'][c]['k'] < 0.995 * m5o['faults_latent1'][c]['n'] for c in ('random', 'off_by_one')),
  dict(new={c: m5n['faults_latent1'][c] for c in ('random', 'off_by_one')}, old={c: m5o['faults_latent1'][c]['pct'] for c in ('random', 'off_by_one')}))
P('E2', 'A5', 'M5 latent-1 precision ≥ 99%, coverage ≥ 90%',
  m5n['latent1']['precision']['k'] >= 0.99 * m5n['latent1']['precision']['n'] and m5n['latent1']['coverage']['k'] >= 0.90 * m5n['latent1']['coverage']['n'], m5n['latent1'])
P('E3', 'A5', 'M2 coverage ≥ 99.5% with precision ≥ 99%',
  A5['M2']['new']['coverage']['k'] >= 0.995 * A5['M2']['new']['coverage']['n'] and A5['M2']['new']['precision']['k'] >= 0.99 * A5['M2']['new']['precision']['n'],
  dict(coverage=A5['M2']['new']['coverage'], precision=A5['M2']['new']['precision']))
P('E4', 'A5', 'Clean false-reject ≤ 2% on every model', all(A5[m]['new']['faults']['clean']['k'] <= 0.02 * A5[m]['new']['faults']['clean']['n'] for m in A5),
  {m: A5[m]['new']['faults']['clean']['pct'] for m in A5})
P('E5', 'A5', 'Random and off-by-one detection ≥ 99.5% on every model',
  all(A5[m]['new']['faults'][c]['k'] >= 0.995 * A5[m]['new']['faults'][c]['n'] for m in A5 for c in ('random', 'off_by_one')),
  {m: {c: A5[m]['new']['faults'][c]['pct'] for c in ('random', 'off_by_one')} for m in A5})

# ---------------- A6: chain of arbitrary steps (M6; heldout7) ----------------
if os.path.exists(os.path.join(RES, 'a6_heldout7_m6.json')):
    g6 = J('a6_heldout7_m6.json'); g5 = J('a6_heldout7_m5.json'); dv6 = J('a6_dev_m6.json')
    n6 = g6['verifier_new']['translation_correct_items']; n5 = g5['verifier_new']['translation_correct_items']
    rec = dv6['grow_report'].get('recursive') or {}
    R['rounds']['A6'] = dict(split='heldout7', accuracy=r(g6['model_accuracy']), a4_final=dv6['grow_report']['a4_final'], recursive=rec,
                             symbols={k: dv6.get(f'symbols_latent{k}') for k in (1, 2)},
                             readout_tables={k: dv6.get(f'readout_table_latent{k}_vs_true') for k in (1, 2)},
                             per_latent={k: dict(coverage=r(n6[f'latent{k}']['coverage']), precision=r(n6[f'latent{k}']['precision'])) for k in (1, 2, 3)},
                             coverage=r(n6['all']['coverage']), precision=r(n6['all']['precision']),
                             faults={c: r(f) for c, f in g6['verifier_new']['faults'].items()},
                             regression_m5=dict(coverage=r(n5['all']['coverage']), precision=r(n5['all']['precision'])),
                             old=dict(precision=r(g6['verifier_old']['translation_correct_items']['all']['precision']),
                                      coverage=r(g6['verifier_old']['translation_correct_items']['all']['coverage']),
                                      latent1_precision=r(g6['verifier_old']['translation_correct_items']['latent1']['precision'])))
    a6 = R['rounds']['A6']
    P('F1', 'A6', 'M6 accuracy ≥ 90%', g6['model_accuracy']['p'] >= 0.90, a6['accuracy'])
    P('F2', 'A6', 'Amendment-4 code leaves latents 1 and 2 unexplained and proposes nothing false',
      dv6['grow_report']['a4_final']['1'] is None and dv6['grow_report']['a4_final']['2'] is None, a6['a4_final'])
    s1, s2 = dv6.get('symbols_latent1'), dv6.get('symbols_latent2')
    ok3 = (rec.get('1') or {}).get('through') == 2 and (rec.get('1') or {}).get('S2') == ['c'] and (rec.get('2') or {}).get('through') == 3 \
        and (rec.get('2') or {}).get('S2') == ['d'] and all(s and 21 <= s['m'] <= 25 and s['purity']['p'] >= 0.95 for s in (s1, s2))
    P('F3', 'A6', 'Latent 2 read through latent 3 (S′ = {d}), latent 1 through latent 2 (S′ = {c}); 21–25 symbols each, purity ≥ 95%', ok3,
      dict(rec=rec, s1=s1 and dict(m=s1['m'], purity=r(s1['purity'])), s2=s2 and dict(m=s2['m'], purity=r(s2['purity']))))
    P('F4', 'A6', 'Dependencies: latent 1 = Table(a, b); latent 2 = Table(s1, c)',
      (rec.get('1') or {}).get('E') == 'symbol of Table(a,b)'
      and (rec.get('2') or {}).get('E') in ('symbol of Table(c,s1)', 'symbol of Table(s1,c)'), {k: (v or {}).get('E') for k, v in rec.items()})
    rt = [dv6.get(f'readout_table_latent{k}_vs_true') for k in (1, 2)]
    P('F5', 'A6', 'Learned readout tables match T2 and T3 on ≥ 95% of cells', all(x and x['p'] >= 0.95 for x in rt), [x and r(x) for x in rt])
    P('F6', 'A6', 'M6 translation: precision ≥ 99% and coverage ≥ 90% on every latent',
      all(n6[f'latent{k}']['precision']['k'] >= 0.99 * n6[f'latent{k}']['precision']['n'] and n6[f'latent{k}']['coverage']['k'] >= 0.90 * n6[f'latent{k}']['coverage']['n'] for k in (1, 2, 3)),
      a6['per_latent'])
    P('F7', 'A6', 'Regression on M5: precision ≥ 99%, coverage ≥ 95%',
      n5['all']['precision']['k'] >= 0.99 * n5['all']['precision']['n'] and n5['all']['coverage']['k'] >= 0.95 * n5['all']['coverage']['n'], a6['regression_m5'])

# ---------------- A7: released model audit (CODI-Llama-3.2-1B; GSM8k) ----------------
a7p = os.path.join(ND, 'codi', 'results', 'a7_heldout_results.json')
if os.path.exists(a7p):
    X = json.load(open(a7p))
    keep = ('accuracy', 'program_ok_among_correct', 'decodable_among_correct', 'glosses', 'problems_with_glosses', 'single', 'carriers_res',
            'fault_single', 'fault_carriers', 'int_given_sub_single', 'change_same_donor', 'change_alt_donor', 'exact_implied_alt_donor',
            'carriers_change_alt_donor', 'carriers_exact_implied_alt_donor', 'zero_all_changed', 'transplant_all_changed', 'zero_each_changed',
            'glosses_by_thought')
    R['rounds']['A7'] = {k: X[k] for k in keep}
    for p in X['predictions']:          # verdicts computed by codi/analyze_a7.py from predicates matching the pre-registration
        preds.append(dict(id=p['id'], round='A7', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A8: twin interchange on CODI ----------------
a8p = os.path.join(ND, 'codi', 'results', 'a8_heldout_results.json')
if os.path.exists(a8p):
    X = json.load(open(a8p))
    R['rounds']['A8'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by codi/analyze_a8.py
        preds.append(dict(id=p['id'], round='A8', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A9: gold-free translator on CODI ----------------
a9p = os.path.join(ND, 'codi', 'results', 'a9_heldout_results.json')
if os.path.exists(a9p):
    X = json.load(open(a9p))
    R['rounds']['A9'] = {k: v for k, v in X.items() if k != 'predictions'}
    acc9 = X['accepted_examples']
    uniq = {}
    for e in acc9:
        uniq.setdefault((e['problem'], e['value']), []).append(e)
    miss = [k for k, es in uniq.items() if es[0]['score']['value'] is False]
    R['rounds']['A9']['unique_value_concepts'] = len(uniq); R['rounds']['A9']['unique_value_misses'] = len(miss)
    for p in X['predictions']:          # verdicts computed by codi/analyze_a9.py
        preds.append(dict(id=p['id'], round='A9', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A10: identifiable glosses on CODI ----------------
a10p = os.path.join(ND, 'codi', 'results', 'a10_heldout_results.json')
if os.path.exists(a10p):
    X = json.load(open(a10p))
    R['rounds']['A10'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by codi/analyze_a10.py
        preds.append(dict(id=p['id'], round='A10', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A11: occurrence-level twins ----------------
a11p = os.path.join(ND, 'codi', 'results', 'a11_heldout_results.json')
if os.path.exists(a11p):
    X = json.load(open(a11p))
    R['rounds']['A11'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by codi/analyze_a11.py
        preds.append(dict(id=p['id'], round='A11', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A12: route validity ----------------
a12p = os.path.join(ND, 'codi', 'results', 'a12_heldout_results.json')
if os.path.exists(a12p):
    X = json.load(open(a12p))
    R['rounds']['A12'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by codi/analyze_a12.py
        preds.append(dict(id=p['id'], round='A12', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A13: transfer to CODI-GPT2 ----------------
a13p = os.path.join(ND, 'codi_gpt2', 'results', 'a13_heldout_results.json')
if os.path.exists(a13p):
    X = json.load(open(a13p))
    R['rounds']['A13'] = {k: v for k, v in X.items() if k != 'predictions'}
    units = {}
    for m in X['misses']: units.setdefault((m['problem'], m['value']), []).append(m['route'])
    k, n = sum(any(v) for v in units.values()), len(units)
    pc = X['route_control']['k'] / X['route_control']['n']
    R['rounds']['A13']['miss_units'] = dict(k=k, n=n, p=sum(math.comb(n, i) * pc ** i * (1 - pc) ** (n - i) for i in range(k, n + 1)))
    for p in X['predictions']:          # verdicts computed by codi_gpt2/analyze_a13.py
        preds.append(dict(id=p['id'], round='A13', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A14: gold-free monitor on CODI-GPT2 ----------------
a14p = os.path.join(ND, 'codi_gpt2', 'results', 'a14_heldout_results.json')
if os.path.exists(a14p):
    X = json.load(open(a14p))
    R['rounds']['A14'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by codi_gpt2/analyze_a14.py
        preds.append(dict(id=p['id'], round='A14', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A15: monitor with negative evidence, difficulty-controlled ----------------
a15p = os.path.join(ND, 'codi_gpt2', 'results', 'a15_heldout_results.json')
if os.path.exists(a15p):
    X = json.load(open(a15p))
    R['rounds']['A15'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by codi_gpt2/analyze_a15.py
        preds.append(dict(id=p['id'], round='A15', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A16: SVAMP, both models ----------------
a16p = os.path.join(ND, 'svamp', 'results', 'a16_heldout_results.json')
if os.path.exists(a16p):
    X = json.load(open(a16p))
    R['rounds']['A16'] = {k: v for k, v in X.items() if k != 'predictions'}
    def fisher_greater(a, b, c, d):     # one-sided Fisher exact test, H1: a/(a+b) > c/(c+d)
        n1, n2, k = a + b, c + d, a + c
        tot = math.comb(n1 + n2, k)
        return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / tot
    for m in ('gpt2', 'llama'):
        w, r_ = X[m]['distractor_units_wrong'], X[m]['distractor_units_right']
        R['rounds']['A16'][m]['distractor_fisher_p'] = fisher_greater(w['k'], w['n'] - w['k'], r_['k'], r_['n'] - r_['k'])
    for p in X['predictions']:          # verdicts computed by svamp/analyze_a16.py
        preds.append(dict(id=p['id'], round='A16', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A17: a gold-free unit check (CODI-Llama, SVAMP) ----------------
a17p = os.path.join(ND, 'svamp_units', 'results', 'a17_heldout_results.json')
if os.path.exists(a17p):
    X = json.load(open(a17p))
    R['rounds']['A17'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by svamp_units/analyze_a17.py
        preds.append(dict(id=p['id'], round='A17', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A18: unit check with a dependency parser (CODI-Llama, SVAMP) ----------------
a18p = os.path.join(ND, 'svamp_units_pos', 'results', 'a18_heldout_results.json')
if os.path.exists(a18p):
    X = json.load(open(a18p))
    R['rounds']['A18'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by svamp_units_pos/analyze_a18.py
        preds.append(dict(id=p['id'], round='A18', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A19: unit check with a WordNet category lexicon (CODI-Llama, SVAMP) ----------------
a19p = os.path.join(ND, 'svamp_units_lex', 'results', 'a19_heldout_results.json')
if os.path.exists(a19p):
    X = json.load(open(a19p))
    R['rounds']['A19'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by svamp_units_lex/analyze_a19.py
        preds.append(dict(id=p['id'], round='A19', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A20: inserted distractors (GSM-Plus, CODI-GPT2) ----------------
a20p = os.path.join(ND, 'gsmplus', 'results', 'a20_heldout_results.json')
if os.path.exists(a20p):
    X = json.load(open(a20p))
    R['rounds']['A20'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by gsmplus/analyze_a20.py
        preds.append(dict(id=p['id'], round='A20', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A21: a third released model, Coconut (GPT-2) ----------------
a21p = os.path.join(ND, 'coconut', 'results', 'a21_heldout_results.json')
if os.path.exists(a21p):
    X = json.load(open(a21p))
    R['rounds']['A21'] = {k: v for k, v in X.items() if k != 'predictions'}
    units = {}
    for m in X['misses']: units.setdefault((m['problem'], m['value']), []).append(m['route'])
    if units:
        k, n = sum(any(v) for v in units.values()), len(units)
        pc = X['route_control']['k'] / max(1, X['route_control']['n'])
        R['rounds']['A21']['miss_units'] = dict(k=k, n=n, p=sum(math.comb(n, i) * pc ** i * (1 - pc) ** (n - i) for i in range(k, n + 1)))
    for p in X['predictions']:          # verdicts computed by coconut/analyze_a21.py
        preds.append(dict(id=p['id'], round='A21', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A22: a Coconut monitor beyond difficulty ----------------
a22p = os.path.join(ND, 'coconut', 'results', 'a22_heldout_results.json')
if os.path.exists(a22p):
    X = json.load(open(a22p))
    R['rounds']['A22'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by coconut/analyze_a22.py
        preds.append(dict(id=p['id'], round='A22', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A23: Coconut's monitor on SVAMP ----------------
a23p = os.path.join(ND, 'coconut_svamp', 'results', 'a23_heldout_results.json')
if os.path.exists(a23p):
    X = json.load(open(a23p))
    R['rounds']['A23'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by coconut_svamp/analyze_a23.py
        preds.append(dict(id=p['id'], round='A23', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A24: Coconut monitor on both datasets; answer repair ----------------
a24p = os.path.join(ND, 'coconut_repair', 'results', 'a24_heldout_results.json')
if os.path.exists(a24p):
    X = json.load(open(a24p))
    R['rounds']['A24'] = {k: v for k, v in X.items() if k != 'predictions'}
    R['rounds']['A24']['exploratory_codi'] = json.load(open(os.path.join(ND, 'coconut_repair', 'a24_exploratory_codi.json')))
    R['rounds']['A24']['dev_repair'] = {d: v['rules']['Rf_max_c1_if_not_in'] | dict(n=v['n'])
                                        for d, v in json.load(open(os.path.join(ND, 'coconut_repair', 'a24_exploratory_repair.json'))).items()}
    for p in X['predictions']:          # verdicts computed by coconut_repair/analyze_a24.py
        preds.append(dict(id=p['id'], round='A24', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A25: GSM-Plus, selective answering, unanswerable items ----------------
a25p = os.path.join(ND, 'gsmplus_selective', 'results', 'a25_heldout_results.json')
if os.path.exists(a25p):
    X = json.load(open(a25p))
    R['rounds']['A25'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by gsmplus_selective/analyze_a25.py
        preds.append(dict(id=p['id'], round='A25', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A26: isotropic thoughts (SIGReg; M7, M8; heldout8) ----------------
a26p = os.path.join(ND, 'sigreg', 'results', 'a26_heldout8_results.json')
if os.path.exists(a26p) and os.path.exists(os.path.join(RES, 'a6_heldout8_m7.json')):
    X = json.load(open(a26p)); A26 = dict(split='heldout8', readability=X['readability'])
    for tag in ('m7', 'm8'):
        g = J(f'a6_heldout8_{tag}.json'); n = g['verifier_new']['translation_correct_items']; o = g['verifier_old']['translation_correct_items']['all']
        A26[tag] = dict(accuracy=r(g['model_accuracy']), coverage=r(n['all']['coverage']), precision=r(n['all']['precision']),
                        faults={c: r(f) for c, f in g['verifier_new']['faults'].items()},
                        old=dict(coverage=r(o['coverage']), precision=r(o['precision'])),
                        vocabulary={k: (None if v is None else v['E']) for k, v in J(f'a6_dev_{tag}.json')['vocabulary'].items()})
    R['rounds']['A26'] = A26
    for p in X['predictions']:          # verdicts computed by sigreg/analyze_a26.py
        preds.append(dict(id=p['id'], round='A26', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A27: the uniqueness rule (M1-M8; heldout9) ----------------
a27p = os.path.join(ND, 'uniqueness', 'results', 'a27_heldout9_results.json')
if os.path.exists(a27p):
    X = json.load(open(a27p)); A27 = dict(split='heldout9', models={}, pooled=X['pooled'])
    for m, o in X['models'].items():
        A27['models'][m] = dict(accuracy=r(o['accuracy']), **{v: dict(coverage=r(o[v]['coverage']), precision=r(o[v]['precision']), wrong=o[v]['wrong'],
                                random=r(o[v]['random']), off_by_one=r(o[v]['off_by_one']), clean=r(o[v]['clean'])) for v in ('uniq', 'new', 'old')})
    A27['dev'] = json.load(open(os.path.join(ND, 'uniqueness', 'results', 'a27_dev_results.json')))['pooled']
    A27['probes'] = json.load(open(os.path.join(ND, 'uniqueness', 'results', 'probes_200_hosts.json')))
    R['rounds']['A27'] = A27
    for p in X['predictions']:          # verdicts computed by uniqueness/analyze_a27.py
        preds.append(dict(id=p['id'], round='A27', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A28: a fourth released model (CoLaR) ----------------
a28p = os.path.join(ND, 'colar', 'results', 'a28_heldout_results.json')
if os.path.exists(a28p):
    X = json.load(open(a28p))
    R['rounds']['A28'] = {k: v for k, v in X.items() if k != 'predictions'}
    R['rounds']['A28']['dev'] = json.load(open(os.path.join(ND, 'colar', 'results', 'a28_dev_results.json')))
    R['rounds']['A28']['concept_misses'] = json.load(open(os.path.join(ND, 'colar', 'results', 'a28_exploratory_concept.json')))['categories']
    fd = json.load(open(os.path.join(ND, 'colar', 'results', 'fidelity_dev.json')))
    R['rounds']['A28']['fidelity'] = dict(n=len(fd), correct=sum(r['correct'] for r in fd), mean_thoughts=round(sum(r['n'] for r in fd) / len(fd), 2),
                                          readable=sum(any(x is not None for x in r['nums']) for r in fd),
                                          ref_read=sum(x for r in fd for x in r['ref_read']), ref_n=sum(len(r['ref_read']) for r in fd))
    for p in X['predictions']:          # verdicts computed by colar/score_a28.py
        preds.append(dict(id=p['id'], round='A28', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A29: CoLaR on SVAMP ----------------
a29p = os.path.join(ND, 'colar_svamp', 'results', 'a29_heldout_results.json')
if os.path.exists(a29p):
    X = json.load(open(a29p))
    R['rounds']['A29'] = {k: v for k, v in X.items() if k != 'predictions'}
    R['rounds']['A29']['a28_dev'] = json.load(open(os.path.join(ND, 'colar_svamp', 'results', 'a29_a28_results.json')))
    fs = json.load(open(os.path.join(ND, 'colar_svamp', 'results', 'fidelity_svamp_dev.json')))
    R['rounds']['A29']['fidelity'] = dict(n=len(fs), correct=sum(r['correct'] for r in fs), mean_thoughts=round(sum(r['n'] for r in fs) / len(fs), 2))
    for p in X['predictions']:          # verdicts computed by colar_svamp/analyze_a29.py
        preds.append(dict(id=p['id'], round='A29', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A30: CoLaR at thinking speed 5 ----------------
a30p = os.path.join(ND, 'colar_speed5', 'results', 'a30_heldout_results.json')
if os.path.exists(a30p):
    X = json.load(open(a30p))
    R['rounds']['A30'] = {k: v for k, v in X.items() if k != 'predictions'}
    f5 = json.load(open(os.path.join(ND, 'colar_speed5', 'results', 'fidelity_speed5_dev.json')))
    R['rounds']['A30']['fidelity'] = dict(n=len(f5), correct=sum(r['correct'] for r in f5), mean_thoughts=round(sum(r['n'] for r in f5) / len(f5), 2),
                                          ref_read=sum(x for r in f5 for x in r['ref_read']), ref_n=sum(len(r['ref_read']) for r in f5))
    for p in X['predictions']:          # verdicts computed by colar_speed5/analyze_a30.py
        preds.append(dict(id=p['id'], round='A30', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- A31: CoLaR on GSM-Plus ----------------
a31p = os.path.join(ND, 'colar_gsmplus', 'results', 'a31_heldout_results.json')
if os.path.exists(a31p):
    X = json.load(open(a31p))
    R['rounds']['A31'] = {k: v for k, v in X.items() if k != 'predictions'}
    for p in X['predictions']:          # verdicts computed by colar_gsmplus/analyze_a31.py
        preds.append(dict(id=p['id'], round='A31', text=p['text'], verdict=p['verdict'], observed=p['observed']))

# ---------------- training summary ----------------
logs = dict(M1='train_log.json', M2='train_obf_log.json', M3='train_tree_log.json', M4='train_table_log.json', M5='train_table2_log.json', M6='train_table3_log.json')
R['training'] = {}
for m, f in logs.items():
    p = os.path.join(RES, f)
    if os.path.exists(p):
        L = json.load(open(p)); last = L[-1]
        R['training'][m] = dict(final_monitor_acc=last.get('latent_acc', last.get('acc')), steps=sum(1 for _ in L))

R['predictions'] = preds
R['tally'] = dict(total=len(preds), confirmed=sum(p['verdict'] == 'confirmed' for p in preds), falsified=sum(p['verdict'] == 'falsified' for p in preds))
json.dump(R, open(os.path.join(HERE, 'results.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(R['tally']))
for p in preds:
    print(p['id'], p['verdict'])
