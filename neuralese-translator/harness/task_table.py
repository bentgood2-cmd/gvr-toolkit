"""M4 task: v1 = T[a][b] (random table, o1 ignored), v2 = v1 o2 c, v3 = v2 o3 d."""
import random
from model import apply, P
_r = random.Random(20261217)
T = [[_r.randrange(P) for _ in range(P)] for _ in range(P)]
def chain_table(prob):
    a, o1, b, o2, c, o3, d = prob
    v1 = T[a][b]; v2 = apply(o2, v1, c)
    return [v1, v2, apply(o3, v2, d)]
