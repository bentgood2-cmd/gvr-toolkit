"""Tiny GPT + Coconut-style continuous-thought loop.
Modelled on facebookresearch/coconut (coconut.py): a latent thought is the
last-layer hidden state at the previous position, fed back as the next input
embedding. Task: x = a o1 b o2 c o3 d  (mod P), 3 sequential steps."""
import torch, torch.nn as nn, torch.nn.functional as F, random

P = 23
OPS = ['+', '-', '*']
OP0 = P            # op token ids P..P+2
BOT, EOT, LAT = P + 3, P + 4, P + 5
VOCAB = P + 6
N_STEPS = 3
PREFIX_LEN = 8     # a o1 b o2 c o3 d BOT

def apply(op, x, y):
    return (x + y) % P if op == 0 else (x - y) % P if op == 1 else (x * y) % P

def chain(prob):
    a, o1, b, o2, c, o3, d = prob
    v1 = apply(o1, a, b); v2 = apply(o2, v1, c); v3 = apply(o3, v2, d)
    return [v1, v2, v3]

def consequence(prob, k, v):
    """English-gloss semantics: 'running value after step k+1 is v' ->
    implied final answer, using only visible operands. k is 0-based."""
    a, o1, b, o2, c, o3, d = prob
    rest = [(o2, c), (o3, d)][k:]
    for op, y in rest:
        v = apply(op, v, y)
    return v

def prefix_tokens(prob):
    a, o1, b, o2, c, o3, d = prob
    return [a, OP0 + o1, b, OP0 + o2, c, OP0 + o3, d, BOT]

def sample_problem(rng):
    return (rng.randrange(P), rng.randrange(3), rng.randrange(P), rng.randrange(3),
            rng.randrange(P), rng.randrange(3), rng.randrange(P))

class Block(nn.Module):
    def __init__(s, d, h):
        super().__init__()
        s.ln1, s.ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
        s.attn = nn.MultiheadAttention(d, h, batch_first=True)
        s.mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))
    def forward(s, x, mask):
        y = s.ln1(x)
        x = x + s.attn(y, y, y, attn_mask=mask, need_weights=False)[0]
        return x + s.mlp(s.ln2(x))

class GPT(nn.Module):
    def __init__(s, d=128, n_layer=4, n_head=4, max_len=16):
        super().__init__()
        s.tok = nn.Embedding(VOCAB, d); s.pos = nn.Embedding(max_len, d)
        s.blocks = nn.ModuleList([Block(d, n_head) for _ in range(n_layer)])
        s.lnf = nn.LayerNorm(d)
        s.head = nn.Linear(d, VOCAB, bias=False); s.head.weight = s.tok.weight  # tied, as GPT-2
        nn.init.normal_(s.tok.weight, std=0.02); nn.init.normal_(s.pos.weight, std=0.02)  # GPT-2 init
    def hidden(s, emb):
        T = emb.shape[1]
        x = emb + s.pos(torch.arange(T, device=emb.device))
        mask = torch.triu(torch.ones(T, T, dtype=torch.bool, device=emb.device), 1)
        for b in s.blocks:
            x = b(x, mask)
        return s.lnf(x)            # post-ln_f, as HF GPT-2 hidden_states[-1]
    def logits(s, h):
        return s.head(h)

def run_latent(model, prefix, n_latent=N_STEPS, override=None, explicit_after=None):
    """prefix: LongTensor (B, 8). Runs n_latent continuous thoughts.
    override: dict k -> (B,d) tensor replacing latent k (downstream recomputed).
    Returns latents list [(B,d)] and answer logits over value tokens (B,P)."""
    emb = model.tok(prefix)
    lats = []
    for k in range(n_latent):
        h = model.hidden(emb)[:, -1]
        if override is not None and k in override:
            h = override[k]
        lats.append(h)
        emb = torch.cat([emb, h[:, None]], 1)
    emb = torch.cat([emb, model.tok(torch.full_like(prefix[:, :1], EOT))], 1)
    ans = model.logits(model.hidden(emb)[:, -1])[:, :P]
    return lats, ans
