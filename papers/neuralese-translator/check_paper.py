"""Check every reported number in the paper (and the docs' headline numbers) against results.json.

Run compute_results.py and build_paper.py first. Exit 1 on any mismatch. Each check builds the expected text from the
computed results and requires it to occur in the document; numbers are never copied into this file by hand.
Modelled on papers/lean-humanizer/check_paper.py.
"""
import json, os, re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ND = os.environ.get('NEURALESE_DIR', os.path.join(REPO, 'neuralese-translator'))
R = json.load(open(os.path.join(HERE, 'results.json')))
RD = R['rounds']
paper = open(os.path.join(HERE, 'neuralese-translator-paper.md'), encoding='utf-8').read()
docs = {f: open(os.path.join(ND, *f.split('/')), encoding='utf-8').read() for f in ('README.md', 'docs/EVALUATION.md')
        if os.path.exists(os.path.join(ND, *f.split('/')))}
fails, n = [], 0


def need(text, options, where='paper', label=''):
    global n
    n += 1
    options = [options] if isinstance(options, str) else options
    if not any(o in text for o in options):
        fails.append(f'{where}: {label or options[0]!r} not found (expected one of {options[:3]})')


def c(x):  # thousands separator
    return f'{x:,}'


def p(v, d=2):
    x = v['pct'] if isinstance(v, dict) else v
    return f'{x:.{d}f}'.rstrip('0').rstrip('.') if x not in (0, 100) else f'{int(x)}'


def kn(v, sep='/'):
    return f"{c(v['k'])}{sep}{c(v['n'])}"


a0, a1, a2, a3, a4, a5 = (RD[k] for k in ('A0', 'A1', 'A2', 'A3', 'A4', 'A5'))
M5 = a5['models']

# ---- abstract ----
need(paper, f"{c(a5['accepted_new_total'])} of {c(a5['accepted_new_total'])} accepted glosses", label='abstract A5 total')
assert a5['wrong_new_total'] == 0 or fails.append('A5 wrong total is not 0; abstract says none wrong')
need(paper, f"{a1['lens_all']['k']} of {c(a1['lens_all']['n'])} correct", label='abstract lens')
cl = [M5[m]['new']['faults']['clean'] for m in M5]
need(paper, f"{p(min(cl, key=lambda v: v['pct']))}–{p(max(cl, key=lambda v: v['pct']))}% of correct glosses were rejected", label='abstract FR range')
need(paper, f"{c(a2['hypotheses'])} hypotheses", label='hypotheses')
need(paper, f"Of {R['tally']['total']} pre-registered predictions, {R['tally']['confirmed']} held", label='abstract tally')
every_rejected = all(M5[m]['new']['faults'][f]['k'] == M5[m]['new']['faults'][f]['n'] for m in M5 for f in ('random', 'off_by_one'))
if every_rejected:
    need(paper, 'every planted wrong gloss was rejected', label='abstract all faults')

# ---- A0 ----
need(paper, f"{p(a0['ablate_mean'])}% ({kn(a0['ablate_mean'])})", label='A0 ablation')
need(paper, f"{p(a0['faults']['random'])}% ({kn(a0['faults']['random'])})", label='A0 random/off detection')
need(paper, f"{p(a0['faults']['step_swap'])}% ({kn(a0['faults']['step_swap'])})", label='A0 step swap')
need(paper, f"({kn(a0['faults']['clean'])})", label='A0 clean')
idn = a0['identical']
need(paper, f"{idn['off_by_one']}, {idn['random']} and {idn['step_swap']} cases", label='A0 identical')
need(paper, f"{kn(a0['swap'], ' of ')} pairs", label='A0 swap')
need(paper, f"All {a0['malformed']['n']} malformed glosses were rejected", label='A0 malformed')
assert a0['malformed']['crashed'] == 0

# ---- A1 ----
need(paper, f"{p(a1['accuracy'])}% accuracy ({kn(a1['accuracy'])})", label='A1 accuracy')
need(paper, f"({kn(a1['coverage_norepair'])})", label='A1 no repair')
need(paper, f"{p(a1['coverage'])}% of steps ({kn(a1['coverage'])})", label='A1 coverage')
assert a1['precision']['k'] == a1['precision']['n']
need(paper, f"all {a1['faults']['clean']['k']} rejected clean glosses", label='A1 clean rejected')
assert a1['faults_identifiable']['clean']['k'] == 0
need(paper, f"remaining {c(a1['faults_identifiable']['clean']['n'])} steps", label='A1 identifiable')

# ---- A2 ----
for v in a2['m3']['vocabulary'][:2] + a2['m3']['readouts']:
    need(paper, f'`{v}`', label=f'A2 vocab {v}')
need(paper, f"scored {a2['m3']['rival_max_intervention']:.1f} under intervention", label='A2 rivals')
need(paper, f"{p(a2['m3']['coverage'])}% coverage on M3 ({kn(a2['m3']['coverage'])})", label='A2 M3')
need(paper, f"{p(a2['m2']['coverage'])}% on M2 ({kn(a2['m2']['coverage'])})", label='A2 M2')
need(paper, f"covering {p(a2['m3_given']['cov1'])}% of latent-1 steps and {p(a2['m3_given']['cov2'])}% of latent-2", label='A2 given cov')
need(paper, f"Its {a2['m3_given']['acc12']['k']} accepted glosses", label='A2 given n')

# ---- A3 ----
pr = a3['primitive']
need(paper, f"learned {pr['cells']} cells", label='A3 cells'); assert a3['table_agreement']['k'] == a3['table_agreement']['n']
for k in ('1', '2', '3'):
    need(paper, f"`{a3['vocabulary'][k]}`", label=f'A3 vocab {k}')
need(paper, f"{p(a3['coverage'])}% coverage ({kn(a3['coverage'])})", label='A3 coverage')
need(paper, f"{p(a3['unseen_cell_frac'])}% of held-out problems", label='A3 unseen')

# ---- A4 ----
need(paper, f"into {a4['symbols']} symbols", label='A4 symbols')
need(paper, f"{p(a4['with_symbol'], 1)}% of development problems", label='A4 with symbol')
need(paper, f"{kn(a4['readout_table'], ' of ')} cells", label='A4 readout table')
need(paper, f"{p(a4['precision'])}% ({kn(a4['precision'])}) at {p(a4['coverage'])}% coverage", label='A4 translation')
need(paper, f"{p(a4['faults']['random'])}% of random and {p(a4['faults']['off_by_one'])}% of off-by-one", label='A4 faults')
need(paper, f"cross-validated accuracy {round(a4['interchange']['cv_acc'], 2)}", label='A4 cv')

# ---- A5 ----
o5 = M5['M5']['old']['faults_latent1']
lo, hi = sorted([o5['random']['pct'], o5['off_by_one']['pct']])
need(paper, f"rose from {p(lo)}–{p(hi)}% to 100%", label='A5 M5 latent-1 detection')
need(paper, f"accepted {c(a5['accepted_new_total'])} glosses, none wrong", label='A5 total')
ratio = {m: M5[m]['old']['faults']['clean']['pct'] / M5[m]['new']['faults']['clean']['pct'] for m in M5 if M5[m]['new']['faults']['clean']['k']}
need(paper, f"about {round(ratio['M4'])} (M4) to {round(ratio['M5'])} (M5)", label='A5 ratios')
assert M5['M3']['new']['faults']['clean']['k'] == 0
m4c = M5['M4']['new']
need(paper, f"({m4c['clean_by_latent']['3']} of {m4c['faults']['clean']['k']})", label='A5 M4 latent 3')

