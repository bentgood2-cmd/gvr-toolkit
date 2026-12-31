import sys,time,numpy as np,torch; from invent import *; from ogpt import O; from board import SQ
z=np.load('/tmp/dev_big.npz'); T=torch.tensor(z['T'].astype(int)); B=z['B']*z['who'][...,None]; M=O('championship_model.pth'); t0=time.time()
import os
if not os.path.exists('/tmp/P_big.npy'):
    with torch.no_grad(): P=torch.cat([M.rest(M.upto(T[i:i+250],0),0)[...,1:].log_softmax(-1) for i in range(0,len(T),250)]); np.save('/tmp/P_big.npy',P.half().numpy())
P=torch.tensor(np.load('/tmp/P_big.npy')).float().exp(); print('answers',time.time()-t0,flush=True)
torch.manual_seed(0); L=Lang(); opt=torch.optim.Adam(L.parameters(),2e-3); N=9500; te=slice(9500,9700); slots=SQ+[27,28,35,36]; mins=float(sys.argv[1]); it=0; ent=-(P[te]*P[te].clamp_min(1e-9).log()).sum(-1).mean()
def score():
    with torch.no_grad(): S,A,G=L(T[te])
    kl=float((-(P[te]*A.log_softmax(-1)).sum(-1)).mean()-ent); b=B[te][...,SQ]; f=b!=0; s=S[...,:60].numpy(); ok=(np.sign(s)==b)[f].mean(); prev=[(np.sign(s[:,a:a+10])==b[:,a:a+10])[f[:,a:a+10]].mean().round(3) for a in range(4,54,10)]
    return round(kl,3),round(ok,4),prev,round(float(G.mean()*64),2),round(float(S.abs()[...,:60][torch.tensor(f)].mean()),2)
t0=time.time()
while time.time()-t0<mins*60:
    i=torch.randint(0,N,(128,)); K=min(59,12+it//40); S,A,G=L(T[i,:K]); l=-(P[i,:K]*A.log_softmax(-1)).sum(-1).mean(); loss=l+.002*G.sum(-1).mean()
    opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(L.parameters(),1.); opt.step(); it+=1
    if it%200==0: print(it,int(time.time()-t0),'len',K,score(),flush=True); torch.save(L.state_dict(),'/tmp/L.pt')
