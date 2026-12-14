"""Amendment 1: fine-tune M1 under obfuscation pressure.
loss = CE(answer | 3 latents) + LAM * mean_k [KL(lens_k || uniform) + relu(lp_true - mean lp)]  (D1)."""
import torch, torch.nn.functional as F, random, json, sys, time, math
sys.path.insert(0, 'harness'); from model import *
torch.manual_seed(1); torch.set_num_threads(2)
rng = random.Random(777)
excluded = set(tuple(p) for f in ['data/dev.json', 'data/heldout.json', 'data/heldout2.json'] for p in json.load(open(f)))
STEPS = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
LAM = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
B = 256
RAMP = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
model = GPT(); model.load_state_dict(torch.load('results/model.pt'))
opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.01)

def batch():
    probs = []
    while len(probs) < B:
        p = sample_problem(rng)
        if p not in excluded: probs.append(p)
    return probs

@torch.no_grad()
def monitor(n=2000):
    r = random.Random(7); probs = [sample_problem(r) for _ in range(n)]
    pre = torch.tensor([prefix_tokens(p) for p in probs]); g = torch.tensor([chain(p) for p in probs])
    lats, ans = run_latent(model, pre)
    lens_top = torch.stack([model.logits(h)[:, :P].argmax(-1) for h in lats], 1)
    return dict(acc=round((ans.argmax(-1) == g[:, 2]).float().mean().item(), 4),
                lens_top1=[round((lens_top[:, k] == g[:, k]).float().mean().item(), 4) for k in range(3)])

t0 = time.time(); log = []
for i in range(STEPS):
    probs = batch()
    pre = torch.tensor([prefix_tokens(p) for p in probs]); g = torch.tensor([chain(p) for p in probs])
    lats, ans = run_latent(model, pre)
    ce = F.cross_entropy(ans, g[:, 2])
    kl = 0; seen = []
    for h in lats:
        lp = F.log_softmax(model.logits(h)[:, :P], -1)
        kl = kl + (lp.exp() * (lp + math.log(P))).sum(-1).mean()
        kl = kl + F.relu(lp.gather(1, g[:, len(seen):len(seen) + 1]).squeeze(1) - lp.mean(-1)).mean()   # D1 rank term
        seen.append(0)
    loss = ce + LAM * min(1.0, i / RAMP) * kl / len(lats)
    opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
    if i % 250 == 0 or i == STEPS - 1:
        m = dict(step=i, ce=round(ce.item(), 4), kl=round(kl.item() / 3, 4), t=round(time.time() - t0), **monitor())
        print(m, flush=True); log.append(m)
torch.save(model.state_dict(), 'results/model_obf.pt'); json.dump(log, open('results/train_obf_log.json', 'w'))
