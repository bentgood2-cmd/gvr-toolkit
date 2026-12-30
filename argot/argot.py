"""Argot command line.
  python3 argot.py learn CHECKPOINT LANG.pkl        extract the language from a latent reasoner
  python3 argot.py show LANG.pkl                    primitives, and how each of the model's own instructions is spelled
  python3 argot.py run LANG.pkl PROGRAM.argot X...  run a program on inputs X (interpreter); add --model CHECKPOINT to run it on the network
  python3 argot.py read LANG.pkl CHECKPOINT a o1 b o2 c o3 d    decompile what the model thinks on one problem (operators + - *)
"""
import pickle, sys
import torch
from argot_model import GPT, P
import extract as E
from lang import Language, INSTR, OPCH, iname


def model(path):
    m = GPT(); m.load_state_dict(torch.load(path)); return m.eval()


def values(L, words):
    xs = []
    for w in words:
        if not w.isdigit() or int(w) not in L.by_print: raise SystemExit(f'input {w!r} is not a value this model can hold (0-{P - 1})')
        xs.append(int(w))
    return xs


def main(a):
    if not a or a[0] not in ('learn', 'show', 'run', 'read'): raise SystemExit(__doc__)
    if a[0] == 'learn':
        try: L = Language(E.extract(model(a[1])))
        except E.Abstain as e: raise SystemExit(f'No language found: {e}')
        pickle.dump(L, open(a[2], 'wb')); print(f'{L.n} states, primitives: {", ".join(L.prims)}; {L.raw_bits:.0f} -> {L.bits:.0f} bits'); return
    L = pickle.load(open(a[1], 'rb'))                      # only open .pkl files you made yourself
    if a[0] == 'show':
        for k, f in L.prims.items(): print(f'{k:8}', ' '.join(f'{int(L.out[s])}>{int(L.out[f[s]])}' for s in sorted(range(L.n), key=lambda s: L.out[s])))
        print()
        for i, f in enumerate(L.surface): print(f'{iname(i):5}= {L.spell(f)}')
    elif a[0] == 'run':
        ck = None
        if '--model' in a: j = a.index('--model'); ck = a[j + 1]; a = a[:j] + a[j + 2:]
        try: tree = L.parse(open(a[2]).read())
        except SyntaxError as e: raise SystemExit(f'{a[2]}: {e}')
        xs = values(L, a[3:]); code = L.compile(tree); s = L.show(code); print('compiled:', s if len(s) < 400 else f'{len(code)} steps')
        if ck: r, n = L.execute(model(ck), code, xs); print('network: ', *(f'{x}->{y} ({k} pass{"" if k == 1 else "es"})' for x, y, k in zip(xs, r, n)))
        print('table:   ', *(f'{x}->{y}' for x, y in zip(xs, L.interp(L.fn(tree), xs))))
    else:
        p = a[3:]
        if len(p) != 7: raise SystemExit('read needs: a o1 b o2 c o3 d')
        n = values(L, p[0::2]); o = [OPCH.index(x) for x in p[1::2]]; prob = (n[0], o[0], n[1], o[1], n[2], o[2], n[3])
        lat, ans = E.run(model(a[2]), [prob]); st = [int(E.read_state(L.ex, k, lat[k])[0]) for k in range(3)]
        print(f'thought 1 holds {int(L.out[st[0]])}')
        for k in (1, 2):
            i = o[k] * P + n[k + 1]; want = int(L.D[st[k - 1], i])
            print(f'thought {k + 1} holds {int(L.out[st[k]])}   {iname(i)} = {L.spell(L.surface[i])}   {"follows" if want == st[k] else f"does NOT follow (language says {int(L.out[want])})"}')
        print('model prints', int(ans[0]))


if __name__ == '__main__': main(sys.argv[1:])
