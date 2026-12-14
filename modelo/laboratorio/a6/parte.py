# Corre una parte de la ampliación de una actividad de un año al siguiente. Uso: parte.py plan 'json [[act, año, cantidad], ...]' tope [salida.json]
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
spec, pl0, r = cargar(sys.argv[1]); preparar(spec); G['cal_real'] = True; nd = len(pl0['b']['GUR'])
pl = copy.deepcopy(pl0)
for a, y, q in json.loads(sys.argv[2]):
    i = y - 2027; q = min(q, pl['b'][a][i]); pl['b'][a][i] -= q; pl['b'][a][i + 1] += q
h = repara_completo(pl, max_it=12); m, d = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(mods=sys.argv[2], ext=round(m['ext']), e20=round(m['e20']), e25=round(m.get('e25', 0)), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 4), sost=m['sost60'], fallas=fa, rep=h[:4])
print(json.dumps(o))
if len(sys.argv) > 4: json.dump(dict(spec=spec, plan=pl, metr=o), open(sys.argv[4], 'w'), default=float)
