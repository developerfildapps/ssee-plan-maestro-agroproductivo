# Reproduce una secuencia de movimientos y guarda el plan. Uso: replay8.py semilla salida '[[mv],...]' ['E']
import sys, json; sys.path.insert(0,'/home/claude/lab/a8'); import lib8 as B
f, out, seq = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); e = json.loads(sys.argv[4]) if len(sys.argv) > 4 else B.E7
spec, p = B.L.setup(f if f.startswith('/') else B.O7 + f + '.json', e)
for mv in seq: p = B.aplica(p, mv)
q, o = B.L.ev(p); B.L.guarda(out, spec, q, o); print(out.split('/')[-1], json.dumps(B.corto(o)))
