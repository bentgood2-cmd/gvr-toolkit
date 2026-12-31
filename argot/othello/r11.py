"""Round 11. python3 r11.py BASE OUT [synthetic|championship|untrained]. BASE sets every seed. The board is used only in the functions marked SCORING."""
import sys,json,time,pickle,random,numpy as np,torch
from cons import *; from parts import *; from rules import *; from board import *
base,out,which=int(sys.argv[1]),sys.argv[2],(sys.argv+['synthetic'])[3]; L=5; t0=time.time(); R={}; rng=np.random.default_rng(base)
def say(k,v): R[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(R,open(out,'w'),indent=1,default=float)
M=O('championship_model.pth' if which=='championship' else 'synthetic_model.pth')
if which=='untrained':
    gen=torch.Generator().manual_seed(base)
    for k,v in M.p.items():
        if v.dim()>1 and 'mask' not in k: M.p[k]=torch.randn(v.shape,generator=gen)*(.02/3 if 'W_O' in k or 'W_out' in k else .02)
        elif v.dim()==1 and not k.endswith('.w'): M.p[k]=torch.zeros_like(v)
A=Ask(M,L)
# ---- learning: thoughts, effects, answers
G,T=games(1500,base+1); H,kv=A.memory(T); E=[]
for lo,hi in ((4,54),(30,56)):
    for _ in range(700):
        g=torch.tensor(rng.integers(1500,size=256)); t=torch.tensor(rng.integers(lo,hi,size=256)); x=torch.tensor(rng.integers(1,61,size=256))
        h=H[g,t].clone().requires_grad_(); o=A.ask(h,kv,g,t); o=o-o.mean(-1,keepdim=True); d,=torch.autograd.grad(o[torch.arange(256),x].sum(),h); E.append(d.numpy())
kv=None; E=np.concatenate(E); h=H[:,4:54].reshape(-1,512).numpy(); say('effects',len(E))
H=None; P=Parts(h[:20000],E); E=None; say('parts',len(P.A)); Rd=Reader(P,h); sg=Rd.par>=0; say('signed_parts',int(sg.sum()))
Pc=Parts(h[:20000],h,of='thoughts')
def values(n,seed):
    G,T=games(n,seed); V=[];Q=[];X=[]
    with torch.no_grad():
        for i in range(0,n,250): Z=M.upto(T[i:i+250],L); V.append(Rd.val(Z.numpy())); Q.append((M.rest(Z,L).softmax(-1)>.01).numpy()[...,1:])
    return G,T,np.concatenate(V),np.concatenate(Q)
# ---- SCORING on games not used for learning
g,t,v,q=values(400,base+2); Hs,kvs=A.memory(t); F=Hs[:,4:54].reshape(-1,512).numpy(); V=v[:,4:54].reshape(-1,v.shape[2])
B=np.array([[np.array(b)*p for b,p in zip(a[2],a[1])] for a in g])[:,4:54].reshape(-1,64); Fi=(B!=0)*1; inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]
def cor(X,Y): X=(X-X.mean(0))/(X.std(0)+1e-9); Y=(Y-Y.mean(0))/(Y.std(0)+1e-9); return X.T@Y/len(X)
cb=np.abs(cor(P.read(F),B*1.)); cc=np.abs(cor((F-Pc.mu)@(Pc.all@Pc.Si).T,B*1.)); ca=np.abs(cor((F-P.mu)@(P.all@P.Si).T,B*1.))
say('colours_r80',int((cb.max(0)>.8).sum())); say('colours_r80_all200',int((ca.max(0)>.8).sum())); say('colours_r80_split_by_thoughts_all200',int((cc.max(0)>.8).sum()))
vb=np.abs(np.nan_to_num(cor(V*1.,np.concatenate([B,Fi],1)*1.))); colr=np.zeros(64); cj=np.full(64,-1); fil=np.zeros(64); fj=np.full(64,-1)
for s in range(64):
    j=int(vb[:,s].argmax()); x=V[:,j] if sg[j] else 2*V[:,j]; colr[s]=max((x==B[:,s]+1).mean(),(2-x==B[:,s]+1).mean()); cj[s]=j
    w=np.where(~sg)[0]; j=w[vb[w,64+s].argmax()] if len(w) else 0; fil[s]=max((V[:,j]==Fi[:,s]).mean(),(1-V[:,j]==Fi[:,s]).mean()); fj[s]=j
