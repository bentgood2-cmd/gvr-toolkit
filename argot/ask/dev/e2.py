import pickle,numpy as np; import stories as W; W.WHO[:]=['Emma','David','Sarah']; W.ROOM[:]=['studio','barn','hall','shop']; from book import *; from collections import Counter,defaultdict
D={}
for m,f in (('q','/tmp/e_q.pkl'),('s','/tmp/e_s.pkl')):
    S,Q=pickle.load(open(f,'rb'))
    for (t,e,k,fr,sp),q in zip(S,Q):
        s,w,r=shape(t); d=D.setdefault(fr,dict(k=k,sp=sp,true=lift(e,w,r),q=[],s=[])); assert d['true']==lift(e,w,r) or 1; d[m]+=[[lift(p,w,r) for p,o in q if o]]
def top(L): c=Counter(x for y in L for x in y if x is not None); return (c.most_common(1)[0][0],c.most_common(1)[0][1]/(8*len(L))) if c else ((),0)
X=[(f,d,top(d['q'][:1]),top(d['s'][:1])) for f,d in D.items()]; n=len(X); wrong=np.array([a[0]!=d['true'] for f,d,a,b in X]); sw=np.array([b[0]!=d['true'] for f,d,a,b in X]); ag=np.array([a[1] for _,_,a,_ in X]); bg=np.array([b[1] for _,_,_,b in X]); dis=np.array([a[0]!=b[0] for _,_,a,b in X])
print(n,'wordings. first sight: Qwen wrong',wrong.sum(),'Smol wrong',sw.sum(),'both wrong',(wrong&sw).sum(),'both wrong the same way',(wrong&~dis).sum())
def pol(nm,ask): print(f'{nm:44s} asks {ask.sum():3d}/{n}  catches {(ask&wrong).sum()}/{wrong.sum()} errors  left wrong {(wrong&~ask).sum()}')
for t in (.5,.7,.8,.9,1.): pol(f'votes below {t}',ag<t)
pol('models disagree',dis)
for t in (.5,.7,.9): pol(f'models disagree or votes below {t}',dis|(ag<t))
for t in (.5,.7,.9): pol(f'disagree or both votes below {t}',dis|((ag<t)&(bg<t)))
print('missed by disagreement:',[(f,d['true'],a[0],round(a[1],2),round(b[1],2)) for (f,d,a,b),w,x in zip(X,wrong,dis) if w and not x])
