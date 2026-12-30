from xc4 import *
for n in ('coconut','codi'):
    M=LM(n); o=Counter()
    for s in range(100,106):
        try: print(n, s, end=" ", flush=True); o[str(registers(M,random.Random(s),say=lambda*a:0)[0])]+=1
        except Abstain as e: o['REFUSED '+str(e)]+=1
    print(n,dict(o),flush=True)
