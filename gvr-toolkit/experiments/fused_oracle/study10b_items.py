"""Study 10b items. Answers are NOT written to disk until all runs have finished.

  python3 study10b_items.py pilot          -> prompts10b/pilot.txt, study10b_pilot_items.json (no answers)
  python3 study10b_items.py main A B C D   -> prompts10b/main.txt,  study10b_main_items.json  (levels per family)
  python3 study10b_items.py hash <set>     -> sha256 of the answer table, computed in memory only
  python3 study10b_items.py truth <set>    -> writes the answers (only after the runs)

Families: A multiset partition counts, B arrangements with no equal neighbours, C dice conditional
probabilities, D exact integer arithmetic. Three difficulty levels each. Truth: sympy multiset_partitions
(A), a memoised count over letter multiplicities cross-checked against brute force on small cases (B), full
enumeration with Fractions (C), Python integers (D).
"""
import hashlib, itertools, json, os, random, sys
from fractions import Fraction
from functools import lru_cache
from sympy.utilities.iterables import multiset_partitions, multiset_permutations

LET = 'ABCDEFG'
SEEDS = dict(pilot=1010, main=2020)


def multiset(rng, n, kinds_lo, kinds_hi, top):
    while True:
        kinds = rng.randint(kinds_lo, min(kinds_hi, n - 1))
        counts = sorted((rng.randint(1, top) for _ in range(kinds)), reverse=True)
        if sum(counts) == n and counts[0] >= 2:
            return ''.join(LET[i] * c for i, c in enumerate(counts))


LEVEL = {
    'A': {1: dict(n=(8, 9), k=(3, 4)), 2: dict(n=(10, 11), k=(3, 5)), 3: dict(n=(12, 13), k=(4, 6))},
    'B': {1: (9, 10), 2: (11, 12), 3: (13, 14)},
    'C': {1: 3, 2: 4, 3: 5},
    'D': {1: ((5, 5), (4, 4)), 2: ((6, 6), (5, 5)), 3: ((7, 7), (6, 5))},
}


def item_a(rng, lv):
    p = LEVEL['A'][lv]
    s = multiset(rng, rng.randint(*p['n']), 2, 5, 4)
    k = rng.randint(*p['k'])
    return (f"In how many ways can the letters {s} be split into exactly {k} non-empty groups? Equal letters are "
            f"indistinguishable and the groups are unlabelled: two splits are the same if they give the same "
            f"collection of groups."), dict(f='A', letters=s, k=k)


def item_b(rng, lv):
    s = multiset(rng, rng.randint(*LEVEL['B'][lv]), 3, 6, 4)
    return (f"How many distinct arrangements of the letters {s} (all of them, in a row) have no two equal letters "
            f"next to each other?"), dict(f='B', letters=s)


def item_c(rng, lv):
    n = LEVEL['C'][lv]
    kind = rng.randrange(3)
    if kind == 0:
        s, a = rng.randint(n + 2, 6 * n - 2), rng.randint(1, 6)
        return (f"{n} fair dice are rolled. Given that their sum is {s}, what is the probability that at least one "
                f"die shows a {a}? Give an exact fraction."), dict(f='C', n=n, kind=0, s=s, a=a)
    if kind == 1:
        m = rng.randint(3, 6); k = rng.randint(1, m - 1)
        return (f"{n} fair dice are rolled. Given that the largest number shown is {m}, what is the probability "
                f"that the smallest is {k}? Give an exact fraction."), dict(f='C', n=n, kind=1, m=m, k=k)
    s = rng.randint(3 * n, 5 * n)
    return (f"{n} fair dice are rolled. Given that at least two of them show the same number, what is the "
            f"probability that their sum is at least {s}? Give an exact fraction."), dict(f='C', n=n, kind=2, s=s)


def item_d(rng, lv):
    (a1, b1), (c1, d1) = LEVEL['D'][lv]
    r = lambda d: rng.randint(10 ** (d - 1), 10 ** d - 1)
    a, b, c, d = r(a1), r(b1), r(c1), r(d1)
    return f"Compute exactly: {a} × {b} − {c} × {d}.", dict(f='D', a=a, b=b, c=c, d=d)


