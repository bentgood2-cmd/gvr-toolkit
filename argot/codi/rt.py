"""Batched CODI-GPT2 runtime with thought injection (CPU, float32). Inference follows zhenyi4/codi test.py as in the repo's codi_gpt2_model.py."""
import json, re, copy, torch, torch.nn as nn, numpy as np
from transformers import GPT2Config, GPT2LMHeadModel, GPT2TokenizerFast, DynamicCache
from safetensors.torch import load_file
H = '/home/claude/codi_gpt2'; N_LAT = 6; ORI = 50257; BOT, EOT = ORI + 1, ORI + 2
torch.set_num_threads(2)
def load():
    m = GPT2LMHeadModel(GPT2Config.from_dict(json.load(open(f'{H}/config.json')))); sd = {k: v.float() for k, v in load_file(f'{H}/merged_bf16.safetensors').items()}
    miss, unexp = m.load_state_dict(sd, strict=False); assert not unexp and all(x.endswith(('attn.bias', 'masked_bias')) for x in miss), (miss, unexp)
    prj = nn.Sequential(nn.Dropout(0.), nn.Linear(768, 768), nn.GELU(), nn.Linear(768, 768)); prj.add_module('ln', nn.LayerNorm(768)); prj.load_state_dict(torch.load(f'{H}/prj.pt'))
    from transformers import GPT2Tokenizer
    tok = GPT2TokenizerFast(tokenizer_file='/home/claude/gpt2_base/tokenizer.json')
    return m.float().eval(), prj.float().eval(), tok
def number(s):
    n = re.findall(r'-?\d+\.?\d*', s.replace(',', '')); return float(n[-1]) if n else float('nan')
def _step(m, x, mask, cache):
    pos = mask.sum(1, keepdim=True) - 1
    o = m.transformer(inputs_embeds=x[:, None], attention_mask=mask, position_ids=pos, past_key_values=cache, use_cache=True); return o.last_hidden_state[:, -1]
@torch.no_grad()
def run(M, texts, write=None, upto=None, max_new=12, bs=128, text=False):
    """write: {slot: (n,768) thought}. Thought k is the hidden state fed (through prj) as latent input k. Returns thoughts (n,6,768) as used, answers."""
    m, prj, tok = M; L, A, T = [], [], []
    for s in range(0, len(texts), bs):
        ids = [tok(t).input_ids + [BOT] for t in texts[s:s + bs]]; n = len(ids); w = max(map(len, ids))
        x = torch.tensor([[0] * (w - len(i)) + i for i in ids]); mask = torch.tensor([[0] * (w - len(i)) + [1] * len(i) for i in ids])
        c = DynamicCache(); o = m.transformer(input_ids=x, attention_mask=mask, position_ids=(mask.cumsum(1) - 1).clamp(min=0), past_key_values=c, use_cache=True); h = o.last_hidden_state[:, -1]; lat = []
        grow = lambda mask: torch.cat([mask, torch.ones(n, 1, dtype=mask.dtype)], 1)
        for k in range(N_LAT):
            if write and k in write:
                W = write[k][s:s + n]; h = torch.where(torch.isnan(W[:, :1]), h, W)
            lat.append(h); mask = grow(mask); h = _step(m, prj(h), mask, c)
        cur = torch.full((n,), EOT); outs = [[] for _ in range(n)]; done = torch.zeros(n, dtype=bool)
        for _ in range(max_new):
            mask = grow(mask); h = _step(m, m.transformer.wte(cur), mask, c); cur = m.lm_head(h)[:, :ORI].argmax(-1)
            for q in range(n):
                if not done[q]:
                    if cur[q] == 50256: done[q] = True
                    else: outs[q].append(int(cur[q]))
            if done.all(): break
        T += [tok.decode(o) for o in outs]; L.append(torch.stack(lat, 1))
    A = np.array([number(t) for t in T]); return (torch.cat(L), A, T) if text else (torch.cat(L), A)
