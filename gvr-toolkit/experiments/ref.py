"""Shared reference implementations / helpers used by the prototype experiments."""

# Exact mirror of selfnet.asm: same xorshift init, layouts, sequential embedding updates.
import numpy as np, sys
img=open(sys.argv[1],'rb').read(); N=len(img)
K,D,PB,NH=4,8,12,64; NI=K*D+PB; lr=float(sys.argv[2]); EP=int(sys.argv[3])
s=0x9E3779B97F4A7C15; M=(1<<64)-1
def rnd():
    global s
    s^=(s<<13)&M; s^=s>>7; s^=(s<<17)&M
    return (s>>11)*2.0**-52-1.0
E=np.array([rnd() for _ in range(256*D)]).reshape(256,D)
W1=np.array([rnd()*0.3 for _ in range(NI*NH)]).reshape(NI,NH)
W2=np.array([rnd()*0.2 for _ in range(NH*256)]).reshape(NH,256)
B1=np.zeros(NH); B2=np.zeros(256)
pad=bytes(K)+img
pos=np.array([[1.0 if (i>>b)&1 else -1.0 for b in range(PB)] for i in range(N)])
def fwd(ctx,i):
    x=np.concatenate([E[list(ctx)].ravel(),pos[i]]); z=B1+x@W1; a=z/(1+abs(z)); l=B2+a@W2
    return x,z,a,l
for ep in range(1,EP+1):
    loss=0
    for i in range(N):
        ctx=pad[i:i+K]; x,z,a,l=fwd(ctx,i)
        p=np.exp(l-l.max()); p/=p.sum(); t=pad[i+K]
        loss-=np.log2(p[t]); g=p; g[t]-=1; g*=lr
        dh=W2@g; W2-=np.outer(a,g); B2-=g
        dz=dh/(1+abs(z))**2; dx=W1@dz; W1-=np.outer(x,dz); B1-=dz
        for k in range(K): E[ctx[k]]-=dx[k*D:(k+1)*D]
    gen=bytearray(K); m=0
    for i in range(N):
        b=int(fwd(gen[i:i+K],i)[3].argmax()); gen.append(b); m+= b==img[i]
    print(ep,f'{loss/N:.4f}',m,flush=True)
