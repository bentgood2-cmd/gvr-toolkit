"""Amendment 8: twin interchange on CODI-Llama-3.2-1B (see PREREG_AMENDMENT_8.md). Reuses the frozen A7 runner (audit.py).
usage: python3 audit8.py dev N | heldout8 [shard_start shard_size]"""
import json, re, random, sys, time, os
import torch
sys.path.insert(0, '/home/claude/codi_real')
import audit as A, codi_model as C

HERE = '/home/claude/codi_real'
DELTAS = (1, 2, 3, -1, 4, 5, -2, 10)
QNUM = re.compile(r'\d[\d,]*(?:\.\d+)?')


def run_program(steps, inputs=None, step_set=None):
    """Execute the reference program. inputs: {original operand value: new value} for operands that are not earlier results;
    step_set: {j: v} overrides step j's result. Returns list of step values or None."""
    inputs, step_set = inputs or {}, step_set or {}
    orig = [s[1] for s in steps]; cur = []
    for t, (expr, _) in enumerate(steps):
        if t in step_set: cur.append(step_set[t]); continue
        def sub(m):
            x = float(m.group(0))
            for u in range(t - 1, -1, -1):
                if A.close(x, orig[u]): return repr(cur[u])
            for k, v in inputs.items():
                if A.close(x, k): return repr(v)
            return m.group(0)
        r = A.ev(re.sub(r'\d+(?:\.\d+)?', sub, expr))
        if r is None: return None
        cur.append(r)
    return cur


def make_twin(question, steps):
    ops = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', steps[0][0])]
    qnums = [(m, float(m.group(0).replace(',', ''))) for m in QNUM.finditer(question)]
    def literal_inputs():
        out = []
        for t, (expr, _) in enumerate(steps):
            for x in re.findall(r'\d+(?:\.\d+)?', expr):
                if not any(A.close(float(x), steps[u][1]) for u in range(t)): out.append(float(x))
        return out
    lits = literal_inputs()
    for n in ops:
        # unambiguous only: the value appears exactly once in the question and exactly once as a literal input of the program
        if sum(A.close(v, n) for _, v in qnums) != 1 or sum(A.close(x, n) for x in lits) != 1: continue
        hit = next(m for m, v in qnums if A.close(v, n))
        for d in DELTAS:
            n2 = n + d
            if n2 <= 0: continue
            vals = run_program(steps, inputs={n: n2})
            if vals is None or any(v <= 0 or abs(v - round(v)) > 1e-9 for v in vals): continue
            if A.close(vals[-1], steps[-1][1]): continue                      # answer must change
            q2 = question[:hit.start()] + str(int(n2) if float(n2).is_integer() else n2) + question[hit.end():]
            return dict(question=q2, operand=n, new=n2, delta=d, values=vals, answer=vals[-1])
    return None


def audit8(M, ids, out_path):
    df, _ = A.load_data()
    bank = torch.load(f'{HERE}/donor_bank.pt')
    rows, t0 = [], time.time()
    for n_, i in enumerate(ids):
        gold = A.gold_of(df, i); steps = A.parse_program(df.answer[i])
        pkv, h0 = A.prefix(M, df.question[i]); y0, feds, hids = A.tail(M, pkv, h0)
        nums = [A.lens_num(M, hids[k]) for k in range(C.N_LAT)]
        row = dict(problem=i, correct=A.close(y0, gold), program_ok=A.program_ok(steps, gold), nums=nums)
        if row['correct'] and row['program_ok']:
            tw = make_twin(df.question[i], steps)
            row['twin_found'] = tw is not None
            if tw:
                tpkv, th0 = A.prefix(M, tw['question']); yt, tfeds, thids = A.tail(M, tpkv, th0)
                row['twin'] = dict(operand=tw['operand'], new=tw['new'], answer=tw['answer'], model_answer=yt,
                                   correct=A.close(yt, tw['answer']), nums=[A.lens_num(M, thids[k]) for k in range(C.N_LAT)])
                if row['twin']['correct']:
                    ya = A.tail(M, pkv, h0, {k: tfeds[k] for k in range(C.N_LAT)})[0]
                    row['t_all'] = dict(answer=ya, equals_twin=A.close(ya, tw['answer']), equals_base=A.close(ya, y0))
                    donors = A.Donors(bank, exclude=i); cache = {}; gl = []
                    step_vals = [s[1] for s in steps]
                    for k, v in enumerate(nums):
                        if v is None: continue
                        js = [t for t, s in enumerate(step_vals) if A.close(v, s)]
                        if not js: continue
                        j = js[0]; v2 = tw['values'][j]
                        g = dict(thought=k, step=j, value=v, twin_value=v2)
                        if A.close(v, v2):
                            g['skipped'] = 'step unchanged by twin'; gl.append(g); continue
                        imp = run_program(steps, step_set={j: v2})
                        g['implied'] = None if imp is None else imp[-1]
                        carriers = [c for c, u in enumerate(nums) if u is not None and A.close(u, v)]
                        g['carriers'] = carriers
                        def patch(kind, cs):
                            key = (kind, j, tuple(cs))
                            if key in cache: return cache[key]
                            if kind == 'twin':
                                ov = {c: tfeds[c] for c in cs}
                            else:
                                ov = {}
                                for c in cs:
                                    d = donors.get(c, v2, random.Random(A.SEED + 53 * i + c), i)
                                    if d is None: cache[key] = None; return None
                                    ov[c] = d
                            a = A.tail(M, pkv, h0, ov)[0]
                            cache[key] = dict(answer=a, implied=A.close(a, g['implied']), changed=not A.close(a, y0))
                            return cache[key]
                        g['t_carriers'] = patch('twin', carriers)
                        g['t_single'] = patch('twin', [k])
                        g['d_carriers'] = patch('donor', carriers)
                        gl.append(g)
                    row['glosses'] = gl
        rows.append(row)
        if n_ % 10 == 0: print(n_, round(time.time() - t0), 's', flush=True)
    json.dump(rows, open(out_path, 'w'))
    return rows


if __name__ == '__main__':
    torch.set_num_threads(2)
    M = C.load()
    if sys.argv[1] == 'dev':
        sp = json.load(open(f'{HERE}/splits.json'))
        audit8(M, sp['dev'][100:100 + int(sys.argv[2])], f'{HERE}/a8_dev_rows.json')
    else:
        held = json.load(open(f'{HERE}/splits_a8.json'))['heldout8']
        for s in range(0, len(held), 15):
            out = f'{HERE}/a8_heldout_shard{s:03d}.json'
            if os.path.exists(out): continue
            audit8(M, held[s:s + 15], out); print('shard', s, 'done', flush=True)
        rows = []
        for s in range(0, len(held), 15): rows += json.load(open(f'{HERE}/a8_heldout_shard{s:03d}.json'))
        json.dump(rows, open(f'{HERE}/a8_heldout_rows.json', 'w')); print('all', len(rows))
