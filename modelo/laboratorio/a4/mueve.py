# Mueve obras y/o actividades de un plan a otro año, repara y mide. Uso: mueve.py plan salida obra=año ... act=desplazamiento ...
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, dst = sys.argv[1], sys.argv[2]; spec, pl0, _ = cargar(src); preparar(spec); nd = len(pl0['b']['GUR']); pl = copy.deepcopy(pl0)
for a in sys.argv[3:]:
    k, v = a.split('='); v = int(v)
    if k in pl['fix']: pl['fix'][k] = v - 2027
    elif k in pl['wat']: pl['wat'][k] = v - 2027
    else:
        n = [0.0] * nd
        for i, x in enumerate(pl0['b'][k]): n[min(nd - 1, max(0, i + v))] += x
        pl['b'][k] = n
h = repara_completo(pl); m, d = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(cambios=sys.argv[3:], ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], emp=round(m['emp'], 1), fallas=fa, rep=h[:5])
json.dump(dict(spec=spec, plan=pl, metr=o), open(dst, 'w'), default=float); print(o, flush=True)
