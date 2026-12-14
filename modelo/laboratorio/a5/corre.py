# Corre bloques completos (actividades y sus obras) d años. Uso: corre.py plan salida etiqueta registro tope bloque=d ...  bloques: cer, poc, lech, til, loc
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, dst, tag, reg, tope = sys.argv[1:6]; spec, pl0, _ = cargar(src); spec = dict(spec, tope=int(tope)); preparar(spec); nd = len(pl0['b']['GUR']); pl = copy.deepcopy(pl0)
BQ = dict(cer=(('CEC', 'CHP', 'CHL', 'CHC', 'CEK'), ('SIT', 'CAM', 'MOL2', 'PIL', 'SALA', 'SIT2')), poc=(('POC', 'MAN'), ('SALm', 'TOS')),
          lech=(('VAS', 'VAK', 'VAB', 'QUE'), ('LAC',)), til=(('TIL',), ()))
def sh(v, k):
    n = [0.0] * nd
    for i, x in enumerate(v): n[min(nd - 1, max(0, i + k))] += x
    return n
for c in sys.argv[6:]:
    k, d = c.split('='); d = int(d)
    if k == 'loc':
        pl['com']['locales'] = {l: min(nd - 1, y + d) for l, y in pl['com']['locales'].items()}; continue
    acts, obras = BQ[k]
    for a in acts:
        if a in pl['b']: pl['b'][a] = sh(pl['b'][a], d)
    for o in obras:
        if pl['fix'].get(o) is not None: pl['fix'][o] = min(nd - 1, max(0, pl['fix'][o] + d))
    if k == 'cer':
        cc = list(pl['com'].get('cerdas_compradas') or []); pl['com']['cerdas_compradas'] = sh(cc + [0.0] * (nd - len(cc)), d)[:len(cc)]
h = repara_completo(pl); m, dd = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(tag=tag, base=src.split('/')[-1], ext=round(m['ext']), e20=round(m['e20']), e25=round(m.get('e25', 0)), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], fallas=fa, rep=h[:5])
json.dump(dict(spec=spec, plan=pl, metr=o), open(dst, 'w'), default=float); print(o, flush=True); open(reg, 'a').write(json.dumps(o) + '\n')
