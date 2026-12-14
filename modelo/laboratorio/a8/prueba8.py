# Uso: prueba8.py plan.json '[[mv,...], ...]' ['E']   — cada secuencia de movimientos se evalúa sobre el plan base
import sys, json; sys.path.insert(0,'/home/claude/lab/a8'); import lib8 as B
f = sys.argv[1]; seqs = json.loads(sys.argv[2]); e = json.loads(sys.argv[3]) if len(sys.argv) > 3 else B.E7
spec, p0 = B.L.setup(f if f.startswith('/') else B.O7 + f + '.json', e); _, o0 = B.L.ev(p0); print('base', json.dumps(B.corto(o0)), flush=True)
for s in seqs:
    p = p0
    try:
        for mv in s: p = B.aplica(p, mv)
        _, o = B.L.ev(p)
    except Exception as ex: print(s, 'ERR', ex); continue
    print(json.dumps(s), json.dumps(B.corto(o)), flush=True)
