"""Leaner full-rigor evaluation sweep replacing rigor.py."""

# Rigorous comparison: best-of-N vs guided repair vs an optimized hybrid, across target widths,
# multiple independent generator seeds, with bootstrap 95% CIs. Equal oracle-run budget.
import numpy as np
from codegen import solves, onehot, collect_valid, train_denoiser, train_surrogate, decode
from repair_test import neighbors, best_of_n, repair

E = 15; T = 25; SEEDS = [7, 11, 23]
WIDTHS = {'narrow (11)': (50, 60), 'wide (41)': (25, 65)}

def mkspec(a, b):
    return lambda v: isinstance(v, (int, float)) and a <= v <= b

def hybrid(D, Vn, spec, E, rng):
    drafts = decode(D, Vn, 200, rng.integers(1, 1 << 30), False)
    _, p = Vn.out(onehot(drafts)); order = np.argsort(-p[:, 0]); execs = 0
    best = drafts[order[0]]; E1 = E // 2
    for i in order:                     # phase 1: diversity (best-of-N)
        execs += 1
        if solves(drafts[i], spec): return True, execs
        if execs >= E1: break
    cur = best                          # phase 2: climb (repair) from the top-ranked draft
    while execs < E:
        execs += 1
        if solves(cur, spec): return True, execs
        nb = neighbors(D, cur); _, pv = Vn.out(onehot(nb)); cur = nb[np.argmax(pv[:, 0])]
    return False, execs

def boot(xs, n=2000):
    xs = np.array(xs, float); m = xs.mean()
    bs = [np.random.default_rng(i).choice(xs, len(xs)).mean() for i in range(n)]
    return m, np.percentile(bs, 2.5), np.percentile(bs, 97.5)

results = {w: {'bestN': [], 'repair': [], 'hybrid': [], 'base': []} for w in WIDTHS}
perseed = {w: {'bestN': [], 'repair': [], 'hybrid': []} for w in WIDTHS}
for sd in SEEDS:
    rng = np.random.default_rng(sd); seedv = collect_valid(rng, 14000); D = train_denoiser(seedv, sd, epochs=40)
    for w, (a, b) in WIDTHS.items():
        spec = mkspec(a, b)
        results[w]['base'].append(np.mean([solves(s, spec) for s in decode(D, None, 400, sd * 3 + 1, False)]))
        Vn, _ = train_surrogate(sd, 1500, 'active', seedv, lambda s: solves(s, spec))
        line = []
        for name, fn in [('bestN', best_of_n), ('repair', repair), ('hybrid', hybrid)]:
            outs = [fn(D, Vn, spec, E, np.random.default_rng(9000 + sd * 100 + t))[0] for t in range(T)]
            results[w][name] += outs
            perseed[w][name].append(np.mean(outs))
            line.append(f'{name} {np.mean(outs):.0%}')
        print(f'  seed {sd} {w:14s} base {results[w]["base"][-1]:.0%} | ' + '  '.join(line), flush=True)
    print(f'seed {sd} done', flush=True)

print(f'\n=== solve-rate within {E} oracle runs, {len(SEEDS)} seeds x {T} trials; mean [95% bootstrap CI] ===')
print(f'{"target width":16s}{"base":>7s}{"best-of-N":>22s}{"repair":>22s}{"hybrid":>22s}')
for w in WIDTHS:
    base = np.mean(results[w]['base'])
    cells = []
    for m in ['bestN', 'repair', 'hybrid']:
        mn, lo, hi = boot(results[w][m]); cells.append(f'{mn:.0%} [{lo:.0%},{hi:.0%}]')
    print(f'{w:16s}{base:>7.1%}' + ''.join(f'{c:>22s}' for c in cells))

print('\n=== paired per-seed differences (positive favors the first named) ===')
for w in WIDTHS:
    rb = np.array(perseed[w]['repair']) - np.array(perseed[w]['bestN'])
    hm = np.array(perseed[w]['hybrid']) - np.array([max(x, y) for x, y in zip(perseed[w]['bestN'], perseed[w]['repair'])])
    print(f'{w:16s} repair-bestN per seed {np.round(rb,2)} (mean {rb.mean():+.2f})')
    print(f'{" ":16s} hybrid-max(both)      {np.round(hm,2)} (mean {hm.mean():+.2f})')
