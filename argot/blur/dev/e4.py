import pickle,time,sys; from lend import *; from blur import *; from board import *
from sklearn.metrics import roc_auc_score as auc
G=pickle.load(open('/tmp/own.pkl','rb')); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); V=np.load('/tmp/V.npy'); B=np.load('/tmp/B.npy'); C=Clean(); N=C.n; M=O('championship_model.pth'); W=slice(4,54); te=slice(1500,2000)
Xa=B[:1500,W].reshape(-1,64); c=np.nan_to_num(np.corrcoef(V[:1500,W].reshape(-1,N).T,np.concatenate([Xa,Xa!=0],1).T)[:N,N:]); inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]
cj={s:int(np.abs(c[:,s]).argmax()) for s in inner}; cj={s:(j,np.sign(c[j,s])) for s,j in cj.items() if abs(c[j,s])>.85}; X=B[te,W].reshape(-1,64); vt=V[te,W].reshape(-1,N); rng=np.random.default_rng(0)
g=torch.arange(500).repeat_interleave(50); t=torch.arange(4,54).repeat(500)
for L in (4,5,6):
    with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],L) for i in range(0,2000,250)])
    A=Ask(M,L); _,kv=A.memory(T[te]); ht=H[te,W].reshape(-1,512); R=Blur(H[:1500,W].reshape(-1,512),V[:1500,W].reshape(-1,N),C.sg,0,epochs=6)
    def out(h,I): 
        with torch.no_grad(): return torch.cat([A.ask(a,kv,g[i],t[i]) for a,i in zip(h.split(500),torch.as_tensor(I).split(500))]).softmax(-1).numpy()
    I=rng.choice(25000,5000,replace=False); leg=np.zeros((5000,61),bool)
    for r,i in enumerate(I):
        for m in legal(G[1500+i//50][2][i%50+4],G[1500+i//50][1][i%50+4]): leg[r,TOK[m]]=1
    def rep(nm,h): z=out(h,I); f=z.argmax(1); il=~leg[np.arange(5000),f]; print('  ',nm,'illegal favourite',round(il.mean(),4),'mass',round(1-(z*leg).sum(1).mean(),4),flush=True); return f,il
    print('L',L); f,il=rep('as is',ht[I])
    for w,wn in ((None,'all'),(torch.tensor(C.sg).float(),'colours')):
        for size in (.2,.35,.5): rep(f'clean {wn} {size}',R.clean(ht[I],vt[I],steps=6,size=size,w=w))
    p=R.read(ht[I]).numpy(); a=p.argmax(-1); hit=n_=ctl=0; dbt=[]
    for r,i in enumerate(I):
        pl=G[1500+i//50][1][i%50+4]; b=[int(q) for q in X[i]]; bb=b[:]; dif=0
        for s,(j,sn) in cj.items():
            if b[s]: 
                if C.sg[j]: z=int((a[r,j]-1)*sn) if a[r,j]!=1 else b[s]
                else: z=int((2*a[r,j]-1)*sn)
                dif+=z!=b[s]; bb[s]=z
        m=SQ[f[r]-1]
        if il[r]:
            n_+=1; hit+=bool(flips(bb,m,1)) if not b[m] else 0; q=[s for s in cj if b[s]]
            for _ in range(10):
                b3=b[:]
                for s in rng.choice(q,min(dif,len(q)),replace=False): b3[s]=-b3[s]
                ctl+=(bool(flips(b3,m,1)) if not b[m] else 0)/10
    print('   illegal favourites',n_,'legal on the believed board',hit/n_,'same number of random wrong discs',ctl/n_,flush=True)
    # the language, run on the belief alone: how sure is it that the favourite is legal?
    sam=np.zeros(5000)
    for k in range(20): u=rng.random((5000,N,1)); s_=(p.cumsum(-1)<u).sum(-1).clip(0,2); sam+=C.rules.answer(s_)[np.arange(5000),f-1]/20
    pf=out(ht[I],I).max(1); print('   catches illegal favourites (AUC): language on the belief',round(auc(il,-sam),3),"| the model's own confidence",round(auc(il,-pf),3),'| both',round(auc(il,-(np.argsort(np.argsort(sam))+np.argsort(np.argsort(pf)))),3),flush=True)
