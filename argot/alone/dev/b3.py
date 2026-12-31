import numpy as np,torch,time; from ogpt import O; from board import *
z=np.load('/tmp/dev_big.npz'); n=4000; T=torch.tensor(z['T'][:n].astype(int)); B=(z['B']*z['who'][...,None])[:n][...,SQ]; M=O('championship_model.pth')
nai=np.zeros((n,59,60),np.int8)
for k in range(59):
    if k: nai[:,k]=-nai[:,k-1]
    nai[np.arange(n),k,z['T'][:n,k]-1]=-1
for L in (2,4,5,6):
    with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],L)[:,4:56] for i in range(0,n,250)]).reshape(-1,512).numpy()
    y=nai[:,4:56].reshape(-1,60).astype(np.float32); b=B[:,4:56].reshape(-1,60); f=b!=0; c=3000*52; mu=H[:c].mean(0); h=H-mu
    # one reader per slot, trained only where the slot is open
    W=np.zeros((512,60)); r=np.zeros_like(y); 
    for s in range(60):
        m=f[:c,s]; hh=h[:c][m]; w=np.linalg.solve(hh.T@hh+300*np.eye(512),hh.T@(y[:c,s][m]-y[:c,s][m].mean())); r[:,s]=h@w+y[:c,s][m].mean()
    g=np.sign(r[c:]); bt=b[c:]; ft=f[c:]; yt=y[c:]; wr=ft&(yt!=bt); ri=ft&(yt==bt)
    print('L',L,'naive right',(yt==bt)[ft].mean().round(3),'reader right',(g==bt)[ft].mean().round(3),'| where naive is wrong',(g==bt)[wr].mean().round(3),'where naive is right',(g==bt)[ri].mean().round(3),'| reader agrees with naive',(g==yt)[ft].mean().round(3),flush=True)
