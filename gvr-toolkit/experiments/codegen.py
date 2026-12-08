"""Toy discrete-diffusion (mask-predict) code generator with verifier-guided decoding and
an interpreter oracle: generate a whole program at once, then check it against the oracle."""

# Toy "write code" closed loop: discrete-diffusion generator + learned validity surrogate +
# real interpreter oracle. Claim under test: surrogate-guided decoding produces more programs
# that actually run than unguided decoding, at equal generator quality.
import numpy as np, sys, warnings
warnings.filterwarnings('ignore')
TOKS=list("123456789+-*()x"); V=len(TOKS); MASK=V; L=9
rng0=np.random.default_rng(0)

def valid(ids):
    s="".join(TOKS[i] for i in ids)
    try:
        r=eval(s,{"__builtins__":{}},{"x":2})
        return 1 if isinstance(r,(int,float)) and np.isfinite(r) else 0
    except Exception:
        return 0

def value(ids):
    s="".join(TOKS[i] for i in ids)
    try:
        r=eval(s,{"__builtins__":{}},{"x":2})
        return r if isinstance(r,(int,float)) and np.isfinite(r) else None
    except Exception:
        return None
def solves(ids,spec):
    v=value(ids)
    return 1 if (v is not None and spec(v)) else 0

def onehot(seqs, with_mask=True):  # seqs: (n,L) ids (MASK allowed) -> (n, L*(V(+1)))
    C=V+1 if with_mask else V
    oh=np.zeros((len(seqs),L,C),np.float32)
    for i,s in enumerate(seqs):
        for j,t in enumerate(s): oh[i,j,t]=1
    return oh.reshape(len(seqs),-1)

class Net:
    def __init__(s,D,O,mode,seed,nh=128):
        r=np.random.default_rng(seed); s.mode=mode
        s.W1=r.uniform(-1,1,(D,nh))/np.sqrt(D); s.b1=np.zeros(nh)
        s.W2=r.uniform(-1,1,(nh,O))/np.sqrt(nh); s.b2=np.zeros(O)
        s.st={}; s.t=0
    def out(s,X):
        a=X@s.W1+s.b1; a=a/(1+np.abs(a)); l=a@s.W2+s.b2
        if s.mode=='sig': return a,1/(1+np.exp(-l))
        return a,l
    def step(s,X,Y,lr=0.004):
        pre=X@s.W1+s.b1; a=pre/(1+np.abs(pre)); l=a@s.W2+s.b2
        if s.mode=='sig': p=1/(1+np.exp(-l)); g=(p-Y)/len(X)
        else:  # softmax per L positions
            l3=l.reshape(len(X),L,V); e=np.exp(l3-l3.max(2,keepdims=True)); p=e/e.sum(2,keepdims=True)
            g=((p-Y.reshape(len(X),L,V))/len(X)).reshape(len(X),-1)
        gW2=a.T@g; gb2=g.sum(0); dz=(g@s.W2.T)/(1+np.abs(pre))**2; gW1=X.T@dz; gb1=dz.sum(0)
        s.t+=1;b1,b2=0.9,0.999
        for P,gg,m,v in[(s.W1,gW1,'mW1','vW1'),(s.b1,gb1,'mb1','vb1'),(s.W2,gW2,'mW2','vW2'),(s.b2,gb2,'mb2','vb2')]:
            M=s.st.setdefault(m,np.zeros_like(P));Vv=s.st.setdefault(v,np.zeros_like(P))
            M[:]=b1*M+(1-b1)*gg;Vv[:]=b2*Vv+(1-b2)*gg*gg
            P-=lr*(M/(1-b1**s.t))/(np.sqrt(Vv/(1-b2**s.t))+1e-8)

def collect_valid(rng,budget):
    out=[]
    for _ in range(budget):
        s=rng.integers(0,V,L)
        if valid(s): out.append(s.copy())
    return out

