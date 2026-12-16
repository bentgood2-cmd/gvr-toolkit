"""Amendment 14: run the frozen A11 translator on every problem (no correctness gate). The function body below is audit11.audit11
copied verbatim except for the gate (test_a14.py checks that rows on correctly answered problems are identical to audit11's).
usage: python3 audit14.py dev START N | heldout14"""
import gpt2_shim, json, os, sys, time, torch
import audit as A, audit11 as U, codi_model as C
from audit11 import occurrences, rep_index, make_twins, expressions, judge, tier_r, show, fclass, qocc, constant_decoy, concept
assert C.__name__ == 'codi_gpt2_model'
HERE = '/home/claude/codi_gpt2'


def audit14(M, ids, out_path):
    """audit11.audit11 with the correctness gate removed (translation never reads gold; correctness is recorded for scoring)."""
    df, _ = A.load_data(); rows, t0 = [], time.time()
    for n_, i in enumerate(ids):
        q = df.question[i]; gold = A.gold_of(df, i); steps = A.parse_program(df.answer[i]); gold_ok = A.program_ok(steps, gold)
        occ = occurrences(q); qvals = [v for _, v in occ]; rep = rep_index(occ)
        pkv, h0 = A.prefix(M, q); y0, feds, hids = A.tail(M, pkv, h0)
        nums = [A.lens_num(M, hids[k]) for k in range(C.N_LAT)]
        row = dict(problem=i, correct=A.close(y0, gold), gold_program_ok=gold_ok, nums=nums, values=[], twins=[],
                   repeated=sorted(rep), n_occ=len(occ))
        if any(v is not None for v in nums):
            twin_runs = []
            for tq, k, x, x2 in make_twins(q):
                tpkv, th0 = A.prefix(M, tq); yt, tfeds, thids = A.tail(M, tpkv, th0)
                twin_runs.append(dict(k=k, x=x, x2=x2, answer=yt, nums=[A.lens_num(M, thids[j]) for j in range(C.N_LAT)], feds=tfeds))
            row['twins'] = [{a: b for a, b in t.items() if a != 'feds'} for t in twin_runs]
            for N in sorted({v for v in nums if v is not None}):
                carriers = [c for c, v in enumerate(nums) if v is not None and A.close(v, N)]
                med = {}
                def mediation(j):
                    if j not in med:
                        tr = twin_runs[j]
                        ya = A.tail(M, pkv, h0, {c: tr['feds'][c] for c in carriers})[0]
                        med[j] = bool(A.close(ya, tr['answer']) and not A.close(tr['answer'], y0))
                    return med[j]
                entry = dict(value=N, carriers=carriers, candidates=[])
                for E in expressions(q, N):
                    ch, inv = judge(E, N, carriers, twin_runs); tr_ = tier_r(E, carriers, ch, inv)
                    r = dict(expr=show(E, rep), cls=fclass(E, len(occ)), change=ch, invariance=inv, own_carriers=tr_['own'],
                             uses_repeated=any(o in rep for o in qocc(E)), **{a: tr_[a] for a in ('all_change_tracked', 'covered', 'tierR', 'tierR_a10')})
                    if r['tierR'] or r['tierR_a10']:
                        r['mediated'] = [c['twin'] for c in ch if mediation(c['twin'])]
                        r['tierC'] = len(r['mediated']) > 0
                        r['concept'] = concept(steps, gold_ok, N, ch, twin_runs, qvals)
                        D = constant_decoy(E, ch)
                        if D is None: r['decoy'] = dict(expr=None, testable=False, tierR=False)
                        else:
                            dch, dinv = judge(D, N, carriers, twin_runs); dt = tier_r(D, carriers, dch, dinv)
                            r['decoy'] = dict(expr=show(D, rep), testable=len(dch) >= 2, tierR=dt['tierR'])
                    entry['candidates'].append(r)
                entry['mediation'] = med
                row['values'].append(entry)
        rows.append(row)
        print(n_, i, round(time.time() - t0), 's', flush=True)
    json.dump(rows, open(out_path, 'w'))
    return rows



if __name__ == '__main__':
    torch.set_num_threads(2)
    M = C.load()
    if sys.argv[1] == 'dev':
        sp = json.load(open('/home/claude/codi_real/splits.json')); s, n = int(sys.argv[2]), int(sys.argv[3])
        audit14(M, sp['dev'][s:s + n], f'{HERE}/a14_dev_rows.json')
    else:
        held = json.load(open(f'{HERE}/splits_a14.json'))['heldout14']
        for s in range(0, len(held), 20):
            out = f'{HERE}/a14_heldout_shard{s:03d}.json'
            if os.path.exists(out): continue
            audit14(M, held[s:s + 20], out); print('shard', s, 'done', flush=True)
        rows = []
        for s in range(0, len(held), 20): rows += json.load(open(f'{HERE}/a14_heldout_shard{s:03d}.json'))
        json.dump(rows, open(f'{HERE}/a14_heldout_rows.json', 'w')); print('all', len(rows))
