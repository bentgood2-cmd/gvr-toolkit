"""After round 10 (exploratory). A rule that reads only its own part and maps every value to itself leaves the part alone, whatever its score against the tolerance."""
from big import *; J={}
for name,ws,ls,ts in (('201a',201,1001,2001),('201b',201,1002,2002)):
    w=Big(ws); A=Agent(w,f'models/r10_{name}.pt'); X=learn(w,A,ls,lambda*a:0); c=[np.bincount(X.L.X[:,f],minlength=len(X.L.val[f])) for f in range(X.nf)]; J_vals=c[6].tolist(); print('outcomes of the experiment',J_vals); hidden=[(X.rule[i,6][0],round(X.rule[i,6][1],4)) for i in range(w.NI) if not X.keeps[i,6]]; idt=0
    for (i,f),(P,s) in X.rule.items():
        if not X.keeps[i,f] and P==(f,) and all(int(X.table[i,f][a]) in (a,-1) for a in range(len(X.table[i,f])) if c[f][a]>=.005*c[f].sum()): X.keeps[i,f]=True; idt+=1
    ok,n,bad=rules_right(w,X); g=np.random.default_rng(ts+50); J[name]=dict(experiment_outcomes=J_vals,tolerance=round(1-X.L.ok,4),lowest_score_of_an_identity=min(s for _,s in hidden),relabelled=idt,rules=wil(ok,n),wrong=bad,shorten=shorten_test(w,A,X,g)); print(name); show({k:v for k,v in J[name].items() if k!='wrong'}); print(bad[:5])
json.dump(J,open('post10.json','w'),indent=1,default=float)
