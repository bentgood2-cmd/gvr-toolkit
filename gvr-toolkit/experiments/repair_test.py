"""Test scaffolding for the automated repair agent."""

# Verifier-guided iterative repair vs best-of-N reranking, at an equal budget of oracle runs.
import sys, numpy as np
from codegen import (TOKS, V, MASK, L, value, solves, onehot, Net,
                     collect_valid, train_denoiser, train_surrogate, decode, SPECS)

def _soft(lg):
    e = np.exp(lg - lg.max()); return e / e.sum()

def neighbors(D, seq, topk=3):
    cands = []
    for j in range(L):
        t = seq.copy(); t[j] = MASK
        _, logit = D.out(onehot(t[None])); pr = _soft(logit.reshape(L, V)[j])
        for tok in np.argsort(-pr)[:topk]:
            if int(tok) != seq[j]:
                c = seq.copy(); c[j] = int(tok); cands.append(c)
    return np.array(cands) if cands else seq[None]

def best_of_n(D, Vn, spec, E, rng):
    drafts = decode(D, Vn, 200, rng.integers(1, 1 << 30), False)
    _, p = Vn.out(onehot(drafts)); order = np.argsort(-p[:, 0]); execs = 0
    for i in order:
        execs += 1
        if solves(drafts[i], spec): return True, execs
        if execs >= E: break
    return False, execs

def repair(D, Vn, spec, E, rng):
    drafts = decode(D, Vn, 40, rng.integers(1, 1 << 30), False)
    _, p = Vn.out(onehot(drafts)); best = drafts[np.argmax(p[:, 0])]; execs = 0
    while execs < E:
        execs += 1
        if solves(best, spec): return True, execs
        nb = neighbors(D, best); _, pv = Vn.out(onehot(nb)); best = nb[np.argmax(pv[:, 0])]
    return False, execs

if __name__ == '__main__':
    specname = sys.argv[1] if len(sys.argv) > 1 else '>40'
    E = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    if specname in SPECS:
        spec = SPECS[specname]
    elif specname.startswith('in['):
        a, b = [int(x) for x in specname[3:-1].split(',')]
        spec = (lambda a, b: (lambda v: isinstance(v, (int, float)) and a <= v <= b))(a, b)
    elif specname.startswith('>'):
        n = int(specname[1:]); spec = (lambda n: (lambda v: v > n))(n)
    else:
        raise SystemExit('unknown spec')
    rng = np.random.default_rng(7)
    seedv = collect_valid(rng, 40000); D = train_denoiser(seedv, 7)
    base = np.mean([solves(s, spec) for s in decode(D, None, 400, 123, False)])
    Vn, _ = train_surrogate(7, 2500, 'active', seedv, lambda s: solves(s, spec))
    T = 60
    bo = [best_of_n(D, Vn, spec, E, np.random.default_rng(1000 + t)) for t in range(T)]
    rp = [repair(D, Vn, spec, E, np.random.default_rng(1000 + t)) for t in range(T)]
    def summ(rs):
        s = [e for ok, e in rs if ok]
        return np.mean([ok for ok, _ in rs]), (np.mean(s) if s else float('nan'))
    bs, be = summ(bo); rs_, re_ = summ(rp)
    print(f'spec "{specname}", budget {E} oracle runs, {T} trials | unguided draft base solve {base:.0%}')
    print(f'  best-of-N rerank : solved {bs:.0%} of trials, mean {be:.1f} runs to first pass')
    print(f'  guided repair    : solved {rs_:.0%} of trials, mean {re_:.1f} runs to first pass')
