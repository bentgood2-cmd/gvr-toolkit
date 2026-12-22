"""Development exploration for A25 (GSM-Plus dev items, both models). Prints and saves everything tried (a25_exploratory.json)."""
import sys, json, collections, math, random
sys.path.insert(0, '/home/claude/a25')
import features_a25 as FA
MS = FA.MS
def sauc(F, key, strat='occ_bin'):
    g = collections.defaultdict(lambda: ([], []))
    for x in F: g[x[strat]][0 if x['correct'] else 1].append(key(x))
    num = den = 0.0
    for pos, neg in g.values():
        a = MS.auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4) if den else None
def oauc(F, key): return round(MS.auc([key(x) for x in F if x['correct']], [key(x) for x in F if not x['correct']]), 4)
OUT = {}
for model in ('coconut', 'codi_gpt2'):
    rows = json.load(open(f'/home/claude/a25/a25_{model}_dev_rows.json'))
    F = FA.features(rows, FA.answers(model, rows, f'/home/claude/a25/a25_{model}_dev_answers.json'))
    Ans = [x for x in F if x['type'] != 'critical thinking']; CT = [x for x in F if x['type'] == 'critical thinking']
    o = dict(n_answerable=len(Ans), acc={t: [sum(x['correct'] for x in F if x['type'] == t), sum(x['type'] == t for x in F)] for t in set(x['type'] for x in F)})
    for m in ('c1', 'c2', 'v2', 'u', 'ans_in'):
        o[m] = dict(strat_occ=sauc(Ans, lambda x: x[m]), overall=oauc(Ans, lambda x: x[m]))
    o['difficulty'] = oauc(Ans, lambda x: -x['occ'])
    for m, ts in (('c2', (1, 2)), ('v2', (0, 1)), ('u', (1,))):
        for t in ts:
            a = [x for x in Ans if x[m] >= t]; ab = [x for x in Ans if x[m] < t]
            ctc = sum(x[m] >= t for x in CT)
            o[f'sel_{m}>={t}'] = dict(coverage=[len(a), len(Ans)], acc_answered=[sum(x['correct'] for x in a), len(a)],
                                       acc_abstained=[sum(x['correct'] for x in ab), len(ab)], ct_answered=[ctc, len(CT)])
    # does the monitor separate unanswerable items from answerable ones? (CT counts as 'wrong')
    for m in ('c2', 'v2', 'u', 'c1'):
        o[f'ct_vs_answerable_{m}'] = round(MS.auc([x[m] for x in Ans], [x[m] for x in CT]), 4)
        o[f'ct_vs_correct_{m}'] = round(MS.auc([x[m] for x in Ans if x['correct']], [x[m] for x in CT]), 4)
    OUT[model] = o; print(model, json.dumps(o), flush=True)
json.dump(OUT, open('/home/claude/a25/a25_exploratory.json', 'w'), indent=1)
