"""Record what the demo page replays. Real runs, on the first unseen games of round 14's test set. The true board is recorded only to be shown next to Argot's reading."""
import sys,json,types,pickle,numpy as np,torch; sys.path[:0]=['../bugs','../blur','../othello']
import lang13 as L; from lang13 import *; from patch import Patched; from board import *; from cons import Ask
import os; os.chdir('../blur')
from lend import Clean; from blur import Blur; import belief as BL; from parts import levels; from fix import probs
z=L.Data('../bugs/games.npz'); seen={a.numpy().tobytes() for a in z.T[:9500]}|{a.astype(int).tobytes() for f in ('../alone/dev_games.npz','../alone/games.npz') for a in np.load(f)['T']}
te=np.array([i for i in range(9500,10000) if z.T[i].numpy().tobytes() not in seen])[:3]; W=slice(4,54); S={}
# mapping from Argot's parts to squares is done with true boards, for display only
C=Clean(); N=C.n; l=np.arange(1500); Vl=C.parts(z.T[l])[:,W].reshape(-1,N); Bl=z.B[l][:,W].reshape(-1,64).numpy(); c=np.nan_to_num(np.corrcoef(Vl.T,np.concatenate([Bl,Bl!=0],1).T)[:N,N:]); inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]
cj={s:int(np.abs(c[:,s]).argmax()) for s in inner}; cj={s:(j,int(np.sign(c[j,s]))) for s,j in cj.items() if abs(c[j,s])>.85}; print(len(cj),flush=True)
B=z.B[te][:,W].numpy().astype(int); T=z.T[te]
def show(v):                                       # parts -> colour per square, 9 where Argot has no colour part
    o=np.full(B.shape,9)
    for s,(j,sn) in cj.items(): o[...,s]=(v[...,j]-1)*sn if C.sg[j] else np.where(v[...,j]==1,sn,-sn)
    return o
S['clean']=show(C.parts(T)[:,W])
# blurred model: reading and running belief, as in round 12 (reader relearned on 1,500 of round 14's games)
M=O('championship_model.pth'); H=thoughts(M,z.T,l,4)[:,W].reshape(-1,512).float(); R=Blur(H,Vl,C.sg,0,epochs=6); prior=np.stack([(Vl==k).mean(0) for k in range(3)],-1)+1e-3
rd=R.read(thoughts(M,z.T,te,4)[:,W].reshape(-1,512).float()).numpy().reshape(3,50,N,3); bel=BL.track(C.rules,rd,T[:,W].numpy(),prior=prior,trust=.3)
def soft(p):                                       # signed confidence -99..99: how much more likely mine than yours
    o=np.full(B.shape,999)
    for s,(j,sn) in cj.items(): q=p[...,j,:]; d=(q[...,2]-q[...,0])/(q[...,2]+q[...,0]+1e-9) if C.sg[j] else q[...,1]-q[...,0]; o[...,s]=np.round(99*d*sn)
    return o
S['read']=soft(rd); S['belief']=soft(bel); print('blur',flush=True)
# program view: the blurred model's own rules, run from the opening, with patches
_,_,Qs=self_taught(z,M,np.arange(9400,9500),np.arange(8500),say=lambda *a:None); f=z.f[te]
for nm,k in (('p0',[]),('pfar',['far missed']),('pnear',['near missed']),('pfalse',['false flips'])): t=track(Patched(Qs,k) if k else Qs,None,T,f)[:,W]; S[nm]=torch.sign(t).numpy().astype(int)
print('program',flush=True)
# writing: flip one found disc in the clean model's thought
A,w,th,par,on,_=pickle.load(open('../othello/r11_language.pkl','rb')); Ms=O('synthetic_model.pth'); K=Ask(Ms,5)
from cons import games
_,T1=games(1500,9001)
with torch.no_grad(): h=torch.cat([Ms.upto(T1[i:i+250],5)[:,4:54] for i in range(0,1500,250)]).reshape(-1,512).numpy()[:20000]
mu=h.mean(0); h=h-mu; Cv=h.T@h/len(h); ev,U=np.linalg.eigh(Cv); ev=np.maximum(ev,1e-6*ev.max()); Sq=(U*np.sqrt(ev))@U.T; Si=(U/np.sqrt(ev))@U.T; Rm=A@Si; lv=np.sort(np.array([levels(x)[0] for x in (h[::5]@Rm.T).T]),1); PW=np.linalg.pinv(A)
Hc,kv=K.memory(T); cb=np.abs(np.nan_to_num(np.corrcoef(((np.concatenate([Ms.upto(z.T[l[a:a+250]],5)[:,W].numpy() for a in range(0,1000,250)])).reshape(-1,512)-mu)@Rm.T,Bl[:50000],rowvar=False)[:N,N:]))
wr=[]; ok=tot=0
for g in range(3):
    for k in (10,18,26,34):
        t=k+4; x=Hc[g,t].numpy(); r=(x-mu)@Rm.T; b=[int(a)*int(z.who[te[g],t]) for a in B[g,k]]; pl=int(z.who[te[g],t]); d=dict(g=g,k=k,b=B[g,k].tolist(),before=None,flips={})
        def ask(e):
            with torch.no_grad(): p=K.ask(torch.tensor((x+e)[None],dtype=torch.float32),kv,torch.tensor([g]),torch.tensor([t])).softmax(-1)[0].numpy()
            return {int(SQ_[a-1]):round(float(p[a])*100,1) for a in range(1,61) if p[a]>.01}
        d['before']=ask(np.zeros(512))
        for s in cj:
            if not b[s]: continue
            j=int(cb[:,s].argmax()); lo,hi=lv[j,0],lv[j,2]; up=r[j]<(lo+hi)/2; dl=np.zeros(N); dl[j]=((hi if up else lo)-r[j])+.5*(hi-lo)*(1 if up else -1); m=ask((PW@dl)@Sq); b2=b[:]; b2[s]=-b2[s]; true=legal(b2,pl); good=set(m)==set(true); tot+=1; ok+=good; d['flips'][s]=dict(m=m,ok=good,true=true)
        wr.append(d)
print('writes exactly right',ok,tot)
S={k:v.tolist() for k,v in S.items()}; json.dump(dict(moves=[[int(SQ_[a-1]) for a in t] for t in T.tolist()],truth=B.tolist(),who=z.who[te][:,W].astype(int).tolist(),write=wr,**S),open('../../site/argot/data.json','w'),separators=(',',':'))
fl=B!=0; m=np.array(S['clean'])!=9
for k in ('clean','read','belief'): v=np.sign(np.array(S[k])); print(k,(v==B)[fl&m].mean().round(3))
for k in ('p0','pfar','pnear','pfalse'): print(k,(np.array(S[k])==B)[fl].mean().round(3),[(np.array(S[k])[g]==B[g])[fl[g]].mean().round(3) for g in range(3)])
