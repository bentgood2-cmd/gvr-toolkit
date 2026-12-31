import sys; sys.argv=[sys.argv[0],sys.argv[1]]
from d3 import *
meta=z['meta']; X=(Gr@S).astype(np.float32); hs=h[::3]; sd=lambda R:(lambda v:(v-v.mean(0))/(v.std(0)+1e-9))(hs@R.T)
def parts(K,thr,seeds=2,mn=2):
    R=[];Q=[]
    for x in range(1,61):
        for s in range(seeds):
            r=ica(X[meta[:,2]==x],K,seed=s,it=200)@Si; R.append(r); Q+=[x]*len(r)
    R=np.concatenate(R); Q=np.array(Q); V=sd(R).astype(np.float32); C=V.T@V/len(V); A=np.abs(C)
    left=np.ones(len(R),bool); out=[]; sup=[]
    while True:                                   # densest agreement first
        N=(A>thr)&left[None]&left[:,None]; qs=np.array([len(set(Q[N[i]])) if left[i] else 0 for i in range(len(R))]) if len(out)%4==0 or 1 else 0
        i=qs.argmax()
        if qs[i]<mn: break
        m=np.where(N[i])[0]; v=(V[:,m]*np.sign(C[i,m])).mean(1); d=np.linalg.solve(hs.T@hs+30*np.eye(512),hs.T@v); out.append(d); sup.append(qs[i]); left[m]=False
        vv=sd(d[None])[:,0]; left&=~(np.abs(V.T@vv/len(V))>thr)
    return np.array(out),np.array(sup)
if __name__=='__main__':
    for K,thr in [(20,.7),(30,.7),(30,.6),(45,.7)]:
        t=time.time(); R,s=parts(K,thr)
        for mn in (2,3,4,6): score(R[s>=mn],f'K{K} thr{thr} support>={mn} {time.time()-t:.0f}s',mn==3 and K==30 and thr==.7)
