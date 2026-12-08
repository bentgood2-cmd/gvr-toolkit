"""Multi-domain transfer study: how far a signal learned in one domain carries to others,
and when selection beats random (only when the informative signal is rare and data suffices)."""

# One active-learning engine, many black boxes. Question: when does "choose your most useful next
# probe" beat random sampling under a fixed query budget? Every domain has known ground truth.
import numpy as np, sys
rng0=np.random.default_rng(0)

class Net:
    def __init__(s,D,O,mode,seed,nh=96):
        r=np.random.default_rng(seed); s.mode=mode
        s.W1=r.uniform(-1,1,(D,nh))*(1/np.sqrt(D)); s.b1=np.zeros(nh)
        s.W2=r.uniform(-1,1,(nh,O))*(1/np.sqrt(nh)); s.b2=np.zeros(O)
        s.o={k:np.zeros_like(v) for k,v in [('mW1',s.W1),('vW1',s.W1),('mW2',s.W2),('vW2',s.W2)]}
        s.o.update(mb1=np.zeros(nh),vb1=np.zeros(nh),mb2=np.zeros(O),vb2=np.zeros(O)); s.t=0
    def out(s,X):
        a=(X@s.W1+s.b1); a=a/(1+np.abs(a)); l=a@s.W2+s.b2
        if s.mode=='softmax': e=np.exp(l-l.max(1,keepdims=True)); return a,e/e.sum(1,keepdims=True)
        if s.mode=='multilabel': return a,1/(1+np.exp(-l))
        return a,l   # regress
    def step(s,X,Y,lr=0.003):
        a_pre=(X@s.W1+s.b1); a=a_pre/(1+np.abs(a_pre)); l=a@s.W2+s.b2
        if s.mode=='softmax': e=np.exp(l-l.max(1,keepdims=True)); p=e/e.sum(1,keepdims=True); g=(p-Y)/len(X)
        elif s.mode=='multilabel': p=1/(1+np.exp(-l)); g=(p-Y)/len(X)
        else: g=2*(l-Y)/len(X)
        gW2=a.T@g; gb2=g.sum(0); dz=(g@s.W2.T)/(1+np.abs(a_pre))**2; gW1=X.T@dz; gb1=dz.sum(0)
        s.t+=1; b1,b2=0.9,0.999
        for P,g_,m,v in [(s.W1,gW1,'mW1','vW1'),(s.b1,gb1,'mb1','vb1'),(s.W2,gW2,'mW2','vW2'),(s.b2,gb2,'mb2','vb2')]:
            M=s.o[m];V=s.o[v];M[:]=b1*M+(1-b1)*g_;V[:]=b2*V+(1-b2)*g_*g_
            P-=lr*(M/(1-b1**s.t))/(np.sqrt(V/(1-b2**s.t))+1e-8)

def acc(mode,p,Y,metric='default',tol=0.1):
    if mode=='softmax': return (p.argmax(1)==Y.argmax(1)).mean()
    if mode=='multilabel':
        if metric=='perbit': return ((p>0.5)==(Y>0.5)).mean()
        return ((p>0.5)==(Y>0.5)).all(1).mean()
    return (np.abs(p-Y).max(1)<tol).mean()

def coverage_key(X):
    q=np.clip(((X+2)*2).astype(int),0,15)   # coarse grid per dim
    h=np.zeros(len(X),dtype=np.int64)
    for d in range(X.shape[1]): h=h*16+q[:,d]
    return h % 4096

