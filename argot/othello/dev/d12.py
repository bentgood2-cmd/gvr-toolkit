import pickle,sys; sys.argv=['x','5']; from d3 import *; from parts import *; from board import *
P=pickle.load(open('/tmp/P2.pkl','rb')); M=O(); Gt,T=games(1500,1)
with torch.no_grad(): HH=torch.cat([M.upto(T[i:i+250],5) for i in range(0,1500,250)])[:,4:54].reshape(-1,512).numpy()
z=HH-P.mu; N=len(P.R)
two=np.array([len(l)==2 for l in P.lv]); v1=z@P.R.T; v2=z@P.R2.T
b2=np.stack([(v2[:,j]>P.lv[j].mean() if two[j] else np.zeros(len(z),bool)) for j in range(N)],1)
ratio=np.full((N,N),9.)
for f in range(N):
    if two[f]:
        for on in (0,1):
            m=b2[:,f]==on
            if .05<m.mean()<.95: r=v1[~m].var(0)/v1[m].var(0); r[f]=9; ratio[:,f]=np.minimum(ratio[:,f],r)
br=ratio.min(1); print('collapse ratio sorted',np.sort(br).round(2))
hv=h@P.R.T; cb=np.abs(corr(P.R,B*1.)); ce=np.abs(corr(P.R,(B!=0)*1.)); isc=cb.max(1)>.7
print('colour parts',np.sort(br[isc]).round(2)); print('others',np.sort(br[~isc]).round(2)[:12])
par=ratio.argmin(1); print('parent is the same square',np.mean([ce[par[j]].argmax()==cb[j].argmax() for j in np.where(isc)[0]]))
