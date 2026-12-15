"""Merge CODI's LoRA into the base weights (scale alpha/r = 32/128) and save bf16 safetensors + the projection.
Reference: zhenyi4/codi scripts/test_llama1b.sh (lora_r 128, lora_alpha 32, use_prj, prj_dim 2048)."""
import torch, json
from safetensors.torch import save_file
sd = torch.load('/home/claude/codi_ckpt/pytorch_model.bin', map_location='cpu', mmap=True, weights_only=True)
P = 'codi.base_model.model.'
out, prj = {}, {}
scale = 32 / 128
for k, v in sd.items():
    if k.startswith('prj.'):
        prj[k[4:]] = v.float().clone(); continue
    if 'lora_' in k: continue
    name = k[len(P):].replace('.base_layer', '')
    w = v
    if '.base_layer.weight' in k:
        stem = k.replace('.base_layer.weight', '')
        A = sd[stem + '.lora_A.default.weight'].float(); B = sd[stem + '.lora_B.default.weight'].float()
        w = w.float() + scale * (B @ A)
    out[name] = w.to(torch.bfloat16).contiguous()
print(len(out), 'merged tensors;', 'tied equal:', torch.equal(out['lm_head.weight'], out['model.embed_tokens.weight']))
save_file(out, 'merged_bf16.safetensors'); torch.save(prj, 'prj.pt')
cfg = json.load(open('/home/claude/llama_base/config.json')); cfg['vocab_size'] = 128259; cfg['tie_word_embeddings'] = False; cfg['torch_dtype'] = 'bfloat16'
json.dump(cfg, open('config.json', 'w'), indent=1)
print('done')