# ---- A6 ----
if 'A6' in RD:
    a6 = RD['A6']
    need(paper, f"{p(a6['accuracy'])}% ({kn(a6['accuracy'])})", label='A6 accuracy')
    need(paper, f"{p(a6['precision'])}% ({kn(a6['precision'])})", label='A6 precision')
    need(paper, f"{p(a6['coverage'])}% ({kn(a6['coverage'])})", label='A6 coverage')
    need(paper, f"{a6['faults']['clean']['k']} correct glosses were rejected", label='A6 clean')
    assert all(a6['faults'][f]['k'] == a6['faults'][f]['n'] for f in ('random', 'off_by_one'))
    o = a6['old']['precision']
    need(paper, f"accepted {o['n'] - o['k']} wrong glosses: its precision was {p(o)}% overall and {p(a6['old']['latent1_precision'])}% on latent 1", label='A6 old')
    s1, s2 = a6['symbols']['1'], a6['symbols']['2']
    need(paper, f"merged the clusters into {s1['m']} symbols", label='A6 m2'); need(paper, f"merged those into {s2['m']} symbols", label='A6 m1')
    need(paper, f"({round(100 * s1['items_with_symbol']['p'], 1)}% and {round(100 * s2['items_with_symbol']['p'], 1)}% of them)", label='A6 with symbol')
    rt = a6['readout_tables']
    assert rt['1']['k'] == rt['1']['n'] == rt['2']['k'] == rt['2']['n']
    need(paper, f"matched the true tables in {rt['1']['k']} of {rt['1']['n']} cells", label='A6 tables')
    rg = a6['regression_m5']['precision']
    need(paper, f"({kn(rg, ' of ')} glosses correct)", label='A6 M5 regression')

# ---- A7: CODI audit ----
if 'A7' in RD:
    a7 = RD['A7']
    need(paper, f"{p(a7['accuracy'], 1)}% ({kn(a7['accuracy'])})", label='A7 accuracy')
    need(paper, f"{p(a7['decodable_among_correct'])}% ({kn(a7['decodable_among_correct'])})", label='A7 decodable')
    need(paper, f"{p(a7['decodable_among_correct'])}% of correctly answered GSM8k problems", label='abstract A7 decodable')
    need(paper, f"{a7['glosses']} glosses on {a7['problems_with_glosses']} problems", label='A7 glosses')
    need(paper, f"none of {a7['glosses']} readings with one thought swapped, {p(a7['carriers_res']['ok'])}% with every thought", label='abstract A7'); assert a7['single']['ok']['k'] == 0
    need(paper, f"| {kn(a7['single']['ok'])} (0%) | {p(a7['change_alt_donor'])}% ({kn(a7['change_alt_donor'])}) | {p(a7['exact_implied_alt_donor'])}% ({kn(a7['exact_implied_alt_donor'])}) | {p(a7['fault_single']['rejected'])}% ({kn(a7['fault_single']['rejected'])}) |", label='Table 4 single')
    need(paper, f"| {kn(a7['carriers_res']['ok'])} ({p(a7['carriers_res']['ok'])}%) | {p(a7['carriers_change_alt_donor'])}% ({kn(a7['carriers_change_alt_donor'])}) | {p(a7['carriers_exact_implied_alt_donor'])}% ({kn(a7['carriers_exact_implied_alt_donor'])}) | {p(a7['fault_carriers']['rejected'])}% ({kn(a7['fault_carriers']['rejected'])}) |", label='Table 4 carriers')
    need(paper, f"{p(a7['change_same_donor'])}% ({kn(a7['change_same_donor'])})", label='A7 same donor')
    need(paper, f"{p(a7['zero_all_changed'])}% ({kn(a7['zero_all_changed'])})", label='A7 zero all')
    need(paper, f"{p(a7['transplant_all_changed'])}% ({kn(a7['transplant_all_changed'])})", label='A7 transplant all')
    ze = [x['pct'] for x in a7['zero_each_changed']]
    need(paper, f"only {p(min(ze))}–{p(max(ze))}%", label='A7 zero each')
    fc = a7['fault_carriers']
    need(paper, f"where {fc['n'] - fc['rejected']['k']} wrong glosses passed against {a7['carriers_res']['ok']['k']} right ones", label='A7 fault vs right')
    need(paper, f"almost never in h3 ({a7['glosses_by_thought'].get('3', 0)} of {a7['glosses']})", label='A7 h3')
    a7p = [x for x in R['predictions'] if x['round'] == 'A7']
    if all(x['verdict'] == 'confirmed' for x in a7p):
        need(paper, f"All {['zero','one','two','three','four','five','six','seven','eight','nine','ten'][len(a7p)]} pre-registered predictions of this round held", label='A7 tally')

# ---- A8: twin interchange ----
if 'A8' in RD:
    a8 = RD['A8']
    need(paper, f"did so for {p(a8['t_carriers']['implied'])}% of readings when every thought showing the value was replaced, and {p(a8['t_single']['implied'])}% when one was", label='abstract A8')
    need(paper, f"| {p(a8['t_all_equals_twin'])}% ({kn(a8['t_all_equals_twin'])}) equal the twin's answer |", label='Table 5 all')
    need(paper, f"| {p(a8['t_carriers']['implied'])}% ({kn(a8['t_carriers']['implied'])}) |", label='Table 5 carriers')
    need(paper, f"| {p(a8['t_single']['implied'])}% ({kn(a8['t_single']['implied'])}) |", label='Table 5 single')
    need(paper, f"| {p(a8['d_carriers']['implied'])}% ({kn(a8['d_carriers']['implied'])}) |", label='Table 5 donors')
    need(paper, f"{a8['valid_twin']['k']} problems with a valid twin, {a8['glosses']} glosses", label='Table 5 caption')
    need(paper, f"gave the twin's answer in {p(a8['t_all_twin_given_changed'])}% ({kn(a8['t_all_twin_given_changed'])})", label='A8 H4')
    pr = a8['paired']
    need(paper, f"on the {pr['n']} glosses where both could be run, twin latents reached the predicted answer in {p(pr['twin'])}% against {p(pr['donor'])}%", label='A8 paired')
    need(paper, f"({pr['only_twin']} glosses where only the twin succeeded, {pr['only_donor']} where only the donor did; exact McNemar p = {pr['mcnemar_p']})", label='A8 mcnemar')
    need(paper, f"only {p(a8['valid_twin'])}% ({kn(a8['valid_twin'])}) of correctly answered base problems", label='A8 H5')
    need(paper, f"{p(a8['twin_found'])}% had an unambiguous number to change, and CODI answered {p(a8['twin_correct_given_found'])}% of those twins", label='A8 twin found')
    need(paper, f"on {a8['n']} new held-out GSM8k problems", label='A8 n')
    need(paper, f"in {p(a8['t_all_equals_base'])}% ({kn(a8['t_all_equals_base'])}) of pairs the all-thoughts patch left the base answer unchanged", label='A8 bypass')

# ---- A9: gold-free translator ----
if 'A9' in RD:
    a9 = RD['A9']
    need(paper, f"accepted {a9['accepted']} glosses on {p(a9['problems_with_accepted'])}% of correctly answered held-out problems, {p(a9['concept_precision'])}% of the scorable ones", label='abstract A9')
    for key in ('problems_with_candidate', 'problems_with_accepted', 'tracking_first_twin', 'mediation_given_tracking', 'value_precision', 'concept_precision', 'decoys_rejected'):
        need(paper, f"| {p(a9[key])}% ({kn(a9[key])}) |", label=f'Table 6 {key}')
    need(paper, f"so the {a9['value_precision']['n'] - a9['value_precision']['k']} misses are {a9['unique_value_misses']} distinct ones", label='A9 misses')
    need(paper, f"{a9['accepted']} accepted glosses)", label='Table 6 caption')

