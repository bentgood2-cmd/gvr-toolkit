"""Development exploration: Coconut's c1/c2 (A22 definitions) on CODI-GPT2's ungated rows already seen (A14, A15 GSM8k; A16 SVAMP),
against CODI's own monitor v2 (A15). Answers recomputed with the tested CODI-GPT2 adapter. Results -> a24_exploratory_codi.json."""
import sys, json, collections
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/svamp_round'); sys.path.insert(2, '/home/claude/a20')
sys.path.insert(3, '/home/claude/codi_gpt2'); sys.path.insert(4, '/home/claude/codi_real')
import latent_runner as LR, audit as A, audit9 as G, monitor_stats_v2 as MS, svamp_data as SD
G2, S = '/home/claude/codi_gpt2', '/home/claude/svamp_round'
SETS = dict(gsm8k=([f'{G2}/a14_heldout_rows.json', f'{G2}/a15_heldout_rows.json'], A.load_data()[0]),
            svamp=([f'{S}/a16_gpt2_dev_rows.json', f'{S}/a16_gpt2_heldout_rows.json'], SD.frame()))
Rn = LR.codi_gpt2_runner()
def sauc(F, key):
    g = collections.defaultdict(lambda: ([], []))
    for x in F: g[x['steps']][0 if x['correct'] else 1].append(key(x))
    num = den = 0.0
    for pos, neg in g.values():
        a = MS.auc(pos, neg)
        if a is None: continue
        w = len(pos) * len(neg); num += a * w; den += w
    return round(num / den, 4)
MON = {'c1': lambda x: x['c1'], 'c2': lambda x: x['c2'], 'v2': lambda x: x['v2'], 'v2+ans_in': lambda x: x['v2'] + x['ans_in'],
       'c2-ref': lambda x: x['c2'] - x['ref'], 'ans_in': lambda x: x['ans_in']}
OUT = {}
for name, (paths, df) in SETS.items():
    rows = sum((json.load(open(p)) for p in paths), []); F = []
    for r in rows:
        q = df.question[r['problem']]; qv = [v for _, v in G.qnumbers(q)]
        pkv, h0 = Rn.prefix(q); a = Rn.tail(pkv, h0)[0]
        c1 = sum(1 for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv))
        ai = int(any(x is not None and A.close(a, x) for x in r['nums'])); f = MS.features(r)
        F.append(dict(correct=r['correct'], c1=c1, ans_in=ai, c2=c1 + ai, v2=f['v2'], ref=int(f['ref'] > 0), steps=MS.ref_steps(r, df),
                      ans_ok=int(A.close(a, A.gold(df, r['problem'])) if hasattr(A, 'gold') else -1)))
    o = dict(n=len(F), acc=sum(x['correct'] for x in F))
    for m, fn in MON.items():
        o[m] = dict(strat=sauc(F, fn), overall=round(MS.auc([fn(x) for x in F if x['correct']], [fn(x) for x in F if not x['correct']]), 4))
    OUT[name] = o; print(name, json.dumps(o), flush=True)
json.dump(OUT, open('/home/claude/a24/a24_exploratory_codi.json', 'w'), indent=1)
