import pickle,sys
from xc import *; M=load(); X=extract(M,11)
print('out',sorted(X.out.tolist())); print('distinct names',len(set(X.out.tolist())))
o=X.out; val={z:int(v) for z,v in enumerate(o)}; F={'+':lambda v,x:v+x,'-':lambda v,x:v-x,'*':lambda v,x:v*x}
good=bad=miss=0; B=[]
for z in range(X.N):
    for i,(op,x) in enumerate(INSTR):
        t=F[op](val[z],x); d=X.D[z,i]
        if d>=0: ok=val[d]==t; good+=ok; bad+=not ok; B+= [] if ok else [(val[z],iname(i),val[d])]
        elif t in val.values(): miss+=1
print('cells right',good,'wrong',bad,'missing though in range',miss,B[:20]); print('entry right',sum(val[z]==a for a,z in X.entry.items()),'of',len(X.entry))
X.read=X.measure=X.vote=None; pickle.dump(X,open('dev5.pkl','wb'))
t=time.time(); S,c,raw=invent(X.D); print('prims',[iname(i) for i in S],round(c),round(raw),round(time.time()-t),'s')
T=[X.D[:,i] for i in range(NI)]; w=spell_all([T[i] for i in S],T,X.N); print({iname(i):(' '.join(iname(S[g]) for g in q) if q is not None else None) for i,q in enumerate(w)})
