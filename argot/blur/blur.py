"""Reading a blurry model with a borrowed language: every part gets a confidence. Teacher labels are the clean model's parts; no board."""
import numpy as np, torch, torch.nn.functional as F
class Blur:
    def __init__(s,H,V,sg,hid=0,epochs=12,seed=0,val=.1):
        torch.manual_seed(seed); H=torch.as_tensor(H); V=torch.as_tensor(V).long(); s.mu=H.mean(0); s.sd=H.std(0); s.sg=torch.as_tensor(sg); n=V.shape[1]
        s.net=torch.nn.Linear(512,n*3) if not hid else torch.nn.Sequential(torch.nn.Linear(512,hid),torch.nn.ReLU(),torch.nn.Linear(hid,n*3)); s.n=n; s.T=torch.ones(n)
        s.mask=torch.zeros(n,3); s.mask[~s.sg,2]=-1e4; k=int(len(H)*(1-val)); o=torch.optim.AdamW(s.net.parameters(),2e-3,weight_decay=.01); sch=torch.optim.lr_scheduler.CosineAnnealingLR(o,epochs*(k//512+1))
        for _ in range(epochs):
            for i in torch.randperm(k).split(512): l=F.cross_entropy(s.logits(H[i]).reshape(-1,3),V[i].reshape(-1)); o.zero_grad(); l.backward(); o.step(); sch.step()
        for q in s.net.parameters(): q.requires_grad_(False)
        lo=s.logits(H[k:]); y=V[k:]; best=torch.full((n,),1e9)             # one temperature per part, from held-out games, so that confidences mean what they say
        for t in np.geomspace(.5,4,25):
            e=F.cross_entropy((lo/t).reshape(-1,3),y.reshape(-1),reduction='none').view(-1,n).mean(0); b=e<best; best[b]=e[b]; s.T[b]=float(t)
    def logits(s,h): return s.net((h-s.mu)/s.sd).view(-1,s.n,3)+s.mask
    def read(s,h): return (s.logits(torch.as_tensor(h))/s.T[:,None]).softmax(-1)
    def clean(s,h,v,steps=20,size=.5,w=None):
        """Move thoughts h until the reader agrees with parts v. size: largest move, as a share of the thought's own spread."""
        h0=h; d=torch.zeros_like(h); v=torch.as_tensor(v).long(); cap=size*s.sd.norm()
        for k in range(steps):
            x=(h0+d).detach().requires_grad_()
            with torch.enable_grad():
                l=F.cross_entropy(s.logits(x).reshape(-1,3),v.reshape(-1),reduction='none').view(-1,s.n); l=(l if w is None else l*w).sum(); g,=torch.autograd.grad(l,x)
            g=g*s.sd**2; d=d-g/(g.norm(dim=1,keepdim=True)+1e-9)*cap/steps*2; nn=d.norm(dim=1,keepdim=True); d=d*(cap/nn).clamp(max=1)
        return h0+d
