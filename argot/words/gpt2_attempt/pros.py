"""Do the thoughts of a released logic model carry anything? Swap or blank them and see whether its choice between the two offered answers moves."""
import sys, json, re; sys.path.insert(0,'../multi'); from lm import *
M=LM('coconut'); sd=torch.load('/home/claude/w/prosqa40',map_location='cpu',weights_only=True); sd={k.replace('module.','').replace('base_causallm.',''):v.float() for k,v in sd.items() if not k.startswith('embedding')}; x=M.m.load_state_dict(sd,strict=False); print('missing',[k for k in x.missing_keys if 'attn' not in k],'unexpected',x.unexpected_keys[:3])
D=json.load(open('/home/claude/w/prosqa_test.json'))[:300]; tok=M.tok
def opts(q): m=re.search(r'Is (\w+) an? (\w+) or (\w+)\?$',q); return m.groups()
print(repr(M.decode(D[0]['question'],24)),'| gold',D[0]['answer'])
@torch.no_grad()
def choose(write=None):
    out=[];L=[]
    for i,d in enumerate(D):
        n,a,b=opts(d['question']); s=[]
        c,mask,h=M.enc([d['question']]); lat,mask=M.think(c,mask,h,{k:v[i:i+1] for k,v in write.items()} if write else None,None); L.append(lat[0].clone())
        for o in (a,b):
            t=torch.tensor([[M.eot]+tok(f'### {n} is a {o}.').input_ids]); c2=copy.deepcopy(c); mk=torch.cat([mask,mask.new_ones(1,t.shape[1])],1)
            lg=M.m(input_ids=t,attention_mask=mk,past_key_values=c2,position_ids=torch.arange(mask.sum(),mask.sum()+t.shape[1])[None]).logits[0].log_softmax(-1); s.append(float(lg[:-1].gather(1,t[0,1:,None]).sum()))
        out.append(a if s[0]>s[1] else b)
    return np.array(out),torch.stack(L)
g=np.array([d['answer'].split()[-1].strip('.') for d in D]); o,L=choose(); print('accuracy',(o==g).mean())
for nm,W in (('all six swapped with another problem',torch.roll(L,1,0)),('all six blank',torch.zeros_like(L)),('all six average',L.mean(0,keepdim=True).expand_as(L))): y,_=choose({k:W[:,k] for k in range(6)}); print(nm,'accuracy',(y==g).mean().round(3),'choices changed',(y!=o).mean().round(3),flush=True)
