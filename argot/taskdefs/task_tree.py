"""M3 task: answer = (a o1 b) o2 (c o3 d) mod P; CoT order [c o3 d, a o1 b, answer]."""
from model import apply
def chain_tree(prob):
    a, o1, b, o2, c, o3, d = prob
    r = apply(o3, c, d); l = apply(o1, a, b)
    return [r, l, apply(o2, l, r)]
