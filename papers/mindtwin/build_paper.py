"""Build mindtwin-paper.md and its PDF from paper_source.md and the data behind every number.

Placeholders {{name}} in paper_source.md are filled from sim_results.json (simulate.py), dev_results.json (analyse_dev.py),
../../mindtwin/studies/m1/results_m1.json and results_m1_heldout.jsonl (round M1), and the same files of round M2,
data/qwen2.5-3b-dev-gate.log (the pre-registered practice run that the accuracy gate stopped) and
data/tests_tiny_model.log. The build stops if any placeholder is left unfilled. Rendering follows the neuralese-translator
paper's build (Markdown to HTML, then Chrome headless to A4 PDF). Usage: python3 build_paper.py
"""
import json, os, re, shutil, subprocess
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
SIM = json.load(open(HERE / 'sim_results.json'))
DEV = json.load(open(HERE / 'dev_results.json'))
GATE = open(HERE / 'data' / 'qwen2.5-3b-dev-gate.log').read()
TESTS = open(HERE / 'data' / 'tests_tiny_model.log').read()


def pc(x, d=1):
    return f'{100 * x:.{d}f} %'


def rng(xs):
    lo, hi = min(xs), max(xs)
    return pc(lo) if lo == hi else f'{100 * lo:.1f}–{100 * hi:.1f} %'


def sweep(s, pred, eff):
    return next(r for r in SIM['sweeps'] if r['set'] == s and r['pred'] == pred and abs(r['effect'] - eff) < 1e-9)


def check(s, pred, cond):
    return next(r for r in SIM['checks'] if r['set'] == s and r['pred'] == pred and r['condition'].startswith(cond))


def nfull(s):
    return sweep(s, 'P1', 0)['n_median']


V = {}
P123 = ('P1', 'P2', 'P3')
V['null_full'] = rng([sweep('full', p, 0)['SUPPORTED'] for p in P123])
V['null_half'] = rng([sweep('half', p, 0)['SUPPORTED'] for p in P123])
V['one_full'] = rng([sweep('full', p, 1)['SUPPORTED'] for p in P123])
V['one_half'] = rng([sweep('half', p, 1)['SUPPORTED'] for p in P123])
V['half_full'] = rng([sweep('full', p, .5)['SUPPORTED'] for p in P123])
V['sim_p2'] = pc(check('full', 'P2', 'similarity')['SUPPORTED'])
V['sim_p3'] = pc(check('full', 'P3', 'similarity')['SUPPORTED'])
V['i1_broken'] = pc(check('full', 'I1', 'broken')['CONTRADICTED'])
V['p4_02'] = pc(sweep('full', 'P4', .02)['SUPPORTED'])
V['p4_30'] = pc(sweep('full', 'P4', .30)['CONTRADICTED'])
V['p4_10u'] = pc(sweep('full', 'P4', .10)['UNDECIDED'])
all_null = [sweep(s, p, 0)['SUPPORTED'] for s in ('full', 'half') for p in P123]

rows = ['| Effect (noise units) | ' + ' | '.join(f'{p}, {nfull(s)} scored' for s in ('full', 'half') for p in P123) + ' |',
        '|---|' + '---|' * 6]
for e in (0, .25, .5, 1, 2):
    rows.append(f'| {e:g} | ' + ' | '.join(pc(sweep(s, p, e)['SUPPORTED']) for s in ('full', 'half') for p in P123) + ' |')
V['SIM_TABLE_POWER'] = (f"*Table 3. Share of {SIM['seeds']:,} simulated models in which the frozen analysis supported each prediction, by true "
                        f"effect size (0 = no effect, so the share is the false-claim rate). About {nfull('full')} of {SIM['questions']['full']} "
                        f"held-back questions are scored; the right half uses a {SIM['questions']['half']}-question subset.*\n\n" + '\n'.join(rows))
c = ['| Condition | Prediction | Scored | SUPPORTED | CONTRADICTED | UNDECIDED |', '|---|---|---|---|---|---|']
items = [(check('full', 'P2', 'similarity'), 'Erasing the bridge harms any use of the answer word; no real use'),
         (check('full', 'P3', 'similarity'), 'Same'),
         (check('full', 'I1', 'broken'), 'Lens does not reproduce the output'),
         (check('full', 'I1', 'working'), 'Lens reproduces the output')]
