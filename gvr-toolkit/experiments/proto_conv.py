"""Convergence study for the active-learning loop: when and how fast selection converges."""

import torch,torch.nn as nn,numpy as np,subprocess,re,sys,io,contextlib
from x86sem import sem,bits_from,G64
torch.set_num_threads(2)
run=sys.argv[1]; binf=sys.argv[2]
EXAM='exam' in sys.argv
img=open(binf,'rb').read()
def bitsv(b): b=b.ljust(16,b'\0')[:16]; return [1.0 if (x>>k)&1 else -1.0 for x in b for k in range(8)]
own=[l.split() for l in open(f'{run}/observations.txt')]
exp=[l.split() for l in open(f'{run}/experiments.txt')]
X=[];L=[];Y=[];S=[]
for o,ln,y,s in own:
    o=int(o,16); X.append(bitsv(img[o:o+16])); L.append(int(ln)); Y.append(int(y,16)); S.append(int(s))
own_train=[i for i,s in enumerate(S) if s==0]
for h,ln,y,s in exp:
    X.append(bitsv(bytes.fromhex(h))); L.append(int(ln)); Y.append(int(y,16)); S.append(int(s))
X=torch.tensor(X); L=torch.tensor(L); S=torch.tensor(S)
Yb=torch.tensor([[ (y>>k)&1 for k in range(34)] for y in Y],dtype=torch.float32)
train=[i for i in range(len(S)) if S[i] in (0,3)]+own_train*9
# never-watched truth
probe={int(l.split()[0],16) for l in open(f'{run}/probe.txt')}
nm=subprocess.run(['objdump','--insn-width=16','-D','-b','binary','-mi386:x86-64','-M','intel',f'--start-address={min(probe)}',binf],capture_output=True,text=True).stdout
watched={int(o,16) for o,*_ in own}
NW=[]
for ln in nm.splitlines():
    m=re.match(r'\s+([0-9a-f]+):\t((?:[0-9a-f]{2} )+)\s*\t(.*)',ln)
    if m:
        a=int(m.group(1),16)
        if a in probe and a not in watched and (EXAM==0 or (a>>8)&1):
            with contextlib.redirect_stderr(io.StringIO()): g,x,f,j,u=sem(m.group(3).strip())
            NW.append((a,len(m.group(2).split()),bits_from(g,x,f,j),u))
XN=torch.tensor([bitsv(img[a:a+16]) for a,*_ in NW])
class Flat(nn.Module):
    def __init__(s,nh=256): super().__init__(); s.h=nn.Linear(128,nh); s.o=nn.Linear(nh,50)
    def forward(s,x): z=s.h(x); return s.o(z/(1+z.abs()))
class Conv(nn.Module):
    def __init__(s,k=3,c=32,nh=256):
        super().__init__(); s.k=k; s.c=nn.Conv1d(8,c,k); s.h=nn.Linear(128+(17-k)*c,nh); s.o=nn.Linear(nh,50)
    def forward(s,x):
        b=x.view(-1,16,8).transpose(1,2); c=s.c(b); c=c/(1+c.abs())
        z=s.h(torch.cat([x,c.flatten(1)],1)); return s.o(z/(1+z.abs()))
def train_eval(model,epochs=15,seed=0):
    torch.manual_seed(seed); opt=torch.optim.SGD(model.parameters(),lr=0.02)
    idx=torch.tensor(train)
    for ep in range(epochs):
        perm=idx[torch.randperm(len(idx))]
        for i in perm.split(1 if BS==1 else BS):
            xb=X[i]; l=L[i]
            if AUG:
                xb=xb.clone(); pos=torch.arange(128)[None,:]; keep=pos<(l[:,None]*8)
                rnd=torch.randint(0,2,xb.shape).float()*2-1
                xb=torch.where(keep|(l[:,None]==0),xb,rnd)
            out=model(xb)
            ll=nn.functional.cross_entropy(out[:,:16],l.clamp(min=0),reduction='none')*(l>0)
            lb=nn.functional.binary_cross_entropy_with_logits(out[:,16:],Yb[i],reduction='none').sum(1)
            loss=(ll+lb).sum(); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        o=model(XN); pl=o[:,1:16].argmax(1)+1; pb=(o[:,16:]>0)
        lo=fo=bo=0
        for k,(a,tl,tb,u) in enumerate(NW):
            pred=sum(1<<j for j in range(34) if pb[k,j]); mask=~(1<<32) if u else ~0
            ok=(pred&mask)==(tb&mask); lo+=int(pl[k])==tl; fo+=ok; bo+=ok and int(pl[k])==tl
        n=len(NW); return lo/n,fo/n,bo/n
