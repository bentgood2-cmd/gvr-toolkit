"""Round 14. python3 r14.py GAMES.npz OUT SEEN1.npz SEEN2.npz. A bug report on a model's rules, and what fixing each bug is worth."""
import sys,json,time; from collections import defaultdict; from lang13 import *; from fix import *; from patch import *
D=Data(sys.argv[1]); out=sys.argv[2]; R={}; t0=time.time(); M=O('championship_model.pth'); w=slice(4,54)
def say(k,v): R[k]=v; print(f'{time.time()-t0:6.0f}s',k,v,flush=True); json.dump(R,open(out,'w'),indent=1,default=float)
seen={a.numpy().tobytes() for a in D.T[:9500]}
for f_ in sys.argv[3:]: seen|={a.astype(int).tobytes() for a in np.load(f_)['T']}
te=np.array([i for i in range(9500,10000) if D.T[i].numpy().tobytes() not in seen]); say('test_games',len(te)); un=np.arange(8500); lab=np.arange(9400,9500); sec=np.arange(8500,9000)
rd,Ql,Qs=self_taught(D,M,lab,un,say=lambda *a:None); say('model_rules_learned',True)
Qt=Trees(D.B[un],D.B[un],D.T[un],60); g=torch.Generator().manual_seed(0); Qn=Trees(D.B[un],torch.where(torch.rand(D.B[un].shape,generator=g)<.19,-D.B[un],D.B[un])*.55,D.T[un],60,np.full(64,.55*.62)); say('controls_learned',True)
V=reader(thoughts(M,D.T,sec,6),D.B[sec])(thoughts(M,D.T,te,6)); P=probs(M,D.T,te); lt,ft=table(D,te)
# ---- the bug report: every learned rule is given a true board and one move
C=defaultdict(lambda:np.zeros((len(te),6))); K=defaultdict(lambda:[0,0]); names=('n','model_rules','trees_true','trees_noise','reading_after','reading_before'); r=np.random.default_rng(0)
for k in range(4,54):
    pr=D.B[te,k-1]; x=D.T[te,k]; n=[q.step(pr,x).numpy() for q in (Qs,Qt,Qn)]
    for i,g_ in enumerate(te):
        b=[int(a) for a in D.abs[g_,k-1]]; b2=[int(a) for a in D.abs[g_,k]]; m=int(SQ_[x[i]-1]); p=int(D.who[g_,k-1]); q=int(D.who[g_,k])
        if q==p: continue
        kind={}
        for ray in RAY[m]:
            run=[]; closed=False
            for s in ray:
                if b[s]==-p: run.append(s)
                else: closed=b[s]==p; break
            for j,s in enumerate(run): kind[s]=f'closed_{min(j+1,4)}' if closed else ('open_1' if j==0 else 'open_2plus')
            for s in ray:
                if s not in kind and b[s]==-p: kind[s]='blocked'
        L=set(legal(b2,q))
        for s in range(64):
            if b[s]!=-p: continue
            t=float(D.B[g_,k,s]); kd=kind.get(s,'off_line'); C[kd][i]+=[1]+[a[i,s]*t<0 for a in n]+[float(V[i,k,s])*t<0,float(V[i,k-1,s])*float(pr[i,s])<0]
            if kd.startswith('closed'):
                bb=b2[:]; bb[s]=-bb[s]
                for a in set(legal(bb,q))-L: K[kd][0]+=1; K[kd][1]+=P[i,k-4,TOK[a]]>.01
        if r.random()<.1:
            for a in SQ:
                if not b2[a] and a not in L: K['ordinary'][0]+=1; K['ordinary'][1]+=P[i,k-4,TOK[a]]>.01
for kd,v in sorted(C.items()): t=v.sum(0); say('bug_'+kd,dict(zip(names,[int(t[0])]+list((t[1:]/t[0]).round(4)))))
v=C['closed_3']+C['closed_4']; t=v.sum(0); say('bug_closed_3plus',dict(zip(names,[int(t[0])]+list((t[1:]/t[0]).round(4)))))
for kd,(a,b) in sorted(K.items()): say('played_if_forgotten_'+kd,dict(n=a,share_above_1pct=b/a))
v=C['open_1']; rs=np.random.default_rng(1); bo=[(lambda t:(t[4]-t[5])/t[0])(v[rs.integers(len(te),size=len(te))].sum(0)) for _ in range(2000)]; say('open_1_reading_jump_ci',[float(np.quantile(bo,q)) for q in (.025,.975)])
# ---- patches
T,f,B=D.T[te],D.f[te],D.B[te]; ok=lambda S:float((torch.sign(S)==B)[:,w][f[:,w]].float().mean())
base=ok(track(Qs,None,T,f)); say('rules_alone_model',base)
for nm,ks in (('near_missed',['near missed']),('far_missed',['far missed']),('false_flips',['false flips'])): a=ok(track(Patched(Qs,ks),None,T,f)); say('rules_alone_patched_'+nm,dict(right=a,gain=a-base))
say('rules_alone_trees_true',ok(track(Qt,None,T,f)))
# ---- lessons in the weights
n=1500; pool=np.arange(n); lp,fp=table(D,pool); Q=lessons(probs(M,D.T,pool),lp); say('as_is',score(P,lt,ft,P)); long_=fp>=3; rm=np.zeros_like(long_); r=np.random.default_rng(0)
for i in range(n): rm[i,r.permutation(50)[:long_[i].sum()]]=1
for nm,m in (('long_captures',long_),('random',rm)): say('lessons_'+nm,dict(positions=int(m.sum()),**score(probs(teach(M,D.T,pool,Q,m,lr=5e-5),D.T,te),lt,ft,P)))
n=4000; pool=np.arange(n); l2,_=table(D,pool); say('lessons_every_4000_games',score(probs(teach(M,D.T,pool,lessons(probs(M,D.T,pool),l2),np.ones((n,50),bool),lr=5e-5),D.T,te),lt,ft,P)); say('done',time.time()-t0)
