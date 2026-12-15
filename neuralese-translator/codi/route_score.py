"""Apply route validity to audit rows (A10 or A11 format). usage: python3 route_score.py ROWS.json a10|a11 OUT.json"""
import json, sys, time
sys.path.insert(0, '/home/claude/codi_real')
import audit as A, audit9 as G, audit10 as T, audit11 as U, route as Rt


def trees(fmt, q, N):
    if fmt == 'a10':
        return {G.show(E): E for E in T.expressions(q, N)}
    rep = U.rep_index(U.occurrences(q))
    return {U.show(E, rep): E for E in U.expressions(q, N)}


def score_rows(rows, fmt):
    df, _ = A.load_data(); out = []
    for r in rows:
        if not r['correct']: continue
        q = df.question[r['problem']]; steps = A.parse_program(df.answer[r['problem']])
        S = Rt.Scorer(q, steps if steps and A.program_ok(steps, A.gold_of(df, r['problem'])) else None)
        for v in r['values']:
            tr = trees(fmt, q, v['value'])
            for c in v['candidates']:
                refuted = len(c['change']) >= 2 and not c['all_change_tracked']
                if not (c['tierR'] or refuted): continue
                E = tr[c['expr']]
                out.append(dict(problem=r['problem'], value=v['value'], expr=c['expr'], tierR=c['tierR'], tierC=c.get('tierC', False) and c['tierR'],
                                refuted=refuted, concept=c.get('concept'), route=S.valid(E)))
    return out


if __name__ == '__main__':
    t0 = time.time()
    res = score_rows(json.load(open(sys.argv[1])), sys.argv[2])
    json.dump(res, open(sys.argv[3], 'w'), indent=0)
    def rate(xs):
        s = [x['route'] for x in xs if x['route'] is not None]
        return f"{sum(s)}/{len(s)} ({100*sum(s)/max(1,len(s)):.1f}%)"
    print('time', round(time.time() - t0), 's')
    print('tierC route', rate([x for x in res if x['tierC']]))
    print('tierR route', rate([x for x in res if x['tierR']]))
    print('tierR concept-miss route', rate([x for x in res if x['tierR'] and x['concept'] is False]))
    print('tierR concept-hit route', rate([x for x in res if x['tierR'] and x['concept'] is True]))
    print('control (refuted) route', rate([x for x in res if x['refuted']]))
