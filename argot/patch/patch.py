"""Gradient-free weight patches. For each misread verb: at its last token, in one layer, make the MLP write (meaning it should have - meaning it has).
W is the MLP output matrix (activations @ W). The edit is k* d^T, one rank per verb, with keys solved jointly against the statistics of ordinary text, so that
the change is close to zero wherever that verb's own activation pattern is absent (the closed form used by ROME and MEMIT; reference: kmeng01/rome)."""
from pt import *; import json, re
def gsm(split): return [(j['question'].strip().replace('  ',' '), float(j['answer'].split('####')[1].replace(',',''))) for j in map(json.loads, open(f'gsm_{split}.jsonl'))]
@torch.no_grad()
def acts(M, texts, L, pos=None):
    """MLP pre-output activations and residuals after layer L; at given token positions, or everywhere."""
    K,R=[],[]; st={}; h1=M.m.transformer.h[L].mlp.c_proj.register_forward_pre_hook(lambda m,i: st.__setitem__('k',i[0])); h2=M.m.transformer.h[L].register_forward_hook(lambda m,i,o: st.__setitem__('r',o[0] if isinstance(o,tuple) else o))
    for q,t in enumerate(texts):
        M.m.transformer(torch.tensor([M.tok(t).input_ids])); k,r=st['k'][0],st['r'][0]; K.append(k if pos is None else k[pos[q]]); R.append(r if pos is None else r[pos[q]])
    h1.remove(); h2.remove(); return (torch.cat(K),torch.cat(R)) if pos is None else (torch.stack(K),torch.stack(R))
def where(M,sent,p,start=S): return [len(M.tok(start.format(a=a)+sent.format(x=x)).input_ids)-2 for a,x in p]
def verb_data(M,L,bad,good,p):
    kb,rb=acts(M,mk(bad,p),L,where(M,bad,p)); _,rg=acts(M,mk(good,p),L,where(M,good,p)); return kb.mean(0),(rg-rb).mean(0)
def solve(M,L,edits,C,scale=1.,lam=1e-2):
    """edits: [(key, wanted change)]. dW = Kt (K Kt)^-1 D with K, Kt in the metric of ordinary activations."""
    K=torch.stack([k for k,_ in edits]); D=torch.stack([d for _,d in edits]); Ci=torch.linalg.inv(C+lam*C.diag().mean()*torch.eye(len(C))); T=K@Ci; return scale*T.T@torch.linalg.solve(T@K.T,D)
def second_moment(M,L,texts): k,_=acts(M,texts,L); return k.T@k/len(k)
class applied:
    def __init__(s,M,dW): s.M,s.dW=M,dW
    def __enter__(s): s.o={L:s.M.m.transformer.h[L].mlp.c_proj.weight.data.clone() for L in s.dW}; [s.M.m.transformer.h[L].mlp.c_proj.weight.data.add_(w) for L,w in s.dW.items()]
    def __exit__(s,*a): [s.M.m.transformer.h[L].mlp.c_proj.weight.data.copy_(o) for L,o in s.o.items()]
