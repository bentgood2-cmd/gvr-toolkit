"""Amendment 11: occurrence-level twins and operand coverage for CODI-Llama-3.2-1B (see PREREG_AMENDMENT_11.md).
Operands are occurrences of numbers in the question; twins edit one occurrence; every operand of a gloss needs an informative change
twin. Otherwise as A10 (with DEVNOTE_A10). Reference solutions: scoring only.
usage: python3 audit11.py dev START N | heldout11"""
import itertools, json, os, random, re, sys, time
import torch
sys.path.insert(0, '/home/claude/codi_real')
import audit as A, audit8 as B, audit9 as G, audit10 as T, codi_model as C

HERE = '/home/claude/codi_real'
TOPK = 15


def occurrences(q):
    return [(m, v) for m, v in G.qnumbers(q)]


def show(t, rep):
    """Occurrence k of a repeated value is shown with a subscript (5₁, 5₂); constants with °."""
    if t[0] == 'q':
        s = f'{t[1]:g}'
        return s + '₀₁₂₃₄₅₆₇₈₉'[rep[t[2]]] if rep.get(t[2]) else s
    if t[0] == 'c': return f'{t[1]:g}°'
    return f'({show(t[2], rep)} {t[1]} {show(t[3], rep)})'


def rep_index(occ):
    """occurrence index -> 1-based rank among equal values, only for repeated values."""
    out = {}
    for k, (_, v) in enumerate(occ):
        same = [j for j, (_, w) in enumerate(occ) if A.close(w, v)]
        if len(same) > 1: out[k] = same.index(k) + 1
    return out


def subst_occ(t, k, new):
    if t[0] == 'q': return ('q', new, k) if t[2] == k else t
    if t[0] == 'c': return t
    return ('op', t[1], subst_occ(t[2], k, new), subst_occ(t[3], k, new))


def ok_node(op, a, b):
    return G.canon_ok(op, a, b) and not (op in '-/' and a == b)


def expressions(q, N, k=TOPK):
    occ = occurrences(q); qv = [v for _, v in occ]
    atoms = [('q', v, i) for i, v in enumerate(qv)] + [('c', c) for c in G.CONSTS if not any(A.close(c, v) for v in qv)]
    out = [a for a in atoms if a[0] == 'q' and A.close(a[1], N)]
    two = [('op', op, a, b) for a, b in itertools.product(atoms, atoms) for op in G.OPS if ok_node(op, a, b)]
    out += [t for t in two if A.close(G.ev(t), N)]
    for t2 in two:
        if G.ev(t2) is None: continue
        for c in atoms:
            for op in G.OPS:
                for t in (('op', op, t2, c), ('op', op, c, t2)):
                    if ok_node(op, t[2], t[3]) and A.close(G.ev(t), N): out.append(t)
    out = [t for t in out if any(l[0] == 'q' for l in G.leaves(t))]
    seen, uniq = set(), []
    for t in out:
        s = repr(t)
        if s not in seen: seen.add(s); uniq.append(t)
    uniq.sort(key=lambda t: (len(G.leaves(t)), sum(l[0] == 'c' for l in G.leaves(t))))
    return uniq[:k]


def qocc(E):
    return sorted({l[2] for l in G.leaves(E) if l[0] == 'q'})


def make_twins(q):
    out = []
    for k, (m, x) in enumerate(occurrences(q)):
        for d in [d for d in B.DELTAS if x + d > 0][:2]:
            x2 = x + d
            out.append((q[:m.start()] + (str(int(x2)) if float(x2).is_integer() else str(x2)) + q[m.end():], k, x, x2))
    return out


def predict(E, N, k, x2):
    if k not in qocc(E): return 'invariance', N
    p = G.ev(subst_occ(E, k, x2))
    if p is None or p <= 0 or abs(p - round(p)) > 1e-9 or A.close(p, N): return None, p
    return 'change', p


def judge(E, N, carriers, twin_runs):
    ch, inv = [], []
    for j, tr in enumerate(twin_runs):
        kind, p = predict(E, N, tr['k'], tr['x2'])
        if kind is None: continue
        at = [c for c in carriers if tr['nums'][c] is not None and A.close(tr['nums'][c], p)]
        (ch if kind == 'change' else inv).append(dict(twin=j, k=tr['k'], p=p, tracked=bool(at), at=at))
    return ch, inv


