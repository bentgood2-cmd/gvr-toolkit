from pt import *; M=LM('codi'); r=random.Random(2); H=M.m.transformer.h
GOOD=' At a stop {x} people join.'; BADS=[' At a stop {x} people get on.',' At a stop {x} people board.',' At a stop {x} people enter.']; OFF=' At a stop {x} people get off.'
def pos(sent,a,x):   # index of last sentence token ('.') in the tokenised prompt
    return len(M.tok(S.format(a=a)+sent.format(x=x)).input_ids)-1
@torch.no_grad()
def resid(sent,p,back):   # residual after every layer, at '.'-back, averaged over problems
    o=[]
    for (a,x),t in zip(p,mk(sent,p)):
        h=M.m.transformer(torch.tensor([M.tok(t).input_ids]),output_hidden_states=True).hidden_states; o.append(torch.stack([z[0,pos(sent,a,x)-back] for z in h[1:-1]]))
    return torch.stack(o).mean(0)
def steer(sent,p,L,back,d):
    """add d after layer L at one position of the question"""
    tx=mk(sent,p); ids=[M.tok(t).input_ids+[M.bot] for t in tx]; w=max(map(len,ids)); P=torch.tensor([w-len(i)+pos(sent,a,x)-back for i,(a,x) in zip(ids,p)])
    def hk(m,i,o):
        h=o[0] if isinstance(o,tuple) else o
        if h.shape[1]!=w: return o
        h=h.clone(); h[torch.arange(len(p)),P]+=d; return (h,)+o[1:] if isinstance(o,tuple) else h
    g=H[L].register_forward_hook(hk); c,mask,h=M.enc(tx); g.remove(); s=M.show(h); A=np.array(p); return round(float((s==A.sum(1)).mean()),2),round(float((s==A[:,0]-A[:,1]).mean()),2)
fit,te=pairs(r,40),pairs(r,40); G={b:resid(GOOD,fit,b) for b in (0,1)}
for s in BADS:
    for b in (0,1):
        B=resid(s,fit,b); print(s,'at','.' if b==0 else 'verb end',{L:steer(s,te,L,b,G[b][L]-B[L]) for L in range(11)},flush=True)
