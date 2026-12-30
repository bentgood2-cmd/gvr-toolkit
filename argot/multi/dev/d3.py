import pickle,time; from score import *; import xc4
X=pickle.load(open('dev_coconut.pkl','rb')); r=random.Random(31); P=probs(r,600); g=np.array([gold(*p) for p in P]); src=open('xc4.py').read()
for need,nmin,maj in ((.85,12,.7),(.75,12,.7),(.65,15,.7),(.65,15,.5),(.75,12,.5),(.5,15,.5)):
    ns={}; body=src[src.index('def algebra'):src.index('def entry')].replace('.85 * n',f'{need} * n').replace('n >= 12',f'n >= {nmin}').replace('.7 * tot',f'{maj} * tot'); exec('import numpy as np\n'+'comp=lambda f,g: np.where(f >= 0, g[f], -1)\n'+body,ns)
    t=time.time(); D=ns['algebra'](X.D,rounds=12,say=lambda *a:0); E=entry(X,D); q=predict(X,D,E,P); print(need,nmin,maj,cells(X,D),'entry',len(E),'covers',(q>=0).mean().round(3),'right',(q==g).mean().round(3),round(time.time()-t),'s',flush=True)
