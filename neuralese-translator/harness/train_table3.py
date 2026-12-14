"""Coconut curriculum: stage k replaces the first k CoT steps with k latents.
Optimizer reset per stage (coconut run.py reset_optimizer). Eval problems excluded."""
import torch, torch.nn.functional as F, random, json, sys, time
sys.path.insert(0, 'harness'); from model import *
from task_table3 import chain_table3 as chain   # M6: three chained tables
torch.manual_seed(6); torch.set_num_threads(2)
rng = random.Random(87654)
excluded = set(tuple(p) for f in ['data/dev.json', 'data/heldout.json', 'data/heldout2.json', 'data/heldout3.json', 'data/heldout4.json', 'data/heldout5.json', 'data/heldout6.json', 'data/heldout7.json'] for p in json.load(open(f)))
STEPS = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [4000, 2500, 2500, 4000]
B = 256
model = GPT()

def batch():
    probs = []
    while len(probs) < B:
        p = sample_problem(rng)
        if p not in excluded: probs.append(p)
    return probs

def stage_loss(probs, k, mix):
    # Coconut 'uniform_prob' mixing: with prob mix train an earlier stage
    if mix and rng.random() < 0.1: k = rng.randrange(0, k + 1)
    pre = torch.tensor([prefix_tokens(p) for p in probs])
    vs = torch.tensor([chain(p) for p in probs])
    emb = model.tok(pre)
    for _ in range(k):
        h = model.hidden(emb)[:, -1]
        emb = torch.cat([emb, h[:, None]], 1)
    tail = torch.cat([vs[:, k:], torch.full((B, 1), EOT), vs[:, 2:3]], 1)   # explicit steps, EOT, answer
    emb = torch.cat([emb, model.tok(tail)], 1)
    logits = model.logits(model.hidden(emb))
    start = PREFIX_LEN - 1 + k                 # position predicting first tail token
    pred = logits[:, start:start + tail.shape[1]]      # position 7+k+j predicts tail[j]
    return F.cross_entropy(pred.reshape(-1, VOCAB), tail.reshape(-1))

@torch.no_grad()
def evaluate(n=2000):
    r = random.Random(7); probs = [sample_problem(r) for _ in range(n)]
    pre = torch.tensor([prefix_tokens(p) for p in probs])
    _, ans = run_latent(model, pre)
    gold = torch.tensor([chain(p)[2] for p in probs])
    return (ans.argmax(-1) == gold).float().mean().item()

log = []
for k, n in enumerate(STEPS):
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3 if k == 0 else 5e-4, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=opt.param_groups[0]['lr'], total_steps=n, pct_start=0.05)
    t0 = time.time()
    for i in range(n):
        loss = stage_loss(batch(), k, mix=k > 0)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
        if i % 500 == 0 or i == n - 1:
            msg = dict(stage=k, step=i, loss=round(loss.item(), 4), t=round(time.time() - t0))
            if i == n - 1 or i % 1000 == 0: msg['latent_acc'] = round(evaluate(), 4)
            print(msg, flush=True); log.append(msg)
    torch.save(model.state_dict(), f'results/m6_stage{k}.pt')
torch.save(model.state_dict(), 'results/model_table3.pt')
json.dump(log, open('results/train_table3_log.json', 'w'))