# ---- A10: identifiable glosses ----
if 'A10' in RD:
    a = RD['A10']
    for key in ('problems_tierR', 'problems_tierC', 'concept_precision_tierR', 'concept_precision_tierC', 'identified', 'decoys_rejected', 'invariance_given_change'):
        need(paper, f"| {p(a[key])}% ({kn(a[key])}) |", label=f'Table 7 {key}')
    need(paper, f"raised coverage to {p(a['problems_tierC'])}% of correctly answered problems for causally verified glosses, all {a['concept_precision_tierC']['n']} scorable", label='abstract A10')
    need(paper, f"{a['tierR_glosses']} Tier R and {a['tierC_glosses']} Tier C glosses; {a['decoys_untestable']} glosses had no testable decoy", label='Table 7 caption')
    need(paper, f"Tier C coverage {p(a['problems_tierC_orig'])}%, decoys rejected {p(a['decoys_rejected_orig'])}%", label='A10 original rule')
    need(paper, f"only {p(a['invariance_given_change'])}% of candidates", label='K7 text')
    orig_verdicts = dict(K1=a['problems_tierR_orig']['pct'] >= 40, K2=a['concept_precision_tierR_orig']['pct'] >= 80,
                         K3=a['concept_precision_tierC_orig']['pct'] >= 85, K4=a['problems_tierC_orig']['pct'] >= 25,
                         K5=a['identified_orig']['pct'] >= 85, K6=a['decoys_rejected_orig']['pct'] >= 95, K7=a['invariance_given_change_orig']['pct'] >= 80)
    prim = {q['id']: q['verdict'] == 'confirmed' for q in R['predictions'] if q['round'] == 'A10'}
    n += 1
    if orig_verdicts != prim: fails.append('A10: original rule does not give the same verdicts as the amended rule (claimed in Appendix D.10 and §9)')

# ---- A11: occurrence-level twins ----
if 'A11' in RD:
    a = RD['A11']
    for key in ('identified', 'decoys_rejected', 'repeated_problems', 'problems_tierC', 'concept_precision_tierC', 'concept_precision_tierR'):
        need(paper, f"| {p(a[key])}% ({kn(a[key])}) |", label=f'Table 8 {key}')
    need(paper, f"{a['tierR_glosses']} Tier R and {a['tierC_glosses']} Tier C glosses; operand coverage removed {a['coverage_rejections']} glosses", label='Table 8 caption')
    need(paper, f"identified every gloss ({a['identified']['k']} of {a['identified']['n']})", label='abstract A11')
    need(paper, f"A10's rule on the same rows gives {p(a['problems_tierC_a10rule'])}%", label='A11 coverage cost')
    need(paper, f"the same {a['concept_precision_tierR']['n'] - a['concept_precision_tierR']['k']} glosses miss under A10's rule", label='A11 misses')
    n += 1
    if a['concept_precision_tierR_a10rule']['n'] - a['concept_precision_tierR_a10rule']['k'] != a['concept_precision_tierR']['n'] - a['concept_precision_tierR']['k']:
        fails.append('A11: miss count differs under the A10 rule (claimed equal in Appendix D.11)')

# ---- A12: route validity ----
if 'A12' in RD:
    a = RD['A12']
    for key in ('route_control', 'route_misses', 'route_hits', 'tierC_acceptable', 'concept_precision_tierC', 'identified', 'decoys_rejected', 'problems_tierC'):
        need(paper, f"| {p(a[key])}% ({kn(a[key])}) |", label=f'Table 9 {key}')
    need(paper, f"binomial p = {a['binomial_p']:.3f}", label='A12 p')
    need(paper, f"false-positive rate on behaviourally refuted candidates was {p(a['route_control'])}%, then found all {a['route_misses']['n']} misses", label='abstract A12')
    need(paper, f"{a['tierR_glosses']} Tier R and {a['tierC_glosses']} Tier C glosses)", label='Table 9 caption')
    for m in a['misses']:
        e = m['expr'].replace('*', '×')
        need(paper, e[1:-1] if e.startswith('(') and e.endswith(')') else e, label=f"A12 miss {m['expr']}")

# ---- A13: CODI-GPT2 ----
if 'A13' in RD:
    a = RD['A13']; u = a['miss_units']
    def f13(x): return f"| {p(x)}% ({kn(x)}) |"
    for key in ('identified', 'decoys_rejected', 'problems_tierC', 'concept_precision_tierC', 'tierC_acceptable', 'route_misses', 'route_control'):
        need(paper, f13(a[key]), label=f'Table 10 {key}')
    need(paper, f"p = {a['binomial_p']:.1e}", label='A13 p')
    need(paper, f"{u['k']} of {u['n']} units have a route-valid form (p = {u['p']:.1e}", label='A13 units')
    need(paper, f"accuracy {p(a['accuracy'])}%; {a['tierR_glosses']} Tier R and {a['tierC_glosses']} Tier C glosses", label='Table 10 caption')
    need(paper, f"every gloss unit was identified ({a['identified']['k']} of {a['identified']['n']})", label='abstract A13')

# ---- A14: monitor ----
if 'A14' in RD:
    a = RD['A14']
    for key in ('acc_with_unit', 'acc_without_unit', 'unit_share_correct', 'unit_share_incorrect', 'route_tierC_incorrect', 'route_tierC_correct', 'route_control_incorrect'):
        need(paper, f"| {p(a[key])}% ({kn(a[key])}) |", label=f'Table 11 {key}')
    need(paper, f"AUROC of the number of verified units {a['auroc']:.4f}", label='Table 11 caption')
    need(paper, f"a gap of {a['acc_difference']:g} points", label='A14 gap')
    need(paper, f"answers were right {p(a['acc_with_unit'])}% of the time when it verified a thought and {p(a['acc_without_unit'])}%", label='abstract A14')

# ---- A15: monitor v2 ----
if 'A15' in RD:
    a = RD['A15']
    for key in ('auroc_v2', 'auroc_u', 'auroc_difficulty_occ', 'strat_auroc_v2_steps'):
        need(paper, f"| {a[key]:.4f} |", label=f'Table 12 {key}')
    for key in ('mh_verified_steps', 'mh_refuted_steps', 'mh_verified_occ'):
        x = a[key]; need(paper, f"| {x['OR']:g} (95% CI {x['ci'][0]:g}–{x['ci'][1]:g}) |", label=f'Table 12 {key}')
    need(paper, f"run once; {a['correct']} answered correctly)", label='Table 12 caption')

# ---- A16: SVAMP ----
if 'A16' in RD:
    a = RD['A16']; g, l = a['gpt2'], a['llama']
    def f16(x): return f"{p(x)}% ({kn(x)})"
    def o16(x): return f"{x['OR']:g} (95% CI {x['ci'][0]:g}–{x['ci'][1]:g})"
    for key in ('accuracy', 'distractor_units_wrong', 'distractor_units_right'):
        need(paper, f"| {f16(g[key])} | {f16(l[key])} |", label=f'Table 13 {key}')
    for key in ('auroc_v2', 'auroc_difficulty_occ'):
        need(paper, f"| {g[key]:.4f} | {l[key]:.4f} |", label=f'Table 13 {key}')
    for key in ('mh_verified_steps', 'mh_refuted_steps'):
        need(paper, f"| {o16(g[key])} | {o16(l[key])} |", label=f'Table 13 {key}')
    need(paper, f"p = {g['distractor_fisher_p']:.1e} (GPT-2) and {l['distractor_fisher_p']:.1e} (Llama)", label='A16 Fisher')
    need(paper, f"{p(g['distractor_units_wrong'])}% of the thoughts it verified on CODI-GPT2's wrong answers", label='abstract A16')
