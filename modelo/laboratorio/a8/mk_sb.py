# Semilla sin guadúa en el bajo: GUB fuera y planta limitada a la caña de ribera y ladera. Uso: mk_sb.py plan salida
import sys, json, math; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
spec, pl = L.setup(sys.argv[1], {'p_canap': 7, 'orden': [7]}); b = pl['b']
b['GUB'] = [0.0] * len(b['GUB'])
cana = sum(b['GUR']) * A['GUR']['out']['cana'] + sum(b['GUL']) * A['GUL']['out']['cana']
cap = math.floor(cana / 1000.0 + 1e-9); acu = 0.0; nv = []
for x in b['PRE']:
    q = max(0.0, min(x, cap - acu)); nv.append(q); acu += q
b['PRE'] = nv; y = next((i for i, x in enumerate(nv) if x > 1e-9), None); pl['fix']['PRES'] = y
p, o = L.ev(pl); L.guarda(sys.argv[2], spec, p, o); print(sys.argv[2].split('/')[-1], json.dumps({k: o[k] for k in ('ext','e20','treg','cobT','fallas')}))
