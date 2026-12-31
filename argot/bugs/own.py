"""Games from the model's own play, fast: one new move at a time, with remembered keys and values. python3 own.py SEED N OUT"""
import sys,time,pickle,math,numpy as np,torch,torch.nn.functional as F; from board import *; from ogpt import O
@torch.no_grad()
def own(M,n,seed,batch=1000):
    gen=np.random.default_rng(seed); out=[]; p=M.p
    while len(out)<n:
        S=[(start(),1,[],[],[]) for _ in range(batch)]; dead=np.zeros(batch,bool); K=[torch.zeros(batch,8,59,64) for _ in range(8)]; V=[torch.zeros(batch,8,59,64) for _ in range(8)]; P=None
        for k in range(59):
            for i in np.where(~dead)[0]:
                b,q,mv,who,bs=S[i]; L=legal(b,q)
                if not L: dead[i]=True; continue
                w=P[i,[TOK[m] for m in L]] if k else np.ones(len(L)); m=L[gen.choice(len(L),p=w/w.sum())]; b=play(b,m,q); q=-q
                if not legal(b,q) and legal(b,-q): q=-q
                mv.append(m); who.append(q); bs.append(b); S[i]=(b,q,mv,who,bs)
            x=p['embed.W_E'][torch.tensor([TOK[s[2][-1]] for s in S])]+p['pos_embed.W_pos'][k]
            for l in range(8):
                b_=f'blocks.{l}.'; y=M.ln(x,b_+'ln1'); a,c,v=[torch.einsum('nd,hde->nhe',y,p[b_+f'attn.W_{z}'])+p[b_+f'attn.b_{z}'] for z in 'QKV']; K[l][:,:,k]=c; V[l][:,:,k]=v
                w=(torch.einsum('nhe,nhte->nht',a,K[l][:,:,:k+1])/math.sqrt(64)).softmax(-1); x=x+torch.einsum('nhe,hed->nd',torch.einsum('nht,nhte->nhe',w,V[l][:,:,:k+1]),p[b_+'attn.W_O'])+p[b_+'attn.b_O']
                y=M.ln(x,b_+'ln2'); x=x+F.gelu(y@p[b_+'mlp.W_in']+p[b_+'mlp.b_in'])@p[b_+'mlp.W_out']+p[b_+'mlp.b_out']
            P=(M.ln(x,'ln_final')@p['unembed.W_U']+p['unembed.b_U']).double().softmax(-1).numpy()
        out+=[(s[2],s[3],s[4]) for s,d in zip(S,dead) if not d]
    return out[:n]
if __name__=='__main__':
    t=time.time(); G=own(O('championship_model.pth'),int(sys.argv[2]),int(sys.argv[1])); T=np.array([[TOK[m] for m in g[0]] for g in G],dtype=np.int8); W=np.array([g[1] for g in G],dtype=np.int8); B=np.array([g[2] for g in G],dtype=np.int8)
    np.savez_compressed(sys.argv[3],T=T,who=W,B=B); print(len(G),len({t.tobytes() for t in T}),time.time()-t)
