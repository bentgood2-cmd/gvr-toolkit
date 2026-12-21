"""Scoring only (reads the reference): a gloss uses a distractor if one of its question-number operands is not a literal of the
reference program. Gloss trees are regenerated with audit11's generator and matched by their printed form."""
import re
import audit as A, route_score as RS, audit11 as U


def ref_literals(steps):
    lits = []
    for k, (expr, _) in enumerate(steps):
        for xx in re.findall(r'\d+(?:\.\d+)?', expr):
            x = float(xx)
            if not any(A.close(x, steps[u][1]) for u in range(k)): lits.append(x)
    return lits


def distractor_rows(rows):
    df, _ = A.load_data(); out = []
    for r in rows:
        q = df.question[r['problem']]; steps = A.parse_program(df.answer[r['problem']])
        if not steps: continue
        lits = ref_literals(steps)
        for v in r['values']:
            tr = RS.trees('a11', q, v['value'])
            for c in v['candidates']:
                if not (c['tierR'] and c.get('tierC')): continue
                ops = [l[1] for l in __import__('audit9').leaves(tr[c['expr']]) if l[0] == 'q']
                out.append(dict(problem=r['problem'], correct=r['correct'], value=v['value'], expr=c['expr'], concept=c.get('concept'),
                                distractor=any(not any(A.close(o, l) for l in lits) for o in ops)))
    return out
