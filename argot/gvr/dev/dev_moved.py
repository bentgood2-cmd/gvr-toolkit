    def moved(s,sents,k=4):
        """a different question about the same sentence: did this person move? Probability of yes for each person, averaged over renamings"""
        import copy; t=s.M.t; m=s.M.m; hd='Did the person end up in a different room?\n\n'+''.join(f'Sentence: {x}\n'+''.join(f'{W.WHO[p]}: {"yes" if p in [a for a,_ in e] else "no"}\n' for p in range(3))+'\n' for x,e in W.shots()); yn=[t.encode(' yes')[0],t.encode(' no')[0]]; hl=len(t.encode(hd))
        if hd not in s.memo: s.memo[hd]=m(t(hd,return_tensors='pt').input_ids,use_cache=True).past_key_values
        J=[(i,q,p) for i in range(len(sents)) for q in range(k) for p in range(3)]; first=[t.encode(f'Sentence: {rename(sents[i],*s.ren[q])}\n{W.WHO[s.ren[q][0][p]]}:') for i,q,p in J]; o=np.zeros((len(sents),3)); order=sorted(range(len(J)),key=lambda i:len(first[i]))
        for a in range(0,len(order),24):
            c=y=None; trim(); j=order[a:a+24]; L=max(len(first[i]) for i in j); c=copy.deepcopy(s.memo[hd]); c.batch_repeat_interleave(len(j)); pad=torch.tensor([L-len(first[i]) for i in j]); x=torch.tensor([[t.eos_token_id]*(L-len(first[i]))+first[i] for i in j]); mask=torch.cat([torch.ones(len(j),hl,dtype=torch.long),(torch.arange(L)[None]>=pad[:,None]).long()],1); pos=(hl+torch.arange(L)[None]-pad[:,None]).clamp(min=0)
            y=m(x,past_key_values=c,attention_mask=mask,position_ids=pos,use_cache=True,logits_to_keep=1); g=y.logits[:,-1][:,yn].float().softmax(-1)[:,0].numpy()
            for i,v in zip(j,g): o[J[i][0],J[i][2]]+=v/k
        return o
