"""Othello-GPT (Li et al. 2023, weights converted by Nanda), plain torch. h(l) is the thought before block l at each move."""
import torch, torch.nn.functional as F, math
torch.set_num_threads(2); C='/home/claude/othello_ckpt/'
class O:
    def __init__(s,name='synthetic_model.pth'):
        s.p={k:v.float() for k,v in torch.load(C+name,weights_only=True,map_location='cpu').items()}; s.nl=8
    def ln(s,x,k):
        x=x-x.mean(-1,keepdim=True); x=x/(x.pow(2).mean(-1,keepdim=True)+1e-5).sqrt()
        return x*s.p[k+'.w']+s.p[k+'.b'] if k+'.w' in s.p else x
    def block(s,l,x):
        p=s.p; b=f'blocks.{l}.'; y=s.ln(x,b+'ln1'); T=x.shape[1]
        q,k,v=[torch.einsum('btd,hde->bhte',y,p[b+f'attn.W_{c}'])+p[b+f'attn.b_{c}'][:,None] for c in 'QKV']
        z=F.scaled_dot_product_attention(q,k,v,is_causal=True)
        x=x+torch.einsum('bhte,hed->btd',z,p[b+'attn.W_O'])+p[b+'attn.b_O']
        y=s.ln(x,b+'ln2'); return x+(F.gelu(y@p[b+'mlp.W_in']+p[b+'mlp.b_in']))@p[b+'mlp.W_out']+p[b+'mlp.b_out']
    def embed(s,t): return s.p['embed.W_E'][t]+s.p['pos_embed.W_pos'][:t.shape[1]]
    def upto(s,t,l):
        x=s.embed(t)
        for i in range(l): x=s.block(i,x)
        return x
    def rest(s,x,l):
        for i in range(l,s.nl): x=s.block(i,x)
        return s.ln(x,'ln_final')@s.p['unembed.W_U']+s.p.get('unembed.b_U',0)
