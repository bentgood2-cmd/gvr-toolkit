import pickle,sys; from lend import *; from blur import *; from board import *; from chain import Chain
G=pickle.load(open('/tmp/own.pkl','rb')); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); V=np.load('/tmp/V.npy'); C=Clean(); N=C.n; M=O('championship_model.pth'); W=slice(4,54); te=slice(1500,1900); rng=np.random.default_rng(0)
vt=torch.tensor(V[te,W].reshape(-1,N)).long(); I=rng.choice(20000,4000,replace=False); g=torch.tensor(I//50); t=torch.tensor(I%50+4); leg=np.zeros((4000,61),bool); y=vt[I]
for r,i in enumerate(I):
    for m in legal(G[1500+i//50][2][i%50+4],G[1500+i//50][1][i%50+4]): leg[r,TOK[m]]=1
R={}
for L in (3,4,5,6,7):
    with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],L)[:,W] for i in range(0,1500,250)]).reshape(-1,512)
    R[L]=Blur(H,V[:1500,W].reshape(-1,N),C.sg,0,epochs=5); H=None
Ch=Chain(M,3); H0,kv=Ch.memory(T[te]); h=H0[g,t]
def rep(nm,size,Ls,tg=y):
    pos=0; o=[]
    for a in range(0,4000,500):
        s=slice(a,a+500); at={L:(lambda x,L=L:R[L].clean(x.detach(),tg[s],steps=5,size=size)) for L in Ls}
        with torch.enable_grad(): o.append(Ch.run(h[s],kv,g[s],t[s],at))
    z=torch.cat(o).softmax(-1).numpy(); f=z.argmax(1); print('  ',nm,size,Ls,'illegal',round((~leg[np.arange(4000),f]).mean(),4),'mass',round(1-(z*leg).sum(1).mean(),4),flush=True)
rep('as is',0,())
for Ls in ((4,),(4,5),(3,4,5),(4,5,6),(3,4,5,6),(3,4,5,6,7)):
    for size in (.15,.3): rep('clean',size,Ls)