def tier_r(E, carriers, ch, inv):
    """A10's primary Tier R (consistent positions) plus operand coverage."""
    prim, _ = T.tiers(carriers, ch, inv)
    covered = all(any(c['k'] == o for c in ch) for o in qocc(E))
    return dict(all_change_tracked=prim['all_change_tracked'], covered=covered, tierR=prim['tierR'] and covered,
                tierR_a10=prim['tierR'], own=prim['own'])


def fclass(E, n_occ):
    rng = random.Random(10); key = []
    for _ in range(3):
        sub = [float(rng.randint(2, 50)) for _ in range(n_occ)]
        def rp(t):
            if t[0] == 'q': return ('q', sub[t[2]], t[2])
            if t[0] == 'c': return t
            return ('op', t[1], rp(t[2]), rp(t[3]))
        v = G.ev(rp(E)); key.append(None if v is None else round(v, 6))
    return tuple(key)


def constant_decoy(E, ch):
    ks = [o for o in qocc(E) if any(c['k'] == o for c in ch)]
    if not ks: return None
    k = ks[0]; done = [False]
    def rp(t):
        if t[0] == 'q' and t[2] == k and not done[0]: done[0] = True; return ('c', t[1])
        if t[0] in ('q', 'c'): return t
        return ('op', t[1], rp(t[2]), rp(t[3]))
    return rp(E)


def concept(steps, gold_ok, N, ch, twin_runs, qvals):
    if not gold_ok: return None
    vals = [s[1] for s in steps]; lits = []
    for k, (expr, _) in enumerate(steps):
        for xx in re.findall(r'\d+(?:\.\d+)?', expr):
            if not any(A.close(float(xx), steps[u][1]) for u in range(k)): lits.append(float(xx))
    sc = [c for c in ch if sum(A.close(v, twin_runs[c['twin']]['x']) for v in qvals) == 1
          and sum(A.close(l, twin_runs[c['twin']]['x']) for l in lits) == 1]
    if not sc: return None
    news = [B.run_program(steps, inputs={twin_runs[c['twin']]['x']: twin_runs[c['twin']]['x2']}) for c in sc]
    if any(n is None for n in news): return None
    return any(A.close(vals[j], N) and all(A.close(n[j], c['p']) for n, c in zip(news, sc)) for j in range(len(vals)))


def audit11(M, ids, out_path):
    df, _ = A.load_data(); rows, t0 = [], time.time()
    for n_, i in enumerate(ids):
        q = df.question[i]; gold = A.gold_of(df, i); steps = A.parse_program(df.answer[i]); gold_ok = A.program_ok(steps, gold)
        occ = occurrences(q); qvals = [v for _, v in occ]; rep = rep_index(occ)
        pkv, h0 = A.prefix(M, q); y0, feds, hids = A.tail(M, pkv, h0)
        nums = [A.lens_num(M, hids[k]) for k in range(C.N_LAT)]
        row = dict(problem=i, correct=A.close(y0, gold), gold_program_ok=gold_ok, nums=nums, values=[], twins=[],
                   repeated=sorted(rep), n_occ=len(occ))
        if row['correct'] and any(v is not None for v in nums):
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
        sp = json.load(open(f'{HERE}/splits.json')); s, n = int(sys.argv[2]), int(sys.argv[3])
        audit11(M, sp['dev'][s:s + n], f'{HERE}/a11_dev_rows.json')
    else:
        held = json.load(open(f'{HERE}/splits_a11.json'))['heldout11']
        for s in range(0, len(held), 10):
            out = f'{HERE}/a11_heldout_shard{s:03d}.json'
            if os.path.exists(out): continue
            audit11(M, held[s:s + 10], out); print('shard', s, 'done', flush=True)
        rows = []
        for s in range(0, len(held), 10): rows += json.load(open(f'{HERE}/a11_heldout_shard{s:03d}.json'))
        json.dump(rows, open(f'{HERE}/a11_heldout_rows.json', 'w')); print('all', len(rows))
