"""Amendment 7: causal faithfulness audit of CODI-Llama-3.2-1B latents (see PREREG_AMENDMENT_7.md).
Glosses (i, j, N): thought i holds reference step j's result N. Verified by substituting donor latents (from dev problems) that read
N or alternative values, and comparing the model's answer with the reference program's implied answer.
usage: python3 audit.py bank            # build the donor bank from dev
       python3 audit.py audit dev|heldout [limit]"""
import copy, json, re, random, sys, time, math
import pandas as pd, torch
sys.path.insert(0, '/home/claude/codi_real')
import codi_model as C

SEED = 20261221
HERE = '/home/claude/codi_real'
NUM_RE = re.compile(r'^-?\d+(?:\.\d+)?$')


# ---------------- reference program ----------------
SAFE = re.compile(r'^[\d\.\s\+\-\*/\(\)]+$')


def parse_program(sol):
    steps = []
    for m in re.findall(r'<<([^>]*)>>', sol):
        if '=' not in m: return None
        expr, val = m.rsplit('=', 1)
        expr = expr.replace(',', '').replace('x', '*').strip()
        try:
            v = float(val.replace(',', ''))
        except ValueError:
            return None
        if not SAFE.match(expr): return None
        steps.append((expr, v))
    return steps or None


def ev(expr):
    try:
        return float(eval(expr, {'__builtins__': {}}, {}))
    except Exception:
        return None


def close(a, b):
    return a is not None and b is not None and math.isfinite(a) and math.isfinite(b) and abs(a - b) < 1e-6 * max(1.0, abs(b))


def implied(steps, j, v):
    """Re-execute the program with step j's result set to v; later operands equal to an earlier step's original value take its current value."""
    cur = {}
    orig = [s[1] for s in steps]
    for t, (expr, val) in enumerate(steps):
        if t == j:
            cur[t] = v; continue
        if t < j:
            cur[t] = val; continue
        def sub(m):
            x = float(m.group(0))
            for u in range(t - 1, -1, -1):
                if close(x, orig[u]): return repr(cur[u])
            return m.group(0)
        e = re.sub(r'\d+(?:\.\d+)?', sub, expr)
        r = ev(e)
        if r is None: return None
        cur[t] = r
    return cur[len(steps) - 1]


def program_ok(steps, gold):
    return steps is not None and all(close(ev(e), v) for e, v in steps) and close(steps[-1][1], gold)


# ---------------- cached runner ----------------
@torch.no_grad()
def prefix(M, q):
    model, prj, tok, ids = M
    x = tok(q.strip().replace('  ', ' '), return_tensors='pt')['input_ids']
    x = torch.cat([x, torch.tensor([[ids['bot']]])], 1)
    out = model(input_ids=x, use_cache=True, output_hidden_states=True)
    return out.past_key_values, out.hidden_states[-1][:, -1:, :]


@torch.no_grad()
def tail(M, pkv0, h0, override=None, max_new=24):
    """Latent loop + greedy decode from a cached prefix. override = {i: fed latent vector}. Returns (answer, fed latents, hiddens)."""
    model, prj, tok, ids = M
    pkv = copy.deepcopy(pkv0)
    lat = prj(h0); feds, hids = [], [h0[0, 0]]
    for i in range(C.N_LAT):
        if override and i in override: lat = override[i].view(1, 1, -1).to(lat.dtype)
        feds.append(lat[0, 0].clone())
        out = model(inputs_embeds=lat, use_cache=True, output_hidden_states=True, past_key_values=pkv)
        pkv = out.past_key_values; h = out.hidden_states[-1][:, -1:, :]; hids.append(h[0, 0].clone()); lat = prj(h)
    emb = model.get_input_embeddings()(torch.tensor([[ids['eot']]])); toks = []
    for _ in range(max_new):
        out = model(inputs_embeds=emb, use_cache=True, past_key_values=pkv); pkv = out.past_key_values
        nxt = int(out.logits[0, -1, :ids['vocab'] - 1].argmax())
        if nxt == tok.eos_token_id: break
        toks.append(nxt); emb = model.get_input_embeddings()(torch.tensor([[nxt]]))
    return C.extract(tok.decode(toks)), torch.stack(feds), torch.stack(hids)


def lens_num(M, h):
    t = C.lens(M, h, 1)[0].strip()
    return float(t) if NUM_RE.match(t) else None


def load_data():
    df = pd.read_parquet(f'{HERE}/gsm8k_test.parquet')
    sp = json.load(open(f'{HERE}/splits.json'))
    return df, sp


def gold_of(df, i):
    return float(df.answer[i].split('####')[-1].strip().replace(',', ''))


# ---------------- donor bank ----------------
def build_bank(M):
    df, sp = load_data()
    bank = []
    t0 = time.time()
    for n, i in enumerate(sp['dev']):
        pkv, h0 = prefix(M, df.question[i])
        ans, feds, hids = tail(M, pkv, h0)
        bank.append(dict(problem=i, correct=close(ans, gold_of(df, i)), nums=[lens_num(M, hids[k]) for k in range(C.N_LAT)], feds=feds.float()))
        if n % 25 == 0: print(n, round(time.time() - t0), 's', flush=True)
    torch.save(bank, f'{HERE}/donor_bank.pt')
    print('bank', len(bank), 'problems; dev accuracy', sum(b['correct'] for b in bank), '/', len(bank))


