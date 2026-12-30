"""Table logic on a synthetic number line (no network)."""
import numpy as np, random
from xc import INSTR, I, NI, algebra, routes, compile_, learn_word, invent, fits, comp, spell_all
N = 70; F = {'+': lambda v, x: v + x, '-': lambda v, x: v - x, '*': lambda v, x: v * x}
perm = list(range(N)); random.Random(4).shuffle(perm); inv = {v: s for s, v in enumerate(perm)}
TRUE = np.array([[inv.get(F[a](perm[s], x), -1) for a, x in INSTR] for s in range(N)])
def test_algebra_repairs_noise():
    r = np.random.RandomState(0); D = TRUE.copy(); m = r.rand(*D.shape); D[m < .15] = -1; b = (m > .95); D[b] = r.randint(0, N, b.sum())
    E = algebra(D, say=lambda *a: None); assert (E != TRUE).sum() < .25 * (D != TRUE).sum()
def test_algebra_leaves_a_lawless_table_alone():
    D = np.random.RandomState(1).randint(0, N, TRUE.shape); assert (algebra(D, say=lambda *a: None) == D).all()
def test_compiled_pairs_are_equal_to_the_program():
    R = routes(TRUE); r = random.Random(1)
    for _ in range(60):
        ops = [r.randrange(20) for _ in range(6)]; z = r.randrange(N); k, n = compile_(R, TRUE, ops, z); 
        if k is None: continue
        f = np.arange(N)
        for i in ops[:n]: f = comp(f, TRUE[:, i])
        g = R[k]; o = (f >= 0) & (g >= 0); assert (f[o] == g[o]).all()
def test_learn_word_from_one_example():
    R = routes(TRUE); f = learn_word(R, TRUE, [(inv[10], inv[33])]); assert np.mean([f[inv[v]] == inv[v + 23] for v in range(2, 45)]) > .95
def test_primitives_spell_every_shift():
    S, c, raw = invent(TRUE); assert c < raw / 4; w = spell_all([TRUE[:, i] for i in S], [TRUE[:, i] for i in range(NI)], N); assert sum(q is not None for q in w) >= 38
