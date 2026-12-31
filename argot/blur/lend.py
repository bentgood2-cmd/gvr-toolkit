"""The language learned from the clean model (round 11), as a teacher. It never saw a board."""
import pickle,types,os,numpy as np,torch; from cons import *; from parts import Reader
class Clean:
    def __init__(s,f='../othello/r11_language.pkl'):
        A,w,th,par,on,s.rules=pickle.load(open(f,'rb')); s.M=O('synthetic_model.pth'); s.sg=par>=0; s.n=len(par)
        if not os.path.exists('clean_mu.npy'):
            _,T=games(1500,9001)
            with torch.no_grad(): np.save('clean_mu.npy',torch.cat([s.M.upto(T[i:i+250],5)[:,4:54] for i in range(0,1500,250)]).reshape(-1,512).numpy()[:20000].mean(0))
        s.r=types.SimpleNamespace(w=w,th=th,par=par,on=on,mu=np.load('clean_mu.npy'))
    def parts(s,T):
        with torch.no_grad(): return np.concatenate([Reader.val(s.r,s.M.upto(T[i:i+250],5).numpy()) for i in range(0,len(T),250)])
