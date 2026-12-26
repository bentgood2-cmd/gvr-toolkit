"""Summarise the exploratory practice-set run with the testbed's own frozen analysis (mindtwin/testbed, analyse()).

Reads data/qwen2.5-3b-dev.jsonl (the testbed's raw results file, copied unchanged) and writes dev_results.json and
fig_dev_layers.png next to this file. Usage: python3 analyse_dev.py
"""
import importlib.machinery, importlib.util, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
MT = os.path.join(HERE, '..', '..', 'mindtwin')
l = importlib.machinery.SourceFileLoader('tb', os.path.join(MT, 'testbed'))
tb = importlib.util.module_from_spec(importlib.util.spec_from_loader('tb', l))
l.exec_module(tb)
RAW = os.path.join(HERE, 'data', 'qwen2.5-3b-dev.jsonl')


def main():
    Q = json.load(open(os.path.join(MT, 'questions.json')))
    dev = [q for q in Q if q['split'] == 'dev']
    head, rows = tb.read_rows(RAW)
    P, why, ok, curve = tb.analyse(dev, rows)
    per = []
    for q in dev:
        r = rows.get(q['id'], {})
        two = r.get('two', {})
        per.append({'id': q['id'], 'bridge': q['bridge'], 'answer': q['answer'], 'scored': q['id'] in ok,
                    'single_token_bridge': bool(r.get('bridge_ids')), 'right': two.get('right'), 'said': two.get('said'),
                    'drop': two.get('drop'), 'max_decoy_drop': max(two['decoy_drops']) if two.get('decoy_drops') and None not in two['decoy_drops'] else None,
                    'copy_drop': r.get('copy', {}).get('drop'), 'pieces': two.get('pieces')})
    out = {'header': head, 'complete': bool(head and head.get('complete')), 'questions': len(dev), 'scored': len(ok),
           'excluded': why, 'predictions': P, 'curve': [{'layer': a, 'bridge_advantage': b, 'mirror_share': c} for a, b, c in curve],
           'per_question': per, 'tuning': head.get('tuning') if head else None, 'style': head.get('style') if head else None}
    json.dump(out, open(os.path.join(HERE, 'dev_results.json'), 'w'), indent=1)
    for p in P:
        print(f"{p['id']} {p['verdict']:<13} {p['k']}/{p['n']}  [{p['lo']:.3f}, {p['hi']:.3f}]  line {p['line']}")
    print('scored', len(ok), 'of', len(dev), 'excluded', why)
    if curve:
        figure(out['curve'], head)


def figure(curve, head):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ink, soft, grid, c1 = '#1a1a1a', '#555555', '#e4e4e4', '#2a6f97'
    plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 8.5, 'axes.edgecolor': soft, 'axes.labelcolor': ink,
                         'xtick.color': soft, 'ytick.color': soft})
    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.3), dpi=200)
    L = [c['layer'] for c in curve]
    for a, key, label in ((ax[0], 'bridge_advantage', 'Bridge reading above its decoy mean (logit)'),
                          (ax[1], 'mirror_share', 'Answers given by a mirror from this layer')):
        ys = [c[key] for c in curve]
        pts = [(x, y) for x, y in zip(L, ys) if y is not None]
        a.plot([p[0] for p in pts], [p[1] for p in pts], color=c1, lw=1.6, marker='o', ms=3.2)
        a.set_title(label, fontsize=8.5, color=ink, loc='left')
        a.set_xlabel('Layer (1 = first)')
        a.set_xlim(0, max(L) + 1)
        a.grid(True, color=grid, lw=.6); a.set_axisbelow(True)
        for s in ('top', 'right'):
            a.spines[s].set_visible(False)
    ax[0].axhline(0, color=soft, lw=.8)
    ax[1].set_ylim(-.03, 1.03)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'fig_dev_layers.png'))


if __name__ == '__main__':
    main()
