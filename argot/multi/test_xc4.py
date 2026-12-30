"""Table logic on a synthetic number line with shuffled state names (no network)."""
import numpy as np, random
from xc4 import *; from score import TF
N = 80; perm = list(range(N)); random.Random(4).shuffle(perm); inv = {v: s for s, v in enumerate(perm)}
T = np.array([[inv.get(TF(t, x, perm[s]), -1) for t, x in INSTR] for s in range(N)]); quiet = dict(say=lambda *a: None)
def noisy(p, seed): r = np.random.RandomState(seed); D = T.copy(); m = r.rand(*D.shape); D[m < p] = r.randint(0, N, (m < p).sum()); D[m > 1 - p] = -1; return D
def test_repair_recovers_a_table_with_a_third_of_cells_damaged():
    D = noisy(.17, 0); E = algebra(D, **quiet); m = T >= 0; assert (D == T)[m].mean() < .7 and (E == T)[m].mean() > .97
def test_repair_leaves_a_lawless_table_alone():
    D = np.random.RandomState(1).randint(0, N, T.shape); assert (algebra(D, **quiet) == D).mean() > .99
def test_compiler_keeps_meaning_and_terminates():
    r = random.Random(1)
    for w in (1, 2):
        C = Compiler(T, w)
        for _ in range(80):
            v = r.randint(5, 55); ops = []; s = v
            while len(ops) < 12:
                i = r.randrange(20); u = TF(*INSTR[i], v)
                if 0 < u <= 60: v = u; ops.append(i)
            z, rest, n = inv[s], ops, 0
            while rest:
                k, rest = C.fold(rest, z); n += 1
                for i in k: z = T[z, i]
                assert n < 30
            assert perm[z] == v
def test_one_bad_example_does_not_veto():
    R = routes(T); f = learn_word(R, T, [(inv[10], inv[33]), (inv[12], inv[35]), (inv[20], inv[3]), (inv[31], inv[54])]); assert np.mean([f[inv[v]] == inv[v + 23] for v in range(2, 50)]) > .95
