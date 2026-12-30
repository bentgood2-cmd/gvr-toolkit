import pickle
from xc import *; F={'+':lambda v,x:v+x,'-':lambda v,x:v-x,'*':lambda v,x:v*x}; X=pickle.load(open('dev5.pkl','rb')); o=X.out
def score(D):
    v=set(o.tolist()); T=np.array([[F[a](int(o[z]),x) for a,x in INSTR] for z in range(X.N)]); d=D>=0; ok=np.where(d,o[D]==T,False); return f'right {ok.sum()} wrong {(d&~ok).sum()} missing-in-range {(~d&np.isin(T,list(v))).sum()}'
print('raw 3-vote',score(np.where(X.D0<0,-1,X.D0))); print('remeasured',score(X.D)); D2=algebra(X.D); print('algebra',score(D2)); 
S,c,raw=invent(D2); print([iname(i) for i in S],round(c),round(raw)); T=[D2[:,i] for i in range(NI)]; w=spell_all([T[i] for i in S],T,X.N); print({iname(i):(' '.join(iname(S[g]) for g in q) if q is not None else None) for i,q in enumerate(w)})
M=load(); r=random.Random(77)
def valid(p):
    v=p[0]
    for a,x in p[1]:
        v=F[a](v,x)
        if not 0<v<=HI: return False
    return True
P=[]
while len(P)<600:
    p=draw(r)
    if valid(p): P.append(p)
g=np.array([__import__('functools').reduce(lambda v,a:F[a[0]](v,a[1]),p[1],p[0]) for p in P])
for n,W in (('dev',DEV),('new',NEW)):
    _,a=go(M,[text(p[0],p[1],r,W) for p in P]); print(n,'model acc',np.mean(a==g))
    for k,D in (('D',X.D),('algebra',D2)): q=predict(X,D,P); print('  ',k,'covers',np.mean(q>=0).round(3),'predicts model',np.mean(q==a).round(3),'right',np.mean(q==g).round(3),'when model wrong: same wrong',np.mean(q[a!=g]==a[a!=g]).round(3))
