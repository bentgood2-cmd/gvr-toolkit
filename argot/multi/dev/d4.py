import pickle,sys; from score import *; from alg import algebra as A2
sys.path.insert(0,'../codi'); import xc
def inr(X,D):
    o=X.out; T=np.array([[TF(t,x,int(o[z])) for t,x in INSTR] for z in range(X.N)]); m=np.isin(T,range(1,61))&np.isin(o,range(1,61))[:,None]; return round(float((np.where(D>=0,o[D],-9)==T)[m].mean()),4)
r=random.Random(32); P=probs(r,1500); g=np.array([gold(*p) for p in P]); X=pickle.load(open('dev_coconut.pkl','rb'))
Y=pickle.load(open('../codi/r3.pkl','rb')); Z=pickle.load(open('../codi/dev5.pkl','rb'))
print('raw in-range coconut',inr(X,X.D),'codi r3',inr(Y,Y.D),'codi dev',inr(Z,Z.D),'| old rule',inr(X,algebra(X.D,say=lambda*a:0)),inr(Y,algebra(Y.D,say=lambda*a:0)),inr(Z,algebra(Z.D,say=lambda*a:0)))
for kw in (dict(),dict(pmin=.3),dict(share=.35),dict(own=1.),dict(own=10.),dict(nmin=20),dict(pmin=.7)):
    D=A2(X.D,say=lambda*a:0,**kw); E=entry(X,D); q=predict(X,D,E,P); print(kw,'coconut',inr(X,D),'covers',(q>=0).mean().round(3),'right',(q==g).mean().round(3),'| codi',inr(Y,A2(Y.D,say=lambda*a:0,**kw)),inr(Z,A2(Z.D,say=lambda*a:0,**kw)),flush=True)
