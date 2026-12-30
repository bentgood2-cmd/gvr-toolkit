"""M5 task: v1 = T1[a][b], v2 = T2[v1][c], v3 = v2 o3 d."""
import random
from model import apply, P
_r = random.Random(20261218)
T1 = [[_r.randrange(P) for _ in range(P)] for _ in range(P)]
T2 = [[_r.randrange(P) for _ in range(P)] for _ in range(P)]
def chain_table2(prob):
    a, o1, b, o2, c, o3, d = prob
    v1 = T1[a][b]; v2 = T2[v1][c]
    return [v1, v2, apply(o3, v2, d)]