items += [(sweep('full', 'P4', a), f'True false-alarm rate {a:.0%} (line 10 %)') for a in (.02, .05, .10, .20, .30)]
items += [(sweep('full', 'P5', m), f'Each of four late middle layers carries the answer with probability {m:.1f} '
           f'({1 - (1 - m) ** 4:.0%} of answers recoverable before the last layer; line 50 %)') for m in (.3, .6, .9)]
for r, label in items:
    c.append(f"| {label} | {r['pred']} | {r['n_median']} | {pc(r['SUPPORTED'])} | {pc(r['CONTRADICTED'])} | {pc(r['UNDECIDED'])} |")
V['SIM_TABLE_CHECKS'] = (f"*Table 4. Checks on the analysis, {SIM['seeds']:,} simulated models each, all {SIM['questions']['full']} held-back "
                         "questions. P4 is scored over pokes (two per question), not questions.*\n\n" + '\n'.join(c))
V['SIM_ABSTRACT'] = (f"wrongly supported a prediction in {rng(all_null)} of simulated models with no effect, found an effect of one noise unit "
                     f"in {V['one_full']} of them with {nfull('full')} scored questions, and told real use from mere word similarity where "
                     "the simpler comparison could not.")

# ------------------------------------------------------------------ the practice runs on Qwen2.5-3B
styles = re.findall(r'\[(\d)/3\] (\w+)\s+(\d+)/(\d+) right', GATE)
best = max(styles, key=lambda s: int(s[2]))
gate = re.search(r'only (\d+)% right at best', GATE)
assert gate and len(styles) == 3, 'gate log not recognised'
V['gate_best'] = f'{best[2]}/{best[3]}'
V['gate_pct'] = f'{100 * int(best[2]) / int(best[3]):.0f} %'
V['gate_n'] = best[3]
V['GATE_TABLE'] = ('*Table 5. Practice questions answered correctly by Qwen2.5-3B-Instruct under the three pre-registered ways of putting '
                   'the question (Amendment 2). The run stops below 60 %.*\n\n| Style | Right |\n|---|---|\n'
                   + '\n'.join(f'| {s[1]} | {s[2]}/{s[3]} ({100 * int(s[2]) / int(s[3]):.0f} %) |' for s in styles))
P = {p['id']: p for p in DEV['predictions']}
rows = ['| ID | Prediction | Observed | 95 % Wilson interval | Line | Verdict |', '|---|---|---|---|---|---|']
for p in DEV['predictions']:
    obs = f"{p['k']}/{p['n']}" + (f" ({100 * p['k'] / p['n']:.0f} %)" if p['n'] else '')
    rows.append(f"| {p['id']} | {p['text']} | {obs} | {100 * p['lo']:.0f}–{100 * p['hi']:.0f} % | {'over' if p['over'] else 'under'} "
                f"{100 * p['line']:.0f} % | {p['verdict']} |")
V['DEV_TABLE'] = (f"*Table 6. Exploratory practice-set run on Qwen2.5-3B-Instruct with the accuracy gate skipped. {DEV['scored']} of "
                  f"{DEV['questions']} questions scored. The verdict column applies the pre-registered rule, but this run is not a test "
                  "of the predictions (see text).*\n\n" + '\n'.join(rows))
V['dev_scored'] = str(DEV['scored'])
V['dev_style'] = DEV['style'] or ''
for k in P:
    V[f'{k}_obs'] = f"{P[k]['k']}/{P[k]['n']}"
    V[f'{k}_verdict'] = P[k]['verdict']
sc = [q for q in DEV['per_question'] if q['scored']]
V['dev_tiny'] = str(sum(abs(q['drop']) < .01 for q in sc))
V['dev_neg'] = str(sum(q['drop'] < 0 for q in sc))
V['dev_excluded'] = '; '.join(f'{n} {w}' for w, n in DEV['excluded'].items())

