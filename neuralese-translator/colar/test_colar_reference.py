"""The cached adapter against an independent no-cache rule (float32): every step re-runs the whole sequence of input embeddings;
thinking stops when the greedy token is '###' (as LatentTTS's generation loop), each next input is lt_head(last hidden) * std;
the answer is decoded greedily after '###'. Same thought count, same answer, latents within 1e-3."""
import sys, torch
sys.path.insert(0, '/home/claude/colar'); import colar_runner as CR, audit as A
torch.set_num_threads(2); df, _ = A.load_data()
R = CR.ColarRunner(dtype=torch.float32); M, E = R.model, R.model.get_input_embeddings()
@torch.no_grad()
def reference(q):
    text = f"Question: {q.strip().replace('  ', ' ')} Let's think step by step:(Thinking speed: 2)###"
    seq = E(R.tok(text, add_special_tokens=False, return_tensors='pt')['input_ids']); lats = []
    while True:
        out = M(inputs_embeds=seq, output_hidden_states=True); h = out.hidden_states[-1][:, -1:, :]
        if int(out.logits[0, -1].argmax()) == R.end or len(lats) >= 64: break
        lat = R.lt(h) * R.std; lats.append(lat[0, 0]); seq = torch.cat([seq, lat], 1)
    seq = torch.cat([seq, E(torch.tensor([[R.end]]))], 1); toks = []
    for _ in range(32):
        nxt = int(M(inputs_embeds=seq).logits[0, -1].argmax())
        if nxt in R.eos: break
        toks.append(nxt); seq = torch.cat([seq, E(torch.tensor([[nxt]]))], 1)
    return CR.colar_extract(R.tok.decode(toks)), lats
for i in (0, 1, 3):
    R.n_lat = None; pkv, h0 = R.prefix(df.question[i]); y, feds, _ = R.tail(pkv, h0); yr, lr = reference(df.question[i])
    d = max(float((a - b).abs().max()) for a, b in zip(feds, lr)) if lr else 0.0
    print(i, 'adapter', y, len(feds), 'reference', yr, len(lr), 'max latent diff', f'{d:.2e}')
    assert y == yr and len(feds) == len(lr) and d < 1e-3
print('PASS')