BS=int(sys.argv[3]) if len(sys.argv)>3 else 32
AUG='aug' in sys.argv
EXAM='exam' in sys.argv
for name,mk in ([] if "diag" in sys.argv else [('flat',lambda:Flat())]):
    r=[train_eval(mk(),seed=s) for s in range(2)]
    print(f"{name:12s} never-watched: len {np.mean([x[0] for x in r]):.1%} effects {np.mean([x[1] for x in r]):.1%} both {np.mean([x[2] for x in r]):.1%}   (n={len(NW)})",flush=True)

if 'diag' in sys.argv:
    from collections import Counter
    torch.manual_seed(0); m=Flat(); print('scores',train_eval(m))
    with torch.no_grad(): o=m(XN)
    pb=(o[:,16:]>0); cats=Counter(); mn_err=Counter(); mn_tot=Counter()
    texts={}
    for ln in nm.splitlines():
        mm=re.match(r'\s+([0-9a-f]+):\t((?:[0-9a-f]{2} )+)\s*\t(.*)',ln)
        if mm: texts[int(mm.group(1),16)]=mm.group(3).strip()
    for k,(a,tl,tb,u) in enumerate(NW):
        pred=sum(1<<j for j in range(34) if pb[k,j]); diff=pred^tb
        if u: diff&=~(1<<32)
        mn=texts[a].split()[0]; mn_tot[mn]+=1
        if diff: mn_err[mn]+=1
        if diff&0xFFFF: cats['GPR']+=1
        if diff&(0xFFFF<<16): cats['xmm']+=1
        if diff&(1<<32): cats['flags']+=1
        if diff&(1<<33): cats['jumps']+=1
    print('instructions with an error in each effect group:',dict(cats),'of',len(NW))
    print('worst mnemonics (errors/total):',[(m,mn_err[m],mn_tot[m]) for m,_ in mn_err.most_common(12)])
    # is the right answer even in the training distribution? fraction of never-watched whose (mnemonic) appears in training effects
    names=G64+[f'xmm{i}' for i in range(16)]+['flags','jumps']
    def show(b): return ','.join(names[j] for j in range(34) if (b>>j)&1) or '-'
    shown=Counter()
    for k,(a,tl,tb,u) in enumerate(NW):
        t=texts[a]; mn=t.split()[0]
        pred=sum(1<<j for j in range(34) if pb[k,j]); diff=pred^tb
        if u: diff&=~(1<<32)
        if diff and shown[mn]<3 and mn in [x for x,_ in mn_err.most_common(8)]:
            shown[mn]+=1; print(f'  {t:48s} true: {show(tb):22s} predicted: {show(pred)}')
if 'cover' in sys.argv:
    from capstone import Cs,CS_ARCH_X86,CS_MODE_64
    from collections import Counter
    md=Cs(CS_ARCH_X86,CS_MODE_64); md.detail=True
    def sig(b):
        i=next(md.disasm(b.ljust(16,b'\0'),0),None)
        if i is None: return None
        op=tuple(x for x in i.opcode if x); mod=(i.modrm>>6)==3 if i.modrm else None
        return (op,mod,bool(i.rex&8) if i.rex else False)
    cnt=Counter()
    for k in train:
        b=bytes(int(sum((1<<j) for j in range(8) if X[k][8*p+j]>0)) for p in range(16))
        cnt[sig(b)]+=1
    torch.manual_seed(0); m=Flat(); train_eval(m)
    with torch.no_grad(): o=m(XN)
    pb=(o[:,16:]>0); pl=o[:,1:16].argmax(1)+1
    buckets=Counter(); ok=Counter()
    for k,(a,tl,tb,u) in enumerate(NW):
        c=cnt[sig(img[a:a+16])]; bucket='opcode never in training' if c==0 else ('1-20 training examples' if c<=20 else ('21-200' if c<=200 else '>200'))
        pred=sum(1<<j for j in range(34) if pb[k,j]); mask=~(1<<32) if u else ~0
        buckets[bucket]+=1; ok[bucket]+= ((pred&mask)==(tb&mask)) and int(pl[k])==tl
    for b in ['opcode never in training','1-20 training examples','21-200','>200']:
        print(f'  {b:26s}: {buckets[b]:4d} never-watched instructions, both right {ok[b]/max(1,buckets[b]):.1%}')
