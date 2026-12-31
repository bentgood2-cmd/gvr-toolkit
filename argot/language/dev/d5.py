import time,pickle; from lm import *; from world import *; from itertools import permutations; from sklearn.tree import DecisionTreeClassifier as DT,export_text; from sklearn.model_selection import GroupKFold
M=LM(); t0=time.time(); S=[]
for st in permutations(range(4),3):
    for k in ('go','send','follow','bring','swap'):
        for a in range(3):
            for b in ([x for x in range(3) if x!=a] if '{B}' in SAY[k] else [None]):
                for r in (range(4) if '{R}' in SAY[k] else [None]): S.append((st,(k,a,b,r)))
P=M.ask([opening(st)+' '+text(i)+ask(p) for st,i in S for p in range(3)]).reshape(-1,3,4); pickle.dump((S,P),open('/tmp/one.pkl','wb')); print(len(S),int(time.time()-t0))
X=P.argmax(-1); SRC=['own room',"partner's room",'named room',"someone else's room",'room nobody mentioned']
for k in ('go','send','follow','bring','swap'):
    ix=[n for n,(st,i) in enumerate(S) if i[0]==k]; 
    for ro in ('A','B','C'):
        F=[];Y=[];G=[];ok=[]
        for n in ix:
            st,i=S[n]; rl=roles(i)
            for p in range(3):
                if rl[p]!=ro: continue
                if i[3] is not None and i[3] in st: continue
                e=6-sum(st); f=[i[1]==0,i[1]==1,i[1]==2]+[i[2]==q for q in range(3)]+[st[p]==q for q in range(4)]+[(i[3] if i[3] is not None else st[i[2]] if p==i[1] else st[i[1]])==q for q in range(4)]
                F.append(f); Y.append(SRC.index(source(X[n,p],st,i,p))); G.append(st); ok.append(X[n,p]==true(st,i)[p])
        if not F: continue
        F=np.array(F,int);Y=np.array(Y);g=np.array([hash(a)%997 for a in G]); names=['A=Ann','A=Bob','A=Carl','B=Ann','B=Bob','B=Carl']+['own '+r for r in ROOM]+['target '+r for r in ROOM]
        if len(set(Y))==1: print(k,ro,len(Y),'always',SRC[Y[0]],'right',np.mean(ok)); continue
        cv=[]; 
        for a,b in GroupKFold(6).split(F,Y,g): cv.append((DT(max_depth=4,min_samples_leaf=4,random_state=0).fit(F[a],Y[a]).predict(F[b])==Y[b]).mean())
        t=DT(max_depth=3,min_samples_leaf=5,random_state=0).fit(F,Y); print(k,ro,len(Y),'right',np.mean(ok).round(2),'| tree predicts the source',np.mean(cv).round(2),'commonest',(np.bincount(Y).max()/len(Y)).round(2)); print('   by A:',{WHO[q]:np.mean([o for o,f in zip(ok,F) if f[q]]).round(2) for q in range(3)},'by own room',{r[:3]:np.mean([o for o,f in zip(ok,F) if f[6+q]]).round(2) for q,r in enumerate(ROOM)},'by target',{r[:3]:np.mean([o for o,f in zip(ok,F) if f[10+q]]).round(2) for q,r in enumerate(ROOM)})