# every bracketed citation in the body resolves to a reference entry
body, _, refs = paper.partition('## References')
cited = {int(x) for grp in re.findall(r'\[(\d+(?:,\s*\d+)*)\]', body) for x in grp.split(',')}
listed = {int(x) for x in re.findall(r'^\[(\d+)\]', refs, flags=re.M)}
n += 1
if not cited <= listed: fails.append(f'citations without a reference entry: {sorted(cited - listed)}')

# ---- A17: unit check ----
if 'A17' in RD:
    a = RD['A17']
    def f17(x): return f"{p(x)}% ({kn(x)})"
    def o17(x): return f"{x['OR']:g} (95% CI {x['ci'][0]:g}–{x['ci'][1]:g})"
    for key in ('mismatch_wrong', 'mismatch_right', 'mismatch_precision'):
        need(paper, f"| {f17(a[key])} |", label=f'Table 14 {key}')
    need(paper, f"| {a['auroc_v2']:.4f} / {a['auroc_v3']:.4f} |", label='Table 14 auroc')
    need(paper, f"| {o17(a['mh_mismatch_steps'])} |", label='Table 14 mh mismatch')
    need(paper, f"| {o17(a['mh_refuted_steps'])} |", label='Table 14 mh refuted')
    need(paper, f"| {f17(a['distractor_wrong'])} / {f17(a['distractor_right'])} |", label='Table 14 distractor')
    need(paper, f"one-sided Fisher p = {a['mismatch_fisher_p']:.2f}", label='A17 U1 p')
    need(paper, f"p = {a['distractor_fisher_p']:.1e}", label='A17 distractor p')

# ---- A18: parser unit check ----
if 'A18' in RD:
    a = RD['A18']; b = RD['A17']
    def f18(x): return f"{p(x)}% ({kn(x)})"
    def o18(x): return f"{x['OR']:g} (95% CI {x['ci'][0]:g}–{x['ci'][1]:g})"
    for key in ('mismatch_wrong', 'mismatch_right', 'mismatch_precision'):
        need(paper, f"| {f18(b[key])} | {f18(a[key])} |", label=f'Table 15 {key}')
    need(paper, f"| {b['mismatch_fisher_p']:.2f} | {a['mismatch_fisher_p']:.2f} |", label='Table 15 p')
    need(paper, f"| {b['auroc_v3'] - b['auroc_v2']:+.4f} | {a['auroc_gain']:+.4f} |", label='Table 15 gain')
    need(paper, f"| {o18(b['mh_mismatch_steps'])} | {o18(a['mh_mismatch_steps'])} |", label='Table 15 OR')
    need(paper, f"p = {a['distractor_fisher_p']:.1e}", label='A18 distractor p')
    need(paper, f"accuracy {p(a['accuracy'])}%", label='Table 15 caption')

# ---- A19: unit check with WordNet ----
if 'A19' in RD:
    x19 = RD['A19']; x18 = RD['A18']; x17 = RD['A17']
    def f19(x): return f"{p(x)}% ({kn(x)})"
    for key in ('mismatch_wrong', 'mismatch_right', 'mismatch_precision'):
        need(paper, f"| {f19(x17[key])} | {f19(x18[key])} | {f19(x19[key])} |", label=f'Table 16 {key}')
    need(paper, f"| {x17['mismatch_fisher_p']:.2f} | {x18['mismatch_fisher_p']:.2f} | {x19['mismatch_fisher_p']:.1e} |", label='Table 16 p')
    need(paper, f"| {x17['auroc_v3'] - x17['auroc_v2']:+.4f} | {x18['auroc_gain']:+.4f} | {x19['auroc_gain']:+.4f} |", label='Table 16 gain')
    n += 1
    if x19['mh_mismatch_steps'] is None and 'undefined |' not in paper: fails.append('Table 16: undefined OR not shown')

# ---- A20: GSM-Plus ----
if 'A20' in RD:
    x20 = RD['A20']
    def f20(x): return f"| {p(x)}% ({kn(x)}) |"
    for key in ('flip_rate', 'verified_flipped', 'verified_still_correct', 'uses_flipped', 'uses_still_correct', 'flipped_given_uses', 'flipped_given_mismatch'):
        need(paper, f20(x20[key]), label=f'Table 17 {key}')
    o = x20['mh_refuted_steps']; need(paper, f"| {o['OR']:g} (95% CI {o['ci'][0]:g}–{o['ci'][1]:g}) |", label='Table 17 OR')
    need(paper, f"p = {x20['uses_fisher_p']:.3f}", label='A20 p')

# ---- A21: Coconut ----
if 'A21' in RD:
    x21 = RD['A21']; x13 = RD['A13']
    ex21 = json.load(open(os.path.join(ND, 'coconut', 'results', 'a21_exploratory.json')))
    def f21(x): return f"{p(x)}% ({kn(x)})"
    for key in ('accuracy', 'identified', 'decoys_rejected', 'problems_tierC', 'concept_precision_tierC', 'route_misses', 'route_control'):
        need(paper, f"| {f21(x13[key])} | {f21(x21[key])} |", label=f'Table 18 {key}')
    need(paper, f"p = {x21['binomial_p']:.1e}", label='A21 route p')
    need(paper, f"Of the {ex21['miss_units']} missed quantities, {ex21['copy_units']} are a thought holding a number", label='A21 copies')
    need(paper, f"gives p = {ex21['other_p']:.3f}", label='A21 other p')
    o = x21['mh_refuted_steps']; need(paper, f"{o['OR']:g} (95% CI {o['ci'][0]:g}–{o['ci'][1]:g})", label='A21 refuted OR')
    need(paper, f"Its AUROC was {x21['auroc_v2']:.2f}", label='A21 AUROC')

# ---- A22: Coconut monitor ----
if 'A22' in RD:
    x22 = RD['A22']
    def f22(x): return f"{p(x)}% ({kn(x)})"
    def o22(x): return f"{x['OR']:g} (95% CI {x['ci'][0]:g}–{x['ci'][1]:g})"
    need(paper, f"| {f22(x22['acc_c1_present'])} / {f22(x22['acc_c1_absent'])} |", label='Table 19 acc')
    for key in ('mh_c1_steps', 'mh_c1_occ', 'mh_refuted_steps'):
        need(paper, f"| {o22(x22[key])} |", label=f'Table 19 {key}')
    need(paper, f"| {x22['strat_auc_c1_steps']:.4f} / {x22['strat_auc_c2_steps']:.4f} |", label='Table 19 strat')
    need(paper, f"| {x22['auroc_c1']:.4f} / {x22['auroc_c2']:.4f} / {x22['auroc_difficulty_occ']:.4f} |", label='Table 19 auroc')
    need(paper, f"| {f22(x22['identified'])} / {f22(x22['decoys_rejected'])} |", label='Table 19 ident')

