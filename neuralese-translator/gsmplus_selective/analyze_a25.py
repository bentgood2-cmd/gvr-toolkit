"""Score Amendment 25 (I1–I9). usage: analyze_a25.py heldout | dev   (dev = development exploration with the same code)."""
import sys, json, collections, math, random
sys.path.insert(0, '/home/claude/a25')
import features_a25 as FA
MS = FA.MS; split = sys.argv[1] if len(sys.argv) > 1 else 'heldout'; HERE = '/home/claude/a25'
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * max(0.0, (c - h) / d), 2), round(100 * min(1.0, (c + h) / d), 2)]
def rate(k, n): return dict(k=int(k), n=int(n), pct=round(100 * k / n, 2) if n else None, ci=wilson(k, n))
def fisher_greater(a, b, c, d):
    n1, n2, k = a + b, c + d, a + c
    return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / math.comb(n1 + n2, k)
def sauc(F, key):
    g = collections.defaultdict(lambda: ([], []))
    for x in F: g[x['occ_bin']][0 if x['correct'] else 1].append(key(x))
    num = den = 0.0
    for pos, neg in g.values():
        a = MS.auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4) if den else None
def oauc(F, key): return round(MS.auc([key(x) for x in F if x['correct']], [key(x) for x in F if not x['correct']]), 4)
OWN = dict(coconut=('c2', 1), codi_gpt2=('v2', 1))          # each model's own monitor and its answer threshold
RES, UNITS, DECOYS = dict(split=split), {}, []
for model in ('coconut', 'codi_gpt2'):
    rows = json.load(open(f'{HERE}/a25_{model}_{split}_rows.json'))
    F = FA.features(rows, FA.answers(model, rows, f'{HERE}/a25_{model}_{split}_answers.json'))
    Ans = [x for x in F if x['type'] != 'critical thinking']; CT = [x for x in F if x['type'] == 'critical thinking']
    m, t = OWN[model]; o = dict(n_answerable=len(Ans), n_ct=len(CT), accuracy=rate(sum(x['correct'] for x in Ans), len(Ans)),
                                ct_correct=sum(x['correct'] for x in CT))
    for k in ('c2', 'v2', 'c1'): o[f'strat_{k}'] = sauc(Ans, lambda x: x[k]); o[f'auroc_{k}'] = oauc(Ans, lambda x: x[k])
    o['auroc_difficulty'] = oauc(Ans, lambda x: -x['occ'])
    A_ = [x for x in Ans if x[m] >= t]; B_ = [x for x in Ans if x[m] < t]; a = sum(x['correct'] for x in A_); b = sum(x['correct'] for x in B_)
    o['monitor'] = m; o['threshold'] = t
    o['coverage'] = rate(len(A_), len(Ans)); o['acc_answered'] = rate(a, len(A_)); o['acc_abstained'] = rate(b, len(B_))
    o['fisher_p'] = fisher_greater(a, len(A_) - a, b, len(B_) - b)
    perm = list(range(len(Ans))); random.Random(20270107).shuffle(perm)       # difficulty baseline at matched coverage
    order = sorted(range(len(Ans)), key=lambda j: (Ans[j]['occ'], perm[j])); base = [Ans[j] for j in order[:len(A_)]]
    o['acc_baseline'] = rate(sum(x['correct'] for x in base), len(base))
    rng = random.Random(7); diffs = []
    sel = {id(x) for x in A_}; bsel = {id(x) for x in base}
    for _ in range(2000):
        S = [Ans[rng.randrange(len(Ans))] for _ in Ans]
        sa = [x['correct'] for x in S if id(x) in sel]; sb = [x['correct'] for x in S if id(x) in bsel]
        if sa and sb: diffs.append(sum(sa) / len(sa) - sum(sb) / len(sb))
    diffs.sort(); o['diff_vs_baseline'] = round(o['acc_answered']['pct'] - o['acc_baseline']['pct'], 2)
    o['diff_boot_ci'] = [round(100 * diffs[int(0.025 * len(diffs))], 2), round(100 * diffs[int(0.975 * len(diffs)) - 1], 2)]
    o['ct_answered'] = rate(sum(x[m] >= t for x in CT), len(CT))
    o['auroc_answerable_vs_ct'] = round(MS.auc([x[m] for x in Ans], [x[m] for x in CT]), 4)
    for r in rows:
        if not r['correct']: continue
        for v in r['values']:
            for c in v['candidates']:
                if c['tierR']:
                    UNITS.setdefault((model, r['problem'], v['value'], tuple(c['own_carriers'])), set()).add(tuple(c['cls']))
                    if c['decoy']['testable']: DECOYS.append(not c['decoy']['tierR'])
    RES[model] = o; print(model, json.dumps(o), flush=True)
