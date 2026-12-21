"""Route validity of Tier C glosses and of refuted candidates on every problem (gate-free rows), reference = the correct solution."""
import audit as A, route as Rt, route_score as RS


def route_rows(rows):
    df, _ = A.load_data(); out = []
    for r in rows:
        q = df.question[r['problem']]; steps = A.parse_program(df.answer[r['problem']])
        S = Rt.Scorer(q, steps if steps and A.program_ok(steps, A.gold_of(df, r['problem'])) else None)
        for v in r['values']:
            tr = RS.trees('a11', q, v['value'])
            for c in v['candidates']:
                refuted = len(c['change']) >= 2 and not c['all_change_tracked']
                tc = bool(c['tierR'] and c.get('tierC'))
                if not (tc or refuted): continue
                out.append(dict(problem=r['problem'], correct=r['correct'], value=v['value'], expr=c['expr'], tierC=tc, refuted=refuted,
                                route=S.valid(tr[c['expr']])))
    return out