# ------------------------------------------------------------------ round M1
import importlib.machinery, importlib.util, statistics
M1D = HERE.parent.parent / 'mindtwin' / 'studies' / 'm1'
M1 = json.load(open(M1D / 'results_m1.json'))
_l = importlib.machinery.SourceFileLoader('tb', str(HERE.parent.parent / 'mindtwin' / 'testbed'))
tb = importlib.util.module_from_spec(importlib.util.spec_from_loader('tb', _l)); _l.exec_module(tb)
_h, m1rows = tb.read_rows(str(M1D / 'results_m1_heldout.jsonl'))
m1q = {q['id']: q for q in json.load(open(M1D / 'questions_m1.json'))}
H1 = M1['heldout']
for p_ in H1['predictions']:
    V[f"m1_{p_['id']}"] = f"{p_['k']}/{p_['n']}"
sel = M1['dev']['selected']
two = [(i, m) for i, m in m1rows.items() if m['two']['right']]
V['m1_two_n'] = str(len(two))
V['m1_lang_n'] = str(sum(m1q[i]['group'] == 'languages' for i, _ in two))
V['m1_small_n'] = str(sum(m1q[i]['group'] != 'languages' for i, _ in two))
V['m1_med_bridge'] = f"{statistics.median(m['two']['harm'][sel][0] for _, m in two):.2f}"
V['m1_med_decoy'] = f"{statistics.median(max(m['two']['harm'][sel][1:]) for _, m in two):.3f}"
V['m1_lang_med'] = f"{statistics.median(m['two']['harm'][sel][0] for i, m in two if m1q[i]['group'] == 'languages'):.2f}"
rows = ['| ID | Prediction | Held-out | 95 % Wilson interval | Line | Verdict |', '|---|---|---|---|---|---|']
for p_ in H1['predictions']:
    rows.append(f"| {p_['id']} | {p_['text']} | {p_['k']}/{p_['n']} ({100 * p_['k'] / p_['n']:.0f} %) | {100 * p_['lo']:.0f}–{100 * p_['hi']:.0f} % | "
                f"{'over' if p_['over'] else 'under'} {100 * p_['line']:.0f} % | {p_['verdict']} |")
V['M1_TABLE'] = (f"*Table 7. Round M1, held-out questions (run once). {H1['counts']['ran']} of {len(m1q)} questions had a single-token bridge; "
                 f"{H1['counts']['one_right']} one-hop and {H1['counts']['two_right']} two-hop answers were right. The edit selected on the practice "
                 f"questions was {sel}.*\n\n" + '\n'.join(rows))
rows = ['| Edit | Positive control, practice | Positive control, held-out | Use, held-out | Two-hop above copy, held-out |', '|---|---|---|---|---|']
names = {'E0': 'E0: forms, layers 0–23', 'E1': 'E1: forms, all layers', 'E2': 'E2: + neighbours, layers 0–23', 'E3': 'E3: + neighbours, all layers'}
for E in ('E0', 'E1', 'E2', 'E3'):
    d, h = M1['dev']['positive_control'][E], H1['all_edits'][E]
    rows.append(f"| {names[E]} | {d['k']}/{d['n']} | {h['positive_control']['k']}/{h['positive_control']['n']} | {h['use']['k']}/{h['use']['n']} | {h['spec']['k']}/{h['spec']['n']} |")
V['M1_EDITS'] = ('*Table 8. All four edits. Positive control and use compare the bridge with its four decoys under the same edit (chance 20 %); '
                 'the last column compares the two-hop harm with the harm to copying the answer word.*\n\n' + '\n'.join(rows))

# ------------------------------------------------------------------ round M2
M2D = HERE.parent.parent / 'mindtwin' / 'studies' / 'm2'
M2 = json.load(open(M2D / 'results_m2.json'))
_h2, m2rows = tb.read_rows(str(M2D / 'results_m2_heldout.jsonl'))
H2 = M2['heldout']
for p_ in H2['predictions']:
    V[f"m2_{p_['id']}"] = f"{p_['k']}/{p_['n']}"
    V[f"m2_{p_['id']}_v"] = p_['verdict']
