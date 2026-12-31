import time,random; from lm import *; from collections import defaultdict
M=LM('/home/claude/qwen15',torch.bfloat16); r=random.Random(0); t0=time.time()
for q in ('{} is in the',' Now {} is in the',' Question: where is {} now? Answer: in the'):
    q=q if q[0]==' ' else ' '+q
    for n in (0,1,3):
        X=[];Y=[];K=[]
        for _ in range(60):
            st=tuple(r.randrange(4) for _ in range(3)); s=opening(st); ks=[]
            for _ in range(n): i=r.choice(INS); s+=' '+text(*i); st=true(st,*i); ks.append(i)
            for p in range(3): X.append(s+q.format(WHO[p])); Y.append(st[p]); K.append((ks[-1][0],'mover' if p==ks[-1][1] else 'other' if ks[-1][0] in('follow','bring','swap') and p==ks[-1][2] else 'bystander') if ks else ('none',''))
        a=M.ask(X).argmax(1)==np.array(Y); d=defaultdict(list); [d[k].append(v) for k,v in zip(K,a)]
        print(repr(q),n,'right',a.mean().round(3),int(time.time()-t0),{' '.join(k):(round(float(np.mean(v)),2),len(v)) for k,v in sorted(d.items())} if n==1 else '',flush=True)