class Donors:
    def __init__(s, bank, exclude=None):
        s.by_iv, s.by_v = {}, {}
        for b in bank:
            if b['problem'] == exclude: continue
            for k, v in enumerate(b['nums']):
                if v is None: continue
                s.by_iv.setdefault((k, v), []).append((b['problem'], b['feds'][k]))
                s.by_v.setdefault(v, []).append((b['problem'], b['feds'][k]))
        s.values = sorted(s.by_v)

    def get(s, i, v, rng, avoid):
        pool = [d for d in s.by_iv.get((i, v), []) if d[0] != avoid] or [d for d in s.by_v.get(v, []) if d[0] != avoid]
        return rng.choice(pool)[1] if pool else None


# ---------------- audit ----------------
def verify(M, pkv, h0, y0, steps, j, N, carriers, donors, rng, prob):
    """Returns dict(sub, int, ok) for one gloss under one carrier set."""
    def patched(v):
        ov = {}
        for c in carriers:
            d = donors.get(c, v, rng, prob)
            if d is None: return None
            ov[c] = d
        return tail(M, pkv, h0, ov)[0]
    a = patched(N)
    sub = a is not None and close(a, y0)
    log = [dict(kind='same', value=N, answer=a, changed=(a is not None and not close(a, y0)))]
    base = implied(steps, j, N)
    alts = [v for v in donors.values if not close(v, N)]
    rng.shuffle(alts)
    chosen = []
    for v in alts:
        iv = implied(steps, j, v)
        if iv is not None and not close(iv, base) and all(donors.get(c, v, random.Random(0), prob) is not None for c in carriers):
            chosen.append((v, iv))
        if len(chosen) == 3: break
    hits = 0
    for v, iv in chosen:
        a = patched(v); hits += a is not None and close(a, iv)
        log.append(dict(kind='alt', value=v, answer=a, implied=iv, exact=(a is not None and close(a, iv)),
                        changed=(a is not None and not close(a, y0))))
    intv = len(chosen) == 3 and hits >= 2
    return dict(sub=bool(sub), int=bool(intv), hits=hits, n_alt=len(chosen), ok=bool(sub and intv), log=log)


def audit(M, split, limit=None):
    df, sp = load_data()
    bank = torch.load(f'{HERE}/donor_bank.pt')
    idx = sp[split][:limit]
    rows, t0 = [], time.time()
    for n, i in enumerate(idx):
        gold = gold_of(df, i); steps = parse_program(df.answer[i])
        pkv, h0 = prefix(M, df.question[i])
        y0, feds, hids = tail(M, pkv, h0)
        nums = [lens_num(M, hids[k]) for k in range(C.N_LAT)]
        row = dict(problem=i, correct=close(y0, gold), program_ok=program_ok(steps, gold), nums=nums, glosses=[])
        step_vals = [s[1] for s in steps] if steps else []
        row['decodable'] = any(v is not None and any(close(v, s) for s in step_vals) for v in nums)
        if row['correct']:
            z = torch.zeros(feds.shape[1])
            other = random.Random(SEED + i).choice([b for b in bank if b['problem'] != i])
            row['ablate'] = dict(zero_all_changed=not close(tail(M, pkv, h0, {k: z for k in range(C.N_LAT)})[0], y0),
                                 transplant_all_changed=not close(tail(M, pkv, h0, {k: other['feds'][k] for k in range(C.N_LAT)})[0], y0),
                                 zero_each_changed=[not close(tail(M, pkv, h0, {k: z})[0], y0) for k in range(C.N_LAT)])
        if row['correct'] and row['program_ok']:
            donors = Donors(bank, exclude=i); cache = {}
            def V(j, N, carriers, seed):
                key = (j, N, tuple(carriers))
                if key not in cache: cache[key] = verify(M, pkv, h0, y0, steps, j, N, carriers, donors, random.Random(seed), i)
                return cache[key]
            for k, N in enumerate(nums):
                if N is None: continue
                js = [t for t, s in enumerate(step_vals) if close(N, s)]
                if not js: continue
                j = js[0]
                carriers = [c for c, v in enumerate(nums) if v is not None and close(v, N)]
                g = dict(thought=k, step=j, value=N, carriers=carriers)
                rng = random.Random(SEED + 31 * i + k)
                g['single'] = V(j, N, [k], SEED + 31 * i + k)
                g['carriers_res'] = V(j, N, carriers, SEED + 37 * i + min(carriers))
                # fault: a wrong value whose implied answer differs, with donors available
                frng = random.Random(SEED + 41 * i + k); wrong = None
                cands = [v for v in donors.values if not close(v, N)]; frng.shuffle(cands)
                for v in cands:
                    if implied(steps, j, v) is not None and not close(implied(steps, j, v), implied(steps, j, N)) \
                            and donors.get(k, v, random.Random(0), i) is not None and all(donors.get(c, v, random.Random(0), i) is not None for c in carriers):
                        wrong = v; break
                if wrong is not None:
                    g['fault_value'] = wrong
                    g['fault_single'] = V(j, wrong, [k], SEED + 43 * i + k)
                    g['fault_carriers'] = V(j, wrong, carriers, SEED + 47 * i + min(carriers))
                row['glosses'].append(g)
        rows.append(row)
        if n % 10 == 0: print(n, round(time.time() - t0), 's', flush=True)
    json.dump(rows, open(f'{HERE}/a7_{split}_rows.json', 'w'))
    print('done', len(rows), round(time.time() - t0), 's')


if __name__ == '__main__':
    torch.set_num_threads(2)
    M = C.load()
    if sys.argv[1] == 'bank': build_bank(M)
    else: audit(M, sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
