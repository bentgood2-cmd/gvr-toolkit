import pickle,functools
from xc import *; F={'+':lambda v,x:v+x,'-':lambda v,x:v-x,'*':lambda v,x:v*x}; X=pickle.load(open('dev5.pkl','rb')); D=algebra(X.D,say=lambda *a:0); R=routes(D); r=random.Random(8)
for ln in (4,8,16,64):
    ok=tab=n=0
    while n<150:
        v=a=r.randint(1,HI); ops=[]
        while len(ops)<ln:
            i=r.choice([k for k in range(38) if INSTR[k][1]<=9]); u=F[INSTR[i][0]](v,INSTR[i][1])
            if 0<u<=HI: v=u; ops.append(i)
        n+=1; k=compile_(R,D,ops,X.entry[a]); ok+=k is not None; tab+= k is not None and gold(a,k)==v if (gold:=lambda a,k:functools.reduce(lambda q,i:F[INSTR[i][0]](q,INSTR[i][1]),k,a)) else 0
    print(ln,'compiled',ok/n,'right pair',tab/n)