# ---- A23: Coconut monitor on SVAMP ----
if 'A23' in RD:
    x23 = RD['A23']
    def f23(x): return f"{p(x)}% ({kn(x)})"
    def o23(x): return f"{x['OR']:g} (95% CI {x['ci'][0]:g}–{x['ci'][1]:g})"
    need(paper, f"| {f23(x23['acc_c1_present'])} / {f23(x23['acc_c1_absent'])} |", label='Table 20 acc')
    for key in ('mh_c1_steps', 'mh_refuted_steps'):
        need(paper, f"| {o23(x23[key])} |", label=f'Table 20 {key}')
    need(paper, f"| {x23['strat_auc_c1_steps']:.4f} / {x23['strat_auc_c2_steps']:.4f} |", label='Table 20 strat')
    need(paper, f"| {x23['auroc_c1']:.4f} / {x23['auroc_c2']:.4f} / {x23['auroc_difficulty_occ']:.4f} |", label='Table 20 auroc')
    need(paper, f"| {f23(x23['distractor_wrong'])} / {f23(x23['distractor_right'])} |", label='Table 20 distractor')
    need(paper, f"| {f23(x23['refuted_share_correct'])} / {f23(x23['refuted_share_wrong'])} |", label='Table 20 refuted share')
    need(paper, f"| {f23(x23['identified'])} / {f23(x23['decoys_rejected'])} |", label='Table 20 ident')
    need(paper, f"accuracy {p(x23['accuracy'])}%)", label='Table 20 caption acc')
    need(paper, f"p = {x23['distractor_fisher_p']:.1e}, R6", label='A23 distractor p')
    need(paper, f"AUROC was {x23['auroc_c2']:.2f}, against {x23['auroc_difficulty_occ']:.2f}", label='A23 c2 vs difficulty')
    need(paper, f"by {x23['mh_refuted_steps']['OR']:g} at equal solution length", label='A23 refuted OR text')
    need(paper, f"{p(x23['distractor_wrong'])}% of Coconut's verified thoughts on wrong answers", label='abstract A23 distractor')

# ---- A24: Coconut monitor on both datasets; repair ----
if 'A24' in RD:
    x24 = RD['A24']; g24, s24 = x24['gsm8k'], x24['svamp']
    def f24(x): return f"{p(x)}% ({kn(x)})"
    def o24(x): return f"{x['OR']:g} (95% CI {x['ci'][0]:g}–{x['ci'][1]:g})"
    need(paper, f"| Accuracy | {f24(g24['accuracy'])} | {f24(s24['accuracy'])} |", label='Table 21 acc')
    need(paper, f"| {g24['strat_c2']:.4f} / {g24['strat_c2_minus_ref']:.4f} | {s24['strat_c2']:.4f} / {s24['strat_c2_minus_ref']:.4f} |", label='Table 21 strat')
    need(paper, f"| {g24['auroc_c2']:.4f} / {g24['auroc_difficulty_occ']:.4f} | {s24['auroc_c2']:.4f} / {s24['auroc_difficulty_occ']:.4f} |", label='Table 21 auroc')
    need(paper, f"| {o24(g24['mh_c1_steps'])} | {o24(s24['mh_c1_steps'])} |", label='Table 21 OR')
    gr, sr = g24['repair_rf'], s24['repair_rf']
    need(paper, f"| {gr['w2r']} / {gr['r2w']} | {sr['w2r']} / {sr['r2w']} |", label='Table 21 repair')
    need(paper, f"| {f24(gr['acc_after'])} | {f24(sr['acc_after'])} |", label='Table 21 acc after')
    need(paper, f"| {f24(g24['gold_in_thoughts_wrong'])} | {f24(s24['gold_in_thoughts_wrong'])} |", label='Table 21 gold in thoughts')
    need(paper, f"{f24(x24['identified'])} of gloss units were identified and {f24(x24['decoys_rejected'])} of testable decoys", label='Table 21 pooled')
    need(paper, f"broke {gr['r2w']} correct answers and fixed none (sign test p = {gr['sign_p_break']:.1e}, X5)", label='A24 X5 text')
    need(paper, f"fixed {sr['w2r']} answers and broke {sr['r2w']} (X4)", label='A24 X4 text')
    need(paper, f"with p = {sr['sign_p_fix']:.2f} the gain", label='A24 X4 p')
    need(paper, f"accuracy fell from {p(gr['acc_before'])}% to {p(gr['acc_after'])}%", label='A24 acc drop')
    need(paper, f"only {p(g24['gold_in_thoughts_wrong'])}% of the time on GSM8k and {p(s24['gold_in_thoughts_wrong'])}% on SVAMP", label='A24 X6 text')
    need(paper, f"only {p(g24['gold_in_thoughts_wrong'])}% (GSM8k) and {p(s24['gold_in_thoughts_wrong'])}% (SVAMP)", label='abstract A24')
    need(paper, f"broke {gr['r2w']} correct GSM8k answers and fixed none", label='abstract A24 repair')
    e = x24['exploratory_codi']; dr = x24['dev_repair']
    need(paper, f"scored {e['gsm8k']['c2']['strat']:g} on GSM8k and {e['svamp']['c2']['strat']:g} on SVAMP, against {e['gsm8k']['v2']['strat']:g} and {e['svamp']['v2']['strat']:g}", label='A24 CODI exploratory')
    need(paper, f"gained {dr['svamp']['net']} of {dr['svamp']['n']} SVAMP answers and lost {-dr['gsm8k']['net']} of {dr['gsm8k']['n']} GSM8k answers", label='A24 dev repair')

# ---- A25: GSM-Plus selective answering ----
if 'A25' in RD:
    x25 = RD['A25']; c25, d25 = x25['coconut'], x25['codi_gpt2']
    def f25(x): return f"{p(x)}% ({kn(x)})"
    need(paper, f"| Accuracy on answerable items | {f25(c25['accuracy'])} | {f25(d25['accuracy'])} |", label='Table 22 acc')
    need(paper, f"| {c25['strat_c2']:.4f} / {c25['strat_v2']:.4f} | {d25['strat_v2']:.4f} / {d25['strat_c2']:.4f} |", label='Table 22 strat')
    need(paper, f"| {f25(c25['coverage'])} | {f25(d25['coverage'])} |", label='Table 22 coverage')
    need(paper, f"| {f25(c25['acc_answered'])} / {f25(c25['acc_abstained'])} | {f25(d25['acc_answered'])} / {f25(d25['acc_abstained'])} |", label='Table 22 answered')
    need(paper, f"| {f25(c25['acc_baseline'])} | {f25(d25['acc_baseline'])} |", label='Table 22 baseline')
    def m25(x): return f"{x:g}".replace('-', '−')   # the paper prints a typographic minus
    need(paper, f"| {m25(c25['diff_boot_ci'][0])} to {m25(c25['diff_boot_ci'][1])} | {m25(d25['diff_boot_ci'][0])} to {m25(d25['diff_boot_ci'][1])} |", label='Table 22 CI')
    need(paper, f"| {f25(c25['ct_answered'])} | {f25(d25['ct_answered'])} |", label='Table 22 CT answered')
    need(paper, f"| {c25['auroc_answerable_vs_ct']:.4f} | {d25['auroc_answerable_vs_ct']:.4f} |", label='Table 22 CT auroc')
    need(paper, f"{f25(x25['identified'])} of gloss units were identified and {f25(x25['decoys_rejected'])} of testable decoys", label='Table 22 pooled')
    need(paper, f"(p = {c25['fisher_p']:.1e}, I2)", label='A25 I2 p'); need(paper, f"(p = {d25['fisher_p']:.1e}, I4)", label='A25 I4 p')
    need(paper, f"beat it by {d25['diff_boot_ci'][0]:g} to {d25['diff_boot_ci'][1]:g} points", label='A25 CODI CI text')
    need(paper, f"Coconut's beat it by {c25['diff_vs_baseline']:g} points", label='A25 Coconut diff')
    need(paper, f"Coconut answered {p(c25['ct_answered'])}% of them and CODI-GPT2 {p(d25['ct_answered'])}%", label='A25 CT text')
    need(paper, f"from {p(c25['accuracy'])}% to {p(c25['acc_answered'])}% for Coconut (on {p(c25['coverage'])}% of items) and from {p(d25['accuracy'])}% to {p(d25['acc_answered'])}% for CODI-GPT2 (on {p(d25['coverage'])}%)", label='abstract A25')
    assert c25['ct_correct'] == 0 and d25['ct_correct'] == 0

