import pickle,numpy as np,torch; from lang13 import *; from board import *
D=Data('../alone/dev_games.npz'); M=O('championship_model.pth'); Qs=pickle.load(open('/tmp/Qs.pkl','rb')); un=np.arange(8500)
Qt=Trees(D.B[un],D.B[un],D.T[un],60)                                             # same games, same trees, same leaf size, but shown the true boards
# same again, with labels as noisy as the reader's but the noise random
g=torch.Generator().manual_seed(0); Yr=torch.where(torch.rand(D.B[un].shape,generator=g)<.19,-D.B[un],D.B[un])*.55; Qn=Trees(D.B[un],Yr,D.T[un],60,np.full(64,.55*.62)); pickle.dump((Qt,Qn),open('/tmp/Qt.pkl','wb'))
te=np.arange(9500,10000); V=torch.load('/tmp/V2.pt'); from collections import defaultdict; C=defaultdict(lambda:np.zeros(5)); K=defaultdict(lambda:[[],[]])
with torch.no_grad(): P=torch.cat([M.rest(M.upto(D.T[te[a:a+250]],0),0) for a in (0,250)]).log_softmax(-1).numpy()
for k in range(4,54):
    pr=D.B[te,k-1]; x=D.T[te,k]; n=[q.step(pr,x).numpy() for q in (Qs,Qt,Qn)]
    for i,g_ in enumerate(te):
        b=[int(a) for a in D.abs[g_,k-1]]; b2=[int(a) for a in D.abs[g_,k]]; m=int(SQ_[x[i]-1]); p=int(D.who[g_,k-1]); q=int(D.who[g_,k])
        if q==p: continue
        L=set(legal(b2,q)); em=[s for s in SQ if not b2[s]]
        for ray in RAY[m]:
            r=[]
            for s in ray:
                if b[s]==-p: r.append(s)
                else:
                    if b[s]==p and r:
                        for j,s_ in enumerate(r):
                            t=float(D.B[g_,k,s_]); C[min(j,3)]+=[1]+[a[i,s_]*t>0 for a in n]+[float(V[i,k,s_])*t>0]
                            # does it play as if this one disc had not flipped?
                            bb=b2[:]; bb[s_]=-bb[s_]; L2=set(legal(bb,q))
                            for a in L2-L: K[min(j,3)][0].append(P[i,k,TOK[a]])      # illegal, but legal if the flip was missed
                            for a in L-L2: K[min(j,3)][1].append(P[i,k,TOK[a]])
                    break
print('place in line | discs | model rules | same trees, true boards | same trees, random noise | reading of thoughts')
for j in range(4): v=C[j]; print(j+1,int(v[0]),*(v[1:]/v[0]).round(3))
ill=[P[i,k,TOK[a]] for k in range(4,54,5) for i in range(0,500,5) for a in SQ if not D.abs[te[i],k,a] and a not in legal([int(c) for c in D.abs[te[i],k]],int(D.who[te[i],k]))]
print('ordinary illegal moves: median log p',np.median(ill).round(2),'share above 1%',(np.array(ill)>np.log(.01)).mean().round(3))
for j in range(4): a,b=[np.array(z) for z in K[j]]; print('place',j+1,'legal only if the flip was missed: n',len(a),'median',np.median(a).round(2),'>1%',(a>np.log(.01)).mean().round(3),'| legal only thanks to the flip: n',len(b),'median',np.median(b).round(2),'>1%',(b>np.log(.01)).mean().round(3))
