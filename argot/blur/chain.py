"""Run one move's thought through the later blocks, stopping at chosen depths so that it can be cleaned there."""
import torch, torch.nn.functional as F, math
class Chain:
    def __init__(s,M,L0): s.M,s.L0=M,L0
    @torch.no_grad()
    def memory(s,T):
        M=s.M; x=M.upto(T,s.L0); H=x; kv=[]
        for l in range(s.L0,M.nl):
            b=f'blocks.{l}.'; y=M.ln(x,b+'ln1'); kv.append([torch.einsum('btd,hde->bthe',y,M.p[b+f'attn.W_{c}'])+M.p[b+f'attn.b_{c}'] for c in 'KV']); x=M.block(l,x)
        return H,kv
    @torch.no_grad()
    def run(s,h,kv,g,t,at={}):                     # at: depth -> function(thoughts) -> thoughts
        M=s.M; p=M.p; mx=int(t.max())+1; past=torch.arange(mx)[None]<t[:,None]; x=h
        for i,l in enumerate(range(s.L0,M.nl)):
            if l in at: x=at[l](x)
            b=f'blocks.{l}.'; y=M.ln(x,b+'ln1'); q,k,v=[torch.einsum('nd,hde->nhe',y,p[b+f'attn.W_{c}'])+p[b+f'attn.b_{c}'] for c in 'QKV']; K,V=[z[g,:mx] for z in kv[i]]
            a=torch.einsum('nhe,nthe->nht',q,K)/math.sqrt(q.shape[-1]); a=torch.cat([a.masked_fill(~past[:,None],-1e9),((q*k).sum(-1)/math.sqrt(q.shape[-1]))[...,None]],-1).softmax(-1)
            x=x+torch.einsum('nhe,hed->nd',torch.einsum('nht,nthe->nhe',a[...,:-1],V)+a[...,-1:]*v,p[b+'attn.W_O'])+p[b+'attn.b_O']
            y=M.ln(x,b+'ln2'); x=x+F.gelu(y@p[b+'mlp.W_in']+p[b+'mlp.b_in'])@p[b+'mlp.W_out']+p[b+'mlp.b_out']
        return M.ln(x,'ln_final')@p['unembed.W_U']+p['unembed.b_U']
