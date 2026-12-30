import sys; sys.path.insert(0,'decorative'); import importlib.util as u
s=u.spec_from_file_location('tiny','decorative/tiny.py'); t=u.module_from_spec(s); s.loader.exec_module(t); from xw import *; from world import World; import json
try: X=extract(t.Model(World(0,(8,5)),'models/dev0.pt'),962,say=lambda*a:0); o=f'ACCEPTED {X.N}'
except Abstain as e: o=f'refused: {e}'
json.dump(dict(text_in_view=o),open('r9_dec.json','w')); print(o)
