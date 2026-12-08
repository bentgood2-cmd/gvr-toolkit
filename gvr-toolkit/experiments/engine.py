"""The universal Engine: a generate->verify->repair loop over a (generator, oracle)
interface, with ArithDomain and PatchDomain adapters. First general form of the loop."""

# Universal verify-and-repair engine. The engine knows nothing about any domain. A domain is an
# adapter supplying exactly two things the engine cannot have in general: a GENERATOR (propose
# candidates) and an ORACLE (check a candidate). The engine supplies everything shared: a verifier
# trained by active probing, calibration, and the hybrid solve loop (rank-and-run, then repair).
import numpy as np
from code_patcher import TASKS, MLP
from codegen import (V as NVOCAB, MASK, L, solves, onehot, collect_valid,
                     train_denoiser, decode)

# ============================ the engine (domain-agnostic) ============================
class Engine:
    def __init__(self, feat_dim, seed=0):
        self.V = MLP(feat_dim, seed)
    def train_verifier(self, domain, budget, strategy, rng):
        X, y = domain.training_pool(rng, budget, strategy, self.V)
        self.V.fit(np.asarray(X), np.asarray(y, float))
    def solve(self, domain, budget, rng):
        cands = domain.sample(rng, 60)
        sc, _ = self.V.p(domain.featurize(cands)); order = list(np.argsort(-sc))
        execs = 0; best = cands[order[0]]; E1 = max(1, budget // 2)
        for i in order:                                  # phase 1: rank-and-run (best-of-N)
            execs += 1
            if domain.check(cands[i]): return True, execs
            if execs >= E1: break
        cur = best                                       # phase 2: repair / climb
        while execs < budget:
            execs += 1
            if domain.check(cur): return True, execs
            nb = domain.neighbors(cur, rng)
            if len(nb) == 0: break
            pn, _ = self.V.p(domain.featurize(nb)); cur = nb[int(np.argmax(pn))]
        return False, execs

# ============================ adapter 1: arithmetic program synthesis ============================
class ArithDomain:
    """Generator: a trained discrete-diffusion model over expressions. Oracle: eval + spec."""
    def __init__(self, D, spec): self.D = D; self.spec = spec
    def sample(self, rng, n): return list(decode(self.D, None, n, rng.integers(1, 1 << 30), False))
    def featurize(self, cands): return onehot(np.array(cands))
    def check(self, c): return bool(solves(c, self.spec))
    def neighbors(self, c, rng):
        out = []
        for j in range(L):
            t = c.copy(); t[j] = MASK
            _, lg = self.D.out(onehot(t[None])); pr = lg.reshape(L, NVOCAB)[j]
            for tok in np.argsort(-pr)[:3]:
                if int(tok) != c[j]:
                    d = c.copy(); d[j] = int(tok); out.append(d)
        return np.array(out) if out else c[None]
    def training_pool(self, rng, budget, strategy, V):
        cands = self.sample(rng, budget)
        return self.featurize(cands), [1.0 if self.check(c) else 0.0 for c in cands]

# ============================ adapter 2: code repair ============================
class PatchDomain:
    """Generator: AST mutants of a buggy function. Oracle: the test suite (precomputed pass flag)."""
    def __init__(self, task): self.task = task; self.M = task['mutants']
    def sample(self, rng, n):
        idx = rng.permutation(len(self.M))[:min(n, len(self.M))]; return [int(i) for i in idx]
    def featurize(self, cands): return np.array([self.M[i][1] for i in cands])
    def check(self, i): return bool(self.M[i][2])
    def neighbors(self, i, rng):
        return [int(j) for j in rng.permutation(len(self.M))[:8]]
    def training_pool(self, rng, budget, strategy, V):
        return np.array([m[1] for m in self.M]), [1.0 if m[2] else 0.0 for m in self.M]

# PatchDomain's verifier must generalize across bugs, so train it on OTHER tasks:
class PatchDomainXfer(PatchDomain):
    def __init__(self, task, train_tasks): super().__init__(task); self.train = train_tasks
    def training_pool(self, rng, budget, strategy, V):
        X = [m[1] for t in self.train for m in t['mutants']]
        y = [1.0 if m[2] else 0.0 for t in self.train for m in t['mutants']]
        return np.array(X), y

if __name__ == '__main__':
    print('ONE engine, two domains. The engine code is identical; only the adapter changes.\n')

    # ---- domain A: arithmetic synthesis ----
    rng = np.random.default_rng(1); seedv = collect_valid(rng, 14000); D = train_denoiser(seedv, 1, epochs=40)
    spec = lambda v: isinstance(v, (int, float)) and 25 <= v <= 65
    solved, runs = [], []
    for t in range(40):
        r = np.random.default_rng(500 + t)
        dom = ArithDomain(D, spec)
        eng = Engine(L * (NVOCAB + 1), seed=1); eng.train_verifier(dom, 1500, 'active', r)
        ok, e = eng.solve(dom, 15, r); solved.append(ok); runs.append(e if ok else np.nan)
    print(f'A. arithmetic synthesis (spec: value in [25,65]) : solved {np.mean(solved):.0%} within 15 oracle runs, '
          f'mean {np.nanmean(runs):.1f} runs when solved')

    # ---- domain B: code repair (held-out bugs) ----
    srate, srun = [], []
    for s in range(6):
        perm = np.random.default_rng(s).permutation(len(TASKS))
        test = [TASKS[i] for i in perm[:5]]; train = [TASKS[i] for i in perm[5:]]
        for task in test:
            dom = PatchDomainXfer(task, train)
            eng = Engine(len(task['mutants'][0][1]), seed=s)
            eng.train_verifier(dom, 0, 'active', np.random.default_rng(s))
            ok, e = eng.solve(dom, 10, np.random.default_rng(1000 + s))
            srate.append(ok); srun.append(e if ok else np.nan)
    print(f'B. code repair (held-out buggy functions)        : fixed {np.mean(srate):.0%} of bugs, '
          f'mean {np.nanmean(srun):.1f} oracle (test-suite) runs to the fix')
    print('\nSame Engine class drove both. A domain is just: sample(), featurize(), check(), neighbors().')