# ---- A26: isotropic thoughts (SIGReg) ----
if 'A26' in RD:
    x26 = RD['A26']; rd26 = x26['readability']
    def q26(x): return f"{100 * x:.2f}".rstrip('0').rstrip('.')
    def t26(m, key): return ' / '.join(q26(v) for v in rd26[m][key])
    need(paper, "| Normality statistic, latents 1 / 2 / 3 (Gaussian samples ≈ 1.0) | " + " | ".join(' / '.join(f"{v:.1f}" for v in rd26[m]['ep']) for m in ('M1', 'M2', 'M7', 'M8')) + " |", label='Table 23 EP')
    need(paper, "| Logit-lens top-1 (%) | " + " | ".join(t26(m, 'lens_top1') for m in ('M1', 'M2', 'M7', 'M8')) + " |", label='Table 23 lens')
    need(paper, "| Linear probe fit on dev (%) | " + " | ".join(t26(m, 'probe') for m in ('M1', 'M2', 'M7', 'M8')) + " |", label='Table 23 probe')
    need(paper, "| Model accuracy | " + " | ".join(q26(rd26[m]['acc']) + '%' for m in ('M1', 'M2', 'M7', 'M8')) + " |", label='Table 23 acc')
    for key, lab in (('coverage', 'Translation coverage'), ('precision', 'Translation precision')):
        need(paper, f"| {lab} | — | — | {p(x26['m7'][key])}% ({kn(x26['m7'][key])}) | {p(x26['m8'][key])}% ({kn(x26['m8'][key])}) |", label=f'Table 23 {key}')
    f7, f8 = x26['m7']['faults'], x26['m8']['faults']
    need(paper, f"| — | — | {p(f7['random'])}% / {p(f7['off_by_one'])}% | {p(f8['random'])}% / {p(f8['off_by_one'])}% |", label='Table 23 faults')
    need(paper, f"| Correct glosses rejected | — | — | {p(f7['clean'])}% ({kn(f7['clean'])}) | {p(f8['clean'])}% ({kn(f8['clean'])}) |", label='Table 23 clean')
    eps = [v for m in ('M7', 'M8') for v in rd26[m]['ep']]
    need(paper, f"down to {min(eps):.1f}–{max(eps):.1f}, against about 1.0", label='A26 EP range')
    need(paper, f"from {round(min(rd26['M1']['ep']))}–{round(max(rd26['M1']['ep']))} for M1 and {c(round(min(rd26['M2']['ep'])))}–{c(round(max(rd26['M2']['ep'])))} for M2", label='A26 base EP')
    for t in ('m7', 'm8'):
        need(paper, f"{c(x26[t]['precision']['k'])} of {c(x26[t]['precision']['n'])}", label=f'A26 {t} precision text')
    pr = [v for m in ('M7', 'M8') for v in rd26[m]['probe']]
    need(paper, f"read {q26(min(pr))}–{q26(max(pr))}% of held-out thoughts", label='A26 probe range')
    need(paper, f"a linear probe still read {q26(min(pr))}–{q26(max(pr))}% of their thoughts", label='abstract A26 probe')
    need(paper, f"reading {q26(min(rd26['M7']['lens_top1']))}–{q26(max(rd26['M7']['lens_top1']))}% of thoughts", label='A26 M7 lens')
    TRUE26 = {'1': '(a o1 b)', '2': '((a o1 b) o2 c)', '3': '(((a o1 b) o2 c) o3 d)'}
    for t in ('m7', 'm8'):
        n += 1
        if x26[t]['vocabulary'] != TRUE26: fails.append(f'A26 {t} discovered vocabulary is not the true chain: {x26[t]["vocabulary"]}')

# ---- A27: the uniqueness rule ----
if 'A27' in RD:
    x27 = RD['A27']
    def q27(k, n): return f"{100 * k / n:.2f}".rstrip('0').rstrip('.')
    for m, o in x27['models'].items():
        u, nw, od = o['uniq'], o['new'], o['old']
        n += 1
        if (u['coverage']['k'], u['wrong'], u['clean']['k']) != (nw['coverage']['k'], nw['wrong'], nw['clean']['k']):
            fails.append(f'A27 {m}: the paper says uniqueness = transplant, but they differ')
        need(paper, f"| {m} | {q27(u['coverage']['k'], u['coverage']['n'])}% ({c(u['coverage']['k'])}/{c(u['coverage']['n'])}) | {u['wrong']} | {u['clean']['k']} | {od['wrong']} / {od['clean']['k']} |", label=f'Table 24 {m}')
    U = x27['pooled']['uniq']; N7 = x27['pooled']['new']
    ow = sum(o['old']['wrong'] for o in x27['models'].values()); oc = sum(o['old']['clean']['k'] for o in x27['models'].values())
    need(paper, f"| All eight | {q27(U['acc'], U['cov_n'])}% ({c(U['acc'])}/{c(U['cov_n'])}) | {U['acc'] - U['correct']} | {U['clean'][0]} | {ow} / {oc} |", label='Table 24 pooled')
    need(paper, f"both rejected all {c(U['random'][1])} random and all {c(U['obo'][1])} off-by-one wrong glosses", label='Table 24 caption')
    n += 1
    if not (U['random'][0] == U['random'][1] and U['obo'][0] == U['obo'][1] and N7['random'][0] == N7['random'][1] and N7['obo'][0] == N7['obo'][1]):
        fails.append('A27: not every random / off-by-one gloss was rejected')
    need(paper, f"each accepted {c(U['acc'])} glosses, {c(U['correct'])} of them correct", label='A27 text pooled')
    D7 = x27['dev']; need(paper, f"cost one correct gloss of {c(D7['uniq']['cov_n'])}", label='A27 dev cost')
    n += 1
    if D7['new']['acc'] - D7['uniq']['acc'] != 1: fails.append('A27: development cost is not one gloss')
    for x in x27['probes']:
        a = x['acts_as']; tv, rv = str(x['translator_value']), str(x['reference_value'])
        need(paper, f"| {x['case'].split(' (')[0]} | {x['latent']} | {tv} | {rv} | {a[tv]} / {a[rv]} |", label=f"Table 25 {x['model']}")
    p8, p4, p2 = x27['probes']
    need(paper, f"the thought acted as 22 in {p8['acts_as']['22']} and as 21 in one", label='A27 M8 probe text')
    need(paper, f"acted as the translator's value in {p2['acts_as']['9']} and as the reference value in one", label='A27 M2 probe text')
    need(paper, f"acted as the translator's value in {p4['acts_as']['0']} and as the reference value in none", label='A27 M4 probe text')

