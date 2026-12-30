import json, sys; from xc4 import *; from lm import C; R = {}; S = int(sys.argv[1])
def t(k, f):
    try: X = f(); R[k] = f'ACCEPTED {X.N}'
    except Abstain as e: R[k] = f'refused: {e}'
    json.dump(R, open(sys.argv[2], 'w'), indent=1); print(k, R[k], flush=True)
for n in ('coconut', 'codi'): M = LM(n); t(n + ' shuffled thoughts', lambda: extract(M, S, shuffle=True, say=lambda *a: None))
sd = torch.load(C + 'codi_gpt2_ckpt/pytorch_model.bin', map_location='cpu', weights_only=True); P = 'codi.base_model.model.'
M = LM('codi'); M.m.load_state_dict({k[len(P):].replace('.base_layer', ''): v.float() for k, v in sd.items() if k.startswith(P) and 'lora_' not in k}, strict=False); t('codi before latent training', lambda: extract(M, S, say=lambda *a: None))
