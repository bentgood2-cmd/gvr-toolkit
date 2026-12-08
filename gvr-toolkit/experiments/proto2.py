"""Active-learning prototype, iteration 2."""

import subprocess,re,numpy as np,sys
img=open('selfnet','rb').read()
out=subprocess.run(['objdump','-D','-b','binary','-mi386:x86-64','-M','intel','--start-address=0x78','--stop-address=0x8b0','selfnet'],capture_output=True,text=True).stdout
ins=[]
for ln in out.splitlines():
    m=re.match(r'\s+([0-9a-f]+):\t((?:[0-9a-f]{2} )+)\s*\t?(.*)',ln)
    if m: ins.append((int(m.group(1),16),len(m.group(2).split())))
print(len(ins),'instructions')
def bits(o): 
    b=img[o:o+16].ljust(16,b'\0'); return np.array([1.0 if (x>>k)&1 else -1.0 for x in b for k in range(8)])
X=np.array([bits(o) for o,_ in ins]); Y=np.array([l for _,l in ins])
enc=[img[o:o+l] for o,l in ins]
te=np.arange(len(ins))%4==3; tr=~te
novel=np.array([te[i] and enc[i] not in set(enc[j] for j in np.where(tr)[0]) for i in range(len(ins))])
print('test',te.sum(),'novel test',novel.sum())
NH=int(sys.argv[1]); lr=float(sys.argv[2]); rng=np.random.default_rng(0)
W1=rng.uniform(-1,1,(128,NH))*0.1; B1=np.zeros(NH); W2=rng.uniform(-1,1,(NH,16))*0.1; B2=np.zeros(16)
def fwd(x):
    z=x@W1+B1; a=z/(1+abs(z)); return z,a,a@W2+B2
for ep in range(1,301):
    for i in rng.permutation(np.where(tr)[0]):
        z,a,l=fwd(X[i]); p=np.exp(l-l.max()); p/=p.sum(); p[Y[i]]-=1; g=p*lr
        dh=W2@g; W2-=np.outer(a,g); B2-=g; dz=dh/(1+abs(z))**2; W1-=np.outer(X[i],dz); B1-=dz
    if ep%50==0:
        pr=np.array([fwd(x)[2].argmax() for x in X]); c=pr==Y
        print(ep,'train',c[tr].mean().round(3),'test',c[te].mean().round(3),'novel',c[novel].mean().round(3))