def learn(dom,strategy,budget,seed):
    D=dom['dim'];O=dom['O'];mode=dom['mode'];rng=np.random.default_rng(seed*13+5)
    net=Net(D,O,mode,seed); net2=Net(D,O,mode,seed+77) if strategy in('committee',) or mode=='regress' else None
    pool=[]; counts=np.zeros(4096)
    def truth(X): return dom['truth'](X)
    def train(ep):
        X=np.array([p[0] for p in pool]); Y=np.array([p[1] for p in pool])
        for _ in range(ep):
            idx=rng.permutation(len(X))
            for c in np.array_split(idx,max(1,len(idx)//64)):
                net.step(X[c],Y[c])
                if net2 is not None: net2.step(X[c],Y[c])
    seed_X=dom['sample'](rng,100); 
    for x,y in zip(seed_X,truth(seed_X)): pool.append((x,y))
    counts[coverage_key(seed_X)]+=1; train(25)
    nseen=len(pool)
    while nseen<budget:
        pastX=np.array([p[0] for p in pool])
        cand=dom['propose'](rng,pastX,1200)
        _,pc=net.out(cand)
        if strategy=='random': score=rng.random(len(cand))
        elif strategy=='uncertainty':
            if mode=='regress': _,p2=net2.out(cand); score=((pc-p2)**2).sum(1)
            elif mode=='softmax': score=-(pc*np.log(pc+1e-9)).sum(1)
            else: score=-(pc*np.log(pc+1e-9)+(1-pc)*np.log(1-pc+1e-9)).sum(1)
        elif strategy=='novunc':
            if mode=='regress': _,p2=net2.out(cand); u=((pc-p2)**2).sum(1)
            elif mode=='softmax': u=-(pc*np.log(pc+1e-9)).sum(1)
            else: u=-(pc*np.log(pc+1e-9)+(1-pc)*np.log(1-pc+1e-9)).sum(1)
            u=u/(u.max()+1e-9); score=u+1.0/np.sqrt(1+counts[coverage_key(cand)])
        pick=cand[np.argsort(-score)[:100]]
        for x,y in zip(pick,truth(pick)): pool.append((x,y))
        counts[coverage_key(pick)]+=1; nseen=len(pool); train(6)
    Xt,Yt,hard=dom['test']
    _,p=net.out(Xt)
    if net2 is not None: _,p2=net2.out(Xt); p=(p+p2)/2
    metric=dom.get('metric','default'); tol=dom.get('tol',0.1)
    ov=acc(mode,p,Yt,metric,tol); hd=None
    if hard is not None and hard.any(): hd=acc(mode,p[hard],Yt[hard],metric,tol)
    return ov,hd

# ---------------- domains ----------------
def D_logic_uniform(seed):
    r=np.random.default_rng(seed); N=16
    allin=np.arange(2**N,dtype=np.uint32); bits=((allin[:,None]>>np.arange(N))&1).astype(np.float32)
    w=[bits[:,i] for i in range(N)]
    for _ in range(70):
        a,b=r.integers(0,len(w),2); x,y=w[a],w[b]; op=r.integers(0,5)
        w.append([x*y,np.maximum(x,y),np.abs(x-y),1-x*y,x*(1-y)][op])
    outs=r.choice(range(N,len(w)),8,replace=False); Y=np.stack([w[o] for o in outs],1)
    feat=bits*2-1
    def truth(X): 
        idx=((np.clip((X+1)/2,0,1).round().astype(int))*(2**np.arange(N))).sum(1).astype(np.uint32); return Y[idx]
    te=r.integers(0,2**N,20000,dtype=np.uint32)
    return dict(dim=N,O=8,mode='multilabel',sample=lambda rng,n:feat[rng.integers(0,2**N,n)],
        truth=lambda X:Y[((np.clip((X+1)/2,0,1).round().astype(int))*(2**np.arange(N))).sum(1).astype(np.uint32)],
        propose=lambda rng,past,n:_flip(rng,past,n,N),
        test=(feat[te],Y[te],None))
def _flip(rng,past,n,N):
    base=past[rng.integers(0,len(past),n)].copy()
    for k in range(n):
        for _ in range(rng.integers(1,4)): base[k,rng.integers(0,N)]*=-1
    return base
def D_logic_regime(seed):
    r=np.random.default_rng(seed); N=16
    allin=np.arange(2**N,dtype=np.uint32); bits=((allin[:,None]>>np.arange(N))&1).astype(np.float32)
    w=[bits[:,i] for i in range(N)]
    for _ in range(90):
        a,b=r.integers(0,len(w),2); x,y=w[a],w[b]; op=r.integers(0,6)
        w.append([x*y,np.maximum(x,y),np.abs(x-y),1-x*y,1-np.maximum(x,y),x*(1-y)][op])
    outs=r.choice(range(N,len(w)),8,replace=False); hard=np.stack([w[o] for o in outs],1)
    simp=bits[:,r.choice(range(N),8,replace=False)]; rb=r.choice(range(N),4,replace=False)
    reg=bits[:,rb].prod(1); Y=np.where(reg[:,None]>0,hard,simp); feat=bits*2-1
    te=r.integers(0,2**N,20000,dtype=np.uint32)
    return dict(dim=N,O=8,mode='multilabel',sample=lambda rng,n:feat[rng.integers(0,2**N,n)],
        truth=lambda X:Y[((np.clip((X+1)/2,0,1).round().astype(int))*(2**np.arange(N))).sum(1).astype(np.uint32)],
        propose=lambda rng,past,n:_flip(rng,past,n,N), test=(feat[te],Y[te],reg[te]>0))
def D_parity(seed):
    r=np.random.default_rng(seed); N=16; sub=r.choice(range(N),5,replace=False)
    def tf(X): b=(X>0).astype(int); p=b[:,sub].sum(1)%2; return np.stack([p,1-p],1).astype(np.float32)
    te=r.integers(0,2,(20000,N))*2-1.0
    return dict(dim=N,O=2,mode='softmax',sample=lambda rng,n:(rng.integers(0,2,(n,N))*2-1.0),
        truth=tf,propose=lambda rng,past,n:_flip(rng,past,n,N),test=(te,tf(te),None))
def D_needle(seed):
    r=np.random.default_rng(seed); N=16; m=r.choice(range(N),8,replace=False); patt=r.integers(0,2,8)*2-1
    def tf(X): hit=(X[:,m]==patt).all(1).astype(np.float32); return np.stack([hit,1-hit],1)
    te=r.integers(0,2,(40000,N))*2-1.0
    return dict(dim=N,O=2,mode='softmax',sample=lambda rng,n:(rng.integers(0,2,(n,N))*2-1.0),
        truth=tf,propose=lambda rng,past,n:_flip(rng,past,n,N),test=(te,tf(te),tf(te)[:,0]>0))
def D_teacher(seed):
    r=np.random.default_rng(seed); D=12; T1=r.normal(0,1,(D,40)); T2=r.normal(0,1,(40,5))
    def truth(X):
        h=np.tanh(X@T1); l=h@T2; oh=np.zeros((len(X),5)); oh[np.arange(len(X)),l.argmax(1)]=1; return oh
    te=r.normal(0,1,(20000,D))
    return dict(dim=D,O=5,mode='softmax',sample=lambda rng,n:rng.normal(0,1,(n,D)),
        truth=truth,propose=lambda rng,past,n:past[rng.integers(0,len(past),n)]+rng.normal(0,0.5,(n,D)),
        test=(te,truth(te),None))
def D_shells(seed):
    r=np.random.default_rng(seed); D=6; edges=np.array([0.6,0.9,1.15,1.35,1.6])*np.sqrt(D)
    def truth(X):
        rad=np.linalg.norm(X,axis=1); c=np.digitize(rad,edges); oh=np.zeros((len(X),6)); oh[np.arange(len(X)),c]=1; return oh
    te=r.normal(0,1,(20000,D)); rad=np.linalg.norm(te,axis=1)
    near=np.min(np.abs(rad[:,None]-edges),1)<0.08
    return dict(dim=D,O=6,mode='softmax',sample=lambda rng,n:rng.normal(0,1,(n,D)),
        truth=truth,propose=lambda rng,past,n:past[rng.integers(0,len(past),n)]+rng.normal(0,0.3,(n,D)),
        test=(te,truth(te),near))
def D_polytope(seed):
    r=np.random.default_rng(seed); D=8; H=r.normal(0,1,(12,D)); b=r.normal(0,1,12)
    def truth(X): inside=((X@H.T+b)>0).all(1).astype(np.float32); return np.stack([inside,1-inside],1)
    te=r.normal(0,1.2,(20000,D))
    return dict(dim=D,O=2,mode='softmax',sample=lambda rng,n:rng.normal(0,1.2,(n,D)),
        truth=truth,propose=lambda rng,past,n:past[rng.integers(0,len(past),n)]+rng.normal(0,0.4,(n,D)),
        test=(te,truth(te),None))
def D_spiral(seed):
    r=np.random.default_rng(seed)
    def truth(X):
        rad=np.linalg.norm(X,axis=1)+1e-9; th=np.arctan2(X[:,1],X[:,0]); arm=((th+rad*4)/(np.pi))%2
        c=(arm<1).astype(int); oh=np.zeros((len(X),2)); oh[np.arange(len(X)),c]=1; return oh
    te=r.uniform(-1.5,1.5,(20000,2))
    return dict(dim=2,O=2,mode='softmax',sample=lambda rng,n:rng.uniform(-1.5,1.5,(n,2)),
        truth=truth,propose=lambda rng,past,n:np.clip(past[rng.integers(0,len(past),n)]+rng.normal(0,0.25,(n,2)),-1.5,1.5),
        test=(te,truth(te),None))
def D_sine(seed):
    r=np.random.default_rng(seed); f=r.uniform(1,6,3); ph=r.uniform(0,6,3)
    def truth(X): v=np.sin(f[0]*X[:,0]+ph[0])+np.sin(f[1]*X[:,1]+ph[1])+0.5*np.sin(f[2]*(X[:,0]+X[:,1])); return v[:,None].astype(np.float32)
    te=r.uniform(-2,2,(20000,2))
    return dict(dim=2,O=1,mode='regress',sample=lambda rng,n:rng.uniform(-2,2,(n,2)),
        truth=truth,propose=lambda rng,past,n:np.clip(past[rng.integers(0,len(past),n)]+rng.normal(0,0.3,(n,2)),-2,2),
        test=(te,truth(te),None),tol=float(0.3*np.std(truth(te))))
def D_ca(seed):
    r=np.random.default_rng(seed); rule=r.integers(0,2,32)  # 5-neighborhood rule
    N=16
    def nxt(row):
        idx=np.zeros(len(row),dtype=int)
        for k,sh in enumerate([-2,-1,0,1,2]): idx+= (np.roll((row>0).astype(int),sh,axis=1)<<k).sum(0) if False else 0
        b=(row>0).astype(int); key=np.zeros((b.shape[0],N),dtype=int)
        for k,sh in enumerate([-2,-1,0,1,2]): key+=np.roll(b,sh,axis=1)*(1<<k)
        return rule[key].astype(np.float32)
    def truth(X): return nxt(X)
    te=r.integers(0,2,(4000,N))*2-1.0
    return dict(dim=N,O=N,mode='multilabel',sample=lambda rng,n:(rng.integers(0,2,(n,N))*2-1.0),
        truth=truth,propose=lambda rng,past,n:_flip(rng,past,n,N),test=(te,truth(te),None))

DOMS={'logic_uniform':D_logic_uniform,'logic_regime':D_logic_regime,'parity':D_parity,'needle':D_needle,
      'teacher_mlp':D_teacher,'shells':D_shells,'polytope':D_polytope,'spiral':D_spiral,'sine_reg':D_sine,'cellular':D_ca}

if __name__=='__main__':
    budget=1200; seeds=range(2); only=sys.argv[1:] or list(DOMS)
    print(f'{"domain":14s}{"random":>12s}{"uncertainty":>14s}{"novunc":>12s}{"  best lift (hard region in [])":s}')
    for name in only:
        res={}
        for st in ['random','uncertainty','novunc']:
            rs=[learn(DOMS[name](s),st,budget,s) for s in seeds]
            ov=np.mean([r[0] for r in rs]); hd=[r[1] for r in rs if r[1] is not None]
            res[st]=(ov, np.mean(hd) if hd else None)
        def fmt(v): o,h=v; return f'{o:.0%}'+(f'[{h:.0%}]' if h is not None else '')
        best=max(res['uncertainty'][0],res['novunc'][0]); lift=best-res['random'][0]
        hard_note=''
        if res['random'][1] is not None:
            bh=max(res['uncertainty'][1],res['novunc'][1]); hard_note=f'  hard: {res["random"][1]:.0%}->{bh:.0%}'
        print(f'{name:14s}{fmt(res["random"]):>12s}{fmt(res["uncertainty"]):>14s}{fmt(res["novunc"]):>12s}  +{lift:.0%}{hard_note}',flush=True)
