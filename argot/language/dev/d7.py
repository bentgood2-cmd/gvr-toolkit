import time,random; from swapthought import *
M=LM(); r=random.Random(4); t0=time.time(); nl=len(M.m.model.layers); print('layers',nl)
def story(st,i): return opening(st)+' '+text(i)
A=[];B=[];W=[];Q=[]
while len(A)<60:
    a=tuple(r.sample(range(4),3)); b=tuple(r.sample(range(4),3)); p=r.randrange(3)
    if a[p]==b[p]: continue
    k=r.choice(['away','stay','go']); 
    i=some(k,r)
    if k=='go' and i[1]==p: continue
    A.append(story(a,i)); B.append(story(b,i)); Q.append(p); W.append((a[p],b[p]))
def go(pos_name,span,layers=None):
    f=np.zeros(3)
    for a,b,p,(wa,wb) in zip(A,B,Q,W):
        q=ask(p); O=M.t(a+q,return_offsets_mapping=True)['offset_mapping']; assert O==M.t(b+q,return_offsets_mapping=True)['offset_mapping'] or len(O)==len(M.t.encode(b+q)); T=len(O); ls=len(a)-len(a.split('. ')[-1])
        cut=[n for n,(u,v) in enumerate(O) if u<len(a)]; last=[n for n,(u,v) in enumerate(O) if ls-1<=u<len(a)]; op=[n for n in cut if n not in last]; qu=[n for n in range(T) if n not in cut]
        pos={'last word of the story':cut[-1:],'whole last sentence':last,'last word of the question':[T-1],'whole question':qu,'opening':op}[pos_name]
        _,rec=run(M,[b+q],take=pos); x,_=run(M,[a+q],put=(rec,pos),layers=layers); y=x.argmax(); f+=[y==wb,y==wa,1]
    print(f'{pos_name:28s} layers {layers if layers else "all"}: follows donor {f[0]/f[2]:.2f} keeps own {f[1]/f[2]:.2f}',int(time.time()-t0),flush=True)
for n in ('last word of the story','whole last sentence','opening','last word of the question'): go(n,None)
for l in (12,16,18,20,22,24): go('last word of the question',None,[l])
