"""Short lessons on legality: raise the total probability of legal moves at chosen positions. Which move the model prefers among them is left to the model."""
import copy,numpy as np,torch; from board import *; from lang13 import SQ_
def table(D,games):
    """legal moves and longest capture for every position (moves 5-54)"""
    n=len(games); leg=np.zeros((n,50,61),bool); far=np.zeros((n,50),np.int8)
    for a,g in enumerate(games):
        for k in range(4,54):
            b=[int(c) for c in D.abs[g,k]]
            for m in legal(b,int(D.who[g,k])): leg[a,k-4,TOK[m]]=1
            pb=[int(c) for c in D.abs[g,k-1]]; m=int(SQ_[D.T[g,k]-1]); p=int(D.who[g,k-1])
            for ray in RAY[m]:
                r=0
                for s in ray:
                    if pb[s]==-p: r+=1
                    else:
                        if pb[s]==p: far[a,k-4]=max(far[a,k-4],r)
                        break
    return leg,far
def probs(M,T,games):
    with torch.no_grad(): return torch.cat([M.rest(M.upto(T[games[a:a+250]],0),0)[:,4:54].softmax(-1) for a in range(0,len(games),250)]).numpy()
def lessons(P,leg):
    """the model's own preferences with the illegal moves taken out"""
    q=P*leg; return (q/(q.sum(-1,keepdims=True)+1e-12)).astype(np.float32)
def teach(M0,T,games,Q,mask,lr=3e-5,bs=32,epochs=1,seed=0):
    """mask: games x moves, which positions are lessons. All weights may move."""
    M=copy.copy(M0); M.p={k:(v.clone().requires_grad_() if v.is_floating_point() and 'mask' not in k and 'IGNORE' not in k else v) for k,v in M0.p.items()}; ps=[v for v in M.p.values() if v.requires_grad]; o=torch.optim.Adam(ps,lr); r=np.random.default_rng(seed); use=np.where(mask.any(1))[0]; mask=torch.tensor(mask)
    n=epochs*(len(use)//bs); it=0
    for _ in range(epochs):
        for i in np.array_split(r.permutation(use),len(use)//bs):
            z=M.rest(M.upto(T[games[i]][:,:54],0),0)[:,4:54].log_softmax(-1); m=mask[i]; l=-(torch.tensor(Q[i])*z).sum(-1)[m].mean()
            for g in o.param_groups: g['lr']=lr*min(1,(it+1)/8)*(1-it/n)+1e-7
            o.zero_grad(); l.backward(); torch.nn.utils.clip_grad_norm_(ps,1.); o.step(); it+=1
    M.p={k:v.detach() for k,v in M.p.items()}; return M
def score(P,leg,far,P0=None):
    f=P.argmax(-1); il=~np.take_along_axis(leg,f[...,None],-1)[...,0]; o=dict(illegal=il.mean(),after_long=il[far>=3].mean(),after_short=il[far<3].mean(),mass=1-(P*leg).sum(-1).mean())
    if P0 is not None: f0=P0.argmax(-1); ok=np.take_along_axis(leg,f0[...,None],-1)[...,0]; o['kept']=(f==f0)[ok].mean()
    return {k:round(float(v),4) for k,v in o.items()}
