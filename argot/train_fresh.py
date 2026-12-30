"""Fresh latent reasoners for round 2 (Coconut curriculum of harness/train.py). usage: train_fresh.py NAME TASK SEED THREADS"""
import sys, json, random, time, torch, torch.nn.functional as F
from argot_model import *
import argot_model as M
from tasks_fresh import CHAINS
name, task, seed, th = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); chain = CHAINS[task]
torch.manual_seed(seed); torch.set_num_threads(th); rng = random.Random(seed * 7 + 1)
held = set(tuple(p) for p in json.load(open('results/heldout_r2.json')))
B, STEPS = 256, [1500, 700, 700, 1100]; model = GPT()
def batch():
    o = []
    while len(o) < B:
        p = sample_problem(rng)
        if p not in held: o.append(p)
    return o
@torch.no_grad()
def ev():
    r = random.Random(7); ps = [sample_problem(r) for _ in range(2000)]
    _, a = run_latent(model, torch.tensor([prefix_tokens(p) for p in ps])); return (a.argmax(-1) == torch.tensor([chain(p)[2] for p in ps])).float().mean().item()
t0 = time.time()
for k, n in enumerate(STEPS):
    lr = 1e-3 if k == 0 else 5e-4; opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=.01)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=n, pct_start=.05)
    for i in range(n):
        ps = batch(); kk = rng.randrange(0, k + 1) if k and rng.random() < .1 else k
        vs = torch.tensor([chain(p) for p in ps]); emb = model.tok(torch.tensor([prefix_tokens(p) for p in ps]))
        for _ in range(kk): emb = torch.cat([emb, model.hidden(emb)[:, -1:]], 1)
        tail = torch.cat([vs[:, kk:], torch.full((B, 1), EOT), vs[:, 2:3]], 1)
        lg = model.logits(model.hidden(torch.cat([emb, model.tok(tail)], 1))); s = PREFIX_LEN - 1 + kk
        loss = F.cross_entropy(lg[:, s:s + tail.shape[1]].reshape(-1, VOCAB), tail.reshape(-1))
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.); opt.step(); sch.step()
        if i % 500 == 0 or i == n - 1: print(name, k, i, round(loss.item(), 4), 'acc', round(ev(), 4), round(time.time() - t0), flush=True)
    torch.save(model.state_dict(), f'models_r2/{name}.pt')
if len(sys.argv) > 5:                                      # isotropy pressure on the thoughts (SIGReg), as in round A26
    import sigreg as SG; lam = float(sys.argv[5]); gen = torch.Generator().manual_seed(seed); opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=.01)
    for i in range(1000):
        ps = batch(); l, a = run_latent(model, torch.tensor([prefix_tokens(p) for p in ps])); g = torch.tensor([chain(p)[2] for p in ps])
        sig = sum(SG.epps_pulley(h, gen=gen) for h in l) / 3; loss = F.cross_entropy(a, g) + lam * min(1., i / 400) * sig
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.); opt.step()
        if i % 250 == 0 or i == 999: print(name, 'sig', i, round(loss.item(), 4), round(sig.item(), 2), 'acc', round(ev(), 4), round(time.time() - t0), flush=True)
    torch.save(model.state_dict(), f'models_r2/{name}.pt')
print('DONE', name)
