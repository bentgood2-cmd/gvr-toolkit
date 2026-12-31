import pickle,time,sys; from lend import *; from blur import *; from board import *
G=pickle.load(open('/tmp/own.pkl','rb')); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); V=np.load('/tmp/V.npy'); B=np.load('/tmp/B.npy'); C=Clean(); N=C.n; M=O('championship_model.pth')
tr=slice(0,1500); te=slice(1500,2000); W=slice(4,54); yt=V[te,W].reshape(-1,N); X=B[te,W].reshape(-1,64); Fi=(X!=0)*1
c=np.nan_to_num(np.corrcoef(V[tr,W].reshape(-1,N).T,np.concatenate([B[tr,W].reshape(-1,64),(B[tr,W].reshape(-1,64)!=0)],1).T)[:N,N:]); inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]
cj={s:(int(np.abs(c[:,s]).argmax()),np.sign(c[np.abs(c[:,s]).argmax(),s])) for s in inner}; cj={s:a for s,a in cj.items() if np.abs(c[a[0],s])>.85}; print('colour parts usable',len(cj))
for L in (4,5):
    with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],L) for i in range(0,2000,250)])
    A=Ask(M,L); Hs,kv=A.memory(T[te]); ht=H[te,W].reshape(-1,512); g=torch.arange(500).repeat_interleave(50); t=torch.arange(4,54).repeat(500)
    leg=np.zeros((25000,61),bool)
    for i in range(25000):
        gm=G[1500+i//50]
        for m in legal(gm[2][i%50+4],gm[1][i%50+4]): leg[i,TOK[m]]=1
    def play_(h,idx=slice(None)):
        with torch.no_grad(): return torch.cat([A.ask(a,kv,b,c_) for a,b,c_ in zip(h.split(500),g[idx].split(500),t[idx].split(500))]).softmax(-1).numpy()
    base=play_(ht); fav=base.argmax(1); bad=~leg[np.arange(25000),fav]; print('L',L,'favourite illegal',bad.mean(),'mass illegal',1-(base*leg).sum(1).mean())
    for hid in (0,1024):
        R=Blur(H[tr,W].reshape(-1,512),V[tr,W].reshape(-1,N),C.sg,hid); p=R.read(ht).numpy(); a=p.argmax(-1)
        ok=[];cf=[]
        for s,(j,sn) in cj.items():
            f=X[:,s]!=0; lev=(X[:,s]*sn+1) if C.sg[j] else (X[:,s]*sn>0)*1; ok.append((a[:,j]==lev)[f]); cf.append(p[:,j].max(-1)[f])
        ok=np.concatenate(ok); cf=np.concatenate(cf); q=np.digitize(cf,[.6,.7,.8,.9,.97]); print(' hid',hid,'colour right on filled',ok.mean(),'calibration',[(round(cf[q==k].mean(),2),round(ok[q==k].mean(),2),int((q==k).sum())) for k in range(6)])
        sub=np.random.default_rng(0).choice(25000,6000,replace=False); subt=torch.tensor(sub)
        def report(nm,h): z=play_(h,subt); fv=z.argmax(1); print('   ',nm,'favourite illegal',round(float((~leg[sub,fv]).mean()),4),'mass illegal',round(float(1-(z*leg[sub]).sum(1).mean()),4),flush=True)
        report('as is',ht[sub]); perm=np.random.default_rng(1).permutation(len(sub))
        mis=yt[sub].copy(); 
        for k in range(50): i=np.where(sub%50==k)[0]; mis[i]=yt[sub][np.random.default_rng(k).permutation(i)]
        for size in (.25,.5,1.):
            hc=R.clean(ht[sub],yt[sub],size=size); report(f'cleaned {size}',hc)
            d=hc-ht[sub]; rnd=torch.randn_like(d)*R.sd; rnd=rnd/rnd.norm(dim=1,keepdim=True)*d.norm(dim=1,keepdim=True); 
            if size==.5: report('random same size',ht[sub]+rnd); report('cleaned with another position',R.clean(ht[sub],mis,size=size))
