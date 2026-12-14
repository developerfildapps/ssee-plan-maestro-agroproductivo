# Aplica una lista de movimientos de bloque a un plan, repara, mide y guarda. Uso: aplica.py plan 'esc' '[[k,t,v],...]' salida.json
import sys, json, copy; out = sys.argv[4]; mvs = json.loads(sys.argv[3]); sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], '1e9', '/tmp/apl_x', '0']
exec(open('/home/claude/lab/a6/busca.py').read().split("base = copy.deepcopy(pl0);")[0])
pl = copy.deepcopy(pl0)
for mv in mvs: pl = mueve(pl, tuple(mv))
pf, o = evalua(pl); print(json.dumps(dict(mvs=mvs, **o)), flush=True)
json.dump(dict(spec=spec, plan=pf, metr=o), open(out, 'w'), default=float)