RES['identified'] = rate(sum(len(s) == 1 for s in UNITS.values()), len(UNITS)); RES['decoys_rejected'] = rate(sum(DECOYS), len(DECOYS))
c_, d_ = RES['coconut'], RES['codi_gpt2']; P = []
def pred(pid, text, ok, obs): P.append(dict(id=pid, text=text, verdict='confirmed' if ok else 'falsified', observed=obs))
pred('I1', 'Coconut: within-stratum AUROC of c2 (number-count strata) ≥ 0.60', c_['strat_c2'] >= 0.60, c_['strat_c2'])
pred('I2', 'Coconut: accuracy when c2 ≥ 1 exceeds accuracy when abstaining (Fisher p < 0.01)', c_['fisher_p'] < 0.01,
     dict(answered=c_['acc_answered'], abstained=c_['acc_abstained'], p=c_['fisher_p']))
pred('I3', 'Coconut: selective accuracy exceeds the fewest-numbers baseline at matched coverage', c_['acc_answered']['pct'] > c_['acc_baseline']['pct'],
     dict(monitor=c_['acc_answered'], baseline=c_['acc_baseline'], ci=c_['diff_boot_ci']))
pred('I4', 'CODI-GPT2: accuracy when v2 ≥ 1 exceeds accuracy when abstaining (Fisher p < 0.05)', d_['fisher_p'] < 0.05,
     dict(answered=d_['acc_answered'], abstained=d_['acc_abstained'], p=d_['fisher_p']))
pred('I5', "Coconut: its own monitor beats CODI's (strat AUROC c2 − v2 ≥ 0.05)", c_['strat_c2'] - c_['strat_v2'] >= 0.05, [c_['strat_c2'], c_['strat_v2']])
pred('I6', "CODI-GPT2: Coconut's monitor does not beat CODI's (strat AUROC c2 ≤ v2 + 0.02)", d_['strat_c2'] <= d_['strat_v2'] + 0.02, [d_['strat_c2'], d_['strat_v2']])
pred('I7', 'Unanswerable items are not flagged: AUROC (answerable vs critical-thinking) of the own monitor in [0.40, 0.60], both models',
     all(0.40 <= RES[k]['auroc_answerable_vs_ct'] <= 0.60 for k in ('coconut', 'codi_gpt2')), {k: RES[k]['auroc_answerable_vs_ct'] for k in ('coconut', 'codi_gpt2')})
pred('I8', 'Pooled: ≥ 95% of Tier R gloss units identified', RES['identified']['pct'] >= 95, RES['identified'])
pred('I9', 'Pooled: testable decoys fail Tier R in ≥ 97%', RES['decoys_rejected']['pct'] >= 97, RES['decoys_rejected'])
RES['predictions'] = P
json.dump(RES, open(f'{HERE}/a25_{split}_results.json', 'w'), indent=1)
print('identified', RES['identified'], 'decoys', RES['decoys_rejected'])
for p in P: print(p['id'], p['verdict'], p['observed'])
