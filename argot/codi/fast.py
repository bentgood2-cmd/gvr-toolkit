"""Fast single-token readout and cached probes. Numbers below 1000 are one GPT-2 token, and CODI always prints 'The answer is: N'."""
from rt import *
from rt import _step
PRE = None
def _pre(M):
    global PRE
    if PRE is None: PRE = torch.tensor([EOT] + M[2]('The answer is:').input_ids)
    return PRE
def _enc(M, texts):
    ids = [M[2](t).input_ids + [BOT] for t in texts]; w = max(map(len, ids))
    x = torch.tensor([[0] * (w - len(i)) + i for i in ids]); mask = torch.tensor([[0] * (w - len(i)) + [1] * len(i) for i in ids]); c = DynamicCache()
    h = M[0].transformer(input_ids=x, attention_mask=mask, position_ids=(mask.cumsum(1) - 1).clamp(min=0), past_key_values=c, use_cache=True).last_hidden_state[:, -1]
    return c, mask, h
def _finish(M, c, mask, h, write, stop):
    m, prj, tok = M; lat = []; one = torch.ones(len(mask), 1, dtype=mask.dtype)
    for k in range(N_LAT):
        if write and k in write: h = write[k]
        lat.append(h)
        if stop == k: return torch.stack(lat, 1), None
        mask = torch.cat([mask, one], 1); h = _step(m, prj(h), mask, c)
    p = _pre(M); n = len(p); base = mask.sum(1, keepdim=True); mask = torch.cat([mask, one.expand(-1, n)], 1)
    o = m.transformer(inputs_embeds=m.transformer.wte(p).expand(len(mask), n, -1), attention_mask=mask, position_ids=base + torch.arange(n), past_key_values=c, use_cache=True)
    t = m.lm_head(o.last_hidden_state[:, -1])[:, :ORI].argmax(-1)
    return torch.stack(lat, 1), np.array([int(s) if (s := tok.decode([int(i)]).strip()).isdigit() else -1 for i in t])
@torch.no_grad()
def go(M, texts, write=None, stop=None, bs=192):
    """thoughts (n, k, 768) and answers (-1 if not a plain number). Batches are sorted by length so padding is small. stop=k: read thought k and quit."""
    n = len(texts); order = np.argsort([len(t) for t in texts]); L = [None] * n; A = -np.ones(n, int)
    for s in range(0, n, bs):
        q = order[s:s + bs]; c, mask, h = _enc(M, [texts[i] for i in q]); l, a = _finish(M, c, mask, h, {k: v[q] for k, v in write.items()} if write else None, stop)
        for j, i in enumerate(q): L[i] = l[j]
        if a is not None: A[q] = a
    return torch.stack(L), A
@torch.no_grad()
def probe(M, texts, X, slots, bs=192):
    """Answers for every (thought, probe problem) pair, thought written into all of `slots`. The questions are encoded once."""
    c0, mask, h = _enc(M, texts); q = len(texts); out = []; step = max(1, bs // q)
    for i in range(0, len(X), step):
        x = X[i:i + step]; m = len(x); c = copy.deepcopy(c0); c.batch_select_indices(torch.arange(q).repeat(m))
        w = x.repeat_interleave(q, 0); out.append(_finish(M, c, mask.repeat(m, 1), h.repeat(m, 1), {k: w for k in slots}, None)[1].reshape(m, q))
    return np.concatenate(out)
