import json, v82
from v82 import *
o81={}; [o81.update(json.load(open(f))) for f in ('res_v81_a.json','res_v81_b.json')]
out={}
for k in ('prudente_sin','central_sin','favorable_sin','prudente_bosque','central_bosque','favorable_bosque'):
    e,b=k.split('_'); escenario82(e,b=='bosque'); out[k]=informe(o81[k]['plan'])
json.dump(out,open('res_v82_final.json','w'),indent=1)
