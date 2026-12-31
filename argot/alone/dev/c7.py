import sys,pickle; from c5 import *; import c5
n=100; lab=np.arange(9400,9500); Rd=reader(lab,B); Yt=read(Rd,te); Q=pickle.load(open('/tmp/Q100.pkl','rb')); c5.T=T[lab]; Q0=Trees(B[lab],B[lab],n,leaf=5); c5.T=T
S=torch.sign(track(Q,None,te)); S0_=torch.sign(track(Q0,None,te)); V=torch.sign(Yt); b=B[te]; o=f[te]
# a second, independent reading of the model: another depth, another set of labelled games
from ogpt import O; M=O('championship_model.pth'); 
with torch.no_grad(): h6=lambda i:torch.cat([M.upto(T[i][a:a+250],6) for a in range(0,len(T[i]),250)])
l2=np.arange(8900,9400); h=h6(l2).reshape(-1,512); mu=h.mean(0); h=h-mu; ht=(h6(te).reshape(-1,512)-mu); y=B[l2].reshape(-1,64); oo=y!=0; V2=torch.zeros(len(ht),64)
for s in range(64): m=oo[:,s]; W=torch.linalg.solve(h[m].T@h[m]+300*torch.eye(512),h[m].T@(y[m,s]-y[m,s].mean())); V2[:,s]=ht@W+y[m,s].mean()
V2=torch.sign(V2).view(500,59,64); w=slice(4,54); q=lambda A,C,mk:round(float((A==C)[:,w][mk[:,w]].float().mean()),3)
print('second reading right',q(V2,b,o))
print('agreement with the model\'s (second) reading: true board',q(b,V2,o),'| self-taught rules',q(S,V2,o),'| label-taught rules',q(S0_,V2,o))
wr=o&(V2!=b); ri=o&(V2==b); print('where the model is WRONG about a disc, rules make the same mistake: self-taught',q(S,V2,wr),'label-taught',q(S0_,V2,wr)); print('where the model is right, rules wrong: self-taught',q(-S,b,ri),'label-taught',q(-S0_,b,ri))
