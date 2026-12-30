"""python3 try_patch.py : CODI-GPT2 on a boarding problem, before and after the patch."""
from pt import *; M = LM('codi'); p = torch.load('boarding_patch_rank3.pt'); q = 'A bus leaves the station with 20 passengers. At a stop 5 people get on. How many passengers are on the bus now?'
q2 = 'A bus leaves the station with 20 passengers. At a stop 5 people get on. At the next stop 8 people board. 3 passengers get off. How many passengers are on the bus now?'
for n in ('before', 'after'):
    print(n, *(int(M.go([x])[1][0]) for x in (q, q2)), '(right: 25 30)'); M.m.transformer.h[p['layer']].mlp.c_proj.weight.data += p['A'] @ p['B']
