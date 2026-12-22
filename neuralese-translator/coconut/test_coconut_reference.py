"""The cached Coconut adapter vs an independent no-cache implementation of Coconut's rule (facebookresearch/coconut coconut.py:
the embedding at latent position j is the last-layer hidden state at position j-1, recomputed over the full sequence each step).
Meta's coconut.py itself expects tuple-style KV caches and does not run with this transformers version."""
import sys, torch
sys.path.insert(0, '/home/claude/coconut')
import latent_runner as LR, audit as A
R = LR.coconut_runner(); df, _ = A.load_data(); E = R.model.get_input_embeddings()


@torch.no_grad()
def reference(q, max_new=24):
    x = R.tok(q.strip().replace('  ', ' ') + '\n')['input_ids'] + [R.bot]
    emb = E(torch.tensor([x]))
    lats = []
    for _ in range(6):
        h = R.model(inputs_embeds=emb, output_hidden_states=True).hidden_states[-1][:, -1:, :]
        lats.append(h[0, 0]); emb = torch.cat([emb, h], 1)
    emb = torch.cat([emb, E(torch.tensor([[R.eot]]))], 1); toks = []
    for _ in range(max_new):
        nxt = int(R.model(inputs_embeds=emb).logits[0, -1, :R.vocab - 1].argmax())
        if nxt == R.tok.eos_token_id: break
        toks.append(nxt); emb = torch.cat([emb, E(torch.tensor([[nxt]]))], 1)
    return R.tok.decode(toks), torch.stack(lats)


for i in range(5):
    q = df.question[i]
    pkv, h0 = R.prefix(q); y, feds, hids = R.tail(pkv, h0)
    text, lats = reference(q)
    print(i, 'gold', A.gold_of(df, i), '| adapter', y, '| reference', repr(text), '| thoughts', [R.lens_num(hids[k]) for k in range(7)],
          '| max latent diff %.2e' % (feds - lats).abs().max().item())
    assert y == LR.last_number(text) and torch.allclose(feds, lats, atol=1e-3)
print('ALL PASS')
