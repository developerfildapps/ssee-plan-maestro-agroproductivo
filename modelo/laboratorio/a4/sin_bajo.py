# Variante sin guadua en el bajo: GUB=0, MZB=0, PRE tope 9.000 cañas (recorta el último tramo). Se repara y se simula entera.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, dst = sys.argv[1], sys.argv[2]; r0 = json.load(open(src)); spec = r0['spec']; nd = len(r0['plan']['b']['GUR'])
preparar(spec); pl = copy.deepcopy(r0['plan'])
pl['b']['GUB'] = [0.0] * nd
if 'MZB' in pl['b']: pl['b']['MZB'] = [0.0] * nd
tot = 0.0; nv = []
for x in pl['b']['PRE']:
    t = min(x, max(0.0, 9.0 - tot)); nv.append(t); tot += t
pl['b']['PRE'] = nv
h = repara_completo(pl); m, d = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(ext=round(m['ext']), e20=round(m['e20']), e25=round(m.get('e25', 0)), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], emp=m.get('emp'), fallas=fa, rep=h[:6])
print(src.split('/')[-1], o, flush=True)
json.dump(dict(spec=spec, plan=pl, metr=o, origen=src), open(dst, 'w'), default=float)
