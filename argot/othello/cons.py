"""The thought at one move, with everything the model remembers from earlier moves held fixed. Edits and gradients go through `ask`."""
import torch, torch.nn.functional as F, math
from ogpt import O
class Ask:
    def __init__(s,M,L): s.M,s.L=M,L
    @torch.no_grad()
    def memory(s,T):
        """Keys and values of blocks L.. for whole games, and the thoughts at L."""
        M=s.M; x=M.upto(T,s.L); H=x; kv=[]
        for l in range(s.L,M.nl):
            b=f'blocks.{l}.'; y=M.ln(x,b+'ln1')
            kv.append([torch.einsum('btd,hde->bthe',y,M.p[b+f'attn.W_{c}'])+M.p[b+f'attn.b_{c}'] for c in 'KV']); x=M.block(l,x)
        return H,kv
    def ask(s,h,kv,g,t):
        """h (n,512) thoughts at move t of game g -> n x 61 scores."""
        M=s.M; p=M.p; n=len(h); mx=int(t.max())+1; ar=torch.arange(mx)[None]; past=(ar<t[:,None]); x=h
        for i,l in enumerate(range(s.L,M.nl)):
            b=f'blocks.{l}.'; y=M.ln(x,b+'ln1')
            q,k,v=[torch.einsum('nd,hde->nhe',y,p[b+f'attn.W_{c}'])+p[b+f'attn.b_{c}'] for c in 'QKV']
            K,V=[z[g,:mx] for z in kv[i]]
            a=torch.einsum('nhe,nthe->nht',q,K)/math.sqrt(q.shape[-1]); a=a.masked_fill(~past[:,None],-1e9)
            a=torch.cat([a,((q*k).sum(-1)/math.sqrt(q.shape[-1]))[...,None]],-1).softmax(-1)
            z=torch.einsum('nht,nthe->nhe',a[...,:-1],V)+a[...,-1:]*v
            x=x+torch.einsum('nhe,hed->nd',z,p[b+'attn.W_O'])+p[b+'attn.b_O']
            y=M.ln(x,b+'ln2'); x=x+F.gelu(y@p[b+'mlp.W_in']+p[b+'mlp.b_in'])@p[b+'mlp.W_out']+p[b+'mlp.b_out']
        return M.ln(x,'ln_final')@p['unembed.W_U']+p['unembed.b_U']
def games(n,seed):
    import random; from board import game,TOK
    r=random.Random(seed); G=[]
    while len(G)<n:
        g=game(r)
        if g: G.append(g)
    return G,torch.tensor([[TOK[m] for m in g[0]] for g in G])
