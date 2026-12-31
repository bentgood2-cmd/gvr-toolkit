import sys,time,numpy as np,torch; from invent import *; from board import *; from sklearn.metrics import roc_auc_score as auc
z=np.load('/tmp/dev_big.npz'); lp=np.load('/tmp/P_big.npy',mmap_mode='r')[:300].astype(np.float32); B=z['B'][:300]; who=z['who'][:300]; T=z['T'][:300]
leg=np.zeros((300,59,60),bool)
for i in range(300):
    for k in range(59):
        for m in legal([int(a) for a in B[i,k]],int(who[i,k])): leg[i,k,TOK[m]-1]=1
fil=np.zeros_like(leg)
for k in range(59): fil[:,k:][np.arange(300),:,T[:,k]-1]=True
e=~fil
for a,b in ((0,12),(12,25),(25,40),(40,58)): x=lp[:,a:b][e[:,a:b]]; y=leg[:,a:b][e[:,a:b]]; print((a,b),'AUC among empty squares',round(auc(y,x),3),'legal share',y.mean().round(2)); h,ed=np.histogram(x,16,(-18,0)); print('  all  ',(h/len(x)*100).round(1)); print('  legal',(np.histogram(x[y],ed)[0]/len(x)*100).round(1))
