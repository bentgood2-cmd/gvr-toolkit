import json,sys; J=json.load(open(sys.argv[1])); f=lambda v: f"{v['pct']} ({v['k']}/{v['n']}) [{v['lo']},{v['hi']}]" if isinstance(v,dict) and 'pct' in v else v
for k,v in J.items():
    if k=='lexicon':
        for s,q in v.items(): print('  ',s,q['model_means'],'human',q['human'],'fresh',q['fresh'])
    elif k=='write':
        for l,w in v.items(): print('  len',l,{a:f(b) for a,b in w.items()})
    elif isinstance(v,dict): print(k,{a:f(b) for a,b in v.items()})
    else: print(k,v)
