"""Merge CODI-GPT2's LoRA into the base weights and save bf16 safetensors + the projection.
Reference: zhenyi4/codi scripts/test_gpt2.sh (lora_r 128, lora_alpha 32, targets c_attn/c_proj/c_fc, use_prj, prj_dim 768).
GPT-2 uses Conv1D (weight stored (in, out)), so PEFT applies the LoRA delta transposed: W += scale * (B @ A).T."""
import json, torch
from safetensors.torch import save_file
sd = torch.load('/home/claude/codi_gpt2_ckpt/pytorch_model.bin', map_location='cpu', weights_only=True)
P = 'codi.base_model.model.'; scale = 32 / 128; out, prj = {}, {}
for k, v in sd.items():
    if k.startswith('prj.'): prj[k[4:]] = v.float().clone(); continue
    if 'lora_' in k: continue
    name = k[len(P):].replace('.base_layer', ''); w = v
    if '.base_layer.weight' in k:
        stem = k.replace('.base_layer.weight', '')
        A = sd[stem + '.lora_A.default.weight'].float(); B = sd[stem + '.lora_B.default.weight'].float()
        d = (B @ A).T
        assert d.shape == w.shape, (k, d.shape, w.shape)
        w = w.float() + scale * d
    out[name] = w.to(torch.bfloat16).contiguous()
print(len(out), 'tensors; lm_head tied to wte:', torch.equal(out['lm_head.weight'], out['transformer.wte.weight']))
save_file(out, 'merged_bf16.safetensors'); torch.save(prj, 'prj.pt')
cfg = json.load(open('/home/claude/gpt2_base/config.json')); cfg['vocab_size'] = 50260; cfg['torch_dtype'] = 'bfloat16'
cfg['tie_word_embeddings'] = bool(torch.equal(out['lm_head.weight'], out['transformer.wte.weight']))
json.dump(cfg, open('config.json', 'w'), indent=1); print('done', cfg['tie_word_embeddings'])
