# Deriva una semilla aplicando movimientos. Uso: semilla.py plan 'E' '[mv,...]' salida
import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
spec, pl = L.setup(sys.argv[1], json.loads(sys.argv[2]))
for mv in json.loads(sys.argv[3]): pl = L.mueve(pl, tuple(mv))
p, o = L.ev(pl); L.guarda(sys.argv[4], spec, p, o); print(sys.argv[4].split('/')[-1], json.dumps(o), flush=True)
