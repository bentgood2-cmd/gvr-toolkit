"""Active-learning study using gradient-alignment / surprise (curiosity) fitness to pick
the most informative next example."""

# Domain-general active learner: the SAME mechanism selfnet uses (choose the experiment that
# most improves you), with the x86 black box swapped for a hidden random logic circuit.
# Fully enumerable: exact accuracy over all 2^16 inputs. Fixed query budget per strategy.
import numpy as np, sys

NIN, NOUT, DEPTH = 16, 8, 60
BUDGET = 1500            # oracle queries each strategy may spend
BATCH  = 100             # queries added per generation
POOL   = 1200            # candidate queries considered per generation
NH     = 96
VAL    = 600             # held-out queried points for learning-progress + calibration

def make_circuit(seed):
    rng = np.random.default_rng(seed)
    allin = np.arange(2**NIN, dtype=np.uint32)
    bits = ((allin[:,None] >> np.arange(NIN)) & 1).astype(np.int8)   # 65536 x NIN
    wires = [bits[:,i] for i in range(NIN)]
    OPS = ['and','or','xor','nand','nor','xnor','andnot']
    for _ in range(DEPTH):
        a,b = rng.integers(0,len(wires),2); op = rng.choice(OPS)
        x,y = wires[a], wires[b]
        w = {'and':x&y,'or':x|y,'xor':x^y,'nand':1-(x&y),'nor':1-(x|y),'xnor':1-(x^y),'andnot':x&(1-y)}[op]
        wires.append(w.astype(np.int8))
    outs = rng.choice(range(NIN, len(wires)), NOUT, replace=False)
    hard = np.stack([wires[o] for o in outs],1).astype(np.float32)   # complex outputs
    # simple regime: outputs = a few raw input bits
    simp = bits[:, rng.choice(range(NIN), NOUT, replace=False)].astype(np.float32)
    rbits = rng.choice(range(NIN), 4, replace=False)
    regime = (bits[:,rbits].all(1)).astype(np.float32)               # ~1/16 of inputs are "hard"
    Y = np.where(regime[:,None]>0, hard, simp)
    return Y, regime

def feats(idx):  # input index -> +/-1 feature vector
    return (((idx[:,None] >> np.arange(NIN)) & 1)*2-1).astype(np.float32)

class Net:
    def __init__(s,seed):
        r=np.random.default_rng(seed+777)
        s.W1=r.uniform(-1,1,(NIN,NH))*0.1; s.b1=np.zeros(NH)
        s.W2=r.uniform(-1,1,(NH,NOUT))*0.1; s.b2=np.zeros(NOUT)
        s.mW1=np.zeros_like(s.W1);s.vW1=np.zeros_like(s.W1);s.mb1=np.zeros(NH);s.vb1=np.zeros(NH)
        s.mW2=np.zeros_like(s.W2);s.vW2=np.zeros_like(s.W2);s.mb2=np.zeros(NOUT);s.vb2=np.zeros(NOUT);s.t=0
    def fwd(s,X):
        z=X@s.W1+s.b1; a=z/(1+np.abs(z)); l=a@s.W2+s.b2; return z,a,l,1/(1+np.exp(-l))
    def step(s,X,Y,lr=0.003):
        z,a,l,p=s.fwd(X); g=(p-Y)/len(X)
        gW2=a.T@g; gb2=g.sum(0); dh=g@s.W2.T; dz=dh/(1+np.abs(z))**2
        gW1=X.T@dz; gb1=dz.sum(0); s.t+=1; b1,b2=0.9,0.999
        for P,g_,m,v in [(s.W1,gW1,'mW1','vW1'),(s.b1,gb1,'mb1','vb1'),(s.W2,gW2,'mW2','vW2'),(s.b2,gb2,'mb2','vb2')]:
            M=getattr(s,m);V=getattr(s,v);M[:]=b1*M+(1-b1)*g_;V[:]=b2*V+(1-b2)*g_*g_
            P-=lr*(M/(1-b1**s.t))/(np.sqrt(V/(1-b2**s.t))+1e-8)
    def grads_each(s,X,Y):      # per-sample flattened gradient (for learning-progress alignment)
        z,a,l,p=s.fwd(X); g=p-Y; dz=(g@s.W2.T)/(1+np.abs(z))**2
        # outer products per sample, flattened
        gW1=(X[:,:,None]*dz[:,None,:]).reshape(len(X),-1)
        gW2=(a[:,:,None]*g[:,None,:]).reshape(len(X),-1)
        return np.concatenate([gW1,dz,gW2,g],1)

