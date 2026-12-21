import sys, json, re
sys.path.insert(0, '/home/claude/a17'); sys.path.insert(0, '/home/claude/svamp_round'); sys.path.insert(1, '/home/claude/codi_real')
import audit as A, svamp_data as SD, distractor as DS, relevance as RV, audit9 as G
df = SD.frame(); ids = json.load(open('splits_a17.json'))['text_dev']
def stem(w):
    w = RV.sing(w)
    for suf in ('ing', 'ed', 'es', 's'):
        if len(w) > len(suf) + 3 and w.endswith(suf): return w[:-len(suf)]
    if w.endswith('ves') and len(w) > 5: return w[:-3] + 'f'
    return w
def content(s): return {stem(w) for w in RV.words(s) if w not in RV.STOP and len(w) > 2}
def clause(q, m):
    left = max(q.rfind(c, 0, m.start()) for c in '.,;?!'); right = min([x for x in (q.find(c, m.end()) for c in '.,;?!') if x >= 0] or [len(q)])
    return q[left + 1:right]
def score_rule(rule):
    tp = fp = fn = tn = 0
    for i in ids:
        st = A.parse_program(df.answer[i]);
        if not st: continue
        lits = DS.ref_literals(st); q = df.question[i]; qs, qe = RV.question_span(q); Q = content(q[qs:qe])
        occ = G.qnumbers(q)
        feats = []
        for m, v in occ:
            inq = m.start() >= qs; cl = content(clause(q, m)) - {''}
            after = RV.head_noun(q, m.end()); after = stem(after) if after else None
            feats.append(dict(v=v, inq=inq, ov=len(cl & Q), head=(after in Q) if after else None))
        fl = rule(feats)
        for f, x in zip(fl, feats):
            gold = not any(A.close(x['v'], l) for l in lits)
            tp += f and gold; fp += f and not gold; fn += (not f) and gold; tn += (not f) and not gold
    return 'P %.3f R %.3f (tp %d fp %d fn %d)' % (tp / max(1, tp + fp), tp / max(1, tp + fn), tp, fp, fn)
rules = {
 'R0 head noun not in Q': lambda F: [(not x['inq']) and x['head'] is False for x in F],
 'R1 clause overlap 0': lambda F: [(not x['inq']) and x['ov'] == 0 for x in F],
 'R2 clause overlap 0, some other number > 0': lambda F: [(not x['inq']) and x['ov'] == 0 and any(y['ov'] > 0 for y in F) for x in F],
 'R3 overlap < max in problem': lambda F: [(not x['inq']) and x['ov'] < max(y['ov'] for y in F) for x in F],
 'R4 overlap < max and head not in Q': lambda F: [(not x['inq']) and x['ov'] < max(y['ov'] for y in F) and x['head'] is not True for x in F],
 'R5 overlap 0 and head not in Q, other > 0': lambda F: [(not x['inq']) and x['ov'] == 0 and x['head'] is not True and any(y['ov'] > 0 for y in F) for x in F],
}
for k, r in rules.items(): print(f'{k:45s}', score_rule(r))
# base rate
