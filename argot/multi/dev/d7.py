from xc4 import *; M=LM('coconut')
for seed in (9101,21,1,2,3):
    r=random.Random(seed); n=60; P=[draw(r) for _ in range(n)]; L,a=M.go([ptext(p) for p in P]); S=np.stack([M.show(L[:,k]) for k in range(6)]); out=[]
    for j in range(3):
        Q=[(p[0],p[1][:j]+draw(r)[1][j:]) for p in P]; l,_=M.go([ptext(q) for q in Q]); out.append([round(float((M.show(l[:,k])==S[k])[S[k]>=0].mean()),2) if (S[k]>=0).any() else 0 for k in range(6)])
    print(seed,'shown',(S>=0).mean(1).round(2).tolist(),'redraw from 1',out[0],'from 2',out[1],'from 3',out[2])
