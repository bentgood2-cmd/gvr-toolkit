"""Per-item features for A25 (shared by exploration and analysis). Decoded answers are computed with the tested adapter and cached."""
import sys, json, os
sys.path.insert(0, '/home/claude/coconut'); sys.path.insert(1, '/home/claude/a25'); sys.path.insert(2, '/home/claude/a20')
sys.path.insert(3, '/home/claude/codi_gpt2'); sys.path.insert(4, '/home/claude/codi_real')
import latent_runner as LR, gsmplus_all as GP, audit as A, audit9 as G, monitor_stats_v2 as MS
DF = GP.frame()
_R = {}


def answers(model, rows, cache):
    ANS = json.load(open(cache)) if os.path.exists(cache) else {}
    for r in rows:
        k = str(r['problem'])
        if k not in ANS:
            if model not in _R: _R[model] = LR.coconut_runner() if model == 'coconut' else LR.codi_gpt2_runner()
            pkv, h0 = _R[model].prefix(DF.question[r['problem']]); ANS[k] = _R[model].tail(pkv, h0)[0]
    json.dump(ANS, open(cache, 'w')); return ANS


def features(rows, ANS):
    F = []
    for r in rows:
        i = r['problem']; q = DF.question[i]; a = ANS[str(i)]
        assert bool(r['correct']) == (a is not None and A.close(a, A.gold_of(DF, i))), i
        qv = [v for _, v in G.qnumbers(q)]; nums = [x for x in r['nums'] if x is not None]
        c1 = sum(1 for v in r['values'] if any(c['tierR'] for c in v['candidates']) and not any(A.close(v['value'], x) for x in qv))
        ans_in = int(a is not None and any(A.close(a, x) for x in nums)); f = MS.features(r)
        F.append(dict(problem=i, type=DF.type[i], seed=int(DF.gsm8k_index[i]), correct=bool(r['correct']), answer=a,
                      c1=c1, ans_in=ans_in, c2=c1 + ans_in, v2=f['v2'], u=f['u'], ref=f['ref'], occ=r['n_occ'], occ_bin=min(r['n_occ'], 6)))
    return F
