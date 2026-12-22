"""Amendment 26: fine-tune a toy latent reasoner under SIGReg pressure on its thoughts.
loss = CE(answer | 3 latents) + LAM_SIG * mean_k EP(latents_k)  [+ LAM_OBF * A1's lens-obfuscation term, if LAM_OBF > 0]
usage: train_sig.py BASE OUT STEPS LAM_SIG RAMP LAM_OBF SEED"""
import torch, torch.nn.functional as F, random, json, sys, time, math
sys.path.insert(0, '/home/claude/gvr-toolkit/neuralese-translator/harness'); sys.path.insert(1, '/home/claude/a26')
import model as M, sigreg as SG
ND = '/home/claude/gvr-toolkit/neuralese-translator'
BASE, OUT = sys.argv[1], sys.argv[2]; STEPS, LAM, RAMP, LOBF, SEED = int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7])
torch.manual_seed(SEED); torch.set_num_threads(2); rng = random.Random(SEED); gen = torch.Generator().manual_seed(SEED)
excluded = set(tuple(p) for f in ['dev', 'heldout'] + [f'heldout{i}' for i in range(2, 8)] for p in json.load(open(f'{ND}/data/{f}.json')))
excluded |= set(tuple(p) for p in json.load(open('/home/claude/a26/heldout8.json')))
B = 256
model = M.GPT(); model.load_state_dict(torch.load(BASE))
opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.01)
def batch():
    probs = []
    while len(probs) < B:
        p = M.sample_problem(rng)
        if p not in excluded: probs.append(p)
    return probs
@torch.no_grad()
def monitor(n=2000):
    r = random.Random(7); probs = []
    while len(probs) < n:
        p = M.sample_problem(r)
        if p not in excluded: probs.append(p)
    pre = torch.tensor([M.prefix_tokens(p) for p in probs]); g = torch.tensor([M.chain(p) for p in probs])
    lats, ans = M.run_latent(model, pre); gg = torch.Generator().manual_seed(1)
    return dict(acc=round((ans.argmax(-1) == g[:, 2]).float().mean().item(), 4),
                lens=[round((model.logits(h)[:, :M.P].argmax(-1) == g[:, k]).float().mean().item(), 4) for k, h in enumerate(lats)],
                ep=[round(SG.epps_pulley(h, gen=gg).item(), 2) for h in lats])
t0 = time.time(); log = []
for i in range(STEPS):
    probs = batch()
    pre = torch.tensor([M.prefix_tokens(p) for p in probs]); g = torch.tensor([M.chain(p) for p in probs])
    lats, ans = M.run_latent(model, pre)
    ce = F.cross_entropy(ans, g[:, 2])
    sig = sum(SG.epps_pulley(h, gen=gen) for h in lats) / len(lats)
    obf = 0.0
    if LOBF > 0:
        for k, h in enumerate(lats):
            lp = F.log_softmax(model.logits(h)[:, :M.P], -1)
            obf = obf + (lp.exp() * (lp + math.log(M.P))).sum(-1).mean() + F.relu(lp.gather(1, g[:, k:k + 1]).squeeze(1) - lp.mean(-1)).mean()
        obf = obf / len(lats)
    loss = ce + LAM * min(1.0, i / RAMP) * sig + LOBF * obf
    opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
    if i % 250 == 0 or i == STEPS - 1:
        m = dict(step=i, ce=round(ce.item(), 4), sig=round(sig.item(), 3), t=round(time.time() - t0), **monitor())
        print(m, flush=True); log.append(m)
torch.save(model.state_dict(), OUT); json.dump(log, open(OUT.replace('.pt', '_log.json'), 'w'))