def train_denoiser(data,seed,epochs=60):
    D=Net(L*(V+1),L*V,'soft',seed)
    data=np.array(data); rng=np.random.default_rng(seed+1)
    for _ in range(epochs):
        idx=rng.permutation(len(data))
        for c in np.array_split(idx,max(1,len(idx)//64)):
            b=data[c].copy(); m=rng.random(b.shape)<rng.uniform(0.2,0.9)
            inp=b.copy(); inp[m]=MASK
            D.step(onehot(inp),onehot(b,False),)
    return D

def train_surrogate(seed,budget,strategy,seed_valid,label):
    Vn=Net(L*(V+1),1,'sig',seed); rng=np.random.default_rng(seed+2)
    X=[];Y=[]
    def add(seqs):
        for s in seqs: X.append(s.copy());Y.append(label(s))
    add([rng.integers(0,V,L) for _ in range(budget//4)])                 # random
    add([seed_valid[rng.integers(0,len(seed_valid))] for _ in range(budget//8)])  # positives
    def fit(ep):
        Xo=onehot(np.array(X)); Yy=np.array(Y,np.float32)[:,None]
        for _ in range(ep):
            idx=rng.permutation(len(X))
            for c in np.array_split(idx,max(1,len(idx)//64)): Vn.step(Xo[c],Yy[c])
    fit(40)
    while len(X)<budget:
        if strategy=='active':
            pool=[rng.integers(0,V,L) for _ in range(400)]
            # perturb known valids too, to probe the boundary
            pool+=[ (seed_valid[rng.integers(0,len(seed_valid))]).copy() for _ in range(400)]
            for p in pool[-400:]:
                for _ in range(rng.integers(1,3)): p[rng.integers(0,L)]=rng.integers(0,V)
            _,pv=Vn.out(onehot(np.array(pool))); unc=-np.abs(pv[:,0]-0.5)
            sel=[pool[i] for i in np.argsort(-unc)[:100]]
        else:
            sel=[rng.integers(0,V,L) for _ in range(100)]
        add(sel); fit(6)
    return Vn, np.mean(Y)

def decode(D,Vn,n,seed,guided,lam=3.0,topk=5):
    rng=np.random.default_rng(seed)
    seq=np.full((n,L),MASK)
    order=np.array([rng.permutation(L) for _ in range(n)])
    for step in range(L):
        pos=order[:,step]
        _,logit=D.out(onehot(seq)); logit=logit.reshape(n,L,V)
        for i in range(n):
            lg=logit[i,pos[i]]; pr=np.exp(lg-lg.max()); pr/=pr.sum()
            if not guided:
                seq[i,pos[i]]=rng.choice(V,p=pr)
            else:
                cand=np.argsort(-pr)[:topk]; scores=[]
                trial=np.repeat(seq[i:i+1],len(cand),0)
                for k,c in enumerate(cand): trial[k,pos[i]]=c
                _,vv=Vn.out(onehot(trial))
                sc=np.log(pr[cand]+1e-9)+lam*np.log(vv[:,0]+1e-9)
                seq[i,pos[i]]=cand[np.argmax(sc)]
    return seq

SPECS={'==24':lambda v:v==24,'%7==0':lambda v:v%7==0 if isinstance(v,int) else False,'in[40,60]':lambda v:40<=v<=60,'>40':lambda v:v>40,'even':lambda v:isinstance(v,int) and v%2==0}
if __name__=='__main__' and (len(sys.argv)<=1 or sys.argv[1]!='loop'):
    seed=int(sys.argv[1]) if len(sys.argv)>1 else 0
    specname=sys.argv[2] if len(sys.argv)>2 else '%7==0'
    spec=SPECS[specname]; rng=np.random.default_rng(seed)
    seedv=collect_valid(rng,40000)
    base_solve=np.mean([solves(s,spec) for s in seedv])      # among valid programs
    D=train_denoiser(seedv,seed)
    label=lambda s: solves(s,spec)
    print(f'seed {seed} spec "{specname}": {len(seedv)} valid seeds, base solve-rate among valid {base_solve:.1%}')
    for strat in ['random','active']:
        Vn,poslab=train_surrogate(seed,2000,strat,seedv,label)
        g_un=decode(D,Vn,400,seed+1,False); g_gd=decode(D,Vn,400,seed+2,True)
        uv=np.mean([valid(s) for s in g_un]); us=np.mean([solves(s,spec) for s in g_un])
        gv=np.mean([valid(s) for s in g_gd]); gs=np.mean([solves(s,spec) for s in g_gd])
        print(f'  surrogate({strat:6s}) +labels {poslab:.0%}pos | unguided: valid {uv:.0%} solve {us:.0%}  ->  GUIDED: valid {gv:.0%} solve {gs:.0%}',flush=True)

def rerank(D,Vn,n,seed,spec,topfrac=0.25):
    seqs=decode(D,Vn,n,seed,False)
    _,p=Vn.out(onehot(seqs)); k=int(n*topfrac)
    top=seqs[np.argsort(-p[:,0])[:k]]
    base=np.mean([solves(s,spec) for s in seqs]); sel=np.mean([solves(s,spec) for s in top])
    return base, sel, seqs

def closed_loop(seed, specname, rounds=5, feedback=True):
    import numpy as np
    spec=SPECS[specname]; rng=np.random.default_rng(seed)
    data=collect_valid(rng,40000); label=lambda s: solves(s,spec)
    Vn,pos=train_surrogate(seed,2500,'active',data,label)
    hist=[]
    for r in range(rounds):
        D=train_denoiser(data,seed+r,epochs=45)
        base,sel,seqs=rerank(D,Vn,800,seed+100+r,spec)
        hist.append((base,sel))
        if feedback:
            solved=[s for s in seqs if solves(s,spec)]
            # dedup-ish: cap how many we add so data doesn't explode
            data=data+solved[:400]
    return hist

if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='loop':
    specname=sys.argv[2] if len(sys.argv)>2 else '%7==0'
    print(f'=== surrogate reranking + closed-loop self-improvement, spec "{specname}" ===')
    for strat in ['random','active']:
        rng=np.random.default_rng(1); data=collect_valid(rng,40000); label=lambda s:solves(s,SPECS[specname])
        D=train_denoiser(data,1); Vn,pos=train_surrogate(1,2500,strat,data,label)
        base,sel,_=rerank(D,Vn,1200,99,SPECS[specname])
        print(f'surrogate({strat:6s}): unguided solve {base:.0%}  ->  surrogate-reranked top-25% solve {sel:.0%}   (verifier picks winners without executing)')
    print('\nclosed loop (active surrogate; feed oracle-verified solutions back into the generator):')
    h=closed_loop(1,specname,rounds=5,feedback=True)
    hc=closed_loop(1,specname,rounds=5,feedback=False)
    for r,((b,s),(bc,sc)) in enumerate(zip(h,hc)):
        print(f'  round {r}: generation solve-rate  with-feedback {b:.0%}  |  control(no feedback) {bc:.0%}')
