import pickle,sys; sys.argv=['x','5']; from d3 import *; from parts import *; from board import *
P=pickle.load(open('/tmp/P.pkl','rb')); M=O(); Gt,T=games(1500,1); 
with torch.no_grad(): HH=torch.cat([M.upto(T[i:i+250],5) for i in range(0,1500,250)])[:,4:54].reshape(-1,512).numpy()
P=sharpen(P,HH[::2]); n=np.array([len(l) for l in P.lv]); print('levels',np.bincount(n))
V=P.val(h+mu); BB=B
for nm,Y in (('colour',BB),('filled',(BB!=0)*1)):
    c=np.abs(np.nan_to_num(np.corrcoef(V.T,Y.T)[:len(n),len(n):])); j=c.argmax(0); print(nm,'>.8',(c.max(0)>.8).sum(),'>.9',(c.max(0)>.9).sum(),'>.95',(c.max(0)>.95).sum(),'levels of best',np.bincount(n[j[c.max(0)>.8]]))
    if nm=='colour':
        ac=[max((V[:,j[s]]==BB[:,s]+1).mean(),(2-V[:,j[s]]==BB[:,s]+1).mean()) for s in range(64) if c[j[s],s]>.8]; print('colour exact value accuracy',np.mean(ac),min(ac))
    else:
        ac=[max((V[:,j[s]]==Y[:,s]).mean(),(1-V[:,j[s]]==Y[:,s]).mean()) for s in range(64) if c[j[s],s]>.8 and n[j[s]]==2]; print('filled exact',np.mean(ac),min(ac))
print((c.max(0)*100).astype(int).reshape(8,8)); 
allc=np.maximum(np.abs(np.nan_to_num(np.corrcoef(V.T,BB.T)[:len(n),len(n):])).max(1),c.max(1)); print('parts matching nothing',(allc<.6).sum())
P.val=None; pickle.dump(P,open('/tmp/P2.pkl','wb'))
