"""Round 12. python3 r12.py GAMES.pkl OUT. Reading and cleaning a blurry model with a borrowed language. The board is used only for SCORING."""
import sys,json,time,pickle; from lend import *; from blur import *; from belief import track; from chain import Chain; from board import *
from sklearn.metrics import roc_auc_score as auc
G=pickle.load(open(sys.argv[1],'rb')); out=sys.argv[2]; O_={}; t0=time.time(); NL,NT=1500,300; TR=.3; DEP=(4,5,6); SIZE=.15
def say(k,v): O_[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(O_,open(out,'w'),indent=1,default=float)
seen={tuple(g[0]) for g in G[:NL]}; te=[i for i in range(NL,len(G)) if tuple(G[i][0]) not in seen][:NT]; say('test_games',len(te))
T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); C=Clean(); N=C.n; M=O('championship_model.pth'); W=slice(4,54); Vl=C.parts(T[:NL])[:,W].reshape(-1,N); Vt=C.parts(T[te])[:,W]
R={}; prior=np.stack([(Vl==k).mean(0) for k in range(3)],-1)+1e-3
for L in DEP:
    with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],L)[:,W] for i in range(0,NL,250)]).reshape(-1,512)
    R[L]=Blur(H,Vl,C.sg,0,epochs=6); H=None
with torch.no_grad(): Ht=M.upto(T[te],4)[:,W].reshape(-1,512)
read=R[4].read(Ht).numpy().reshape(NT,50,N,3); mv=T[te][:,W].numpy(); bel=track(C.rules,read,mv,prior=prior,trust=TR); alone=track(C.rules,read,mv,prior=prior,use_read=False); say('belief_ready',True)
# ---- SCORING: the board
Bl=np.array([[np.array(b)*p for b,p in zip(a[2],a[1])] for a in G[:NL]])[:,W].reshape(-1,64); B=np.array([[np.array(b)*p for b,p in zip(G[i][2],G[i][1])] for i in te])[:,W]
c=np.nan_to_num(np.corrcoef(Vl.T,np.concatenate([Bl,Bl!=0],1).T)[:N,N:]); inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]; cj={s:int(np.abs(c[:,s]).argmax()) for s in inner}; cj={s:(j,np.sign(c[j,s])) for s,j in cj.items() if abs(c[j,s])>.85}; say('colours_scored',len(cj))
def colour(p):
    v=p.argmax(-1) if p.ndim==4 else p; o=np.array([np.where(B[...,s]!=0,v[...,j]==((B[...,s]*sn+1) if C.sg[j] else (B[...,s]*sn>0)*1),np.nan) for s,(j,sn) in cj.items()]); return float(np.nanmean(o)),[round(float(np.nanmean(o[:,:,a:a+10])),3) for a in range(0,50,10)]
for nm,p in (('clean_model',Vt),('reading_alone',read),('rules_alone',alone),('belief',bel)): say('discs_right_'+nm,colour(p))
def calib(p):
    ok=[];cf=[]
    for s,(j,sn) in cj.items(): x=B[...,s]; f=x!=0; lev=(x*sn+1) if C.sg[j] else (x*sn>0)*1; ok.append((p[...,j,:].argmax(-1)==lev)[f]); cf.append(p[...,j,:].max(-1)[f])
    ok=np.concatenate(ok); cf=np.concatenate(cf); q=np.digitize(cf,np.arange(.5,1,.1)); return float(sum((q==k).mean()*abs(cf[q==k].mean()-ok[q==k].mean()) for k in np.unique(q))),[(round(float(cf[q==k].mean()),3),round(float(ok[q==k].mean()),3),int((q==k).sum())) for k in np.unique(q)]
say('calibration_reading',calib(read)); say('calibration_belief',calib(bel))
# ---- cleaning: legal moves
leg=np.zeros((NT,50,61),bool)
for a,i in enumerate(te):
    for k in range(50):
        for m in legal(G[i][2][k+4],G[i][1][k+4]): leg[a,k,TOK[m]]=1
leg=leg.reshape(-1,61); g=torch.arange(NT).repeat_interleave(50); t=torch.arange(4,54).repeat(NT); Ch=Chain(M,4); H0,kv=Ch.memory(T[te]); h=H0[g,t]; ar=np.arange(len(leg))
def clean_run(target,weight,rand=False):
    o=[]; tg=None if target is None else torch.tensor(target.reshape(-1,N)).long(); w=None if weight is None else torch.tensor(weight.reshape(-1,N),dtype=torch.float32); gen=torch.Generator().manual_seed(1)
    for i in ar.reshape(-1,500):
        def f(x,L):
            z=R[L].clean(x,tg[i],steps=5,size=SIZE,w=None if w is None else w[i])
            if rand: u=torch.randn(z.shape,generator=gen)*R[L].sd; return x+u/u.norm(dim=1,keepdim=True)*(z-x).norm(dim=1,keepdim=True)
            return z
        o.append(Ch.run(h[i],kv,g[i],t[i],{} if tg is None else {L:(lambda x,L=L:f(x,L)) for L in DEP}))
    z=torch.cat(o).softmax(-1).numpy(); f_=z.argmax(1); il=~leg[ar,f_]; return z,f_,il,dict(illegal_favourite=float(il.mean()),count=int(il.sum()),illegal_mass=float(1-(z*leg).sum(1).mean()))
z,fav,il,d=clean_run(None,None); say('as_is',d)

def show(nm,f2):
    il2=~leg[ar,f2]; print('  ',nm,'illegal',round(float(il2.mean()),4),'legal favourites kept',round(float((f2==fav)[~il].mean()),3),flush=True)
bf=bel.reshape(-1,N,3); rs=np.random.default_rng(1); q=np.zeros((len(ar),60))
for _ in range(20): u=rs.random((len(ar),N,1)); q+=C.rules.answer((bf.cumsum(-1)<u).sum(-1).clip(0,2))/20
rf=read.reshape(-1,N,3); q2=np.zeros((len(ar),60))
for _ in range(20): u=rs.random((len(ar),N,1)); q2+=C.rules.answer((rf.cumsum(-1)<u).sum(-1).clip(0,2))/20
for e in (.02,.05,.1,.2,.4): show(f'second opinion, floor {e}',(z[:,1:]*(q+e)).argmax(1)+1)
for e in (.1,.2): show(f'  from reading alone {e}',(z[:,1:]*(q2+e)).argmax(1)+1); show(f'  other game {e}',(z[:,1:]*(np.roll(q,50,0)+e)).argmax(1)+1)
qc=C.rules.answer(Vt.reshape(-1,N)); show('  from clean model .1',(z[:,1:]*(qc+.1)).argmax(1)+1)
bt=bel.argmax(-1); cf=bel.max(-1)
for size in (.07,.1,.15):
    for dep in ((4,),(4,5)):
        SIZE=size; DEP=dep
        for nm,w in (('conf',np.clip(cf*2-1,0,1)),('sure>.9',(cf>.9)*1.),('conf, colours',np.clip(cf*2-1,0,1)*C.sg)): show(f'clean {size} {dep} {nm}',clean_run(bt,w)[1])