two2 = [(i, m) for i, m in m2rows.items() if m['two']['right']]
V['m2_two_n'] = str(len(two2))
V['m2_lang_n'] = str(sum(m1q[i]['group'] == 'languages' for i, _ in two2))
V['m2_by_group'] = ', '.join(f'{g} {n}' for g, n in H2['two_right_by_group'].items())
V['m2_style'] = M2['dev']['style']
for E in ('E0', 'E1', 'E4'):
    V[f'm2_med_bridge_{E}'] = f"{H2['edits'][E]['median_two_bridge']:.2f}"
    V[f'm2_med_decoy_{E}'] = f"{H2['edits'][E]['median_two_decoy']:.3f}"
rows = ['| ID | Prediction | Held-out | 95 % Wilson interval | Line | Verdict |', '|---|---|---|---|---|---|']
for p_ in H2['predictions']:
    rows.append(f"| {p_['id']} | {p_['text']} | {p_['k']}/{p_['n']} ({100 * p_['k'] / p_['n']:.0f} %) | {100 * p_['lo']:.0f}–{100 * p_['hi']:.0f} % | "
                f"{'over' if p_['over'] else 'under'} {100 * p_['line']:.0f} % | {p_['verdict']} |")
V['M2_TABLE'] = (f"*Table 9. Round M2 on Llama-3.1-8B-Instruct, held-out questions (round M1's, run once on this model). "
                 f"{H2['counts']['ran']} questions had a single-token bridge; {H2['counts']['one_right']} one-hop and {H2['counts']['two_right']} "
                 f"two-hop answers were right. The tested edit was fixed in advance (E1).*\n\n" + '\n'.join(rows))
names2 = {'E0': 'E0: forms, layers 0–20', 'E1': 'E1: forms, all layers', 'E2': 'E2: + neighbours, layers 0–20', 'E3': 'E3: + neighbours, all layers',
          'E4': 'E4: forms, layers 21–31 only'}
rows = ['| Edit | Positive control, practice | Positive control, held-out | Use, held-out | Two-hop above copy, held-out |', '|---|---|---|---|---|']
for E in ('E0', 'E1', 'E2', 'E3', 'E4'):
    d, h = M2['dev']['edits'][E], H2['edits'][E]
    rows.append(f"| {names2[E]} | {d['positive_control']['k']}/{d['positive_control']['n']} | {h['positive_control']['k']}/{h['positive_control']['n']} | "
                f"{h['use']['k']}/{h['use']['n']} | {h['spec']['k']}/{h['spec']['n']} |")
V['M2_EDITS'] = ('*Table 10. Round M2, all five edits on Llama-3.1-8B-Instruct (32 layers). Comparisons as in Table 8. E2 and E3 can also '
                 'erase the question\'s clue (for example Lisbon is among Portugal\'s neighbours), so they are reported but not tested.*\n\n' + '\n'.join(rows))

# ------------------------------------------------------------------ tests
blocks = dict(re.findall(r'### (\w+)\n(.*?)(?=\n### |\Z)', TESTS, re.S))
V['tests_engine'] = f"{blocks['test_engine'].count('PASS ')}/{blocks['test_engine'].count('PASS ') + blocks['test_engine'].count('FAIL ')}"
V['tests_probe'] = f"{blocks['test_probe'].count('PASS ')}/{blocks['test_probe'].count('PASS ') + blocks['test_probe'].count('FAIL ')}"
V['tests_testbed'] = f"{blocks['test_testbed'].count('PASS ')}/{blocks['test_testbed'].count('PASS ') + blocks['test_testbed'].count('FAIL ')}"
V['tests_home'] = f"{blocks['test_home'].count('PASS ')}/{blocks['test_home'].count('PASS ') + blocks['test_home'].count('FAIL ')}"
assert 'ALL PASS' in blocks['test_measure'] and not any('FAIL ' in b for b in blocks.values()), 'a test failed'

# ------------------------------------------------------------------ fill, then render
src = open(HERE / 'paper_source.md').read()
blocks_src = dict(re.findall(r'<!-- BLOCK (\w+) -->\n(.*?)\n<!-- END \1 -->\n', src, re.S))
src = re.sub(r'<!-- BLOCK (\w+) -->\n.*?\n<!-- END \1 -->\n', '', src, flags=re.S)
for _ in range(3):                                            # blocks may contain placeholders
    for k, v in {**blocks_src, **V}.items():
        src = src.replace('{{' + k + '}}', v)
