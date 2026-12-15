"""Amendment 10: identifiable glosses for CODI-Llama-3.2-1B (see PREREG_AMENDMENT_10.md).
Shared twins (two edits of every question number that appears once), change and invariance predictions, Tier R (tracking on every
informative twin) and Tier C (+ mediation on a change twin), functional classes, constant decoys. Reference solutions: scoring only.
usage: python3 audit10.py dev START N | heldout10"""
import itertools, json, os, random, re, sys, time
import torch
sys.path.insert(0, '/home/claude/codi_real')
import audit as A, audit8 as B, audit9 as G, codi_model as C

HERE = '/home/claude/codi_real'
TOPK = 10


def expressions(q, N, k=TOPK):
    """A9's generator and ranking, keeping the top k."""
    qv = sorted({v for _, v in G.qnumbers(q)})
    atoms = [('q', v) for v in qv] + [('c', c) for c in G.CONSTS if not any(A.close(c, v) for v in qv)]
    out = [a for a in atoms if a[0] == 'q' and A.close(a[1], N)]
    two = [('op', op, a, b) for a, b in itertools.product(atoms, atoms) for op in G.OPS if G.canon_ok(op, a, b)]
    out += [t for t in two if A.close(G.ev(t), N)]
    for t2 in two:
        if G.ev(t2) is None: continue
        for c in atoms:
            for op in G.OPS:
                for t in (('op', op, t2, c), ('op', op, c, t2)):
                    if G.canon_ok(op, t[2], t[3]) and A.close(G.ev(t), N): out.append(t)
    out = [t for t in out if any(l[0] == 'q' for l in G.leaves(t))]
    seen, uniq = set(), []
    for t in out:
        s = G.show(t)
        if s not in seen: seen.add(s); uniq.append(t)
    uniq.sort(key=lambda t: (len(G.leaves(t)), sum(l[0] == 'c' for l in G.leaves(t))))
    return uniq[:k]


def qops(E):
    return sorted({l[1] for l in G.leaves(E) if l[0] == 'q'})


def make_twins(q):
    """Two twins per question number that appears exactly once: [(twin question, x, x')]."""
    qn = G.qnumbers(q); out = []
    for m, x in qn:
        if sum(A.close(v, x) for _, v in qn) != 1: continue
        ds = [d for d in B.DELTAS if x + d > 0][:2]
        for d in ds:
            x2 = x + d
            out.append((q[:m.start()] + (str(int(x2)) if float(x2).is_integer() else str(x2)) + q[m.end():], x, x2))
    return out


def predict(E, N, x, x2):
    """('change'|'invariance'|None, p)."""
    if not any(A.close(o, x) for o in qops(E)): return 'invariance', N
    p = G.ev(G.subst(E, x, x2))
    if p is None or p <= 0 or abs(p - round(p)) > 1e-9 or A.close(p, N): return None, p
    return 'change', p


def judge(E, N, carriers, twin_runs):
    """Tracking verdicts of E on every informative twin; 'at' = carrier positions that read the prediction."""
    ch, inv = [], []
    for k, tr in enumerate(twin_runs):
        kind, p = predict(E, N, tr['x'], tr['x2'])
        if kind is None: continue
        at = [c for c in carriers if tr['nums'][c] is not None and A.close(tr['nums'][c], p)]
        (ch if kind == 'change' else inv).append(dict(twin=k, p=p, tracked=bool(at), at=at))
    return ch, inv


def consistent(carriers, ch, inv):
    """DEVNOTE_A10 rule: positions that read the prediction on every informative change twin (S_ch), and of those, on every
    invariance twin too (S)."""
    s_ch = [c for c in carriers if all(c in t['at'] for t in ch)]
    return s_ch, [c for c in s_ch if all(c in t['at'] for t in inv)]


def tiers(carriers, ch, inv):
    """(primary, original) Tier R verdicts and the gloss's own carrier set."""
    s_ch, s = consistent(carriers, ch, inv)
    prim = dict(all_change_tracked=len(ch) >= 2 and bool(s_ch), tierR=len(ch) >= 2 and bool(s), own=s)
    orig = dict(all_change_tracked=len(ch) >= 2 and all(c['tracked'] for c in ch),
                tierR=len(ch) >= 2 and all(c['tracked'] for c in ch + inv))
    return prim, orig


def fclass(E, qv):
    rng = random.Random(10); key = []
    for _ in range(3):
        sub = {v: float(rng.randint(2, 50)) for v in qv}
        t = E
        def rep(t):
            if t[0] == 'q': return ('q', sub[t[1]])
            if t[0] == 'c': return t
            return ('op', t[1], rep(t[2]), rep(t[3]))
        val = G.ev(rep(t)); key.append(None if val is None else round(val, 6))
    return tuple(key)


