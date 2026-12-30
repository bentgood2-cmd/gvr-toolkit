from sw import *; w=World(0,(8,5)); M=Model(w,'models/dev0.pt'); r=random.Random(1); P=[w.draw(r) for _ in range(1500)]; L,a=M.run(P); T=[w.trace(p[0],p[1]) for p in P]; pi=np.random.RandomState(0).permutation(1500); f=lambda s,ops:w.trace(s,ops)[-1] if ops else s
for ks in [(0,),(1,),(2,),(0,1),(1,2),(0,1,2)]:
    b=M.run(P,{k:L[pi,k] for k in ks})[1]; k=max(ks); want=np.array([w.ix[f(T[pi[i]][k],P[i][1][k+1:])[P[i][2]]] for i in range(1500)]); mv=want!=a; print(ks,'moved',(b!=a).mean().round(3),'could move',mv.mean().round(3),'follows donor where it matters',(b==want)[mv].mean().round(3))
for k in range(3):
    s=M.net.u(L[:,k]).argmax(-1).numpy(); print('thought',k,'shows room',np.mean([s[i]==w.ix[T[i][k][0]] for i in range(1500)]).round(2),'thing',np.mean([s[i]==w.ix[T[i][k][1]] for i in range(1500)]).round(2))
    from sklearn.linear_model import LogisticRegression as LR
    for q in (0,1): y=np.array([t[k][q] for t in T]); print('   linearly readable',w.names[q],round(LR(max_iter=300).fit(L[:1000,k].numpy(),y[:1000]).score(L[1000:,k].numpy(),y[1000:]),3))
