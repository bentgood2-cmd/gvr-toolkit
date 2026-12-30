import sys, random, itertools, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pytest
from extract import align, INSTR
from lang import Language, IDX, iname, bfs
from argot_model import P, apply
def toy():
    r = random.Random(3); out = list(range(P)); r.shuffle(out); inv = {v: s for s, v in enumerate(out)}
    D = np.array([[inv[apply(o, out[s], y)] for o, y in INSTR] for s in range(P)])
    return Language(dict(N=P, D=D, out=np.array(out), loader={s: [(0, 0, 0)] for s in range(P)}))
L = toy()
def ref(tok, x): i = INSTR[IDX[tok]]; return apply(i[0], x, i[1])
def run(src): return L.interp(L.fn(L.parse(src)), list(range(P)))
def test_million_loop():
    def f(x):
        for _ in range(1000000): x = (3 * x + 1) % 23
        return x
    assert run('def s { *3 +1 } repeat 1000000 { s }') == [f(x) for x in range(P)]
def test_primitives_rebuild_every_instruction():
    for i, f in enumerate(L.surface): assert L.fn(L.parse(L.spell(f))) == f, iname(i)
def test_when_and_power():
    def f(x):
        for _ in range(4): x = (x + 9) % 23 if x == 4 else (2 * x + 1) % 23
        return x
    assert run('repeat 4 { when 4 { +9 } else { *2 +1 } }') == [f(x) for x in range(P)]
    assert run('+3^5') == [(x + 15) % 23 for x in range(P)]
def sim(code, z):
    for c in code:
        if c[0] == 'run': z = L.surface[c[2]][L.surface[c[1]][z]]
        else: z = sim(c[2] if z == c[1] else c[3], z)
    return z
def test_compiler_preserves_meaning():
    r = random.Random(5)
    def gen(d):
        o = []
        for _ in range(r.randint(1, 4)):
            q = r.random()
            if d and q < .2: o.append(f'repeat {r.randint(0, 4)} {{ {gen(d-1)} }}')
            elif d and q < .45: o.append(f'when {r.randrange(P)} {{ {gen(d-1)} }}' + (f' else {{ {gen(d-1)} }}' if r.random() < .6 else ''))
            else: o.append(iname(r.randrange(69)))
        return ' '.join(o)
    for _ in range(300):
        src = gen(2); t = L.parse(src); f = L.fn(t); c = L.compile(t)
        assert all(sim(c, z) == f[z] for z in range(P)), src
@pytest.mark.parametrize('bad', ['blah', 'repeat { +1 }', 'repeat 3 { +1', '+1 }', 'when 99 { +1 }', 'def nop { +1 }', '+23', 'repeat', 'def', '+1^'])
def test_bad_source(bad):
    with pytest.raises(SyntaxError): L.parse(bad)
def test_align_finds_renaming_and_rejects_strangers():
    r = np.random.RandomState(0); a, b = r.permutation(P), r.permutation(P); D = L.D
    D1 = np.empty_like(D); D1[a] = b[D]                 # step1 name a[s]; next-step name b[s]
    s, p01, p12 = align(D, D1, P); assert s == 1 and (p01 == a).all() and (p12 == b).all()
    assert align(r.randint(0, P, D.shape), D1, P)[0] < .5
