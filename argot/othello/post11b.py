"""Exploratory, after 11b: how cleanly does each model hold the board at each depth, for a probe told the true board? And a control for S3."""
import pickle,json,numpy as np,torch; from cons import *; from board import *
inner=[s for s in range(64) if 0<s//8<7 and 0<s%8<7]; R={}
def bd(G): return np.array([[np.array(b)*p for b,p in zip(a[2],a[1])] for a in G])[:,4:54].reshape(-1,64)
own=pickle.load(open('/tmp/own.pkl','rb')); rnd=games(1200,777)[0]
for nm,ck,G in (('synthetic, random games','synthetic_model.pth',rnd),('championship, own games','championship_model.pth',own[:1200])):
    M=O(ck); T=torch.tensor([[TOK[m] for m in g[0]] for g in G]); B=bd(G); n=900*50; row=[]
    with torch.no_grad():
        for l in range(1,9):
            H=M.upto(T,l)[:,4:54].reshape(-1,512).numpy(); z=H-H[:n].mean(0); W=np.linalg.solve(z[:n].T@z[:n]+1e-3*np.eye(512)*np.trace(z[:n].T@z[:n])/512,z[:n].T@(B[:n]-B[:n].mean(0))); p=z[n:]@W
            r=[np.corrcoef(p[:,s],B[n:,s])[0,1] for s in inner]; row.append((l,round(float(np.mean(r)),3),int(sum(a>.8 for a in r))))
    R[nm]=row; print(nm,row,flush=True)
# S3 control: a random direction of the same size in the same data
M=O('championship_model.pth'); L=5; A=Ask(M,L); T=torch.tensor([[TOK[m] for m in g[0]] for g in own]); Tl,G=T[:1200],own[1500:]; t=T[1500:]
with torch.no_grad(): h=M.upto(Tl,L)[:,4:54].reshape(-1,512).numpy()
B0=bd(own[:1200]); z=h-h.mean(0); C=z.T@z/len(z); W=np.linalg.solve(z.T@z+1e-3*np.eye(512)*np.trace(z.T@z)/512,z.T@(B0-B0.mean(0))); Hs,kv=A.memory(t); B=bd(G); rng=np.random.default_rng(5); c=dict(told=[0]*4,random=[0]*4); ev,U=np.linalg.eigh(C); S=(U*np.sqrt(np.maximum(ev,0)))@U.T
for _ in range(1500):
    i=int(rng.integers(len(B))); s=int(rng.choice(inner))
    if not B[i,s]: continue
    pl=G[i//50][1][i%50+4]; b=[int(a)*pl for a in B[i]]; b2=b[:]; b2[s]=-b2[s]; a,q=set(legal(b,pl)),set(legal(b2,pl))
    if a==q: continue
    e=-3*B[i,s]*(C@W[:,s]/(W[:,s]@C@W[:,s])); u=S@rng.normal(size=512); u*=np.linalg.norm(e)/np.linalg.norm(u); g,k=torch.tensor([i//50]),torch.tensor([i%50+4])
    with torch.no_grad():
        o=A.ask(Hs[g,k],kv,g,k).log_softmax(-1)
        for nm,v in (('told',e),('random',u)):
            d=(A.ask(Hs[g,k]+torch.tensor(v[None],dtype=torch.float32),kv,g,k).log_softmax(-1)-o)[0]
            for m in q-a: c[nm][0]+=float(d[TOK[m]])>1; c[nm][1]+=1
            for m in a-q: c[nm][2]+=float(d[TOK[m]])<-1; c[nm][3]+=1
R['s3']={k:(v[0]/v[1],v[2]/v[3]) for k,v in c.items()}; print(R['s3']); json.dump(R,open('post11b.json','w'),indent=1)
