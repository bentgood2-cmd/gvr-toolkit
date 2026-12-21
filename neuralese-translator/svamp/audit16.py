"""Amendment 16: the frozen A11 translator without the correctness gate, model-agnostic (the same verbatim copy as audit14.py,
without audit14's GPT-2 assertion). Install a model shim and the SVAMP shim before importing. test_a16.py checks equality with audit14."""
import json, time
import audit as A, codi_model as C
from audit11 import occurrences, rep_index, make_twins, expressions, judge, tier_r, show, fclass, qocc, constant_decoy, concept


def audit16(M, ids, out_path):
    """audit11.audit11 with the correctness gate removed (as audit14), for any model module installed as codi_model."""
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

