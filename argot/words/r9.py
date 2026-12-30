from sw import *; import subprocess,os,time
J={}; save=lambda: json.dump(J,open('r9.json','w'),indent=1,default=float); q=lambda*a:0; keep={}
for name,ws,sz,seed in (('101a',101,(8,5),1),('101b',101,(8,5),2),('102',102,(6,4,3),1),('103',103,(10,6),1)):
    w=World(ws,sz); f=f'models/r9_{name}.pt'
    if not os.path.exists(f): train(w,seed,f,4000)
    M=Model(w,f); t=time.time()
    try: X,j=full(w,M,900+len(J),950+len(J),say=q); j['write']=write_test(w,M,X,970+len(J),150,(20,60)); keep[name]=(w,M,X)
    except Abstain as e: j=dict(refused=str(e))
    j['seconds']=round(time.time()-t); J[name]=j; save(); print(name,{k:v for k,v in j.items() if k!='signature'},flush=True)
if '101a' in keep and '101b' in keep: (w,A,XA),(_,B,XB)=keep['101a'],keep['101b']; J['handoff']=dict(ab=handoff(w,A,XA,B,XB,991),ba=handoff(w,B,XB,A,XA,992)); save(); print(J['handoff'],flush=True)
def refuse(k,f):
    try: X=f(); J[k]=f'ACCEPTED {X.N}'
    except Abstain as e: J[k]=f'refused: {e}'
    save(); print(k,J[k],flush=True)
w,M,_=keep.get('101a') or (World(101,(8,5)),Model(World(101,(8,5)),'models/r9_101a.pt'),0); refuse('shuffled',lambda: extract(M,960,shuffle=True,say=q)); torch.manual_seed(5); refuse('untrained',lambda: extract(Model(w),961,say=q)); print('DONE')
