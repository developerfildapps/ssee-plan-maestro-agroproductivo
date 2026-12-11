import json, numpy as np, v8
from v8 import *
out = json.load(open('res_v8.json')); res = {}
reg = slice(15, 25)
for esc in ('central_sin', 'prudente_sin'):
    e, bq = esc.split('_'); escenario8(e, bq == 'bosque'); pl = out[esc]['plan']
    def r(pm=None, **kw):
        d = simular(pl, detalle=True, pm=pm, **kw); return float(np.mean(d['R']['aporte'][reg]))
    base = r()
    pm = {p: np.ones(NY) for p in PK}; pm['maiz'] = np.ones(NY)
    f = (1.30*0.9 if e == 'prudente' else 1.30) / (1.70*0.9 if e == 'prudente' else 1.70)
    pm2 = dict(pm); pm2['pollo'] = np.full(NY, 1.30/1.70)
    pm3 = dict(pm); pm3['canap'] = np.full(NY, 0.5); pm3['cana'] = np.full(NY, 0.5)
    pm4 = dict(pm); pm4['tilapia'] = np.full(NY, 0.55); pm4['queso'] = np.full(NY, 0.7); pm4['chac'] = np.full(NY, 0.6)
    res[esc] = dict(base=base, pollo130=r(pm2), cana_mitad=r(pm3), tilapia_queso_chac_viejos=r(pm4))
    print(esc, {k: round(v) for k, v in res[esc].items()})
# compra libre de vientres en el central
v8.FUND = 99.0; escenario8('central', False)
pl = redondear(optimizar(modelo8())); o = informe(pl)
d = simular(pl, detalle=True); L = d['L']; ac = np.cumsum(d['R']['aporte'])
vac = sum(np.array(L[a]) for a in VACAS) * 10
res['central_compra_libre'] = dict(regimen=o['regimen'], van=o['K']['van_aporte'], pico=float(-ac.min()), vacas=[round(float(x)) for x in vac[:12]], comp=sum(sum(pl['b'][a]) for a in RET)*10, inv10=o['K']['inv_10a'], aporte=[round(float(x)) for x in d['R']['aporte'][:10]])
print(res['central_compra_libre'])
json.dump(res, open('res_extra8.json', 'w'), indent=1)
