"""Development exploration of gold-free answer repair on Coconut (rows already seen). Answers cached in a24_dev_answers.json.
All rules tried are listed here and their results recorded in a24_exploratory_repair.json."""
import sys, json, os
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/svamp_round'); sys.path.insert(2, '/home/claude/a20')
sys.path.insert(3, '/home/claude/codi_gpt2'); sys.path.insert(4, '/home/claude/codi_real')
import latent_runner as LR, audit as A, audit9 as G, svamp_data as SD
C, S = '/home/claude/coconut', '/home/claude/a23'
SETS = dict(gsm8k=([f'{C}/a21_dev_rows.json', f'{C}/a21_heldout_rows.json', f'{C}/a22_heldout_rows.json'], A.load_data()[0]),
            svamp=([f'{S}/a23_dev_rows.json', f'{S}/a23_heldout_rows.json'], SD.frame()))
CACHE = '/home/claude/a24/a24_dev_answers.json'
ANS = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
Rn = None
def answer(name, df, i):
    global Rn
    k = f'{name}:{i}'
    if k not in ANS:
        Rn = Rn or LR.coconut_runner(); pkv, h0 = Rn.prefix(df.question[i]); ANS[k] = Rn.tail(pkv, h0)[0]
    return ANS[k]
def latest(vals):                                     # value whose last carrier position is latest
    return max(vals, key=lambda v: max(v['carriers']))['value'] if vals else None
OUT = {}
for name, (paths, df) in SETS.items():
    rows = sum((json.load(open(p)) for p in paths), [])
    agg = dict(n=len(rows), base=0, oracle_nums=0, oracle_vals=0)
    rules = {}
    for r in rows:
        i = r['problem']; g = A.gold_of(df, i); a = answer(name, df, i)
        ok = a is not None and A.close(a, g); assert ok == bool(r['correct']), (name, i, a, g, r['correct'])
        qv = [v for _, v in G.qnumbers(df.question[i])]
        nums = [x for x in r['nums'] if x is not None]
        ans_in = any(A.close(a, x) for x in nums) if a is not None else False
        trR = [v for v in r['values'] if any(c['tierR'] for c in v['candidates'])]
        c1v = [v for v in trR if not any(A.close(v['value'], x) for x in qv)]
        tC = [v for v in c1v if any(c['tierR'] and c.get('tierC') for c in v['candidates'])]
        agg['base'] += ok
        if not ok:
            agg['oracle_nums'] += any(A.close(x, g) for x in nums); agg['oracle_vals'] += any(A.close(v['value'], g) for v in r['values'])
        cand = {
            'Ra_last_lens_if_not_in': (nums[-1] if nums else None) if not ans_in else None,
            'Rb_latest_c1_if_not_in': latest(c1v) if not ans_in else None,
            'Rc_latest_tierR_if_not_in': latest(trR) if not ans_in else None,
            'Rd_latest_c1_always': latest(c1v),
            'Re_latest_tierC_c1_if_not_in': latest(tC) if not ans_in else None,
            'Rf_max_c1_if_not_in': (max(v['value'] for v in c1v) if c1v else None) if not ans_in else None,
        }
        for k, new in cand.items():
            t = rules.setdefault(k, dict(changed=0, w2r=0, r2w=0, w2w=0))
            if new is None or (a is not None and A.close(new, a)): continue
            nok = A.close(new, g); t['changed'] += 1
            t['w2r'] += (not ok) and nok; t['r2w'] += ok and not nok; t['w2w'] += (not ok) and not nok
    for k, t in rules.items(): t['net'] = t['w2r'] - t['r2w']
    agg['rules'] = rules; OUT[name] = agg; print(name, json.dumps(agg), flush=True)
json.dump(ANS, open(CACHE, 'w')); json.dump(OUT, open('/home/claude/a24/a24_exploratory_repair.json', 'w'), indent=1)
