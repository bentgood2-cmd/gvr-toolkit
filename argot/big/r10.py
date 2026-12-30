from big import *; import os
q=lambda*a:0; J=json.load(open('r10.json')) if os.path.exists('r10.json') else {}; save=lambda: json.dump(J,open('r10.json','w'),indent=1,default=float); K={}
for j,(name,ws,seed) in enumerate((('201a',201,1),('201b',201,2),('202',202,1))):
    w=Big(ws); f=f'models/r10_{name}.pt'
    if not os.path.exists(f): grow(w,seed,f+'.part',2000,1700); os.rename(f+'.part',f)
    A=Agent(w,f); g=np.random.default_rng(4000+j)
    if name not in J or name!='202': X,P,o=full(w,A,1001+j,2001+j,say=q); o['agent_five_steps']=acc(A,w,g,3000,5); o['agent_switch_memory']=switch_memory(A,w,5); J[name]=o; save(); K[name]=(w,A,X,P); print('==',name,flush=True); show(o)
w,A,XA,PA=K['201a']; _,B,XB,PB=K['201b']
J['handoff']=dict(ab=handoff_test(w,A,XA,B,XB,PB,np.random.default_rng(3001)),ba=handoff_test(w,B,XB,A,XA,PA,np.random.default_rng(3002))); save(); show(J['handoff']); print('DONE')
