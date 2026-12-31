"""Argot's part finder for a big thought. Uses the model's thoughts and answers only: no board, no rules."""
import numpy as np, torch
def ica(X,K,it=200,seed=0):
    X=torch.from_numpy(X); X-=X.mean(0); e,V=torch.linalg.eigh(X.T@X/len(X)); e,V=e[-K:],V[:,-K:]; Z=X@V/e.sqrt(); del X
    r=torch.Generator().manual_seed(seed); W=torch.linalg.qr(torch.randn(K,K,generator=r))[0]
    for _ in range(it):
        Y=Z@W.T; g=torch.tanh(Y); a,_,b=torch.linalg.svd(g.T@Z/len(Z)-(1-g*g).mean(0)[:,None]*W); W2=a@b; d=float((1-(W2*W).sum(1).abs()).max()); W=W2
        if d<1e-5: break
    return ((W*e.sqrt())@V.T).numpy()
def levels(x):
    c=np.quantile(x,[.1,.5,.9])
    for _ in range(40):
        a=np.abs(x[:,None]-c).argmin(1); c=np.array([x[a==i].mean() if (a==i).any() else c[i] for i in range(3)])
    return c,1-((x-c[a])**2).mean()/x.var()
def gap(s):                                       # split snap scores in two groups (Otsu), no threshold given
    q=np.sort(s); v=[i*(len(q)-i)*(q[:i].mean()-q[i:].mean())**2 for i in range(5,len(q)-5)]; i=int(np.argmax(v))+5; return (q[i-1]+q[i])/2
class Parts:
    def __init__(s,h,eff,K=200,seed=0,of='effects'):
        s.mu=h.mean(0); h=h-s.mu; C=h.T@h/len(h); w,U=np.linalg.eigh(C); w=np.maximum(w,1e-6*w.max()); s.S=(U*np.sqrt(w))@U.T; s.Si=(U/np.sqrt(w))@U.T
        X=eff@s.S.astype(np.float32) if of=='effects' else (h@s.Si).astype(np.float32); X/=np.linalg.norm(X,axis=1,keepdims=True)
        A=ica(X,K,seed=seed); A/=np.linalg.norm(A,axis=1,keepdims=True); v=h[::5]@(A@s.Si).T; L=[levels(v[:,j]) for j in range(K)]
        s.all=A; s.snap=np.array([l[1] for l in L]); s.cut=gap(s.snap); k=s.snap>s.cut
        A=A[k]; cs=np.array([l[0] for l,b in zip(L,k) if b]); o=[]                   # drop repeats of the same part
        G=np.abs(A@A.T)
        for j in np.argsort(-s.snap[k]):
            if all(G[j,i]<.7 for i in o): o.append(j)
        s.A=A[o]; s.c=np.sort(cs[o],1); s.R=s.A@s.Si; s.W=np.linalg.pinv(s.A)@np.eye(len(o)); s.W1=s.A.T; s.S_=s.S
    def read(s,h): return (h-s.mu)@s.R.T
    def val(s,h): return np.abs(s.read(h)[...,None]-s.c).argmin(-1)
    def write(s,j,delta,alone=True):              # change part j's reading by delta; alone=True holds the other parts still
        return delta[:,None]*((s.W[:,j] if alone else s.W1[:,j])@s.S_)[None]
def nlev(x,c):                                    # keep neighbouring levels apart only if there is a valley between them
    c=list(np.sort(c)); hst,ed=np.histogram(x,120); hst=np.convolve(hst,np.ones(7)/7,'same'); mid=(ed[1:]+ed[:-1])/2; at=lambda a,b:hst[(mid>=a)&(mid<=b)]
    while len(c)>2:
        sp=np.diff(c); peak=[at(ci-.2*sp.min(),ci+.2*sp.min()).max() for ci in c]; r=[at(c[i],c[i+1]).min()/min(peak[i],peak[i+1]) for i in range(len(c)-1)]
        i=int(np.argmax(r))
        if r[i]<.6: break
        lab=np.abs(x[:,None]-np.array(c)).argmin(1); n=[(lab==i).sum(),(lab==i+1).sum()]; c[i:i+2]=[(c[i]*n[0]+c[i+1]*n[1])/sum(n)]
        for _ in range(30): a=np.abs(x[:,None]-np.array(c)).argmin(1); c=[x[a==k].mean() for k in range(len(c))]
    return np.array(c)
