"""Amendment 9: gold-free translator for CODI-Llama-3.2-1B (see PREREG_AMENDMENT_9.md).
Generate: expressions over the question's numbers (+ small constants) equal to a thought's lens number.
Verify inside the problem: twins that change one operand; tracking (a carrier thought reads E(twin)) and mediation (patching the
twin's carrier latents into the base run gives the twin's answer). Accept after two twins. Reference solutions: scoring only.
usage: python3 audit9.py dev N | heldout9"""
import itertools, json, os, re, sys, time
import torch
sys.path.insert(0, '/home/claude/codi_real')
import audit as A, audit8 as B, codi_model as C

HERE = '/home/claude/codi_real'
CONSTS = (2.0, 7.0, 12.0, 24.0, 60.0, 100.0)
DELTAS = B.DELTAS
OPS = ('+', '-', '*', '/')


def qnumbers(q):
    return [(m, float(m.group(0).replace(',', ''))) for m in B.QNUM.finditer(q)]


def ev(t):
    if t[0] in ('q', 'c'): return t[1]
    a, b = ev(t[2]), ev(t[3])
    if a is None or b is None: return None
    if t[1] == '+': return a + b
    if t[1] == '-': return a - b
    if t[1] == '*': return a * b
    return None if b == 0 else a / b


def leaves(t):
    return [t] if t[0] in ('q', 'c') else leaves(t[2]) + leaves(t[3])


def show(t):
    if t[0] == 'q': return f'{t[1]:g}'
    if t[0] == 'c': return f'{t[1]:g}°'          # ° marks a constant not taken from the question
    return f'({show(t[2])} {t[1]} {show(t[3])})'


def subst(t, old, new):
    if t[0] == 'q': return ('q', new) if A.close(t[1], old) else t
    if t[0] == 'c': return t
    return ('op', t[1], subst(t[2], old, new), subst(t[3], old, new))


def canon_ok(op, l, r):
    return op not in '+*' or repr(l) <= repr(r)


def expressions(q, N):
    """Candidate expressions equal to N, ranked by (operands, constants, order); top 3."""
    qv = sorted({v for _, v in qnumbers(q)})
    atoms = [('q', v) for v in qv] + [('c', c) for c in CONSTS if not any(A.close(c, v) for v in qv)]   # a constant equal to a question number would duplicate it
    out = []
    for a in atoms:
        if a[0] == 'q' and A.close(a[1], N): out.append(a)
    for a, b in itertools.product(atoms, atoms):
        for op in OPS:
            if canon_ok(op, a, b):
                t = ('op', op, a, b)
                if A.close(ev(t), N): out.append(t)
    two = [('op', op, a, b) for a, b in itertools.product(atoms, atoms) for op in OPS if canon_ok(op, a, b)]
    for t2 in two:
        v2 = ev(t2)
        if v2 is None: continue
        for c in atoms:
            for op in OPS:
                for t in (('op', op, t2, c), ('op', op, c, t2)):
                    if canon_ok(op, t[2], t[3]) and A.close(ev(t), N): out.append(t)
    out = [t for t in out if any(l[0] == 'q' for l in leaves(t))]
    seen, uniq = set(), []
    for t in out:
        k = show(t)
        if k not in seen: seen.add(k); uniq.append(t)
    uniq.sort(key=lambda t: (len(leaves(t)), sum(l[0] == 'c' for l in leaves(t))))
    return uniq[:3]


def twins(q, E, N):
    """Yield (twin question, operand, new value, E(twin)) for the perturbable operands of E, in delta order."""
    qn = qnumbers(q)
    for leaf in leaves(E):
        if leaf[0] != 'q': continue
        n = leaf[1]
        if sum(A.close(v, n) for _, v in qn) != 1: continue
        m = next(mm for mm, v in qn if A.close(v, n))
        for d in DELTAS:
            n2 = n + d
            if n2 <= 0: continue
            e2 = ev(subst(E, n, n2))
            if e2 is None or e2 <= 0 or abs(e2 - round(e2)) > 1e-9 or A.close(e2, N): continue
            yield q[:m.start()] + str(int(n2) if float(n2).is_integer() else n2) + q[m.end():], n, n2, e2
        return                                    # the first perturbable operand only


def check_twin(M, pkv, h0, y0, tq, e2, carriers):
    tpkv, th0 = A.prefix(M, tq); yt, tfeds, thids = A.tail(M, tpkv, th0)
    tnums = [A.lens_num(M, thids[k]) for k in range(C.N_LAT)]
    tracking = any(tnums[c] is not None and A.close(tnums[c], e2) for c in carriers)
    res = dict(twin_answer=yt, twin_nums=tnums, tracking=tracking, mediation=False, patched=None)
    if tracking:
        ya = A.tail(M, pkv, h0, {c: tfeds[c] for c in carriers})[0]
        res['patched'] = ya
        res['mediation'] = A.close(ya, yt) and not A.close(yt, y0)
    return res


