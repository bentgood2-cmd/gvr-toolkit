import re; src=open('d8.py').read().split("inner=[")[0]; src=re.sub(r"for nm,E in .*?\nP=","P=",src,flags=re.S); exec(src)
import pickle; pickle.dump(P,open('/tmp/P.pkl','wb')); print('saved',len(P.A),flush=True)
Wt=np.linalg.solve(h.T@h,h.T@B); inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]; rim=[s for s in range(64) if s not in inner]
for sc in (1,1.5,2.5,4):
    r=np.array([edit(s,lambda i:-2*sc*B[i,s][:,None]*(C@Wt[:,s]/(Wt[:,s]@C@Wt[:,s]))[None]) for s in rim]); print('RIM told-board flip',sc,'exact',(r[:,0].sum()/r[:,1].sum()).round(3),'overlap',(r[:,2].sum()/r[:,1].sum()).round(3),flush=True)
