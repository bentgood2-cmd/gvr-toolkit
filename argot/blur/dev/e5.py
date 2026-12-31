"""Cleaning with the direction in which the model itself writes each part: thought ~ U . belief. Correction = a U (right - believed)."""
import pickle,sys; from lend import *; from blur import *; from board import *
G=pickle.load(open('/tmp/own.pkl','rb')); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); V=np.load('/tmp/V.npy'); C=Clean(); N=C.n; M=O('championship_model.pth'); W=slice(4,54); te=slice(1500,2000); rng=np.random.default_rng(0)
g=torch.arange(500).repeat_interleave(50); t=torch.arange(4,54).repeat(500); vt=V[te,W].reshape(-1,N); I=rng.choice(25000,5000,replace=False); leg=np.zeros((5000,61),bool)
for r,i in enumerate(I):
    for m in legal(G[1500+i//50][2][i%50+4],G[1500+i//50][1][i%50+4]): leg[r,TOK[m]]=1
hot=lambda v:np.concatenate([(v==k) for k in range(3)],-1).astype(np.float32)
for L in (3,4,5,6):
    with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],L) for i in range(0,1500,250)])[:,W].reshape(-1,512); Hs=M.upto(T[te],L); 
    A=Ask(M,L); _,kv=A.memory(T[te]); ht=Hs[:,W].reshape(-1,512); Hs=None; va=V[:1500,W].reshape(-1,N); R=Blur(H,va,C.sg,0,epochs=6); bel=lambda h:np.concatenate([R.read(h)[...,k].numpy() for k in range(3)],-1)
    P=bel(H); mu=P.mean(0); Z=P-mu; U=np.linalg.solve(Z.T@Z+1e-3*len(Z)*np.eye(3*N,dtype=np.float32),Z.T@(H.numpy()-H.numpy().mean(0))); P=Z=None
    d=torch.tensor((hot(vt[I])-bel(ht[I]))@U,dtype=torch.float32); k=torch.tensor(np.tile(C.sg,3)); dc=torch.tensor(((hot(vt[I])-bel(ht[I]))*k.numpy())@U,dtype=torch.float32)
    def rep(nm,h):
        with torch.no_grad(): z=torch.cat([A.ask(a,kv,g[i],t[i]) for a,i in zip(h.split(500),torch.as_tensor(I).split(500))]).softmax(-1).numpy()
        f=z.argmax(1); print('  ',nm,round((~leg[np.arange(5000),f]).mean(),4),'mass',round(1-(z*leg).sum(1).mean(),4),flush=True)
    print('L',L); rep('as is',ht[I])
    for a in (.5,1,1.5,2.5): rep(f'all x{a}',ht[I]+a*d); rep(f'colours x{a}',ht[I]+a*dc)