def verify(M, q, pkv, h0, y0, E, N, carriers):
    ts = list(twins(q, E, N))
    out = dict(expr=show(E), value=N, carriers=carriers, n_twins_available=len(ts), twins=[], accepted=False)
    for tq, n, n2, e2 in ts[:2]:
        r = check_twin(M, pkv, h0, y0, tq, e2, carriers); r.update(operand=n, new=n2, e_twin=e2)
        out['twins'].append(r)
        if not (r['tracking'] and r['mediation']): break
    out['accepted'] = len(out['twins']) == 2 and all(t['tracking'] and t['mediation'] for t in out['twins'])
    return out


def decoy_of(q, E, operand):
    others = [v for v in sorted({v for _, v in qnumbers(q)}) if not A.close(v, operand)]
    for m in others:
        D = subst(E, operand, m)
        if not any(A.close(ev(D) or -1e9, x) for x in [ev(E)]) and ev(D) is not None:
            return D
    return None


def score(steps, gold_ok, N, acc):
    """Reference solution used for scoring only."""
    if not gold_ok: return dict(value=None, concept=None)
    vals = [s[1] for s in steps]
    value = any(A.close(N, v) for v in vals)
    t = acc['twins'][0]; n, n2 = t['operand'], t['new']
    lits = []
    for k, (expr, _) in enumerate(steps):
        for x in re.findall(r'\d+(?:\.\d+)?', expr):
            if not any(A.close(float(x), steps[u][1]) for u in range(k)): lits.append(float(x))
    if sum(A.close(x, n) for x in lits) != 1: return dict(value=value, concept=None)
    new = B.run_program(steps, inputs={n: n2})
    concept = new is not None and any(A.close(vals[j], N) and A.close(new[j], t['e_twin']) for j in range(len(vals)))
    return dict(value=value, concept=bool(concept))


def audit9(M, ids, out_path):
    df, _ = A.load_data(); rows, t0 = [], time.time()
    for n_, i in enumerate(ids):
        q = df.question[i]; gold = A.gold_of(df, i); steps = A.parse_program(df.answer[i]); gold_ok = A.program_ok(steps, gold)
        pkv, h0 = A.prefix(M, q); y0, feds, hids = A.tail(M, pkv, h0)
        nums = [A.lens_num(M, hids[k]) for k in range(C.N_LAT)]
        row = dict(problem=i, correct=A.close(y0, gold), gold_program_ok=gold_ok, nums=nums, values=[])
        if row['correct']:
            for N in sorted({v for v in nums if v is not None}):
                carriers = [c for c, v in enumerate(nums) if v is not None and A.close(v, N)]
                cands = expressions(q, N)
                entry = dict(value=N, carriers=carriers, candidates=[])
                for E in cands:
                    r = verify(M, q, pkv, h0, y0, E, N, carriers)
                    if r['accepted']:
                        r['score'] = score(steps, gold_ok, N, r)
                        D = decoy_of(q, E, r['twins'][0]['operand'])
                        if D is not None:
                            dv = verify(M, q, pkv, h0, y0, D, ev(D), carriers)
                            r['decoy'] = dict(expr=dv['expr'], value=ev(D), accepted=dv['accepted'], tested=len(dv['twins']) > 0)
                    entry['candidates'].append(r)
                row['values'].append(entry)
        rows.append(row)
        if n_ % 10 == 0: print(n_, round(time.time() - t0), 's', flush=True)
    json.dump(rows, open(out_path, 'w'))
    return rows


if __name__ == '__main__':
    torch.set_num_threads(2)
    M = C.load()
    if sys.argv[1] == 'dev':
        sp = json.load(open(f'{HERE}/splits.json'))
        audit9(M, sp['dev'][150:150 + int(sys.argv[2])], f'{HERE}/a9_dev_rows.json')
    else:
        held = json.load(open(f'{HERE}/splits_a9.json'))['heldout9']
        for s in range(0, len(held), 15):
            out = f'{HERE}/a9_heldout_shard{s:03d}.json'
            if os.path.exists(out): continue
            audit9(M, held[s:s + 15], out); print('shard', s, 'done', flush=True)
        rows = []
        for s in range(0, len(held), 15): rows += json.load(open(f'{HERE}/a9_heldout_shard{s:03d}.json'))
        json.dump(rows, open(f'{HERE}/a9_heldout_rows.json', 'w')); print('all', len(rows))
