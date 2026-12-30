"""Coconut curriculum on the text world: written steps are replaced, one at a time, by thoughts. GPT-2 small, starting from the released Coconut maths model."""
import sys, time; sys.path.insert(0,'../multi'); from lm import *; from world import *
seed,out,ini=int(sys.argv[1]),sys.argv[2],sys.argv[3]; torch.manual_seed(seed); r=random.Random(seed); M=LM('coconut'); m=M.m; tok=M.tok; NL=tok('\n').input_ids[0]; T1=lambda w: tok(' '+w).input_ids
assert all(len(T1(w))==1 for w in ROOMS+ITEMS),[(w,len(T1(w))) for w in ROOMS+ITEMS]
one={w:T1(w)[0] for w in ROOMS+ITEMS}; H3=tok('###').input_ids; F=torch.nn.functional; B=32
def batch():
    P=[]
    while len(P)<B:
        p=draw(r)
        if not held(p): P.append(p)
    ids=[tok(text(*p)).input_ids+[NL,M.bot] for p in P]; w=max(map(len,ids)); return P,torch.tensor([[0]*(w-len(i))+i for i in ids]),torch.tensor([[0]*(w-len(i))+[1]*len(i) for i in ids])
def loss_of(k):
    P,x,mk=batch(); e=m.transformer.wte(x); 
    c=DynamicCache(); h=m.transformer(inputs_embeds=e,attention_mask=mk,position_ids=(mk.cumsum(1)-1).clamp(min=0),past_key_values=c,use_cache=True).last_hidden_state[:,-1:]; first=h
    for _ in range(k):
        mk=torch.cat([mk,mk.new_ones(B,1)],1); h=m.transformer(inputs_embeds=h,attention_mask=mk,position_ids=mk.sum(1,keepdim=True)-1,past_key_values=c,use_cache=True).last_hidden_state[:,-1:]
    tail=[]
    for p in P: t=trace(p[0],p[1]); tail.append([z for s in t[k:] for z in (one[s[0]],one[s[1]])]+[M.eot]+H3+[one[t[-1][p[2]]]])
    t=torch.tensor(tail); n=t.shape[1]; base=mk.sum(1,keepdim=True); mk2=torch.cat([mk,mk.new_ones(B,n)],1); y=m.transformer(inputs_embeds=m.transformer.wte(t),attention_mask=mk2,position_ids=base+torch.arange(n),past_key_values=c,use_cache=True).last_hidden_state
    lg=m.lm_head(torch.cat([h,y[:,:-1]],1).float()); return F.cross_entropy(lg.reshape(-1,lg.shape[-1]),t.reshape(-1))
@torch.no_grad()
def ev(k,n=300,ho=True):
    rr=random.Random(5); P=[]
    while len(P)<n:
        p=draw(rr)
        if held(p)==ho: P.append(p)
    global N_LAT; import lm; old=lm.N_LAT; lm.N_LAT=k; ok=0
    for b in range(0,n,60):
        q=P[b:b+60]; c,mk,h=M.enc([text(*p) for p in q]); _,mk=M.think(c,mk,h,None,None); pr=torch.tensor([M.eot]+H3); j=len(pr); base=mk.sum(1,keepdim=True); mk=torch.cat([mk,mk.new_ones(len(q),j)],1)
        o=m.transformer(inputs_embeds=m.transformer.wte(pr).expand(len(q),j,-1),attention_mask=mk,position_ids=base+torch.arange(j),past_key_values=c,use_cache=True).last_hidden_state[:,-1]; ok+=sum(int(a)==one[trace(p[0],p[1])[-1][p[2]]] for a,p in zip(m.lm_head(o).argmax(-1),q))
    lm.N_LAT=old; return ok/n
t0=time.time(); m.train(); [setattr(d,'p',0.) for d in m.modules() if isinstance(d,torch.nn.Dropout)]; opt=torch.optim.AdamW(m.parameters(),lr=1e-4,weight_decay=.01)
for k,n in enumerate(map(int,ini.split(','))):
    for i in range(n):
        for g in opt.param_groups: g['lr']=(1e-4 if k==0 else 6e-5)*min(1,(i+1)/50)*(1 if i<n*.6 else max(.05,(n-i)/(n*.4)))
        with torch.autocast('cpu',dtype=torch.bfloat16): L=loss_of(k)
        opt.zero_grad(); L.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(),1.); opt.step()
        if i%100==0 or i==n-1: print('stage',k,i,round(L.item(),4),'held-out acc' if k==3 or i==n-1 else '',round(ev(k),3) if (k==3 or i==n-1) and k>0 else '',round(time.time()-t0),flush=True)
    torch.save({a:b.half() for a,b in m.state_dict().items()},out)
print('DONE train-type',ev(3,ho=False),'held-out',ev(3))
