import sys; from c5 import *
n=int(sys.argv[1]); N=int(sys.argv[3]); lab=np.arange(9500-n,9500); Rd=reader(lab,B); Y0=torch.cat([read(Rd,slice(a,min(a+500,N))) for a in range(0,N,500)]); Yt=read(Rd,te); t0=time.time()
at=((Y0*0+1)*0).sum()  # placeholder
Yl=read(Rd,slice(9500-n,9500)); a=torch.ones(64)*.5
def atten(Y,S,o):                                   # how much a reading shrinks when the belief is right: slope of reading on belief sign
    return ((Y*torch.sign(S)*o).sum((0,1))/o.sum((0,1))).clamp(.15,1).numpy()
print('labelled',n,'reader',acc(Yt),flush=True)
Q=Trees(B[lab],B[lab],n,leaf=8) if False else None
# labels only: trees on the labelled games
Tsave=T.clone(); 
import c2,c5
def fit(prev,target,n_,leaf,att,TT): 
    c5.T=TT; q=Trees(prev,target,n_,leaf=leaf,atten=att); c5.T=T; return q
Q=fit(B[lab],B[lab],n,5,None,T[lab]); print('labels only: rules',acc(track(Q,None,te))[0],'belief',acc(track(Q,Yt,te))[0],flush=True)
bel=track(Q,Y0,slice(0,N))
for rd in range(int(sys.argv[2])):
    att=atten(Y0,bel,f[:N]); leaf=[80,60,50,40,40,40][rd]; Q=fit(bel,Y0,N,leaf,att,T); ra=track(Q,None,slice(0,N)); print(' round',rd,int(time.time()-t0),'rules alone',acc(track(Q,None,te)),'belief',[(tr,acc(track(Q,Yt,te,trust=tr))[0]) for tr in (.15,.3,.6)],flush=True)
    bel=track(Q,Y0,slice(0,N),trust=.3)
    import pickle; pickle.dump(Q,open(f'/tmp/Q{n}.pkl','wb'))
