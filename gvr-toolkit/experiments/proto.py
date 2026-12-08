"""Active-learning prototype: baseline comparison of selection vs random sampling."""

import numpy as np, sys, time
d=np.frombuffer(open('xornet','rb').read().rstrip(b'\0'),dtype=np.uint8)
N=len(d); K=4; D=8; PB=12; NH=int(sys.argv[1]); lr=float(sys.argv[2]); EP=int(sys.argv[3])
rng=np.random.default_rng(1)
E=rng.uniform(-1,1,(256,D)); NI=K*D+PB
W1=rng.uniform(-1,1,(NI,NH))*float(sys.argv[4]); B1=np.zeros(NH)
W2=rng.uniform(-1,1,(NH,256))*float(sys.argv[5]); B2=np.zeros(256)
pad=np.concatenate([np.zeros(K,np.uint8),d])
pos=np.array([[1.0 if (i>>b)&1 else -1.0 for b in range(PB)] for i in range(N)])
t0=time.time()
for ep in range(1,EP+1):
    loss=0;acc=0
    for i in range(N):
        ctx=pad[i:i+K]; x=np.concatenate([E[ctx].ravel(),pos[i]])
        z=x@W1+B1; a=z/(1+abs(z)); l=a@W2+B2
        p=np.exp(l-l.max()); p/=p.sum(); tg=d[i]
        loss-=np.log2(p[tg]); acc+= l.argmax()==tg
        g=p.copy(); g[tg]-=1; g*=lr
        dh=W2@g; W2-=np.outer(a,g); B2-=g
        dz=dh/(1+abs(z))**2
        dx=W1@dz; W1-=np.outer(x,dz); B1-=dz
        E[ctx]-=dx[:K*D].reshape(K,D)  # note: repeated ctx bytes -> last write wins in numpy fancy idx
    if ep%5==0 or acc==N: print(ep,round(loss/N,4),acc,N,round(time.time()-t0,1),flush=True)
    if acc==N: break
