import random,numpy as np,torch
from dev import load; import extract as E; from argot_model import *
import sys; sys.path.insert(0,'taskdefs'); from task_table import chain_table
for n,c in [('model_obf',chain),('model_sig',chain),('model_sigobf',chain),('model_table',chain_table)]:
    m=load(n); r=random.Random(9); ps=[sample_problem(r) for _ in range(12000)]; L,_=E.run(m,ps); v=np.array([c(p) for p in ps])
    for k in range(3):
        st=E.find_states(m,L[k],k,random.Random(1)); s=E.assign(st,L[k])
        raw=E.nearest(L[k],st['protos']); pur=sum(np.bincount(v[raw==q,k]).max() for q in range(64) if (raw==q).any())/len(ps)
        # behaviour of individual thoughts
        idx=np.arange(200); probe=[sample_problem(r) for _ in range(48)]
        _,a=E.run(m,probe*200,{k:L[k][idx].repeat_interleave(48,0)}); a=a.reshape(200,48)
        A=(a[:,None]==a[None]).mean(-1); same=v[idx,k][:,None]==v[idx,k][None]; off=~np.eye(200,dtype=bool)
        print(n,k,'states',st['n'],'sizes',sorted(np.bincount(s,minlength=st['n']))[:4],'cluster purity',round(pur,3),'| sig agreement same min/1%%: %.2f %.2f  diff 99%%/max: %.2f %.2f'%(A[same&off].min(),np.quantile(A[same&off],.01),np.quantile(A[~same],.99),A[~same].max()))
