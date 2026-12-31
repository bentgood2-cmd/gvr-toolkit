import pickle,time,sys; from lend import *; from blur import *; from board import *
G=pickle.load(open('/tmp/own.pkl','rb')); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); V=np.load('/tmp/V.npy'); C=Clean(); N=C.n; M=O('championship_model.pth')
ne=150; te=slice(1500,1500+ne); W=slice(4,54); leg=np.zeros((ne,59,61),bool)
for i in range(ne):
    for k in range(4,54):
        for m in legal(G[1500+i][2][k],G[1500+i][1][k]): leg[i,k,TOK[m]]=1
def rep(nm,X,L):
    with torch.no_grad(): z=M.rest(X,L)[:,W].softmax(-1).numpy()
    l=leg[:,W]; f=z.argmax(-1); print('  ',nm,'illegal favourite',round(float(1-np.take_along_axis(l,f[...,None],-1).mean()),4),'illegal mass',round(float(1-(z*l).sum(-1).mean()),4),flush=True)
for L in (2,3,4,5,6):
    with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],L) for i in range(0,1500,250)]); X=M.upto(T[te],L)
    R=Blur(H[:,W].reshape(-1,512),V[:1500,W].reshape(-1,N),C.sg,0,epochs=6); a=R.read(X[:,W].reshape(-1,512)).argmax(-1).numpy(); print('L',L,'signed parts read right',(a==V[te,W].reshape(-1,N))[:,C.sg].mean().round(3))
    if L==2: rep('as is',X,L)
    for w,nm in ((None,'all parts'),(torch.tensor(C.sg).float(),'colours')):
        for size in (.3,.6,1.):
            Y=X.clone(); Y[:,W]=R.clean(X[:,W].reshape(-1,512),V[te,W].reshape(-1,N),steps=8,size=size,w=w).view(ne,50,512); rep(f'{nm} {size}',Y,L)
