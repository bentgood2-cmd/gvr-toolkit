import pickle,time; from lend import *; from board import *
G=pickle.load(open('/tmp/own.pkl','rb')); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); C=Clean(); V=C.parts(T); np.save('/tmp/V.npy',V)
B=np.array([[np.array(b)*p for b,p in zip(a[2],a[1])] for a in G]); np.save('/tmp/B.npy',B)
v=V[1500:,4:54].reshape(-1,C.n); X=B[1500:,4:54].reshape(-1,64); F=(X!=0)*1
c=np.nan_to_num(np.corrcoef(v.T,np.concatenate([X,F],1).T)[:C.n,C.n:]); inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]
acc={s:max((( v[:,j] if C.sg[j] else 2*v[:,j])==X[:,s]+1).mean(),((2-v[:,j] if C.sg[j] else 2-2*v[:,j])==X[:,s]+1).mean()) for s in inner for j in [int(np.abs(c[:,s]).argmax())]}
print('clean language on human-style games: inner colours>95%',sum(a>.95 for a in acc.values()),'mean',np.mean(list(acc.values())),'worst',sorted(acc.values())[:4])
# how much of the board does the sister hold? told probes, linear and small network
M=O('championship_model.pth'); n=1500*50
for l in (4,5,6):
    with torch.no_grad(): H=torch.cat([M.upto(T[i:i+250],l) for i in range(0,2000,250)])[:,4:54].reshape(-1,512)
    H=(H-H[:n].mean(0))/H[:n].std(0); y=torch.tensor(B[:,4:54].reshape(-1,64)[:,inner]+1)
    for hid in (0,768):
        torch.manual_seed(0); net=torch.nn.Linear(512,36*3) if not hid else torch.nn.Sequential(torch.nn.Linear(512,hid),torch.nn.ReLU(),torch.nn.Linear(hid,36*3)); o=torch.optim.AdamW(net.parameters(),1e-3,weight_decay=.01); t0=time.time()
        for ep in range(8):
            for i in torch.randperm(n).split(512): L=F_=torch.nn.functional.cross_entropy(net(H[i]).view(-1,3),y[i].reshape(-1)); o.zero_grad(); L.backward(); o.step()
        with torch.no_grad(): p=net(H[n:]).view(-1,36,3).argmax(-1)
        nz=y[n:]!=1; print('depth',l,'hidden',hid,'told accuracy',(p==y[n:]).float().mean().item(),'on filled',(p==y[n:])[nz].float().mean().item(),round(time.time()-t0),flush=True)
