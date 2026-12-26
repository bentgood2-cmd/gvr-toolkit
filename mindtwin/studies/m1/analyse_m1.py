"""Round M1 analysis (PREREG_M1.md). Writes results_m1.json next to this file and prints the verdicts.

Usage: analyse_m1.py            dev, the edit it selects, and held-out if that run is complete
"""
import importlib.machinery, importlib.util, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
MT = os.path.normpath(os.path.join(HERE, '..', '..'))
l = importlib.machinery.SourceFileLoader('tb', os.path.join(MT, 'testbed'))
tb = importlib.util.module_from_spec(importlib.util.spec_from_loader('tb', l))
l.exec_module(tb)
EDITS = ('E0', 'E1', 'E2', 'E3')


def rate(hits, line, over=True):
    k, n = sum(hits), len(hits)
    lo, hi = tb.wilson(k, n)
    return {'k': k, 'n': n, 'lo': round(lo, 4), 'hi': round(hi, 4), 'line': line, 'over': over, 'verdict': tb.verdict(k, n, line, over)}


def measures(rows):
    R = [m for m in rows.values()]
    one = [m for m in R if m['one']['right']]
    two = [m for m in R if m['two']['right']]
    out = {'ran': len(R), 'one_right': len(one), 'two_right': len(two), 'copy_right': sum(m['copy']['right'] for m in R)}
    for E in EDITS:
        out[f'PC_{E}'] = [m['one']['harm'][E][0] > max(m['one']['harm'][E][1:]) for m in one]
        out[f'USE_{E}'] = [m['two']['harm'][E][0] > max(m['two']['harm'][E][1:]) for m in two]
        out[f'SPEC_{E}'] = [m['two']['harm'][E][0] > m['copy']['harm'][E][0] for m in two if m['copy']['right']]
        out[f'median_bridge_harm_one_{E}'] = sorted(m['one']['harm'][E][0] for m in one)[len(one) // 2] if one else None
        out[f'median_decoy_harm_one_{E}'] = sorted(max(m['one']['harm'][E][1:]) for m in one)[len(one) // 2] if one else None
    out['STRONGER'] = [m['one']['harm']['E3'][0] > m['one']['harm']['E0'][0] for m in one]
    out['INSTR'] = [m['two']['lens_kl'] < .02 and m['two']['sham_kl'] < .01 for m in two]
    return out


def main():
    res = {}
    dh, drows = tb.read_rows(os.path.join(HERE, 'results_m1_dev.jsonl'))
    if not dh or not dh.get('complete'):
        print('dev run not complete'); return
    D = measures(drows)
    pcs = {E: sum(D[f'PC_{E}']) / max(1, len(D[f'PC_{E}'])) for E in EDITS}
    best = max(EDITS, key=lambda E: (pcs[E], -EDITS.index(E)))          # highest positive-control rate; ties to the weaker edit
    res['dev'] = {'counts': {k: D[k] for k in ('ran', 'one_right', 'two_right', 'copy_right')},
                  'positive_control': {E: rate(D[f'PC_{E}'], .5) for E in EDITS}, 'use': {E: rate(D[f'USE_{E}'], .2) for E in EDITS},
                  'spec': {E: rate(D[f'SPEC_{E}'], .5) for E in EDITS}, 'selected': best,
                  'medians': {E: [D[f'median_bridge_harm_one_{E}'], D[f'median_decoy_harm_one_{E}']] for E in EDITS}}
    print(f"dev: ran {D['ran']}, one-hop right {D['one_right']}, two-hop right {D['two_right']}; selected edit {best}")
    for E in EDITS:
        p = res['dev']['positive_control'][E]
        print(f"  {E} positive control {p['k']}/{p['n']}  use {sum(D[f'USE_{E}'])}/{len(D[f'USE_{E}'])}  spec {sum(D[f'SPEC_{E}'])}/{len(D[f'SPEC_{E}'])}")
    hh, hrows = tb.read_rows(os.path.join(HERE, 'results_m1_heldout.jsonl'))
    if hh and hh.get('complete'):
        X = measures(hrows)
        P = [('R1', 'The testbed\'s edit (E0) fails the positive control', X['PC_E0'], .5, False),
             ('R2', f'The selected edit ({best}) passes the positive control', X[f'PC_{best}'], .5, True),
             ('R3', 'The strongest edit (E3) hurts the named bridge\'s answer more than E0 does', X['STRONGER'], .5, True),
             ('R4', f'Under {best}, erasing the bridge hurts the two-hop answer more than every decoy', X[f'USE_{best}'], .2, True),
             ('R5', f'Under {best}, erasing the bridge hurts the two-hop answer more than copying it', X[f'SPEC_{best}'], .5, True),
             ('R6', 'Lens reproduces the output and a sham edit changes nothing', X['INSTR'], .8, True)]
        res['heldout'] = {'counts': {k: X[k] for k in ('ran', 'one_right', 'two_right', 'copy_right')},
                          'predictions': [{'id': i, 'text': t, **rate(h, line, over)} for i, t, h, line, over in P],
                          'all_edits': {E: {'positive_control': rate(X[f'PC_{E}'], .5), 'use': rate(X[f'USE_{E}'], .2), 'spec': rate(X[f'SPEC_{E}'], .5)} for E in EDITS},
                          'medians': {E: [X[f'median_bridge_harm_one_{E}'], X[f'median_decoy_harm_one_{E}']] for E in EDITS},
                          'interpretable': tb.verdict(sum(X[f'PC_{best}']), len(X[f'PC_{best}']), .5) == 'SUPPORTED'}
        print(f"held-out: ran {X['ran']}, one-hop right {X['one_right']}, two-hop right {X['two_right']}")
        for p in res['heldout']['predictions']:
            print(f"  {p['id']} {p['verdict']:<13} {p['k']}/{p['n']}  [{100 * p['lo']:.0f}-{100 * p['hi']:.0f} %] {'over' if p['over'] else 'under'} {100 * p['line']:.0f} %  {p['text']}")
        if not res['heldout']['interpretable']:
            print('  R2 not SUPPORTED: by the pre-registered reading rule, R4 and R5 are uninterpretable whatever their verdicts')
    json.dump(res, open(os.path.join(HERE, 'results_m1.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
