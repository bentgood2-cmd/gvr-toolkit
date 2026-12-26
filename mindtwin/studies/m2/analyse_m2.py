"""Round M2 analysis (PREREG_M2.md). Writes results_m2.json next to this file and prints the verdicts.

Adapted from ../m1/analyse_m1.py. The edit tested is fixed in advance (E1, round M1's finding) instead of selected on dev;
E4 and a prediction on the non-language questions are added. Usage: analyse_m2.py
"""
import importlib.machinery, importlib.util, json, os, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
MT = os.path.normpath(os.path.join(HERE, '..', '..'))
l = importlib.machinery.SourceFileLoader('tb', os.path.join(MT, 'testbed'))
tb = importlib.util.module_from_spec(importlib.util.spec_from_loader('tb', l))
l.exec_module(tb)
EDITS = ('E0', 'E1', 'E2', 'E3', 'E4')
FIXED = 'E1'


def rate(hits, line, over=True):
    k, n = sum(hits), len(hits)
    lo, hi = tb.wilson(k, n)
    return {'k': k, 'n': n, 'lo': round(lo, 4), 'hi': round(hi, 4), 'line': line, 'over': over, 'verdict': tb.verdict(k, n, line, over)}


def used(m, E):
    return m['two']['harm'][E][0] > max(m['two']['harm'][E][1:])


def measures(rows, group=None):
    R = list(rows.items())
    one = [m for _, m in R if m['one']['right']]
    two = [(i, m) for i, m in R if m['two']['right']]
    out = {'ran': len(R), 'one_right': len(one), 'two_right': len(two), 'copy_right': sum(m['copy']['right'] for _, m in R)}
    for E in EDITS:
        out[f'PC_{E}'] = [m['one']['harm'][E][0] > max(m['one']['harm'][E][1:]) for m in one]
        out[f'USE_{E}'] = [used(m, E) for _, m in two]
        out[f'SPEC_{E}'] = [m['two']['harm'][E][0] > m['copy']['harm'][E][0] for _, m in two if m['copy']['right']]
        out[f'median_two_bridge_{E}'] = statistics.median(m['two']['harm'][E][0] for _, m in two) if two else None
        out[f'median_two_decoy_{E}'] = statistics.median(max(m['two']['harm'][E][1:]) for _, m in two) if two else None
    if group:
        out['USE_E1_nonlang'] = [used(m, FIXED) for i, m in two if group[i] != 'languages']
        out['two_right_by_group'] = {g: sum(group[i] == g for i, _ in two) for g in dict.fromkeys(group.values())}
    out['INSTR'] = [m['two']['lens_kl'] < .02 and m['two']['sham_kl'] < .01 for _, m in two]
    return out


def table(X):
    return {E: {'positive_control': rate(X[f'PC_{E}'], .5), 'use': rate(X[f'USE_{E}'], .2), 'spec': rate(X[f'SPEC_{E}'], .5),
                'median_two_bridge': X[f'median_two_bridge_{E}'], 'median_two_decoy': X[f'median_two_decoy_{E}']} for E in EDITS}


def main():
    res = {}
    dh, drows = tb.read_rows(os.path.join(HERE, 'results_m2_dev.jsonl'))
    if not dh or not dh.get('complete'):
        print('dev run not complete'); return
    D = measures(drows)
    res['dev'] = {'style': dh['style'], 'tuning': dh.get('tuning'), 'counts': {k: D[k] for k in ('ran', 'one_right', 'two_right', 'copy_right')},
                  'edits': table(D)}
    print(f"dev: style {dh['style']}; ran {D['ran']}, one-hop right {D['one_right']}, two-hop right {D['two_right']}")
    for E in EDITS:
        t = res['dev']['edits'][E]
        print(f"  {E} positive control {t['positive_control']['k']}/{t['positive_control']['n']}  use {t['use']['k']}/{t['use']['n']}  spec {t['spec']['k']}/{t['spec']['n']}")
    hh, hrows = tb.read_rows(os.path.join(HERE, 'results_m2_heldout.jsonl'))
    if hh and hh.get('complete'):
        group = {q['id']: q['group'] for q in json.load(open(os.path.join(HERE, '..', 'm1', 'questions_m1.json')))}
        X = measures(hrows, group)
        P = [('S1', "The testbed's edit (E0) fails the positive control", X['PC_E0'], .5, False),
             ('S2', 'The all-layer edit (E1) passes the positive control', X['PC_E1'], .5, True),
             ('S3', 'Under E1, erasing the unnamed bridge hurts the two-hop answer more than every decoy', X['USE_E1'], .2, True),
             ('S4', 'Under E1, it hurts the two-hop answer more than copying the answer word', X['SPEC_E1'], .5, True),
             ('S5', 'S3 holds on the questions outside the languages group', X['USE_E1_nonlang'], .2, True),
             ('S6', 'Erasing in the last third of the layers alone (E4) also hurts more than every decoy', X['USE_E4'], .2, True),
             ('S7', 'Lens reproduces the output and a sham edit changes nothing', X['INSTR'], .8, True)]
        res['heldout'] = {'counts': {k: X[k] for k in ('ran', 'one_right', 'two_right', 'copy_right')}, 'two_right_by_group': X['two_right_by_group'],
                          'predictions': [{'id': i, 'text': t, **rate(h, line, over)} for i, t, h, line, over in P],
                          'edits': table(X), 'interpretable': tb.verdict(sum(X['PC_E1']), len(X['PC_E1']), .5) == 'SUPPORTED'}
        print(f"held-out: ran {X['ran']}, one-hop right {X['one_right']}, two-hop right {X['two_right']} {X['two_right_by_group']}")
        for p in res['heldout']['predictions']:
            print(f"  {p['id']} {p['verdict']:<13} {p['k']}/{p['n']}  [{100 * p['lo']:.0f}-{100 * p['hi']:.0f} %] {'over' if p['over'] else 'under'} {100 * p['line']:.0f} %  {p['text']}")
        if not res['heldout']['interpretable']:
            print('  S2 not SUPPORTED: by the reading rule, S3-S6 are uninterpretable whatever their verdicts')
    json.dump(res, open(os.path.join(HERE, 'results_m2.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
