# Sin guadúa en el bajo: GUB fuera, planta de preservado limitada a la caña de ribera y ladera (capacidad acumulada), obra alineada.
import sys, json, math; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
spec, pl = L.setup(sys.argv[1], {'p_canap': 7}); b = pl['b']
b['GUB'] = [0.0] * len(b['GUB']); fy = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
cana = (sum(b['GUR']) * A['GUR']['out']['cana'] + sum(b['GUL']) * A['GUL']['out']['cana']) * fy
cap = math.floor(cana / 1000.0 + 1e-9); acu = 0.0; nv = []
for x in b['PRE']:
    q = max(0.0, min(x, cap - acu)); nv.append(q); acu += q
b['PRE'] = nv; y = next((i for i, x in enumerate(nv) if x > 1e-9), None); pl['fix']['PRES'] = y
p, o = L.ev(pl); L.guarda(sys.argv[2], spec, p, o); print(sys.argv[2].split('/')[-1], round(cana), cap, json.dumps({k: o[k] for k in ('ext','e20','vaT','cob','sost','fallas','emp_prod','emp_com')}))
