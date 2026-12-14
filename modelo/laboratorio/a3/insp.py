import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/lab/cand/C7r.json'); preparar(spec, dict(f_part=0.75))
d = simular(pl, detalle=True); print(list(d.keys())); print([k for k in d['R'].keys()][:80])
for k in ('desp', 'sin_destino', 'mer'):
    if k in d: print(k, {p: [round(float(x)) for x in v[:12]] for p, v in d[k].items() if max(v) > 1})
c = d.get('com'); print(type(c), (list(c[10].keys()) if isinstance(c, list) and c[10] else None))
