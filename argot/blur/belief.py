"""A running belief: the language's rules carry it forward, the blurry model's own reading corrects it. No clean model at run time."""
import numpy as np
def track(rules,read,moves,S=24,seed=0,trust=1.,prior=None,use_read=True,keep=.02):
    """read: games x steps x parts x 3 confidences (first step starts the belief); moves: games x steps tokens. Returns the belief after every step."""
    rng=np.random.default_rng(seed); n,K,N,_=read.shape; out=np.zeros_like(read); b=read[:,0]
    for k in range(K):
        if k:
            u=rng.random((n,S,N,1)); v=(b[:,None].cumsum(-1)<u).sum(-1).clip(0,2).astype(np.int8); w=rules.step(v.reshape(-1,N),np.repeat(moves[:,k],S)).reshape(n,S,N)
            q=np.stack([(w==c).mean(1) for c in range(3)],-1); q=(1-keep)*q+keep*prior
            b=q*(read[:,k]/prior)**trust if use_read else q; b=b/b.sum(-1,keepdims=True)
        out[:,k]=b
    return out
