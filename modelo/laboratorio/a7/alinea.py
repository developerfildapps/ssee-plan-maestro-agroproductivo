# Semilla con la planta de preservado alineada a la primera caña y movimientos opcionales. Uso: alinea.py plan 'E' '[mv...]' salida
import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
spec, pl = L.setup(sys.argv[1], json.loads(sys.argv[2]))
for mv in json.loads(sys.argv[3]): pl = L.mueve(pl, tuple(mv))
y = next((i for i, x in enumerate(pl['b']['PRE']) if x > 1e-9), None)
if y is not None: pl['fix']['PRES'] = y
p, o = L.ev(pl); L.guarda(sys.argv[4], spec, p, o); print(sys.argv[4].split('/')[-1], json.dumps({k: o[k] for k in ('ext','e20','vaT','cob','sost','fallas','emp_prod','emp_com')}), flush=True)
