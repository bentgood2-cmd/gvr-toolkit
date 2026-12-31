"""Invent a language from a model's answers alone. Each square played opens a slot holding +1 or -1 (mine, yours). A move turns every slot
round (the players swap) and may flip some. Which ones, and what the slots say about the next answer, is learned. No board, no geometry, no rules, no other model."""
import torch, torch.nn as nn, torch.nn.functional as F, numpy as np
class Lang(nn.Module):
    def __init__(s,hid=1024,extra=4,hq=1024):
        super().__init__(); s.n=60+extra; s.e=nn.Parameter(torch.randn(extra)*.1)
        s.a=nn.Linear(2*s.n,hid); s.m=nn.Embedding(61,hid); s.gate=nn.Embedding(61,hid); s.b=nn.Linear(hid,s.n); s.q1=nn.Linear(2*s.n,hq); s.q2=nn.Linear(hq,60); nn.init.constant_(s.b.bias,-2.); nn.init.ones_(s.gate.weight); nn.init.normal_(s.m.weight,std=.1)
    def feats(s,r): return torch.cat([r.clamp(min=0),(-r).clamp(min=0)],-1)
    def flipp(s,r,x): return torch.sigmoid(s.b(F.relu(s.a(s.feats(r))*s.gate(x)+s.m(x))))
    def forward(s,T,hard=False):
        B,K=T.shape; r=torch.cat([torch.zeros(B,60),torch.tanh(s.e)[None].expand(B,-1)],1); S=[]; Fl=[]
        for k in range(K):
            x=T[:,k]; g=s.flipp(r,x)
            if hard: g=(g>.5).float()+(g-g.detach())
            r=-r*(1-2*g); r=torch.where(F.one_hot(x-1,s.n).bool(),-torch.ones_like(r),r); S.append(r); Fl.append(g)
        S=torch.stack(S,1); return S,s.q2(F.relu(s.q1(s.feats(S)))),torch.stack(Fl,1)