def run(seed, strategy):
    Y,regime = make_circuit(seed); rng=np.random.default_rng(seed*13+5)
    net=Net(seed); queried=set(); Xi=[]
    def oracle(idxs):
        for i in idxs: queried.add(int(i))
        return idxs
    # seed pool
    init=rng.integers(0,2**NIN,BATCH,dtype=np.uint32); oracle(init); Xi+=list(init)
    def train(idx,epochs):
        idx=np.array(idx,dtype=np.uint32); X=feats(idx); T=Y[idx]
        for _ in range(epochs):
            p=rng.permutation(len(idx))
            for c in np.array_split(p,max(1,len(p)//64)): net.step(X[c],T[c])
    train(Xi,25)
    while len(queried) < BUDGET:
        tr=np.array(Xi,dtype=np.uint32); val=tr[-VAL:] if len(tr)>VAL else tr
        base=tr[rng.integers(0,len(tr),POOL)]
        nflip=rng.integers(1,4,POOL)
        cand=base.copy()
        for k in range(POOL):
            for _ in range(nflip[k]): cand[k]^=np.uint32(1<<rng.integers(0,NIN))
        if strategy=='random':
            pick=cand[:BATCH]
        else:
            Xc=feats(cand); _,_,_,pc=net.fwd(Xc)
            if strategy=='uncertainty':
                ent=-(pc*np.log(pc+1e-9)+(1-pc)*np.log(1-pc+1e-9)).sum(1)
                pick=cand[np.argsort(-ent)[:BATCH]]
            elif strategy=='learnprog':
                gval=net.grads_each(feats(val),Y[val]).mean(0)
                gc=net.grads_each(Xc,(pc>0.5).astype(np.float32))  # predicted labels (unlabeled scoring)
                align=gc@gval
                pick=cand[np.argsort(-align)[:BATCH]]
        pick=np.array([int(i) for i in pick if int(i) not in queried][:BATCH],dtype=np.uint32)
        if len(pick)==0: pick=rng.integers(0,2**NIN,BATCH,dtype=np.uint32)
        oracle(pick); Xi+=list(pick); train(Xi,6)
    # exact test over ALL inputs never queried
    allidx=np.arange(2**NIN,dtype=np.uint32); mask=np.ones(2**NIN,bool)
    qi=np.array(sorted(queried),dtype=np.uint32); mask[qi]=False
    te=allidx[mask]
    accs=[]
    for c in np.array_split(te, 32):
        _,_,_,p=net.fwd(feats(c)); accs.append(((p>0.5)==(Y[c]>0.5)).all(1))
    em=np.concatenate(accs); reg=regime[te]>0
    exact=em.mean(); hard=em[reg].mean() if reg.any() else 0; easy=em[~reg].mean()
    # calibrated confidence: fit exponent on held-out queried points so mean conf == accuracy
    hv=np.array(sorted(queried),dtype=np.uint32)[-VAL:]
    _,_,_,pv=net.fwd(feats(hv)); cv=np.prod(np.maximum(pv,1-pv),1)
    accv=((pv>0.5)==(Y[hv]>0.5)).all(1).mean()
    lo,hi=0.01,50.0
    for _ in range(60):
        a=(lo+hi)/2
        if (cv**a).mean()>accv: lo=a
        else: hi=a
    A=(lo+hi)/2
    confs=[]
    for c in np.array_split(te,32):
        _,_,_,p=net.fwd(feats(c)); confs.append(np.prod(np.maximum(p,1-p),1)**A)
    cf=np.concatenate(confs)
    return exact, hard, easy, len(queried), reg.mean(), cf.mean(), cf[~reg].mean(), cf[reg].mean(), easy, hard

if __name__=='__main__':
    strat=sys.argv[1] if len(sys.argv)>1 else 'all'
    strategies=[strat] if strat!='all' else ['random','uncertainty','learnprog']
    for st in strategies:
        rs=[run(s,st) for s in range(int(sys.argv[2]) if len(sys.argv)>2 else 3)]
        ex=np.mean([r[0] for r in rs]); hard=np.mean([r[1] for r in rs]); easy=np.mean([r[2] for r in rs])
        cE=np.mean([r[6] for r in rs]); cH=np.mean([r[7] for r in rs])
        print(f'{st:12s} budget={rs[0][3]:5d}  overall {ex:.1%} | easy: KNOWS {cE:.0%} / IS {easy:.0%} | HARD: KNOWS {cH:.0%} / IS {hard:.0%}',flush=True)
