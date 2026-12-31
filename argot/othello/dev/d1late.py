import sys,time,numpy as np,torch
from cons import *
L=int(sys.argv[1]); M=O(); A=Ask(M,L); G,T=games(1500,1); t0=time.time()
H,kv=A.memory(T)
g=torch.arange(5).repeat_interleave(20); t=torch.arange(20,40).repeat(5)
print('same as full model:',float((A.ask(H[g,t],kv,g,t)-M.rest(H[:5],L)[g,t]).abs().max()))
rng=np.random.default_rng(5); Gr=[]; meta=[]
for it in range(700):
    g=torch.tensor(rng.integers(1500,size=256)); t=torch.tensor(rng.integers(30,56,size=256)); x=torch.tensor(rng.integers(1,61,size=256))
    h=H[g,t].clone().requires_grad_(); o=A.ask(h,kv,g,t); o=o-o.mean(-1,keepdim=True)
    d,=torch.autograd.grad(o[torch.arange(256),x].sum(),h); Gr.append(d.numpy()); meta+=list(zip(g.tolist(),t.tolist(),x.tolist()))
Gr=np.concatenate(Gr); print(Gr.shape,'secs',time.time()-t0)
np.savez(f'/tmp/late{L}.npz',Gr=Gr,meta=np.array(meta),H=H[:400].numpy())
s=np.linalg.svd(Gr/np.linalg.norm(Gr,axis=1,keepdims=True),compute_uv=False)**2; c=s.cumsum()/s.sum(); print('dims for 50/80/90/95%:',[int((c<q).sum())+1 for q in(.5,.8,.9,.95)])
