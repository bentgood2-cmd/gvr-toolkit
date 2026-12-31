"""Round 12. python3 r12.py GAMES.pkl OUT. Reading and cleaning a blurry model with a borrowed language. The board is used only for SCORING."""
import sys,json,time,pickle; from lend import *; from blur import *; from belief import track; from chain import Chain; from board import *
from sklearn.metrics import roc_auc_score as auc
G=pickle.load(open(sys.argv[1],'rb')); out=sys.argv[2]; O_={}; t0=time.time(); NL,NT=1500,300; TR=.3; DEP=(4,5); SIZE=.1; FLOOR=.05
def say(k,v): O_[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(O_,open(out,'w'),indent=1,default=float)
seen={tuple(g[0]) for g in G[:NL]}
if len(sys.argv)>3: seen|={tuple(g[0]) for g in pickle.load(open(sys.argv[3],'rb'))}      # development games are not scored
te=[i for i in range(NL,len(G)) if tuple(G[i][0]) not in seen][:NT]; say('test_games',len(te))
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
# told probe: a small network that is given the true board, same thoughts, same games
with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],4)[:,W] for i in range(0,NL,250)]).reshape(-1,512)
ss=list(cj); y=torch.tensor(Bl[:,ss]+1); mu,sd=H.mean(0),H.std(0); torch.manual_seed(0); net=torch.nn.Sequential(torch.nn.Linear(512,768),torch.nn.ReLU(),torch.nn.Linear(768,len(ss)*3)); o=torch.optim.AdamW(net.parameters(),1e-3,weight_decay=.01)
for _ in range(8):
    for i in torch.randperm(len(H)).split(512): l=F.cross_entropy(net((H[i]-mu)/sd).view(-1,3),y[i].reshape(-1)); o.zero_grad(); l.backward(); o.step()
with torch.no_grad(): p=net((Ht-mu)/sd).view(-1,len(ss),3).argmax(-1).numpy()
yb=B.reshape(-1,64)[:,ss]; say('discs_right_told_probe',float((p==yb+1)[yb!=0].mean())); H=None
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
bt,bw=bel.argmax(-1),np.clip(bel.max(-1)*2-1,0,1)*C.sg
z2,f2,il2,d=clean_run(bt,bw); say('self_cleaned',d); say('fixed_broken',(int((il&~il2).sum()),int((~il&il2).sum())))
per=np.array([(il.reshape(NT,50)[r].sum(),il2.reshape(NT,50)[r].sum()) for r in range(NT)]); rs=np.random.default_rng(0); bo=[1-(lambda q:q[1]/q[0])(per[rs.integers(NT,size=NT)].sum(0)) for _ in range(2000)]; say('share_removed',(1-il2.sum()/il.sum(),float(np.quantile(bo,.025)),float(np.quantile(bo,.975))))
kl=lambda a,b:float((a*(np.log(a+1e-9)-np.log(b+1e-9))).sum(1).mean()); both=~il&~il2; say('same_favourite_when_it_was_legal',float((fav==f2)[~il].mean()))
say('random_same_size',clean_run(bt,bw,True)[3]); say('other_games_belief',clean_run(np.roll(bt,1,0),np.roll(bw,1,0))[3])
ra,rw=read.argmax(-1),np.clip(read.max(-1)*2-1,0,1)*C.sg; say('own_reading_only',clean_run(ra,rw)[3]); say('clean_model_as_teacher',clean_run(Vt,np.ones(Vt.shape)*C.sg)[3])
# ---- second opinion: the model's own scores, weighed by what the language allows on the belief. No board, no clean model.
def opinion(p):
    rs=np.random.default_rng(1); f=p.reshape(-1,N,3); q=np.zeros((len(ar),60))
    for _ in range(20): u=rs.random((len(ar),N,1)); q+=C.rules.answer((f.cumsum(-1)<u).sum(-1).clip(0,2))/20
    return q
def second(nm,q):
    f=(z[:,1:]*(q+FLOOR)).argmax(1)+1; j=~leg[ar,f]; r=j.reshape(NT,50).sum(1); r0=il.reshape(NT,50).sum(1); rs=np.random.default_rng(0); bo=[(lambda k:1-r[k].sum()/r0[k].sum())(rs.integers(NT,size=NT)) for _ in range(2000)]
    say('second_'+nm,dict(illegal_favourite=float(j.mean()),removed=float(1-j.sum()/il.sum()),lo=float(np.quantile(bo,.025)),hi=float(np.quantile(bo,.975)),legal_favourites_kept=float((f==fav)[~il].mean()),fixed=int((il&~j).sum()),broken=int((~il&j).sum())))
q=opinion(bel); second('belief',q); second('reading_alone',opinion(read)); second('rules_alone',opinion(alone)); second('other_game',np.roll(q,50,0)); second('clean_model',C.rules.answer(Vt.reshape(-1,N))*1.)
say('auc_language_on_belief',float(auc(il,-q[ar,fav-1]))); say('auc_models_own_confidence',float(auc(il,-z.max(1))))
say('done',time.time()-t0)
