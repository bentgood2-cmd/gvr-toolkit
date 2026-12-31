import pickle,sys; sys.argv=['x','5']; from d3 import *; from parts import *
P=pickle.load(open('/tmp/P2.pkl','rb')); Rd=pickle.load(open('/tmp/Rd.pkl','rb'))
F=(B!=0)*1.; v=h@P.R.T; Y=((h+mu-Rd.mu)@Rd.w.T>Rd.th)*1.; cf=np.abs(np.nan_to_num(np.corrcoef(Y.T,F.T)[:99,99:])); cp=np.abs(corr(P.R,B*1.)); cfr=np.abs(corr(P.R,F))
for s in (9,54,41,17,50,10,22,30,11):
    j=cp[:,s].argmax(); f=cf[:,s].argmax(); f2=cfr[:,s].argmax(); m=Y[:,f]==1; r=v[~m,j].var()/v[m,j].var(); r2=v[m,j].var()/v[~m,j].var()
    x=v[:,j]; t=[x[B[:,s]==k].mean().round(2) for k in(-1,0,1)]; print(s,'colour part',j,'means yours/empty/mine',t,'fill part',f,round(cf[f,s],3),f2,round(cfr[f2,s],2),'collapse',round(r,3),round(r2,3),'par of f',Rd.par[f],'par j',Rd.par[j])
