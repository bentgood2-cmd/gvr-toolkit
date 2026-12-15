"""CODI-GPT2 on CPU with the same interface as codi_model.py (load, extract, lens, N_LAT), so the frozen audit code runs unchanged
when this module is installed as `codi_model` (see run_gpt2.py). Inference as zhenyi4/codi test.py with scripts/test_gpt2.sh:
greedy, 6 latent iterations, use_prj (dim 768, LayerNorm), remove_eos: question tokens + <bot>, latents fed back through prj, <eot>."""
import json, re, torch, torch.nn as nn
from transformers import GPT2Config, GPT2LMHeadModel, GPT2Tokenizer
from safetensors.torch import load_file

HERE = '/home/claude/codi_gpt2'
torch.set_num_threads(2)
N_LAT = 6


def load():
    cfg = GPT2Config.from_dict(json.load(open(f'{HERE}/config.json')))
    model = GPT2LMHeadModel(cfg)
    sd = load_file(f'{HERE}/merged_bf16.safetensors')
    missing, unexpected = model.load_state_dict(sd, strict=False)
    missing = [m for m in missing if not m.endswith('attn.bias') and not m.endswith('attn.masked_bias')]
    assert not missing and not unexpected, (missing, unexpected)
    model = model.to(torch.bfloat16).eval()
    prj = nn.Sequential(nn.Dropout(0.0), nn.Linear(768, 768), nn.GELU(), nn.Linear(768, 768))
    prj.add_module('ln', nn.LayerNorm(768))
    prj.load_state_dict(torch.load(f'{HERE}/prj.pt')); prj = prj.to(torch.bfloat16).eval()
    tok = GPT2Tokenizer.from_pretrained('/home/claude/gpt2_base')        # CODI uses use_fast=False
    ori = 50257
    return model, prj, tok, dict(bot=ori + 1, eot=ori + 2, vocab=ori + 3)


def extract(sentence):
    """zhenyi4/codi test.py extract_answer_number (gsm8k): last number in the output; inf if none."""
    nums = re.findall(r'-?\d+\.?\d*', sentence.replace(',', ''))
    return float(nums[-1]) if nums else float('inf')


@torch.no_grad()
def lens(M, vec, k=5):
    """CODI probe_latent_token.py: top-k tokens of lm_head(h), h = last-layer hidden state (after ln_f) before prj."""
    model, _, tok, ids = M
    logits = model.lm_head(vec.view(1, -1).to(torch.bfloat16))[0, :ids['vocab'] - 3]
    return [tok.decode([t]) for t in logits.topk(k).indices.tolist()]