# ---- A28: CoLaR ----
if 'A28' in RD:
    x28 = RD['A28']; fd28 = x28['fidelity']; cm = x28['concept_misses']
    def f28(x): return f"{p(x)}% ({kn(x)})"
    need(paper, f"| Accuracy / mean thoughts | {f28(x28['accuracy'])} / {x28['mean_thoughts']} |", label='Table 26 acc')
    need(paper, f"| Reference steps read by the lens | {f28(x28['reference_steps_read'])} |", label='Table 26 lens')
    need(paper, f"| {f28(x28['identified'])} / {f28(x28['decoys_rejected'])} |", label='Table 26 ident')
    need(paper, f"| Correct problems with a verified (Tier C) gloss | {f28(x28['problems_tierC'])} |", label='Table 26 tierC')
    need(paper, f"| Verified glosses matching a reference result | {f28(x28['concept_precision_tierC'])} |", label='Table 26 concept')
    need(paper, f"| {x28['strat_c2']:.4f} / {x28['strat_v2']:.4f} |", label='Table 26 strat')
    need(paper, f"| Overall AUROC: c2 / difficulty proxy | {x28['auroc_c2']:.4f} / {x28['auroc_difficulty_occ']:.4f} |", label='Table 26 overall')
    o28 = x28['mh_verified_steps']; need(paper, f"| {o28['OR']:g} (95% CI {o28['ci'][0]:g}–{o28['ci'][1]:g}) |", label='Table 26 OR')
    need(paper, f"read a number in {fd28['readable']} and read {fd28['ref_read']} of {fd28['ref_n']} reference steps", label='A28 fidelity lens')
    need(paper, f"Accuracy there was {round(100 * fd28['correct'] / fd28['n'], 1)}%, with {fd28['mean_thoughts']} thoughts", label='A28 fidelity acc')
    need(paper, f"Of the {sum(cm.values())} verified glosses that missed, {cm['copy of a question number']} hold a number copied from the question", label='A28 concept breakdown')
    n += 1
    if cm.get('digit chunk of a reference result') != 1 or cm.get('other') != 1: fails.append(f'A28 concept breakdown text does not match {cm}')
    ce = x28['concept_precision_tierC']
    need(paper, f"Excluding copied numbers, {ce['k']} of {ce['n'] - cm['copy of a question number']} matched", label='A28 excluding copies')
    need(paper, f"Within strata it scored {x28['strat_c2']:.2f}, against {x28['strat_v2']:.2f} for CODI's monitor", label='A28 monitor text')
    need(paper, f"Coconut's monitor transferred to it (within-stratum AUROC {x28['strat_c2']:.2f})", label='abstract A28')
    need(paper, f"multiplied the odds of a correct answer by {o28['OR']:.1f}", label='A28 OR text')

# ---- A29: CoLaR on SVAMP ----
if 'A29' in RD:
    x29 = RD['A29']
    def f29(x): return f"{p(x)}% ({kn(x)})"
    need(paper, f"| Accuracy / mean thoughts | {f29(x29['accuracy'])} / {x29['mean_thoughts']} |", label='Table 27 acc')
    need(paper, f"| {f29(x29['identified'])} / {f29(x29['decoys_rejected'])} |", label='Table 27 ident')
    need(paper, f"| Correct problems with a verified (Tier C) gloss | {f29(x29['problems_tierC'])} |", label='Table 27 tierC')
    need(paper, f"| {f29(x29['concept'])} / {f29(x29['concept_operand_aware'])} |", label='Table 27 concept')
    need(paper, f"| {f29(x29['distractor_wrong'])} / {f29(x29['distractor_right'])} |", label='Table 27 distractor')
    need(paper, f"| {x29['strat_c2']:.4f} / {x29['strat_v2']:.4f} |", label='Table 27 strat')
    need(paper, f"| Overall AUROC: c2 / difficulty proxy | {x29['auroc_c2']:.4f} / {x29['auroc_difficulty_occ']:.4f} |", label='Table 27 overall')
    need(paper, f"| Selective answering (c2 ≥ 1): coverage | {f29(x29['coverage'])} |", label='Table 27 coverage')
    need(paper, f"| {f29(x29['acc_answered'])} / {f29(x29['acc_abstained'])} / {f29(x29['acc_baseline'])} |", label='Table 27 selective')
    need(paper, f"(p = {x29['distractor_fisher_p']:.1e}, SV3)", label='A29 SV3 p'); need(paper, f"(p = {x29['selective_fisher_p']:.1e}, SV7)", label='A29 SV7 p')
    oa = x29['a28_dev']['concept_operand_aware']; need(paper, f"the operand-aware measure accepted {oa['k']} of {oa['n']} glosses", label='A29 dev concept')
    fs = x29['fidelity']; need(paper, f"CoLaR answered {fs['correct']} of {fs['n']} SVAMP development problems correctly, with {fs['mean_thoughts']} thoughts", label='A29 fidelity')
    need(paper, f"used a number the question never needed {p(x29['distractor_wrong'])}% of the time against {p(x29['distractor_right'])}% on right ones", label='abstract A29 distractor')
    need(paper, f"gave {p(x29['acc_answered'])}% accuracy against {p(x29['acc_abstained'])}% when abstaining", label='abstract A29 selective')

# ---- A30: CoLaR at speed 5 ----
if 'A30' in RD:
    x30 = RD['A30']; s30 = x30['speed2']; fd30 = x30['fidelity']
    def f30(x): return f"{p(x)}% ({kn(x)})"
    for key, lab in (('accuracy', 'Accuracy'), ('reference_steps_read', 'Reference steps read by the lens'), ('problems_tierC', 'Correct problems with a verified (Tier C) gloss'),
                     ('identified', 'Gloss units identified'), ('decoys_rejected', 'Testable decoys rejected')):
        need(paper, f"| {lab} | {f30(x30[key])} | {f30(s30[key])} |", label=f'Table 28 {key}')
    need(paper, f"| Mean thoughts | {x30['mean_thoughts']} | {s30['mean_thoughts']} |", label='Table 28 thoughts')
    need(paper, f"| Operand-aware concept precision | {f30(x30['concept_operand_aware'])} | — |", label='Table 28 concept')
    need(paper, f"| Within-stratum AUROC of c2 | {x30['strat_c2']:.4f} | {s30['strat_c2']:.4f} |", label='Table 28 c2')
    need(paper, f"(p = {x30['p_accuracy_lower']:.1e})", label='A30 acc p'); need(paper, f"(p = {x30['p_lens_lower']:.1e})", label='A30 lens p')
    need(paper, f"(p = {x30['p_tierC_lower']:.2f}, SP4)", label='A30 SP4 p')
    need(paper, f"speed 5 cut accuracy to {fd30['correct']} of {fd30['n']} (from 124), thoughts to {fd30['mean_thoughts']} (from 12.69), and reference steps read by the lens to {fd30['ref_read']} of {fd30['ref_n']} (from 402)", label='A30 fidelity')
    need(paper, f"lost accuracy ({p(x30['accuracy'])}% against {p(s30['accuracy'])}%)", label='abstract A30')
    n += 1
    if not (x30['identified']['pct'] >= 95 and x30['decoys_rejected']['pct'] >= 97 and x30['concept_operand_aware']['pct'] >= 85 and x30['strat_c2'] >= 0.55 and x30['problems_tierC']['pct'] >= 25):
        fails.append('A30: the paper says every first-draft prediction would have held, but one would not')

# ---- A31: CoLaR on GSM-Plus ----
if 'A31' in RD:
    x31 = RD['A31']
    def f31(x): return f"{p(x)}% ({kn(x)})"
    need(paper, f"| Accuracy on answerable items / mean thoughts | {f31(x31['accuracy'])} / {x31['mean_thoughts']} |", label='Table 29 acc')
    need(paper, f"| {x31['strat_c2']:.4f} / {x31['strat_v2']:.4f} |", label='Table 29 strat')
    need(paper, f"| Selective answering (c2 ≥ 1): coverage | {f31(x31['coverage'])} |", label='Table 29 coverage')
    need(paper, f"| {f31(x31['acc_answered'])} / {f31(x31['acc_abstained'])} / {f31(x31['acc_baseline'])} |", label='Table 29 selective')
    need(paper, f"| Unanswerable items answered (c2 ≥ 1) | {f31(x31['ct_answered'])} |", label='Table 29 CT')
    need(paper, f"| AUROC, answerable against unanswerable items | {x31['auroc_answerable_vs_ct']:.4f} |", label='Table 29 CT auroc')
    need(paper, f"| {f31(x31['identified'])} / {f31(x31['decoys_rejected'])} |", label='Table 29 ident')
    need(paper, f"(p = {x31['selective_fisher_p']:.1e}, PL2)", label='A31 PL2 p')
    need(paper, f"the monitor did not flag questions that could not be answered (AUROC {x31['auroc_answerable_vs_ct']:.2f})", label='abstract A31')
    need(paper, f"nearly so for CoLaR ({x31['auroc_answerable_vs_ct']:.2f}). With selective answering, Coconut still answered 57% of them and CoLaR {p(x31['ct_answered'])}%", label='A31 limitation')
    n += 1
    if x31['ct_correct'] != 0: fails.append('A31: an unanswerable item was scored correct')