left = re.findall(r'\{\{(\w+)\}\}', src)
assert not left, f'unfilled placeholders: {sorted(set(left))}'
open(HERE / 'mindtwin-paper.md', 'w').write(src)
os.makedirs(HERE / 'build', exist_ok=True)
json.dump(V, open(HERE / 'build' / 'values.json', 'w'), indent=1)

lines = src.split('\n')
title, dateline = lines[0].lstrip('# ').strip(), lines[2].strip()
header, body = src.split('## 1. Introduction', 1)
body = '## 1. Introduction' + body
abstract_md = header.split('**Abstract.**', 1)[1].strip()
md = markdown.Markdown(extensions=['tables', 'fenced_code'])
abstract_html = md.convert('**Abstract.** ' + abstract_md); md.reset()
body_html = md.convert(body)
body_html = re.sub(r'<p><em>((?:Table|Figure) \d+\..*?)</em></p>', r'<p class="cap"><em>\1</em></p>', body_html, flags=re.S)
body_html = re.sub(r'<p><img alt="(Figure \d+)" src="([^"]+)" /></p>', r'<figure><img src="\2" style="max-width:100%"></figure>', body_html)
body_html = body_html.replace('<h2>References</h2>', '<h2>References</h2><div class="refs">')
body_html = body_html.replace('<h2>Appendix A.', '</div><h2>Appendix A.', 1)
CSS = """
@page{size:A4;margin:19mm 17mm}
*{box-sizing:border-box}
body{font:10.4pt/1.48 Georgia,'Times New Roman',serif;color:#1a1a1a;margin:0;text-align:justify;hyphens:auto}
h1.title{font-size:17pt;text-align:center;line-height:1.25;margin:0 0 .45em}
.byline{text-align:center;font-size:10.5pt;margin-bottom:.3em;color:#333}
.abstract{font-size:9.5pt;margin:1em 1.6em 1.4em;color:#222;line-height:1.45}
.abstract p{margin:.3em 0}
h2{font-size:12pt;margin:1.35em 0 .4em;font-weight:bold;page-break-after:avoid}
h3{font-size:10.4pt;margin:1em 0 .3em;font-weight:bold;font-style:italic;page-break-after:avoid}
p{margin:.45em 0}
ol,ul{margin:.35em 0 .45em 1.2em;padding-left:.6em}
li{margin:.12em 0}
a{color:#333;text-decoration:none}
code{font:8.4pt 'DejaVu Sans Mono',Consolas,monospace;background:#f3f1ec;padding:.05em .25em;border-radius:3px}
pre code{display:block;padding:.5em .7em;white-space:pre-wrap;font-size:8pt}
table{border-collapse:collapse;margin:.8em auto .3em;font-size:8pt;page-break-inside:avoid;text-align:left}
th,td{border-bottom:1px solid #ddd;padding:3px 6px;vertical-align:top;hyphens:none;text-align:left}
th{border-bottom:1.5px solid #555;font-weight:bold}
table code{font-size:7.4pt}
p.cap{font-size:8.6pt;color:#333;text-align:justify;margin:.2em 0 .9em}
p.cap{page-break-after:avoid}
pre,pre code{text-align:left}
.refs p{text-align:left;font-size:9pt;margin:.3em 0;padding-left:1.6em;text-indent:-1.6em;word-break:break-word}
figure{margin:1.1em 0 .2em;text-align:center;page-break-inside:avoid}
"""
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>{CSS}</style></head><body>
<h1 class="title">{title}</h1>
<div class="byline">{dateline}</div>
<div class="abstract">{abstract_html}</div>
{body_html}
</body></html>"""
out_html = HERE / 'build' / 'mindtwin-paper.html'
for f in HERE.glob('fig_*.png'):
    shutil.copy2(f, HERE / 'build' / f.name)
open(out_html, 'w', encoding='utf-8').write(html)
chrome = shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
pdf = HERE / 'mindtwin-paper.pdf'
subprocess.run([chrome, '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                f'--print-to-pdf={pdf}', out_html.as_uri()], check=True, capture_output=True, timeout=180)
print('wrote', pdf, pdf.stat().st_size, 'bytes')
