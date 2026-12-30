import json, sys, numpy as np
for f in sys.argv[1:]:
    J = json.load(open(f'r6_{f}.json')); b, a = J['B_before'], J.get('B_after'); o = {}
    for j in J['jobs']: o.setdefault(j['outcome'], []).append(j['sentence'])
    print('\n', f, 'sentences', len(J['screen']), 'misread', len(J['jobs']), {k: len(v) for k, v in o.items()}, o)
    fx = o.get('fixed', []) + o.get('already fixed by an earlier patch', []); at = [t for j in J['jobs'] for t in j['attempts']]
    print('attempts', len(at), 'accepted', sum(t['accepted'] for t in at), 'fixed target but rejected for damage', sum(t['fixed'] >= .8 and not t['accepted'] for t in at))
    if a:
        ok = [k for k in b if b[k] >= .8]; und = [k for k, v in J['screen'].items() if v >= .5]
        print('held-out: fixed sentences', np.mean([b[k] for k in fx]).round(3), '->', np.mean([a[k] for k in fx]).round(3), '| understood', len(und), np.mean([b[k] for k in und]).round(4), '->', np.mean([a[k] for k in und]).round(4)); print({k: (round(b[k], 2), round(a[k], 2)) for k in fx}); print('all', np.mean(list(b.values())).round(3), np.mean(list(a.values())).round(3), J.get('gsm'), J.get('size'))
