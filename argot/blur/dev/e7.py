import pickle,time; from lend import *; from blur import *; from board import *; from belief import track
G=pickle.load(open('/tmp/own.pkl','rb')); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); V=np.load('/tmp/V.npy'); B=np.load('/tmp/B.npy'); C=Clean(); N=C.n; M=O('championship_model.pth'); W=slice(4,54); n=120; te=slice(1500,1500+n)
Xa=B[:1500,W].reshape(-1,64); va=V[:1500,W].reshape(-1,N); c=np.nan_to_num(np.corrcoef(va.T,np.concatenate([Xa,Xa!=0],1).T)[:N,N:]); inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]
cj={s:int(np.abs(c[:,s]).argmax()) for s in inner}; cj={s:(j,np.sign(c[j,s])) for s,j in cj.items() if abs(c[j,s])>.85}
def colour(v):                                    # share of filled inner discs right, by stretch of the game
    o=[]
    for s,(j,sn) in cj.items(): x=B[te,W][...,s]; lev=(x*sn+1) if C.sg[j] else (x*sn>0)*1; o.append(np.where(x!=0,v[...,j]==lev,np.nan))
    o=np.array(o); return round(float(np.nanmean(o)),3),[round(float(np.nanmean(o[:,:,a:a+10])),3) for a in range(0,50,10)]
prior=np.stack([(va==k).mean(0) for k in range(3)],-1)+1e-3
print('clean model',colour(V[te,W]))
for L in (4,5):
    with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],L)[:,W] for i in range(0,2000,250)])
    R=Blur(H[:1500].reshape(-1,512),va,C.sg,0,epochs=6); r=R.read(H[te].reshape(-1,512)).numpy().reshape(n,50,N,3); print('L',L,'reading alone',colour(r.argmax(-1)),flush=True)
    mv=T[te,W].numpy()
    if L==4: t0=time.time(); print('rules alone',colour(track(C.rules,r,mv,prior=prior,use_read=False).argmax(-1)),time.time()-t0,flush=True)
    for tr in (.3,.6,1.): print('  belief, trust',tr,colour(track(C.rules,r,mv,prior=prior,trust=tr).argmax(-1)),flush=True)
