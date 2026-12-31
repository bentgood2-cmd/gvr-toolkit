from d3 import *
X=(Gr@S).astype(np.float32); X/=np.linalg.norm(X,axis=1,keepdims=True); meta=z['meta']
def disc(R):                                   # how two- or three-valued each reading is: 1 - within/total for the best 3 levels
    v=h@R.T; v=(v-v.mean(0))/v.std(0); o=[]
    for j in range(v.shape[1]):
        x=v[::7,j]; c=np.quantile(x,[.1,.5,.9])
        for _ in range(25):
            a=np.abs(x[:,None]-c).argmin(1); c=np.array([x[a==i].mean() if (a==i).any() else c[i] for i in range(3)])
        o.append(1-((x-c[a])**2).mean())
    return np.array(o)
def deflate(X,A):                              # remove shares of found parts (mixing directions A) from the effects
    Q=np.linalg.qr(A.T)[0]; return X-(X@Q)@Q.T
if __name__=='__main__':
    for K in (240,300,360): R=ica(X,K)@Si; score(R,f'K{K}')
    A=ica(X,144); R=A@Si; d=disc(R); c=np.maximum(np.abs(corr(R,B.astype(float))).max(1),np.abs(corr(R,(B!=0)*1.)).max(1))
    print('disc of true parts vs others',np.quantile(d[c>.8],[.05,.5,.95]).round(3),np.quantile(d[c<.6],[.05,.5,.95]).round(3))
    keep=d>np.median(d); allA=A[c>-1]; 
    X2=deflate(X,A)
    for K in (100,160): R2=ica(X2,K)@Si; score(np.concatenate([R,R2]),f'deflate +{K}',K==160)
    # late questions only: where little is left open the rim decides
    for lo,hi in [(4,20),(20,38),(38,54)]:
        m=(meta[:,1]>=lo)&(meta[:,1]<hi); score(ica(X[m],144)@Si,f'moves {lo}-{hi}',lo==38)
