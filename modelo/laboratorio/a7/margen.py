# Descomposición de precios -5 % y costos +10 % por producto y componente, con umbrales. Uso: margen.py plan
import sys, json, copy; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
import v13
f = sys.argv[1]; DF = L.DF; pv = lambda x: float((np.array(x[:25], float) * DF).sum())
spec, pl = L.setup(f, {'p_canap': 7}); p, o, d, T, inj = L.ev(pl, full=True); R = d['R']; Lv = d['L']
P12, PRES = v13.P12, v13.PRES; pm = G['p_maiz_c']; imp = 1 + G.get('imprev', 0.0)
out = dict(plan=f.split('/')[-1], e20=o['e20'])
ing = {q: pv(d['ing'][q]) for q in d['ing']}; out['ventas_pv'] = round(pv(R['ventas'])); out['ing_pv'] = {q: round(v) for q, v in sorted(ing.items(), key=lambda t: -t[1]) if v > 1000}
out['precio5'] = {q: round(0.05 * ing.get(q, 0)) for q in ('pollo', 'cerdo', 'queso', 'tilapia', 'huevo', 'chp', 'chl', 'chc')}
# costos de granja por componente
comp = {}
def add(k, v): comp[k] = comp.get(k, 0.0) + v
add('maiz_comprado', pv(np.array(R['maiz_comp'][:25]) * pm))
for a in ('POC', 'POB', 'CEC', 'CEK', 'CEE', 'CEB', 'GAC', 'GAB', 'LEC', 'TIL'):
    if a not in Lv: continue
    lv = np.array([Lv[a][y] for y in range(25)], float); c = A[a]['cost']
    if a in ('POC', 'POB'):
        bb = 100 * 0.825; san = 20.0; add('pollito_bb', pv(lv * bb) * imp); add('sanidad_otros', pv(lv * san) * imp); add('resto_alimento', pv(lv * (c - bb - san)) * imp)
    elif a in ('CEC', 'CEK'):
        pre = PRES['preinicio'] * P12['preinicio']; san = 27.5; add('preinicio', pv(lv * 10 * pre) * imp); add('sanidad_otros', pv(lv * 10 * san) * imp); add('resto_alimento', pv(lv * (c - 10 * (pre + san))) * imp)
    elif a == 'TIL': add('tilapia_alevin_alimento', pv(lv * c) * imp)
    else: add('otras_granjas', pv(lv * c) * imp)
out['costo_pv'] = {k: round(v) for k, v in comp.items()}
out['costo10'] = {k: round(0.1 * v) for k, v in comp.items()}
proc = {}
for a in ('QUE', 'CHP', 'CHL', 'CHC', 'CHA', 'MAN', 'PRE'):
    if a in Lv: proc[a] = pv(np.array([Lv[a][y] for y in range(25)], float) * A[a]['cost'] * imp)
out['proc_pv'] = {k: round(v) for k, v in proc.items()}
out['otros_pv'] = dict(comercial=round(pv(R['com_costo'])), personal_comercial=round(pv(R['com_personal'])), estructura=round(pv(R['estructura']) + pv(R['coord'])), contratados=round(pv(R['mo_contratada'])),
                      orden_jor=round(pv(R['jor_hundidos'])), reposicion=round(pv(R['reposicion'])), inversion=round(pv(R['inversion'])), costos_tot=round(pv(R['costos'])))
print(json.dumps(out), flush=True); open('/home/claude/lab/a7/margen.jsonl', 'a').write(json.dumps(out) + '\n')
