import sys,time,numpy as np,torch; from invent import *; from board import SQ
z=np.load('/tmp/dev_big.npz'); T=torch.tensor(z['T'].astype(int)); B=(z['B']*z['who'][...,None])[...,SQ]; lp=torch.tensor(np.load('/tmp/P_big.npy')).float(); mode,K,mins,lr=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
if mode=='truth':
    from board import *
    lg=torch.zeros(len(T),K,60)
    for i in range(len(T)):
        for k in range(K):
            for m in legal([int(a) for a in z['B'][i,k]],int(z['who'][i,k])): lg[i,k,TOK[m]-1]=1
torch.manual_seed(0); L=Lang(); opt=torch.optim.Adam(L.parameters(),lr); te=slice(9500,10000); it=0; t0=time.time(); b=B[te][:,:K]; f=b!=0; nx=0
opened=torch.zeros(len(T),K,60,dtype=torch.bool); oh=F.one_hot(T[:,:K]-1,60).bool().cumsum(1)>0
def loss_(i):
    S,A,G=L(T[i,:K]); e=~oh[i]
    if mode=='truth': return F.binary_cross_entropy_with_logits(A[e],lg[i][e]),S,G
    if mode=='kl': p=lp[i,:K].exp(); return -(p*A.log_softmax(-1)).sum(-1).mean(),S,G
    y=lp[i,:K].clamp(-14,0); return F.smooth_l1_loss(A[e],y[e]/3),S,G                      # 'log': predict how much the model likes every open square, dislikes included
while time.time()-t0<mins*60:
    i=torch.randint(0,9500,(256,)); l,S,G=loss_(i); opt.zero_grad(); l.backward(); torch.nn.utils.clip_grad_norm_(L.parameters(),1.); opt.step(); it+=1
    if time.time()-t0>nx:
        nx+=mins*60/8
        with torch.no_grad(): l,S,G=loss_(torch.arange(9500,10000))
        s=np.sign(S[...,:60].numpy()); print(mode,it,int(time.time()-t0),'loss',round(float(l),4),'discs right',(s==b)[f].mean().round(4),'last move',(s==b)[:,-1][f[:,-1]].mean().round(4),'flips',round(float(G.sum(-1).mean()),2),flush=True)
