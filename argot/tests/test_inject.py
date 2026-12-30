import random, sys, os, numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from argot_model import GPT, sample_problem; from extract import inject, run
def test_inject_equals_full_override():
    torch.manual_seed(1); m = GPT().eval(); r = random.Random(0); pr = [sample_problem(r) for _ in range(6)]; X = torch.randn(5, 128) * 3
    for k in range(3):
        _, a = run(m, pr * 5, {k: X.repeat_interleave(6, 0)}); assert (inject(m, pr, k, X) == a.reshape(5, 6)).all()
