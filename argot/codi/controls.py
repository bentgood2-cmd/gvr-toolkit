"""Same extractor, same settings: (a) GPT-2 before CODI training (CODI's own base weights, LoRA removed), (b) thoughts detached from their source."""
import json, sys
from xc import *; M = load(); R = {}
try: X = extract(M, int(sys.argv[1]), shuffle=True); R['shuffled_thoughts'] = f'ACCEPTED {X.N}'
except Abstain as e: R['shuffled_thoughts'] = f'refused: {e}'
json.dump(R, open(sys.argv[2], 'w'), indent=1); print(R, flush=True)
sd = torch.load('/home/claude/codi_gpt2_ckpt/pytorch_model.bin', map_location='cpu', weights_only=True); P = 'codi.base_model.model.'
M[0].load_state_dict({k[len(P):].replace('.base_layer', ''): v.float() for k, v in sd.items() if k.startswith(P) and 'lora_' not in k}, strict=False)
try: X = extract(M, int(sys.argv[1])); R['before_codi_training'] = f'ACCEPTED {X.N}'
except Abstain as e: R['before_codi_training'] = f'refused: {e}'
json.dump(R, open(sys.argv[2], 'w'), indent=1); print(R, flush=True)
