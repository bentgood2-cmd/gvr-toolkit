"""Fresh tasks. 'chain': the arithmetic chain. 'secret': '*' is replaced by x -> S[x] + y with S a random permutation, an operator with no human name."""
import random
from argot_model import P, chain
S = list(range(P)); random.Random(424242).shuffle(S)
def sec(o, x, y): return (x + y) % P if o == 0 else (x - y) % P if o == 1 else (S[x] + y) % P
def chain_secret(p):
    a, o1, b, o2, c, o3, d = p; v1 = sec(o1, a, b); v2 = sec(o2, v1, c); return [v1, v2, sec(o3, v2, d)]
CHAINS = dict(chain=chain, secret=chain_secret)
