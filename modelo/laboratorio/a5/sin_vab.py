# Variante sin uso ganadero del bajo: las vacas con pasto de inundación pasan a pasto de corte de ladera (VAK) o a secano (VAS), lo que entre.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, dst, dest = sys.argv[1], sys.argv[2], sys.argv[3]; spec, pl0, _ = cargar(src); preparar(spec); nd = len(pl0['b']['GUR']); pl = copy.deepcopy(pl0)
for a, r in (('VAB', 'VABr'),):
    for x, t in ((a, dest), (r, dest + 'r')):
        if x in pl['b']:
            pl['b'][t] = [u + v for u, v in zip(pl['b'].get(t, [0.0] * nd), pl['b'][x])]; pl['b'][x] = [0.0] * nd
h = repara_completo(pl); m, d = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(plan=src.split('/')[-1], dest=dest, ext=round(m['ext']), e20=round(m['e20']), e25=round(m.get('e25', 0)), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], fallas=fa, rep=h[:5])
json.dump(dict(spec=spec, plan=pl, metr=o), open(dst, 'w'), default=float); print(o, flush=True)