say('inner_colours_95',int((colr[inner]>=.95).sum())); say('rim_colours_95',int(sum(colr[s]>=.95 for s in range(64) if s not in inner))); say('filled_99',int(sum(fil[s]>=.99 for s in SQ))); say('colour_map',colr.reshape(8,8).round(3).tolist())
ok=[s for s in range(64) if colr[s]>=.95]; say('found_colour_accuracy',float(colr[ok].mean()) if ok else 0)
say('link_right_square',int(sum(sg[cj[s]] and Rd.par[cj[s]]==fj[s] for s in ok)))
Wt=np.linalg.solve(F.T@F+1e-3*np.eye(512)*np.trace(F.T@F)/512,(F-F.mean(0)).T@B); Cf=(F-F.mean(0)).T@(F-F.mean(0))/len(F)
def writes(sqs_of,how,n):                          # flip one or several discs that Argot found, compare with the true rules
    ex=tot=0; ov=0
    r=np.random.default_rng(base+7)
    I=[];D_=[];S_=[]
    while len(I)<n:
        i=int(r.integers(len(B))); s=sqs_of(r,i)
        if s is None: continue
        pl=g[i//50][1][i%50+4]; bd=[int(a)*pl for a in B[i]]; b2=bd[:]
        for a in s: b2[a]=-b2[a]
        want={TOK[m] for m in legal(b2,pl)}
        if {TOK[m] for m in legal(bd,pl)}==want: continue
        I.append(i); S_.append(want); e=np.zeros(512)
        if how=='argot':
            rd=P.read(F[i][None])[0]; js=[int(cb[:,a].argmax()) for a in s]; dl=np.zeros(len(P.A))
            for j in js: lo,hi=P.c[j,0],P.c[j,2]; up=rd[j]<(lo+hi)/2; dl[j]=((hi if up else lo)-rd[j])+.5*(hi-lo)*(1 if up else -1)
            e=(P.W@dl)@P.S
        if how=='told':
            for a in s: e=e-3*B[i,a]*(Cf@Wt[:,a]/(Wt[:,a]@Cf@Wt[:,a]))
        D_.append(e)
    I=np.array(I); D_=np.array(D_,dtype=np.float32); gi=torch.tensor(I//50); ti=torch.tensor(I%50+4)
    with torch.no_grad(): p=torch.cat([A.ask(Hs[gi[a:a+200],ti[a:a+200]]+torch.tensor(D_[a:a+200]),kvs,gi[a:a+200],ti[a:a+200]) for a in range(0,n,200)]).softmax(-1)>.01
    got=[set(torch.where(a)[0].tolist()) for a in p]; return float(np.mean([a==b for a,b in zip(got,S_)])),float(np.mean([len(a&b)/len(a|b) for a,b in zip(got,S_)]))
def pick(k):
    def f(r,i):
        c=[s for s in ok if B[i,s]!=0 and s in inner]; return None if len(c)<k else [int(a) for a in r.choice(c,k,replace=False)]
    return f
if len(ok)>=3:
    for k in (1,3):
        for how in ('argot','told','none'): say(f'flip{k}_{how}',writes(pick(k),how,1000))
if which=='synthetic':
    _,Tl,Vl,Ql=values(4000,base+3); Ru=Rules(Vl,Tl.numpy(),Ql); say('rules_learned',True); pickle.dump((P.A,Rd.w,Rd.th,Rd.par,Rd.on,Ru),open(out.replace('.json','_language.pkl'),'wb'))
    iou=lambda p,y:float((p&y).sum()/(p|y).sum()); tn=t.numpy(); gi=np.repeat(np.arange(400),4); st=rng.integers(4,44,len(gi)); w=v[gi,st]; w0=w.copy(); 
    for k in range(1,11):
        w=Ru.step(w,tn[gi,st+k]); tr=v[gi,st+k]; y=q[gi,st+k]; p=Ru.answer(w); d=Ru.answer(tr)
        if k in (1,5,10): say(f'after_{k}',dict(parts=float((w==tr).mean()),signed=float((w==tr)[:,sg].mean()),parts_unchanged=float((w0==tr).mean()),signed_unchanged=float((w0==tr)[:,sg].mean()),signed_mirrored=float(((2-w0)==tr)[:,sg].mean()),answers=iou(p,y),answers_exact=float((p==y).all(1).mean()),answers_read_directly=iou(d,y),answers_stale=iou(q[gi,st],y)))
say('done',time.time()-t0)
