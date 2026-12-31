"""Exploratory, after the locked run: are the learned rules really Othello's?"""
import pickle,json,numpy as np,torch; from cons import *; from rules import *; from board import *
A,w,th,par,on,Ru=pickle.load(open('r11_language.pkl','rb')); L=5; M=O(); base=9000; N=len(par); sg=par>=0
# rebuild only the values: same reader, new games
import types; from parts import Reader; Rd=types.SimpleNamespace(w=w,th=th,par=par,on=on)
G1,T1=games(1500,base+1)
with torch.no_grad(): mu=torch.cat([M.upto(T1[i:i+250],L)[:,4:54] for i in range(0,1500,250)]).reshape(-1,512).numpy()[:20000].mean(0)
Rd.mu=mu; G,T=games(400,base+40)
with torch.no_grad(): H=M.upto(T[:200],L); H=torch.cat([H,M.upto(T[200:],L)]).numpy()
v=Reader.val(Rd,H); B=np.array([[np.array(b)*p for b,p in zip(a[2],a[1])] for a in G]); V=v[:,4:54].reshape(-1,N); X=B[:,4:54].reshape(-1,64)
c=np.nan_to_num(np.corrcoef(V.T,np.concatenate([X,(X!=0)*1],1).T)[:N,N:]); name={}
for j in range(N): k=int(np.abs(c[j]).argmax()); name[j]=(k%64,'colour' if k<64 else 'filled',int(np.sign(c[j,k])))
cap=[];kept=[];mir=[]
cj={name[j][0]:j for j in range(N) if name[j][1]=='colour' and par[j]>=0}
t=T.numpy()
for k in range(4,54):
    a=v[:,k]; p=Ru.step(a,t[:,k+1]); b=v[:,k+1]
    for i in range(400):
        same=G[i][1][k]!=G[i][1][k+1]
        for s,j in cj.items():
            x,y=G[i][2][k][s],G[i][2][k+1][s]
            if x and y: want=(y*G[i][1][k+1])*name[j][2]+1; (cap if x!=y else kept).append(p[i,j]==want)
print('against the true board: captured discs right',np.mean(cap),len(cap),'discs left alone right',np.mean(kept),len(kept))
line=lambda m,s:any(s in r for r in RAY[m])
on_=tot=0; u=[]
for x in range(1,61):
    m=SQ[x-1]
    for s,j in cj.items():
        tr=Ru.t[x][j].tree_; f=tr.feature[tr.feature>=0]; q=[name[int(a)%N][0] for a in f if name[int(a)%N][0]!=s]
        if line(m,s):
            ray=[r for r in RAY[m] if s in r][0]; imp=Ru.t[x][j].feature_importances_.reshape(3,N).sum(0)
            for a in np.where(imp>0)[0]:
                z=name[int(a)][0]
                if z!=s: tot+=imp[a]; on_+=imp[a]*(z in ray)
        else: u.append(tr.node_count)
base_=np.mean([len([1 for z in r])/59 for m in SQ for s in cj for r in RAY[m] if s in r])
print('weight of other squares used that lies on the line through move and disc',on_/tot,'by chance',base_); 
json.dump(dict(captured=float(np.mean(cap)),n_captured=len(cap),left=float(np.mean(kept)),n_left=len(kept),on_line=float(on_/tot),chance=float(base_)),open('post11.json','w'),indent=1)
sq=lambda s:'abcdefgh'[s%8]+str(s//8+1)
from sklearn.tree import export_text
m=SQ.index(19)+1; j=cj[20]; print('move',sq(19),'disc',sq(20)); print(export_text(Ru.t[m][j],feature_names=[f'{sq(name[a][0])} {name[a][1]}{"" if name[a][2]>0 else " (reversed)"}={lv}' for lv in (0,1,2) for a in range(N)],max_depth=4)[:1500])
