import sys; from c2 import *
def whole(R,Y,mins,bs=96,lr=1e-3,Kmax=59,extra=None,ramp=.5):
    """rules alone must explain the readings of whole games, from the opening on"""
    opt=torch.optim.Adam(R.parameters(),lr); t0=time.time(); it=0; n=len(Y)
    while time.time()-t0<mins*60:
        u=(time.time()-t0)/mins/60; K=int(min(Kmax,10+u/ramp*Kmax))
        for q in opt.param_groups: q['lr']=lr*min(1,1.5*(1.02-u))
        i=torch.randint(0,n,(bs,)); r=S0.expand(bs,64); l=0
        for k in range(K):
            r=R.step(r,T[i,k]); o=f[i,k]; p=(1+r*.98)/2; y=(1+Y[i,k])/2; l=l+F.binary_cross_entropy(p.clamp(.01,.99)[o],y[o])
        if extra is not None: j=extra[torch.randint(0,len(extra),(1024,))]; k=torch.randint(0,59,(1024,)); r=torch.where((k==0)[:,None],S0.expand(1024,64),B[j,k-1]); p=(1+R.step(r,T[j,k])*.98)/2; o=f[j,k]; l=l/K+F.binary_cross_entropy(p.clamp(.005,.995)[o],((1+B[j,k])/2)[o])
        else: l=l/K
        opt.zero_grad(); l.backward(); torch.nn.utils.clip_grad_norm_(R.parameters(),1.); opt.step(); it+=1
    return it
if __name__=='__main__':
    n=int(sys.argv[1]); m=float(sys.argv[2]); lab=np.arange(9000-n,9000); lt=torch.tensor(lab); Rd=reader(lab,B); Y=torch.cat([read(Rd,slice(a,a+500)) for a in range(0,N,500)]); Yt=read(Rd,te); print('labelled',n,'reader',acc(Yt)[0],flush=True); torch.manual_seed(0); R=Rule()
    # rules from the labelled games only (baseline)
    opt=torch.optim.Adam(R.parameters(),2e-3)
    for it in range(600): j=lt[torch.randint(0,n,(1024,))]; k=torch.randint(0,59,(1024,)); r=torch.where((k==0)[:,None],S0.expand(1024,64),B[j,k-1]); p=(1+R.step(r,T[j,k])*.98)/2; o=f[j,k]; l=F.binary_cross_entropy(p.clamp(.005,.995)[o],((1+B[j,k])/2)[o]); opt.zero_grad(); l.backward(); opt.step()
    print('labels only: rules',acc(track(R,None,te))[0],'belief',acc(track(R,Yt,te))[0],flush=True)
    H_=None
    for rd,(mm,rp,lr) in enumerate([(6,.5,2e-3),(6,.01,2e-3),(6,.01,2e-3),(6,.01,1.5e-3)]):
        it=whole(R,Y,mm,extra=lt,ramp=rp,lr=lr,bs=128); print(' part',rd,it,'rules alone',acc(track(R,None,te)),'belief',acc(track(R,Yt,te))[0],flush=True); torch.save(R.state_dict(),'/tmp/R4.pt')
        bel=track(R,Y,slice(0,N)); Rd2=reader(np.arange(0,N,4),bel); Y=torch.cat([read(Rd2,slice(a,a+500)) for a in range(0,N,500)]); Yt=read(Rd2,te); print('   reader',acc(Yt)[0],'belief',acc(track(R,Yt,te))[0],flush=True)
