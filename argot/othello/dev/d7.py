from d5 import *
zl=np.load(f'/tmp/late{L}.npz'); XL=(zl['Gr']@S).astype(np.float32); XL/=np.linalg.norm(XL,axis=1,keepdims=True); XA=np.concatenate([X,XL])
for nm,Y in (('late',XL),('all',XA)):
    for K in (144,200,280):
        R=ica(Y,K)@Si; d=disc(R); score(R,f'{nm} K{K}'); 
        for th in (.84,.86): score(R[d>th],f'   snap>{th}')