def sharpen(P,h,rounds=4):
    """Reread each part from its own discrete values. Nothing but the thoughts is used."""
    z=h-P.mu; Cz=z.T@z; Cz+=1e-3*np.trace(Cz)/len(Cz)*np.eye(len(Cz)); R=P.R.copy(); lv=[None]*len(R)
    for r in range(rounds):
        v=z@R.T; Y=np.empty_like(v)
        for j in range(len(R)):
            x=v[:,j]; lv[j]=nlev(x[::3],levels(x[::3])[0]) if r in (0,rounds-1) else np.array([x[lab[j]==k].mean() for k in range(len(lv[j]))]); 
        if r==0: lab=[None]*len(R)
        for j in range(len(R)): lab[j]=np.abs(v[:,j][:,None]-lv[j]).argmin(1); Y[:,j]=(lab[j]-lab[j].mean())/lab[j].std()
        if r<rounds-1: R=np.linalg.solve(Cz,z.T@Y).T
    P.R2=R; P.lv=lv; P.c2=np.array([np.r_[l,[1e9]*(3-len(l))] for l in lv]); P.val=lambda q:np.abs(((q-P.mu)@P.R2.T)[...,None]-P.c2).argmin(-1); return P
class Reader:
    """Final reading of a thought: switches (0/1) and signed parts (0/1/2, 1 = no value because its switch is off)."""
    def __init__(s,P,h,rounds=3):
        s.mu=P.mu; z=h-s.mu; C=z.T@z; C+=1e-3*np.trace(C)/len(C)*np.eye(len(C)); v=z@P.R.T; N=len(P.R)
        def split(x):                              # best two groups
            c=np.quantile(x,[.1,.9])
            for _ in range(40):
                a=np.abs(x[:,None]-c).argmin(1); c=np.array([x[a==i].mean() if (a==i).any() else c[i] for i in (0,1)])
            return a.astype(bool),1-((x-c[a])**2).mean()/x.var()
        def fit(j,on):                             # reread part j from its own two values, on the rows where it means something
            m=on; y,_=split(v[m,j]); 
            zz=z[m]; Cm=C if m.all() else zz.T@zz+1e-3*np.trace(C)/len(C)*np.eye(len(C))
            for _ in range(rounds):
                yy=y*2.-1; b=yy.mean(); w=np.linalg.solve(Cm,zz.T@(yy-b)); y,sc=split(zz@w+b)
            q=zz@w+b; return w,(q[y].mean()+q[~y].mean())/2-b,sc,y
        al=np.ones(len(z),bool); s.w=np.zeros((N,z.shape[1])); s.th=np.zeros(N); s.sc=np.zeros(N); Y=np.zeros((len(z),N),bool)
        for j in range(N): s.w[j],s.th[j],s.sc[j],Y[:,j]=fit(j,al)
        s.par=np.full(N,-1); s.on=np.zeros(N,int)
        cand=[]
        for f in range(N):
            for on in (0,1):
                m=Y[:,f]==on
                if not .01<m.mean()<.995: continue
                r=v[~m].var(0)/v[m].var(0)
                for j in np.where(r<.1)[0]:
                    if j==f: continue
                    y,_=split(v[m,j]); lo,hi=v[m,j][~y].mean(),v[m,j][y].mean(); p=(v[~m,j].mean()-lo)/(hi-lo)
                    if .03<p<.97: cand.append((r[j],j,f,on))
        isp=set()                                  # clearest first; a part cannot both depend on another and be depended on
        for r,j,f,on in sorted(cand):
            if s.par[j]<0 and s.par[f]<0 and j not in isp: s.par[j],s.on[j]=f,on; isp.add(f)
        for j in np.where(s.par>=0)[0]: s.w[j],s.th[j],s.sc[j],_=fit(j,Y[:,s.par[j]]==s.on[j])
        keep=[]                                    # drop parts that say the same as another
        for j in np.argsort(-s.sc):
            q=z[::7]@s.w[j]>s.th[j]
            if all((s.par[i]>=0)!=(s.par[j]>=0) or max((q==t).mean(),(q!=t).mean())<.97 for i,t in keep): keep.append((j,q))
        s.keep=np.array(sorted(i for i,_ in keep if s.sc[i]>.0))
        s.full=Y
    def val(s,h):
        b=(h-s.mu)@s.w.T>s.th; o=b.astype(np.int8)
        for j in np.where(s.par>=0)[0]: o[...,j]=np.where(b[...,s.par[j]]==s.on[j],2*b[...,j],1)
        return o
