"""The language: what each move does to each part, and which parts decide each answer. Learned from the model's thoughts and answers only."""
import numpy as np
from sklearn.tree import DecisionTreeClassifier as DT
hot=lambda V:np.concatenate([V==0,V==1,V==2],-1)
class Rules:
    def __init__(s,V,T,Q,leaf=15,lo=3,hi=55):       # values, moves (tokens), the model's own legal-move answers
        n=V.shape[2]; s.n=n; a=V[:,lo:hi-1].reshape(-1,n); b=V[:,lo+1:hi].reshape(-1,n); m=T[:,lo+1:hi].reshape(-1); s.t={}
        for x in range(1,61):
            k=m==x; X=hot(a[k]); s.t[x]=[DT(min_samples_leaf=leaf,random_state=0).fit(X,b[k][:,j]) for j in range(n)]
        X=hot(V[:,lo:hi].reshape(-1,n)); y=Q[:,lo:hi].reshape(-1,60); s.q=[DT(min_samples_leaf=leaf,random_state=0).fit(X,y[:,x]) for x in range(60)]
    def step(s,v,m):
        o=np.empty_like(v)
        for x in np.unique(m):
            k=m==x; X=hot(v[k]); o[k]=np.stack([t.predict(X) for t in s.t[x]],1)
        return o
    def answer(s,v): X=hot(v); return np.stack([t.predict(X) for t in s.q],1).astype(bool)
