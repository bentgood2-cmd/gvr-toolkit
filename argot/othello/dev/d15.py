import pickle,time,sys; from rules import *; from parts import *; from cons import *; from board import *
Rd=pickle.load(open('/tmp/Rd.pkl','rb')); M=O(); t0=time.time(); NG=int(sys.argv[1])
def data(n,seed):
    G,T=games(n,seed); V=[];Q=[]
    with torch.no_grad():
        for i in range(0,n,250): H=M.upto(T[i:i+250],5); V.append(Rd.val(H.numpy())); Q.append((M.rest(H,5).softmax(-1)>.01).numpy()[...,1:])
    return G,T.numpy(),np.concatenate(V),np.concatenate(Q)
G,T,V,Q=data(NG,11); g,t,v,q=data(300,12); R=Rules(V,T,Q); print('learned',time.time()-t0,flush=True); pickle.dump(R,open('/tmp/Rules.pkl','wb'))
sg=Rd.par>=0
iou=lambda p,y:(p&y).sum()/(p|y).sum()
a=R.answer(v[:,4:54].reshape(-1,R.n)); y=q[:,4:54].reshape(-1,60); print('answers from the parts: overlap',iou(a,y),'exact',(a==y).all(1).mean())
rng=np.random.default_rng(3); gi=np.repeat(np.arange(300),4); st=rng.integers(4,44,len(gi)); w=v[gi,st]; w0=w.copy()
for k in range(1,11):
    w=R.step(w,t[gi,st+k]); tr=v[gi,st+k]; y=q[gi,st+k]; p=R.answer(w); r=R.answer(tr)
    if k in(1,2,3,5,10): print(k,'moves on: parts right',(w==tr).mean().round(4),'signed',(w==tr)[:,sg].mean().round(4),'| unchanged',(w0==tr).mean().round(3),(w0==tr)[:,sg].mean().round(3),'| answers overlap',iou(p,y).round(3),'exact',(p==y).all(1).mean().round(3),'| read directly',iou(r,y).round(3),(r==y).all(1).mean().round(3),'| stale',iou(q[gi,st],y).round(3),flush=True)
