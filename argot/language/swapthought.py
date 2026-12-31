"""Put the thought from one story into another and see whose answer comes out."""
import torch,numpy as np; from lm import *; from world import *
def run(M,texts,take=None,put=None,layers=None):
    """take: positions (from the end) whose thoughts to record at every layer. put: (recorded, positions) to overwrite."""
    e=M.t(texts,return_tensors='pt'); rec=[]; hs=[]; L=M.m.model.layers
    def hook(l):
        def f(m,a,o):
            h=o[0] if isinstance(o,tuple) else o
            if put is not None and (layers is None or l in layers): h=h.clone(); h[:,put[1]]=put[0][l]; return (h,)+tuple(o[1:]) if isinstance(o,tuple) else h
            if take is not None: rec.append(h[:,take].clone())
        return f
    hs=[L[l].register_forward_hook(hook(l)) for l in range(len(L))]
    try: x=M.m(**e,logits_to_keep=1).logits[:,-1].float()[:,M.room]
    finally: [h.remove() for h in hs]
    return x.numpy(),rec
