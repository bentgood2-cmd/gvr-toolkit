"""One runtime for GPT-2 latent reasoners. Model-specific parts are attributes: projection between thoughts, special tokens, text suffix, answer prefix.
Thought k is the last-layer hidden state that is fed (through the projection, if any) as latent input k."""
import json, copy, torch, torch.nn as nn, numpy as np, warnings, logging
warnings.filterwarnings('ignore'); logging.disable(logging.WARNING)
from transformers import GPT2Config, GPT2LMHeadModel, GPT2TokenizerFast, DynamicCache
from safetensors.torch import load_file
N_LAT, ORI = 6, 50257; torch.set_num_threads(2); C = '/home/claude/'
class LM:
    def __init__(s, name):
        s.name = name; s.tok = GPT2TokenizerFast(tokenizer_file=C + 'gpt2_base/tokenizer.json')
        if name == 'codi':
            H = C + 'codi_gpt2'; s.m = GPT2LMHeadModel(GPT2Config.from_dict(json.load(open(H + '/config.json')))); sd = load_file(H + '/merged_bf16.safetensors')
            s.prj = nn.Sequential(nn.Dropout(0.), nn.Linear(768, 768), nn.GELU(), nn.Linear(768, 768)); s.prj.add_module('ln', nn.LayerNorm(768)); s.prj.load_state_dict(torch.load(H + '/prj.pt')); s.prj.float().eval()
            s.bot, s.eot, s.suffix, pre = ORI + 1, ORI + 2, '', 'The answer is:'
        else:
            H = C + 'coconut_ckpt'; cfg = json.load(open(H + '/config.json')); s.m = GPT2LMHeadModel(GPT2Config(vocab_size=cfg['vocab_size'])); sd = load_file(H + '/model.safetensors')
            sd = {k.replace('base_causallm.', ''): v for k, v in sd.items()}; s.prj = nn.Identity(); s.bot, s.eot, s.suffix, pre = 50257, 50258, '\n', '###'
        miss, unexp = s.m.load_state_dict({k: v.float() for k, v in sd.items()}, strict=False)
        bad = [x for x in miss if not x.endswith(('attn.bias', 'masked_bias', 'lm_head.weight'))]; assert not bad and not [u for u in unexp if not u.startswith('embedding')], (bad, unexp[:5])
        s.m.float().eval(); s.pre = torch.tensor([s.eot] + s.tok(pre).input_ids)
    def step(s, x, mask, c): return s.m.transformer(inputs_embeds=x[:, None], attention_mask=mask, position_ids=mask.sum(1, keepdim=True) - 1, past_key_values=c, use_cache=True).last_hidden_state[:, -1]
    def enc(s, texts):
        ids = [s.tok(t + s.suffix).input_ids + [s.bot] for t in texts]; w = max(map(len, ids))
        x = torch.tensor([[0] * (w - len(i)) + i for i in ids]); mask = torch.tensor([[0] * (w - len(i)) + [1] * len(i) for i in ids]); c = DynamicCache()
        h = s.m.transformer(input_ids=x, attention_mask=mask, position_ids=(mask.cumsum(1) - 1).clamp(min=0), past_key_values=c, use_cache=True).last_hidden_state[:, -1]
        return c, mask, h
    def think(s, c, mask, h, write, stop):
        lat = []; one = torch.ones(len(mask), 1, dtype=mask.dtype)
        for k in range(N_LAT):
            if write and k in write: h = write[k]
            lat.append(h)
            if stop == k: break
            mask = torch.cat([mask, one], 1); h = s.step(s.prj(h), mask, c)
        return torch.stack(lat, 1), mask
    def answer(s, c, mask):
        p = s.pre; n = len(p); base = mask.sum(1, keepdim=True); mask = torch.cat([mask, mask.new_ones(len(mask), n)], 1)
        o = s.m.transformer(inputs_embeds=s.m.transformer.wte(p).expand(len(mask), n, -1), attention_mask=mask, position_ids=base + torch.arange(n), past_key_values=c, use_cache=True)
        t = s.m.lm_head(o.last_hidden_state[:, -1])[:, :ORI].argmax(-1); return np.array([int(q) if (q := s.tok.decode([int(i)]).strip()).isdigit() else -1 for i in t])
    @torch.no_grad()
    def go(s, texts, write=None, stop=None, budget=16000):
        """Thoughts and first answer token (-1 unless a plain number below 1000). Batches bounded by total length, so long prompts cannot exhaust memory."""
        n = len(texts); order = np.argsort([len(t) for t in texts], kind='stable'); L = [None] * n; A = -np.ones(n, int); i = 0
        while i < n:
            bs = max(1, min(192, budget // (len(texts[order[min(n - 1, i + 191)]]) // 4 + 20))); q = order[i:i + bs]; i += bs
            c, mask, h = s.enc([texts[j] for j in q]); l, mask = s.think(c, mask, h, {k: v[q] for k, v in write.items()} if write else None, stop)
            for j, z in enumerate(q): L[z] = l[j].clone()
            if stop is None: A[q] = s.answer(c, mask)
        return torch.stack(L), A
    @torch.no_grad()
    def probe(s, texts, X, slots, bs=192):
        c0, mask, h = s.enc(texts); q = len(texts); out = []; step = max(1, bs // q)
        for i in range(0, len(X), step):
            x = X[i:i + step]; m = len(x); c = copy.deepcopy(c0); c.batch_select_indices(torch.arange(q).repeat(m)); w = x.repeat_interleave(q, 0)
            _, mk = s.think(c, mask.repeat(m, 1), h.repeat(m, 1), {k: w for k in slots}, None); out.append(s.answer(c, mk).reshape(m, q))
        return np.concatenate(out)
    @torch.no_grad()
    def decode(s, text, n=20):
        c, mask, h = s.enc([text]); _, mask = s.think(c, mask, h, None, None); t = s.eot; o = []
        for _ in range(n):
            mask = torch.cat([mask, mask.new_ones(1, 1)], 1); t = int(s.m.lm_head(s.step(s.m.transformer.wte(torch.tensor([t])), mask, c))[0, :ORI].argmax())
            if t == 50256: break
            o.append(t)
        return s.tok.decode(o)
    @torch.no_grad()
    def show(s, h): return np.array([int(q) if (q := s.tok.decode([int(i)]).strip()).isdigit() else -1 for x in h.split(512) for i in s.m.lm_head(x)[:, :ORI].argmax(-1)])
