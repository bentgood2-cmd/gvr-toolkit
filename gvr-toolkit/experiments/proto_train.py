"""Minimal training-loop prototype for the active-learning experiments."""

import sys
sys.argv=[sys.argv[0],'qq_s1','q_s1','32','aug','exam']
exec(open('proto_conv.py').read().split("for name,mk in")[0])
import time
def run(nh,epochs,opt,lr,seed=0):
    torch.manual_seed(seed); m=Flat(nh)
    o=torch.optim.Adam(m.parameters(),lr=lr) if opt=='adam' else torch.optim.SGD(m.parameters(),lr=lr)
    idx=torch.tensor(train); t=time.time()
    for ep in range(epochs):
        perm=idx[torch.randperm(len(idx))]
        for i in perm.split(32):
            xb=X[i].clone(); l=L[i]; pos=torch.arange(128)[None,:]; keep=pos<(l[:,None]*8)
            xb=torch.where(keep|(l[:,None]==0),xb,torch.randint(0,2,xb.shape).float()*2-1)
            out=m(xb)
            ll=nn.functional.cross_entropy(out[:,:16],l.clamp(min=0),reduction='none')*(l>0)
            lb=nn.functional.binary_cross_entropy_with_logits(out[:,16:],Yb[i],reduction='none').sum(1)
            loss=(ll+lb).sum(); o.zero_grad(); loss.backward(); o.step()
    with torch.no_grad():
        out=m(XN); pl=out[:,1:16].argmax(1)+1; pb=(out[:,16:]>0)
        lo=fo=bo=0
        for k,(a,tl,tb,u) in enumerate(NW):
            pred=sum(1<<j for j in range(34) if pb[k,j]); mask=~(1<<32) if u else ~0
            ok=(pred&mask)==(tb&mask); lo+=int(pl[k])==tl; fo+=ok; bo+=ok and int(pl[k])==tl
        n=len(NW)
    print(f'nh={nh:4d} epochs={epochs:3d} {opt:4s} lr={lr:<6} exam: len {lo/n:.1%} effects {fo/n:.1%} both {bo/n:.1%}  ({time.time()-t:.0f}s)',flush=True)
for cfg in [(256,15,"adam",0.001),(256,40,"adam",0.002),(256,60,"adam",0.001)]:
    run(*cfg)
