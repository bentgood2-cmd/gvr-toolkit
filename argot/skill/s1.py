"""Can a sentence with no number be given the effect of a compiled program? Transplant the donor sentence's residuals onto the new word and see which layer and tokens are enough."""
import sys; sys.path.insert(0,'../multi'); from lm import *; import random
M=LM('codi'); r=random.Random(1); H=M.m.transformer.h; N=40
ST='Sam has {a} marbles.'; Q=' How many marbles does Sam have now?'; NEW=' He plays a round of zorp.'; DON=' He finds 7 more marbles.'
P=[(r.randint(12,40),r.randint(2,9)) for _ in range(N)]; A=np.array(P); tail=' He loses {y} marbles.'
mk=lambda s: [ST.format(a=a)+s+tail.format(y=y)+Q for a,y in P]; n0=[len(M.tok(ST.format(a=a)).input_ids) for a,_ in P]
tn=M.tok(NEW).input_ids; td=M.tok(DON).input_ids; print([M.tok.decode([t]) for t in tn],[M.tok.decode([t]) for t in td])
def rd(h): s=M.show(h); return [round(float((s==A[:,0]+7).mean()),2), round(float((s==A[:,0]-A[:,1]).mean()),2)]
print('baseline: new word',rd(M.go(mk(NEW),stop=0)[0][:,0]),'donor',rd(M.go(mk(DON),stop=0)[0][:,0]))
@torch.no_grad()
def grab(sent):
    o=[]
    for (a,y),t,b in zip(P,mk(sent),n0):
        h=M.m.transformer(torch.tensor([M.tok(t).input_ids]),output_hidden_states=True).hidden_states; o.append(torch.stack([z[0,b:b+len(M.tok(sent).input_ids)] for z in h[1:]]))
    return torch.stack(o).mean(0)          # layer x token x 768
G=grab(DON); B=grab(NEW)
@torch.no_grad()
def test(L,pairs):
    tx=mk(NEW); ids=[M.tok(t).input_ids+[M.bot] for t in tx]; w=max(map(len,ids)); off=torch.tensor([w-len(i)+b for i,b in zip(ids,n0)])
    def hk(m,i,o):
        h=(o[0] if isinstance(o,tuple) else o)
        if h.shape[1]!=w: return o
        h=h.clone()
        for tg,sr in pairs: h[torch.arange(N),off+tg]+=G[L,sr]-B[L,tg]
        return (h,)+o[1:] if isinstance(o,tuple) else h
    g=H[L].register_forward_hook(hk); c,mask,h=M.enc(tx); g.remove(); return rd(h)
e=len(tn)-1; d=len(td)-1
for nm,prs in (('last word<-last word',[(e-1,d-1)]),('last word<-number',[(e-1,2)]),('stop<-stop',[(e,d)]),('word+stop',[(e-1,d-1),(e,d)]),('two tokens<-number, end; stop',[(e-2,2),(e-1,d-1),(e,d)]),('number,more,noun -> of zorp',[(e-3,2),(e-2,3),(e-1,d-1),(e,d)])):
    print(nm,{L:test(L,prs) for L in range(0,11)},flush=True)
