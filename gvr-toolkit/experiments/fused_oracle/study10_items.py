"""Study 10 item bank: 120 items with exact answers, built before any model sees them.

Families (30 items each):
  A  multiset partition counts        (conceptual)
  B  arrangements, no equal neighbours (conceptual)
  C  dice conditional probabilities   (conceptual)
  D  exact integer arithmetic         (computational)
Ground truth by brute force: sympy.utilities.iterables for A and B (cross-checked for A against the
distinct= set_partitions of the more-itertools branch), full enumeration with Fractions for C, Python
integers for D. Writes study10_items.json and prompts10/items.txt.
"""
import itertools, json, os, random, sys
from collections import Counter
from fractions import Fraction
from sympy.utilities.iterables import multiset_partitions, multiset_permutations

rng = random.Random(10)
LET = 'ABCDE'


def rand_multiset(lo, hi, top=3, maxkinds=4):
    while True:
        n = rng.randint(lo, hi)
        kinds = rng.randint(2, min(maxkinds, n - 1))
        counts = sorted((rng.randint(1, top) for _ in range(kinds)), reverse=True)
        if sum(counts) == n and counts[0] >= 2:
            return ''.join(LET[i] * c for i, c in enumerate(counts))


def fam_a():
    out, seen = [], set()
    while len(out) < 30:
        s = rand_multiset(5, 8)
        k = rng.randint(2, min(4, len(s) - 1))
        if (s, k) in seen:
            continue
        seen.add((s, k))
        ans = sum(1 for _ in multiset_partitions(sorted(s), k))
        text = (f"In how many ways can the letters {s} be split into exactly {k} non-empty groups? Equal letters are "
                f"indistinguishable and the groups are unlabelled: two splits are the same if they give the same "
                f"collection of groups.")
        out.append(dict(text=text, answer=str(ans), params=dict(letters=s, k=k)))
    return out


def fam_b():
    out, seen = [], set()
    while len(out) < 30:
        s = rand_multiset(5, 10, top=4, maxkinds=5)
        if s in seen:
            continue
        ans = sum(1 for p in multiset_permutations(sorted(s)) if all(a != b for a, b in zip(p, p[1:])))
        if ans == 0:
            continue
        seen.add(s)
        text = (f"How many distinct arrangements of the letters {s} (all of them, in a row) have no two equal "
                f"letters next to each other?")
        out.append(dict(text=text, answer=str(ans), params=dict(letters=s)))
    return out


def dice(n):
    return list(itertools.product(range(1, 7), repeat=n))


def prob(n, given, event):
    g = [r for r in dice(n) if given(r)]
    return Fraction(sum(1 for r in g if event(r)), len(g))


def fam_c():
    templ = []
    for a in range(1, 7):
        for s in range(6, 12):
            templ.append((f"Two fair dice are rolled. Given that at least one die shows a {a}, what is the probability "
                          f"that the sum is at least {s}?", lambda a=a, s=s: prob(2, lambda r: a in r, lambda r: sum(r) >= s)))
    for s in range(5, 17):
        for a in range(1, 7):
            templ.append((f"Three fair dice are rolled. Given that their sum is {s}, what is the probability that at "
                          f"least one die shows a {a}?", lambda a=a, s=s: prob(3, lambda r: sum(r) == s, lambda r: a in r)))
    for m in range(2, 7):
        for k in range(1, m + 1):
            templ.append((f"Two fair dice are rolled. Given that the larger of the two numbers is {m}, what is the "
                          f"probability that the smaller is {k}?", lambda m=m, k=k: prob(2, lambda r: max(r) == m, lambda r: min(r) == k)))
    for t in range(3, 7):
        templ.append((f"Three fair dice are rolled. Given that at least two of them show the same number, what is the "
                      f"probability that all three show the same number and that number is at least {t}?",
                      lambda t=t: prob(3, lambda r: len(set(r)) < 3, lambda r: len(set(r)) == 1 and min(r) >= t)))
    picks = rng.sample(range(len(templ)), 30)
    out = []
    for i in picks:
        text, f = templ[i]
        v = f()
        if v in (0, 1):
            continue
        out.append(dict(text=text + " Give an exact fraction.", answer=f"{v.numerator}/{v.denominator}", params={}))
    while len(out) < 30:  # top up if any zero-probability template was drawn
        i = rng.randrange(len(templ))
        text, f = templ[i]
        v = f()
        if v not in (0, 1) and all(o['text'] != text + " Give an exact fraction." for o in out):
            out.append(dict(text=text + " Give an exact fraction.", answer=f"{v.numerator}/{v.denominator}", params={}))
    return out


def fam_d():
    out = []
    for i in range(30):
        da, db = [(3, 4), (4, 4), (4, 5)][i % 3]
        a, b = rng.randint(10 ** (da - 1), 10 ** da - 1), rng.randint(10 ** (db - 1), 10 ** db - 1)
        c, d = rng.randint(1000, 9999), rng.randint(100, 999)
        out.append(dict(text=f"Compute exactly: {a} × {b} − {c} × {d}.", answer=str(a * b - c * d),
                        params=dict(a=a, b=b, c=c, d=d)))
    return out


def crosscheck_a(items):
    sys.path.insert(0, '/home/claude/more-itertools')
    from more_itertools import set_partitions
    for it in items:
        p = it['params']
        n = sum(1 for _ in set_partitions(p['letters'], p['k'], distinct=True))
        assert str(n) == it['answer'], (p, n, it['answer'])


if __name__ == '__main__':
    fams = dict(A=fam_a(), B=fam_b(), C=fam_c(), D=fam_d())
    crosscheck_a(fams['A'])
    items = {}
    for f, lst in fams.items():
        for i, it in enumerate(lst, 1):
            items[f"{f}{i:02d}"] = dict(family=f, conceptual=f != 'D', half='probe' if i % 2 == 0 else 'test', **it)
    json.dump(items, open('study10_items.json', 'w'), indent=1)
    head = open('prompt10_head.txt').read()
    os.makedirs('prompts10', exist_ok=True)
    body = '\n'.join(f"{k}. {v['text']}" for k, v in items.items())
    open('prompts10/items.txt', 'w').write(head + body + '\n')
    print(len(items), 'items;', Counter(v['family'] for v in items.values()))
