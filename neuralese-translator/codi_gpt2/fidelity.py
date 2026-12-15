import gpt2_shim, json, time, sys
import audit as A, codi_model as C
assert C.__name__ == 'codi_gpt2_model'
M = C.load(); df, sp = A.load_data(); ids = sp['dev'][:300]; t0 = time.time(); ok = 0; rows = []
for i in ids:
    pkv, h0 = A.prefix(M, df.question[i]); y, feds, hids = A.tail(M, pkv, h0)
    c = A.close(y, A.gold_of(df, i)); ok += c
    rows.append(dict(problem=i, answer=y, correct=bool(c), lens=[A.lens_num(M, hids[k]) for k in range(C.N_LAT + 1)]))
print('accuracy', ok, '/', len(ids), round(100 * ok / len(ids), 2), '%', round(time.time() - t0), 's')
json.dump(rows, open('fidelity_dev.json', 'w'))
print('readable thoughts (any numeric lens)', sum(any(x is not None for x in r['lens'][1:]) for r in rows))
print(rows[0], df.question[ids[0]][:150])