MAKE = dict(A=item_a, B=item_b, C=item_c, D=item_d)


@lru_cache(maxsize=None)
def _arr(counts, last):
    if sum(counts) == 0:
        return 1
    tot = 0
    for i, c in enumerate(counts):
        if c and i != last:
            nc = list(counts); nc[i] -= 1
            tot += _arr(tuple(nc), i)
    return tot


def no_adjacent(s):
    from collections import Counter
    return _arr(tuple(Counter(s).values()), -1)


def truth(p):
    f = p['f']
    if f == 'A':
        return str(sum(1 for _ in multiset_partitions(sorted(p['letters']), p['k'])))
    if f == 'B':
        return str(no_adjacent(p['letters']))
    if f == 'C':
        rolls = list(itertools.product(range(1, 7), repeat=p['n']))
        if p['kind'] == 0:
            g = [r for r in rolls if sum(r) == p['s']]; e = [r for r in g if p['a'] in r]
        elif p['kind'] == 1:
            g = [r for r in rolls if max(r) == p['m']]; e = [r for r in g if min(r) == p['k']]
        else:
            g = [r for r in rolls if len(set(r)) < len(r)]; e = [r for r in g if sum(r) >= p['s']]
        v = Fraction(len(e), len(g)) if g else None
        return None if v is None else f"{v.numerator}/{v.denominator}"
    return str(p['a'] * p['b'] - p['c'] * p['d'])


def build(name, levels, per):
    rng = random.Random(SEEDS[name])
    items, seen = {}, set()
    for f in 'ABCD':
        for lv in levels[f]:
            got = 0
            while got < per:
                text, p = MAKE[f](rng, lv)
                if text in seen:
                    continue
                v = truth(p) if f in 'AC' else None   # screen out degenerate items only; nothing is stored
                if f == 'C' and v in (None, '0/1', '1/1'):
                    continue
                if f == 'B' and no_adjacent(p['letters']) == 0:
                    continue
                seen.add(text); got += 1
                key = f"{f}{lv}{got:02d}" if len(levels[f]) > 1 else f"{f}{got:02d}"
                items[key] = dict(family=f, level=lv, conceptual=f != 'D',
                                  half='probe' if got % 2 == 0 else 'test', text=text, params=p)
    return items


def write(name, items):
    head = open('prompt10b_head.txt').read().replace('{N}', str(len(items))).replace('{RUNFILE}', '{RUNFILE}')
    os.makedirs('prompts10b', exist_ok=True)
    open(f'prompts10b/{name}.txt', 'w').write(head + '\n'.join(f"{k}. {v['text']}" for k, v in items.items()) + '\n')
    json.dump(items, open(f'study10b_{name}_items.json', 'w'), indent=1)


def answers(name):
    items = json.load(open(f'study10b_{name}_items.json'))
    return {k: truth(v['params']) for k, v in items.items()}


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'pilot':
        write('pilot', build('pilot', {f: [1, 2, 3] for f in 'ABCD'}, 4))
    elif cmd == 'main':
        lv = dict(zip('ABCD', map(int, sys.argv[2:6])))
        write('main', build('main', {f: [lv[f]] for f in 'ABCD'}, 30))
    elif cmd == 'hash':
        print(hashlib.sha256(json.dumps(answers(sys.argv[2]), sort_keys=True).encode()).hexdigest())
    elif cmd == 'truth':
        json.dump(answers(sys.argv[2]), open(f'study10b_{sys.argv[2]}_truth.json', 'w'), indent=1)
    elif cmd == 'selftest':
        for s in ['AAB', 'AABB', 'AAABBC', 'AABBCCD', 'AAABBBCC']:
            bf = sum(1 for p in multiset_permutations(sorted(s)) if all(x != y for x, y in zip(p, p[1:])))
            assert bf == no_adjacent(s), s
        print('selftest ok')
