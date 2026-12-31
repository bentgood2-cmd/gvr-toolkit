import pickle,time; from lang13 import *; from fix import *; from patch import *
D=Data('../alone/dev_games.npz'); M=O('championship_model.pth'); Qs=pickle.load(open('/tmp/Qs.pkl','rb')); Qt,_=pickle.load(open('/tmp/Qt.pkl','rb')); te=np.arange(9500,9800); T,f,B=D.T[te],D.f[te],D.B[te]; _,_,lt,ft=pickle.load(open('/tmp/tab.pkl','rb')); lt,ft=lt[:300],ft[:300]; P=probs(M,D.T,te); fav=P.argmax(-1); il=~np.take_along_axis(lt,fav[...,None],-1)[...,0]
lab=np.arange(9400,9500); Y=reader(thoughts(M,D.T,lab,4),D.B[lab])(thoughts(M,D.T,te,4)); w=slice(4,54); t0=time.time()
def second(S):
    S=torch.sign(S[:,w]).numpy().astype(int); q=np.zeros(P.shape)
    for i in range(300):
        for k in range(50):
            for a in np.argsort(-P[i,k])[:8]:
                if a and S[i,k,SQ_[a-1]]==0: q[i,k,a]=can(S[i,k],int(SQ_[a-1]))
    n=(P*(q+.05)).argmax(-1); j=~np.take_along_axis(lt,n[...,None],-1)[...,0]; return round(1-j.sum()/il.sum(),3),round((n==fav)[~il].mean(),3)
def show(nm,Q):
    a=track(Q,None,T,f); c=track(Q,Y,T,f); ok=lambda S:round(float((torch.sign(S)==B)[:,w][f[:,w]].float().mean()),4); print(f'{nm:42s} rules alone {ok(a)}  second opinion {second(a)} | belief {ok(c)} second opinion {second(c)} {time.time()-t0:.0f}s',flush=True)
show('the model\'s rules',Qs)
for k in KINDS: show('patched: '+k,Patched(Qs,[k]))
show('patched: far missed (from place 2)',Patched(Qs,['far missed'],2)); show('patched: near + false',Patched(Qs,['near missed','false flips'])); show('patched: far + false',Patched(Qs,['far missed','false flips'])); show('all patched',Patched(Qs,KINDS)); show('true-board trees',Qt)
