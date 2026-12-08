"""Small optimization prototype for the learning loop."""

# Optimize the acquisition rule: sample-efficiency curves on the uneven target.
# Baselines: random, uncertainty. New: committee (2-net disagreement + ensemble), novunc (uncertainty + coverage bonus).
import numpy as np, sys
from proto_active import make_circuit, feats, Net, NIN, NOUT, NH, VAL

def run(seed, strategy, budget):
    Y,regime = make_circuit(seed); rng=np.random.default_rng(seed*13+5)
    net=Net(seed); net2=Net(seed+101) if strategy=='committee' else None
    queried=set(); Xi=[]; counts=np.zeros(256)
    def train(epochs):
        idx=np.array(Xi,dtype=np.uint32); X=feats(idx); T=Y[idx]
        for _ in range(epochs):
            p=rng.permutation(len(idx))
            for c in np.array_split(p,max(1,len(p)//64)):
                net.step(X[c],T[c])
                if net2 is not None: net2.step(X[c],T[c])
    init=rng.integers(0,2**NIN,100,dtype=np.uint32)
    for i in init: queried.add(int(i)); counts[i>>8]+=1
    Xi+=list(init); train(25)
    while len(queried) < budget:
        tr=np.array(Xi,dtype=np.uint32); val=tr[-VAL:]
        base=tr[rng.integers(0,len(tr),1200)]; nf=rng.integers(1,4,1200); cand=base.copy()
        for k in range(1200):
            for _ in range(nf[k]): cand[k]^=np.uint32(1<<rng.integers(0,NIN))
        Xc=feats(cand); _,_,_,pc=net.fwd(Xc)
        if strategy=='random':
            pick=cand[:100]
        elif strategy=='uncertainty':
            ent=-(pc*np.log(pc+1e-9)+(1-pc)*np.log(1-pc+1e-9)).sum(1); pick=cand[np.argsort(-ent)[:100]]
        elif strategy=='committee':
            _,_,_,p2=net2.fwd(Xc); dis=((pc-p2)**2).sum(1); pick=cand[np.argsort(-dis)[:100]]
        elif strategy=='novunc':
            ent=-(pc*np.log(pc+1e-9)+(1-pc)*np.log(1-pc+1e-9)).sum(1)
            bonus=1.0/np.sqrt(1+counts[cand>>8]); pick=cand[np.argsort(-(ent+3.0*bonus))[:100]]
        pick=np.array([int(i) for i in pick if int(i) not in queried][:100],dtype=np.uint32)
        if len(pick)==0: pick=rng.integers(0,2**NIN,100,dtype=np.uint32)
        for i in pick: queried.add(int(i)); counts[i>>8]+=1
        Xi+=list(pick); train(6)
    allidx=np.arange(2**NIN,dtype=np.uint32); mask=np.ones(2**NIN,bool); mask[np.array(sorted(queried),dtype=np.uint32)]=False
    te=allidx[mask]; reg=regime[te]>0; em=[]
    for c in np.array_split(te,32):
        _,_,_,p=net.fwd(feats(c))
        if net2 is not None: _,_,_,q=net2.fwd(feats(c)); p=(p+q)/2
        em.append(((p>0.5)==(Y[c]>0.5)).all(1))
    em=np.concatenate(em)
    return em.mean(), (em[reg].mean() if reg.any() else 0)

if __name__=='__main__':
    seeds=range(3)
    print(f'{"strategy":12s}' + ''.join(f'{"B="+str(b):>22s}' for b in [700,1100,1500]))
    for st in ['random','uncertainty','committee','novunc']:
        cells=[]
        for b in [700,1100,1500]:
            rs=[run(s,st,b) for s in seeds]
            cells.append(f'{np.mean([r[0] for r in rs]):.0%}/{np.mean([r[1] for r in rs]):.0%}')
        print(f'{st:12s}' + ''.join(f'{c:>22s}' for c in cells), flush=True)
    print('\ncells = overall / HARD-region exact-match, averaged over 3 seeds')
