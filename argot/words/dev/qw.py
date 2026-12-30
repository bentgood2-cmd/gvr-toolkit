"""Ordinary pretrained language model (no latent-reasoning training). The 'thought' is the residual stream at the end of a sentence."""
import json, random, itertools, functools, torch, numpy as np, warnings, logging, copy
warnings.filterwarnings('ignore'); logging.disable(logging.WARNING)
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(2)
class QW:
    def __init__(s, d='q15'):
        p='/home/claude/w/'+d; s.tok=AutoTokenizer.from_pretrained(p); s.m=AutoModelForCausalLM.from_pretrained(p,dtype=torch.bfloat16).eval(); s.nl=len(s.m.model.layers); s.pre={}
    def ids(s,t): return s.tok(t).input_ids
    @torch.no_grad()
    def prefix(s,text):
        """Cache a shared few-shot prefix; later prompts are its continuations."""
        if text not in s.pre: i=torch.tensor([s.ids(text)]); s.pre[text]=(s.m.model(i,use_cache=True).past_key_values,i.shape[1])
        return s.pre[text]
    @torch.no_grad()
    def go(s,pre,texts,read=None,write=None,cands=None,bs=64):
        """texts continue `pre`. read: (positions list, layers) -> residuals after those layers. write: (positions, layer, vectors). cands: first-token ids to choose between (argmax over all tokens if None)."""
        pc,n0=s.prefix(pre); A=[];R=[]
        for b in range(0,len(texts),bs):
            T=[s.ids(t) for t in texts[b:b+bs]]; k=len(T); w=max(map(len,T)); x=torch.tensor([t+[0]*(w-len(t)) for t in T]); last=torch.tensor([len(t)-1 for t in T]); c=copy.deepcopy(pc); c.batch_repeat_interleave(k); hs=[]; got={}
            if write:
                P,L,V=write; P=torch.tensor(P[b:b+bs]); V=V[b:b+bs]
                def wr(m,i,o):
                    h=o[0] if isinstance(o,tuple) else o; h=h.clone(); h[torch.arange(k),P]=V.to(h.dtype); return (h,)+tuple(o[1:]) if isinstance(o,tuple) else h
                hs.append(s.m.model.layers[L].register_forward_hook(wr))
            if read:
                for l in read[1]: hs.append(s.m.model.layers[l].register_forward_hook(lambda m,i,o,l=l: got.__setitem__(l,(o[0] if isinstance(o,tuple) else o))))
            h=s.m.model(x,past_key_values=c,attention_mask=torch.ones(k,n0+w,dtype=torch.long),position_ids=torch.arange(n0,n0+w)[None].expand(k,-1)).last_hidden_state
            [q.remove() for q in hs]; lg=s.m.lm_head(h[torch.arange(k),last]).float()
            A+=(lg.argmax(-1) if cands is None else torch.tensor(cands)[lg[:,cands].argmax(-1)]).tolist()
            if read: p=torch.tensor(read[0][b:b+bs]); R.append(torch.stack([got[l][torch.arange(k),p].float() for l in read[1]],1))
        return A,(torch.cat(R) if read else None)
