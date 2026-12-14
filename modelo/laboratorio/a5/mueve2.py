# Variante incremental de un plan: mueve actividades (k=desplazamiento), obras/agua (k@año), cerdas compradas (cerdas=desplazamiento) y locales (loc:JIP@año).
# Repara, mide y guarda. Uso: mueve2.py plan salida etiqueta registro.jsonl cambio1 cambio2 ...
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, dst, tag, reg = sys.argv[1:5]; spec, pl0, _ = cargar(src); preparar(spec); nd = len(pl0['b']['GUR']); pl = copy.deepcopy(pl0)
def sh(v, k):
    n = [0.0] * nd
    for i, x in enumerate(v): n[min(nd - 1, max(0, i + k))] += x
    return n
for c in sys.argv[5:]:
    if c.startswith('loc:'):
        l, y = c[4:].split('@'); pl['com']['locales'][l] = int(y) - 2027
    elif '@' in c:
        k, y = c.split('@'); y = int(y) - 2027
        if k in pl['fix']: pl['fix'][k] = y
        elif k in pl['wat']: pl['wat'][k] = y
        else: pl['fix'][k] = y
    else:
        k, v = c.split('='); v = int(v)
        if k == 'cerdas': pl['com']['cerdas_compradas'] = sh(list(pl0['com']['cerdas_compradas']) + [0.0] * (nd - len(pl0['com']['cerdas_compradas'])), v)[:len(pl0['com']['cerdas_compradas'])]
        else: pl['b'][k] = sh(pl0['b'][k], v)
h = repara_completo(pl); m, d = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(tag=tag, base=src.split('/')[-1], ext=round(m['ext']), e20=round(m['e20']), e25=round(m.get('e25', 0)), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], emp=round(m['emp'], 1), fallas=fa, rep=h[:6])
json.dump(dict(spec=spec, plan=pl, metr=o), open(dst, 'w'), default=float); print(o, flush=True); open(reg, 'a').write(json.dumps(o) + '\n')