def constant_decoy(E, edited):
    """Replace the first question-number operand of E that some twin edits by an equal constant (None if no operand is edited)."""
    xs = [o for o in qops(E) if any(A.close(o, e) for e in edited)]
    if not xs: return None
    x = xs[0]; done = [False]
    def rep(t):
        if t[0] == 'q' and A.close(t[1], x) and not done[0]: done[0] = True; return ('c', t[1])
        if t[0] in ('q', 'c'): return t
        return ('op', t[1], rep(t[2]), rep(t[3]))
    return rep(E)


def concept(steps, gold_ok, N, ch, twin_runs):
    """Reference program used for scoring only. None if unscorable."""
    if not gold_ok: return None
    vals = [s[1] for s in steps]; lits = []
    for k, (expr, _) in enumerate(steps):
        for xx in re.findall(r'\d+(?:\.\d+)?', expr):
            if not any(A.close(float(xx), steps[u][1]) for u in range(k)): lits.append(float(xx))
    sc = [c for c in ch if sum(A.close(l, twin_runs[c['twin']]['x']) for l in lits) == 1]
    if not sc: return None
    news = [B.run_program(steps, inputs={twin_runs[c['twin']]['x']: twin_runs[c['twin']]['x2']}) for c in sc]
    if any(n is None for n in news): return None
    return any(A.close(vals[j], N) and all(A.close(n[j], c['p']) for n, c in zip(news, sc)) for j in range(len(vals)))


def audit10(M, ids, out_path):
    df, _ = A.load_data(); rows, t0 = [], time.time()
    for n_, i in enumerate(ids):
        q = df.question[i]; gold = A.gold_of(df, i); steps = A.parse_program(df.answer[i]); gold_ok = A.program_ok(steps, gold)
        pkv, h0 = A.prefix(M, q); y0, feds, hids = A.tail(M, pkv, h0)
        nums = [A.lens_num(M, hids[k]) for k in range(C.N_LAT)]
        row = dict(problem=i, correct=A.close(y0, gold), gold_program_ok=gold_ok, nums=nums, values=[], twins=[])
        if row['correct'] and any(v is not None for v in nums):
            qv = sorted({v for _, v in G.qnumbers(q)})
            twin_runs = []
            for tq, x, x2 in make_twins(q):
                tpkv, th0 = A.prefix(M, tq); yt, tfeds, thids = A.tail(M, tpkv, th0)
                twin_runs.append(dict(x=x, x2=x2, answer=yt, nums=[A.lens_num(M, thids[k]) for k in range(C.N_LAT)],
                                      feds=tfeds, pkv=None))
            row['twins'] = [{k: v for k, v in t.items() if k not in ('feds', 'pkv')} for t in twin_runs]
            for N in sorted({v for v in nums if v is not None}):
                carriers = [c for c, v in enumerate(nums) if v is not None and A.close(v, N)]
                med = {}
                def mediation(k):
                    if k not in med:
                        tr = twin_runs[k]
                        ya = A.tail(M, pkv, h0, {c: tr['feds'][c] for c in carriers})[0]
                        med[k] = bool(A.close(ya, tr['answer']) and not A.close(tr['answer'], y0))
                    return med[k]
                entry = dict(value=N, carriers=carriers, candidates=[])
                for E in expressions(q, N):
                    ch, inv = judge(E, N, carriers, twin_runs)
                    prim, orig = tiers(carriers, ch, inv)
                    r = dict(expr=G.show(E), cls=fclass(E, qv), change=ch, invariance=inv, own_carriers=prim['own'],
                             all_change_tracked=prim['all_change_tracked'], tierR=prim['tierR'],
                             all_change_tracked_orig=orig['all_change_tracked'], tierR_orig=orig['tierR'])
                    if r['tierR'] or r['tierR_orig']:
                        r['mediated'] = [c['twin'] for c in ch if mediation(c['twin'])]
                        r['tierC'] = len(r['mediated']) > 0
                        r['concept'] = concept(steps, gold_ok, N, ch, twin_runs)
                        D = constant_decoy(E, [t['x'] for t in twin_runs])
                        if D is None: r['decoy'] = dict(expr=None, testable=False, tierR=False, tierR_orig=False)
                        else:
                            dch, dinv = judge(D, N, carriers, twin_runs); dp, do = tiers(carriers, dch, dinv)
                            r['decoy'] = dict(expr=G.show(D), testable=len(dch) >= 2, tierR=dp['tierR'], tierR_orig=do['tierR'])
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
        sp = json.load(open(f'{HERE}/splits.json')); s, n = int(sys.argv[2]), int(sys.argv[3])
        audit10(M, sp['dev'][s:s + n], f'{HERE}/a10_dev_rows.json')
    else:
        held = json.load(open(f'{HERE}/splits_a10.json'))['heldout10']
        for s in range(0, len(held), 10):
            out = f'{HERE}/a10_heldout_shard{s:03d}.json'
            if os.path.exists(out): continue
            audit10(M, held[s:s + 10], out); print('shard', s, 'done', flush=True)
        rows = []
        for s in range(0, len(held), 10): rows += json.load(open(f'{HERE}/a10_heldout_shard{s:03d}.json'))
        json.dump(rows, open(f'{HERE}/a10_heldout_rows.json', 'w')); print('all', len(rows))
