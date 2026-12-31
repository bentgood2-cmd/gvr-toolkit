import pickle,time; from rules import *; from cons import *; from board import *
P=pickle.load(open('/tmp/P.pkl','rb')); M=O(); t0=time.time()
def data(n,seed):
    G,T=games(n,seed); V=[];Q=[]
    with torch.no_grad():
        for i in range(0,n,250):
            H=M.upto(T[i:i+250],5); V.append(P.val(H.numpy()).astype(np.int8)); Q.append((M.rest(H,5).softmax(-1)>.01).numpy()[...,1:])
    return G,T.numpy(),np.concatenate(V),np.concatenate(Q)
G,T,V,Q=data(6000,11); g,t,v,q=data(300,12); print('data',time.time()-t0,V.shape)
np.savez_compressed('/tmp/rd.npz',T=T,V=V,Q=Q,t=t,v=v,q=q)
S=slice(4,54); same=(V[:,5:54]==V[:,4:53]).mean(); print('next part = same',same,'= mirrored',(V[:,5:54]==2-V[:,4:53]).mean())
for leaf in (4,10,30):
    # one independent tree per part instead of a joint one
    R={}; a=V[:,3:54].reshape(-1,V.shape[2]); b=V[:,4:55].reshape(-1,V.shape[2]); m=T[:,4:55].reshape(-1); va=v[:,3:54].reshape(-1,V.shape[2]); vb=v[:,4:55].reshape(-1,V.shape[2]); vm=t[:,4:55].reshape(-1)
    ok=tot=0; base=0
    for x in range(1,61,6):
        k=m==x; kk=vm==x; X=onehot(a[k]); Xt=onehot(va[kk])
        for j in range(V.shape[2]):
            p=DT(min_samples_leaf=leaf,random_state=0).fit(X,b[k][:,j]).predict(Xt); ok+=(p==vb[kk][:,j]).sum(); tot+=len(p); base+=max((va[kk][:,j]==vb[kk][:,j]).sum(),((2-va[kk][:,j])==vb[kk][:,j]).sum())
    print('leaf',leaf,'rule accuracy',ok/tot,'copy or mirror',base/tot,time.time()-t0,flush=True)
X=onehot(V[:,4:54].reshape(-1,V.shape[2])); Xt=onehot(v[:,4:54].reshape(-1,V.shape[2])); y=Q[:,4:54].reshape(-1,60); yt=q[:,4:54].reshape(-1,60)
acc=[];pr=[]
for x in range(0,60,5):
    p=DT(min_samples_leaf=10,random_state=0).fit(X[::2],y[::2,x]).predict(Xt); acc.append((p==yt[:,x]).mean()); pr.append([(p&yt[:,x]).sum(),(p|yt[:,x]).sum()])
print('answers from parts, tree: acc',np.round(acc,3),'overlap',np.sum(pr,0)[0]/np.sum(pr,0)[1],time.time()-t0)
