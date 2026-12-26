"""Number-level agreement of the gold-free rule with reference-based distractor labels. usage: eval_text.py text_dev|heldout_llama17"""
import sys, json
sys.path.insert(0, '/home/claude/a17'); sys.path.insert(0, '/home/claude/svamp_round'); sys.path.insert(1, '/home/claude/codi_real')
import audit as A, svamp_data as SD, distractor as DS, relevance as RV
df = SD.frame(); ids = json.load(open('/home/claude/a17/splits_a17.json'))[sys.argv[1]]
tp = fp = fn = tn = unk = 0; ex = []
for i in ids:
    st = A.parse_program(df.answer[i])
    if not st: continue
    lits = DS.ref_literals(st)
    for v, f in RV.flags(df.question[i]):
        gold = not any(A.close(v, l) for l in lits)
        if f is None: unk += 1; continue
        tp += f and gold; fp += f and not gold; fn += (not f) and gold; tn += (not f) and not gold
        if f and not gold and len(ex) < 6: ex.append((i, v, df.question[i][:150]))
print(dict(tp=tp, fp=fp, fn=fn, tn=tn, unknown=unk), 'precision %.3f recall %.3f' % (tp / max(1, tp + fp), tp / max(1, tp + fn)))
for e in ex: print('FP', e)
