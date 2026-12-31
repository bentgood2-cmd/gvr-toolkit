import torch,numpy as np; from lm import LM; import stories as W
from collections import Counter
import ctypes,gc
trim=lambda:(gc.collect(),ctypes.CDLL('libc.so.6').malloc_trim(0))      # hand finished batches back, or the weights get paged out
class Reader:
    """the language model turns one sentence at a time into Argot's small language; and, as the rival, keeps its own notes"""
    def __init__(s,M):
        s.M=M; s.head='Each sentence is followed by who moves, and to where.\n\n'+''.join(f'Sentence: {t}\nMoves: {W.write(e)}\n\n' for t,e in W.shots())
        # the rival sees the same twelve sentences, each with rooms before and after
        rng=np.random.default_rng(0); o='Each sentence changes who is where. The rooms after it are written down.\n\n'
        for t,e in W.shots(): st=tuple(int(a) for a in rng.permutation(4)[:3]); o+=f'Before: {s.rooms(st)}\nSentence: {t}\nAfter: {s.rooms(W.run(st,e))}\n\n'
        s.notes=o; s.memo={}
    def rooms(s,st): return ', '.join(f'{W.WHO[i]} in the {W.ROOM[r]}' for i,r in enumerate(st))
    def gen(s,head,tails,n):
        """greedy continuation of head + tail; the head is computed once, the tails are padded between the two and the padding is masked"""
        import copy; t=s.M.t; m=s.M.m; hl=len(t.encode(head)); out=[None]*len(tails)
        if head not in s.memo: s.memo[head]=m(t(head,return_tensors='pt').input_ids,use_cache=True).past_key_values
        ids=[t.encode(x) for x in tails]; order=sorted(range(len(ids)),key=lambda i:len(ids[i]))
        for a in range(0,len(order),16):
            c=y=None; trim(); j=order[a:a+16]; L=max(len(ids[i]) for i in j); c=copy.deepcopy(s.memo[head]); c.batch_repeat_interleave(len(j)); pad=torch.tensor([L-len(ids[i]) for i in j])
            x=torch.tensor([[t.eos_token_id]*(L-len(ids[i]))+ids[i] for i in j]); mask=torch.cat([torch.ones(len(j),hl,dtype=torch.long),(torch.arange(L)[None]>=pad[:,None]).long()],1); pos=(hl+torch.arange(L)[None]-pad[:,None]).clamp(min=0); G=[]
            for q in range(n):
                y=m(x,past_key_values=c,attention_mask=mask,position_ids=pos,use_cache=True,logits_to_keep=1); c=y.past_key_values; x=y.logits[:,-1:].argmax(-1); G.append(x); mask=torch.cat([mask,torch.ones(len(j),1,dtype=torch.long)],1); pos=pos[:,-1:]+1
                if q>1 and all('\n' in t.decode(r) for r in torch.cat(G,1)): break
            for k,r in zip(j,torch.cat(G,1)): out[k]=t.decode(r).split('\n')[0]
        return out
    def moves(s,sents): u=sorted(set(sents)); g=dict(zip(u,s.gen(s.head,[f'Sentence: {x}\nMoves:' for x in u],26))); return [(W.parse(g[x]),g[x]) for x in sents]
    def update(s,states,sents):
        """the rival's own notes. The form is fixed (each person, then one of the four rooms), so that it cannot fail on formatting"""
        import copy; t=s.M.t; m=s.M.m; hd=s.notes; hl=len(t.encode(hd)); out=np.zeros((len(sents),3),int)
        if hd not in s.memo: s.memo[hd]=m(t(hd,return_tensors='pt').input_ids,use_cache=True).past_key_values
        first=[t.encode(f'Before: {s.rooms(a)}\nSentence: {b}\nAfter: {W.WHO[0]} in the') for a,b in zip(states,sents)]; order=sorted(range(len(first)),key=lambda i:len(first[i])); nxt=[t.encode(f', {w} in the') for w in W.WHO[1:]]
        for a in range(0,len(order),16):
            c=y=None; trim(); j=order[a:a+16]; L=max(len(first[i]) for i in j); c=copy.deepcopy(s.memo[hd]); c.batch_repeat_interleave(len(j)); pad=torch.tensor([L-len(first[i]) for i in j]); x=torch.tensor([[t.eos_token_id]*(L-len(first[i]))+first[i] for i in j]); mask=torch.cat([torch.ones(len(j),hl,dtype=torch.long),(torch.arange(L)[None]>=pad[:,None]).long()],1); pos=(hl+torch.arange(L)[None]-pad[:,None]).clamp(min=0)
            for p in range(3):
                y=m(x,past_key_values=c,attention_mask=mask,position_ids=pos,use_cache=True,logits_to_keep=1); c=y.past_key_values; r=y.logits[:,-1][:,s.M.room].argmax(-1); out[j,p]=r.numpy()
                if p<2: n=nxt[p]; x=torch.cat([s.M.room[r][:,None],torch.tensor(n)[None].expand(len(j),-1)],1); mask=torch.cat([mask,torch.ones(len(j),x.shape[1],dtype=torch.long)],1); pos=pos[:,-1:]+1+torch.arange(x.shape[1])[None]
        return [tuple(int(v) for v in o) for o in out]
