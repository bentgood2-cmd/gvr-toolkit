"""A general-purpose language model, asked where people are in short stories. Only its answers among the rooms are used."""
import torch,numpy as np; from transformers import AutoTokenizer,AutoModelForCausalLM; from stories import ROOM
torch.set_num_threads(2); torch.set_grad_enabled(False)
class LM:
    def __init__(s,p='/home/claude/qwen15',dtype=torch.bfloat16):
        s.t=AutoTokenizer.from_pretrained(p); s.m=AutoModelForCausalLM.from_pretrained(p,dtype=dtype).eval(); r=[s.t.encode(' '+a) for a in ROOM]; assert all(len(a)==1 for a in r); s.room=torch.tensor([a[0] for a in r]); s.t.padding_side='left'; s.t.pad_token=s.t.eos_token
    def ask(s,texts,bs=24):
        """log-probabilities of the rooms as the next word"""
        o=torch.zeros(len(texts),len(ROOM)); ix=np.argsort([len(t) for t in texts],kind='stable')
        for i in range(0,len(ix),bs):
            j=ix[i:i+bs]; e=s.t([texts[k] for k in j],return_tensors='pt',padding=True); o[j]=s.m(**e,logits_to_keep=1).logits[:,-1].float().log_softmax(-1)[:,s.room]
        return o.numpy()
