import pickle,sys; sys.argv=['x','5']; from d3 import *; from parts import *; from board import *
P=pickle.load(open('/tmp/P2.pkl','rb')); M=O(); Gt,T=games(1500,1)
with torch.no_grad(): HH=torch.cat([M.upto(T[i:i+250],5) for i in range(0,1500,250)])[:,4:54].reshape(-1,512).numpy()
Rd=Reader(P,HH[400*50:]); V=Rd.val(h+mu); sg=Rd.par>=0; print('signed',sg.sum(),'switches',(~sg).sum(),'after merging',len(Rd.keep),'snap',np.sort(Rd.sc).round(2)[:12])
c=np.abs(np.nan_to_num(np.corrcoef(V.T,np.concatenate([B,(B!=0)*1],1).T)[:len(sg),len(sg):])); Fv=(B!=0)*1
col=[]
for s in range(64):
    j=c[:,s].argmax()
    if c[j,s]>.8: x=V[:,j] if sg[j] else V[:,j]*2; col.append((max((x==B[:,s]+1).mean(),(2-x==B[:,s]+1).mean()),s,bool(sg[j])))
print('colours found',len(col),'exact value: mean',np.mean([a for a,_,_ in col]),'min',min(col)); 
f=[(max((V[:,j]==Fv[:,s]).mean(),(1-V[:,j]==Fv[:,s]).mean())) for s in range(64) for j in [np.where(~sg)[0][c[~sg][:,64+s].argmax()]] if c[j,64+s]>.8]; print('filled',len(f),np.mean(f))
print('unmatched parts',[(j,round(Rd.sc[j],2)) for j in range(len(sg)) if c[j].max()<.8])
print('signed not found:',[(s,round(float(Rd.sc[c[:,s].argmax()]),2)) for a,s,q in col if not q],'signed acc',np.mean([a for a,_,q in col if q])); print(sorted([(round(float(a),3),s,q) for a,s,q in col])[:12])
pickle.dump(Rd,open('/tmp/Rd.pkl','wb'))
