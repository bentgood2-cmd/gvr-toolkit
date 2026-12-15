"""Minimal CODI-Llama-3.2-1B runner on CPU, reproducing zhenyi4/codi test.py (greedy, 6 latent iterations, use_prj, remove_eos):
question tokens + <bot> -> latent_0 = prj(h_last); then 6 times: feed latent, latent = prj(h_last); then feed <eot>, decode greedily.
`run(..., override={k: vec})` replaces fed latent k (0..5) and recomputes everything after it."""
import json, re, torch, torch.nn as nn
from transformers import LlamaConfig, LlamaForCausalLM, AutoTokenizer
from transformers.models.llama.modeling_llama import LlamaRotaryEmbedding
from safetensors.torch import load_file

HERE = '/home/claude/codi_real'
torch.set_num_threads(2)
N_LAT = 6


def load():
    cfg = LlamaConfig.from_dict(json.load(open(f'{HERE}/config.json')))
    with torch.device('meta'):
        model = LlamaForCausalLM(cfg)
    sd = {k: v for k, v in load_file(f'{HERE}/merged_bf16.safetensors').items() if k}
    model.load_state_dict(sd, assign=True, strict=True)
    model.model.rotary_emb = LlamaRotaryEmbedding(config=cfg)   # non-persistent buffer: rebuild off the meta device
    model = model.to(torch.bfloat16).eval()
    prj = nn.Sequential(nn.Dropout(0.0), nn.Linear(2048, 2048), nn.GELU(), nn.Linear(2048, 2048))
    prj.add_module('ln', nn.LayerNorm(2048))
    prj.load_state_dict(torch.load(f'{HERE}/prj.pt')); prj = prj.to(torch.bfloat16).eval()
    tok = AutoTokenizer.from_pretrained('/home/claude/llama_base')
    ori = 128256
    return model, prj, tok, dict(bot=ori + 1, eot=ori + 2, vocab=ori + 3)


@torch.no_grad()
def run(M, question, override=None, max_new=40, capture_hidden=False):
    model, prj, tok, ids = M
    x = tok(question.strip().replace('  ', ' '), return_tensors='pt')['input_ids']
    x = torch.cat([x, torch.tensor([[ids['bot']]])], 1)
    out = model(input_ids=x, use_cache=True, output_hidden_states=True)
    pkv = out.past_key_values
    h0 = out.hidden_states[-1][:, -1:, :]
    lat = prj(h0)
    lats, hids = [], [h0[0, 0].clone()]
    for i in range(N_LAT):
        if override is not None and i in override:
            lat = override[i].view(1, 1, -1).to(lat.dtype)
        lats.append(lat[0, 0].clone())
        out = model(inputs_embeds=lat, use_cache=True, output_hidden_states=True, past_key_values=pkv)
        pkv = out.past_key_values
        h = out.hidden_states[-1][:, -1:, :]
        hids.append(h[0, 0].clone())
        lat = prj(h)
    emb = model.get_input_embeddings()(torch.tensor([[ids['eot']]]))
    toks = []
    for _ in range(max_new):
        out = model(inputs_embeds=emb, use_cache=True, past_key_values=pkv)
        pkv = out.past_key_values
        nxt = int(out.logits[0, -1, :ids['vocab'] - 1].argmax())
        if nxt == tok.eos_token_id: break
        toks.append(nxt)
        emb = model.get_input_embeddings()(torch.tensor([[nxt]]))
    text = tok.decode(toks)
    return dict(text=text, answer=extract(text), latents=torch.stack(lats), hidden=torch.stack(hids))


def extract(sentence):
    """Exactly zhenyi4/codi test.py extract_answer_number (gsm8k): last number in the output; inf if none."""
    nums = re.findall(r'-?\d+\.?\d*', sentence.replace(',', ''))
    return float(nums[-1]) if nums else float('inf')


@torch.no_grad()
def lens(M, vec, k=5):
    """Exactly CODI probe_latent_token.py: top-k tokens of lm_head(h), h = last-layer hidden state (already final-normed) before prj."""
    model, _, tok, ids = M
    logits = model.lm_head(vec.view(1, -1).to(torch.bfloat16))[0, :ids['vocab'] - 3]
    top = logits.topk(k).indices.tolist()
    return [tok.decode([t]) for t in top]