# ---- synthesis (§6.1–6.4) and abstract ranges ----
if all(k in RD for k in ('A12', 'A13', 'A21', 'A28', 'A29', 'A30', 'A31', 'A25', 'A23', 'A22', 'A16', 'A15', 'A26')):
    def fs(x): return f"{p(x)}% ({kn(x)})"
    TRs = [('A12', 'CODI-Llama-3.2-1B', 'distillation', 'GSM8k'), ('A13', 'CODI-GPT2', 'distillation', 'GSM8k'), ('A21', 'Coconut', 'curriculum', 'GSM8k'),
           ('A28', 'CoLaR', 'compression', 'GSM8k'), ('A29', 'CoLaR', 'compression', 'SVAMP'), ('A30', 'CoLaR, speed 5', 'compression', 'GSM8k')]
    for r, m, t, d in TRs:
        need(paper, f"| {r} | {m} ({t}) | {d} | {fs(RD[r]['accuracy'])} | {fs(RD[r]['identified'])} | {fs(RD[r]['decoys_rejected'])} | {fs(RD[r]['problems_tierC'])} |", label=f'Table S1 {r}')
        n += 1
        if RD[r]['identified']['k'] != RD[r]['identified']['n'] or RD[r]['decoys_rejected']['k'] != RD[r]['decoys_rejected']['n']:
            fails.append(f'Table S1 {r}: the text says every unit identified and every decoy rejected')
    g16, l16 = RD['A16']['gpt2'], RD['A16']['llama']
    DIs = [('A16', 'CODI-GPT2', g16['distractor_units_wrong'], g16['distractor_units_right'], g16['distractor_fisher_p']),
           ('A16', 'CODI-Llama-3.2-1B', l16['distractor_units_wrong'], l16['distractor_units_right'], l16['distractor_fisher_p']),
           ('A23', 'Coconut', RD['A23']['distractor_wrong'], RD['A23']['distractor_right'], RD['A23']['distractor_fisher_p']),
           ('A29', 'CoLaR', RD['A29']['distractor_wrong'], RD['A29']['distractor_right'], RD['A29']['distractor_fisher_p'])]
    for r, m, w, ri, pv in DIs:
        need(paper, f"| {r} | {m} | {fs(w)} | {fs(ri)} | {pv:.1e} |", label=f'Table S2 {m}')
    def rg(xs): return f"{round(min(xs))}–{round(max(xs))}%"
    need(paper, f"computed with a number the question never needed {rg([x[2]['pct'] for x in DIs])} of the time, against {rg([x[3]['pct'] for x in DIs])} on right answers", label='abstract distractor ranges')
    need(paper, f"verified thoughts on {rg([RD[r]['problems_tierC']['pct'] for r, *_ in TRs])} of correctly answered problems", label='abstract coverage range')
    a25s = RD['A25']
    MOs = [('A15', 'CODI-GPT2', 'GSM8k', 'v2', f"{RD['A15']['strat_auroc_v2_steps']:.4f}", '—', '—'),
           ('A22', 'Coconut', 'GSM8k', 'c2', f"{RD['A22']['strat_auc_c2_steps']:.4f}", '—', '—'),
           ('A23', 'Coconut', 'SVAMP', 'c2', f"{RD['A23']['strat_auc_c2_steps']:.4f}", '—', '—'),
           ('A28', 'CoLaR', 'GSM8k', 'c2', f"{RD['A28']['strat_c2']:.4f}", f"{RD['A28']['strat_v2']:.4f}", '—'),
           ('A29', 'CoLaR', 'SVAMP', 'c2', f"{RD['A29']['strat_c2']:.4f}", f"{RD['A29']['strat_v2']:.4f}", f"{p(RD['A29']['acc_answered'])}% / {p(RD['A29']['acc_abstained'])}%"),
           ('A25', 'Coconut', 'GSM-Plus', 'c2', f"{a25s['coconut']['strat_c2']:.4f}", f"{a25s['coconut']['strat_v2']:.4f}", f"{p(a25s['coconut']['acc_answered'])}% / {p(a25s['coconut']['acc_abstained'])}%"),
           ('A25', 'CODI-GPT2', 'GSM-Plus', 'v2', f"{a25s['codi_gpt2']['strat_v2']:.4f}", f"{a25s['codi_gpt2']['strat_c2']:.4f}", f"{p(a25s['codi_gpt2']['acc_answered'])}% / {p(a25s['codi_gpt2']['acc_abstained'])}%"),
           ('A31', 'CoLaR', 'GSM-Plus', 'c2', f"{RD['A31']['strat_c2']:.4f}", f"{RD['A31']['strat_v2']:.4f}", f"{p(RD['A31']['acc_answered'])}% / {p(RD['A31']['acc_abstained'])}%")]
    for r, m, d, o, a, b, sel in MOs:
        need(paper, f"| {r} | {m} | {d} | {o} | {a} | {b} | {sel} |", label=f'Table S3 {r} {m} {d}')
    n += 1
    if not (a25s['coconut']['strat_c2'] > a25s['coconut']['strat_v2'] and a25s['codi_gpt2']['strat_v2'] > a25s['codi_gpt2']['strat_c2']):
        fails.append("§6.4 says each model's own monitor beat the other's on GSM-Plus")
    need(paper, f"An operand-aware measure, defined after that failure and tested on fresh data, accepted {fs(RD['A29']['concept_operand_aware'])} of them", label='§6.2 operand-aware')
    m8 = RD['A26']['m8']
    n += 1
    if not (m8['precision']['n'] - m8['precision']['k'] == 1 and m8['faults']['off_by_one']['n'] - m8['faults']['off_by_one']['k'] == 1):
        fails.append('abstract: one false acceptance and one planted wrong gloss since A5 (M8) does not match A26')

# ---- model accuracy range (§3.1) ----
accs = [a0['accuracy'], a1['accuracy'], a2['m3']['accuracy'], a3['accuracy'], a4['accuracy']] + ([RD['A6']['accuracy']] if 'A6' in RD else [])
need(paper, f"{min(v['pct'] for v in accs):.1f}–{p(max(accs, key=lambda v: v['pct']))}% of held-out problems correctly", label='accuracy range')
need(paper, f"{kn(a0['swap'], ' of ')} swaps on M1 and {kn(a1['swap'], ' of ')} on M2", label='§8 swaps')

# ---- tally block is generated; check it agrees ----
need(paper, f"Of {R['tally']['total']} pre-registered predictions, {R['tally']['confirmed']} were confirmed", label='tally')

# ---- docs headline numbers ----
for name, text in docs.items():
    need(text, f"{c(a5['accepted_new_total'])} of {c(a5['accepted_new_total'])}", where=name, label='A5 total')
    need(text, f"{R['tally']['confirmed']} of {R['tally']['total']}", where=name, label='tally')

print(f'{n} checks, {len(fails)} failures')
for f in fails:
    print('  FAIL', f)
sys.exit(1 if fails else 0)
