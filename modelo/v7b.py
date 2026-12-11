import sys, json, copy, numpy as np, v7
from v7 import *
out = json.load(open('res_v7.json')); extra = {}
def reg_plan(pl, **kw):
    d = simular(pl, detalle=True, **kw); return float(np.mean(d['R']['aporte'][15:25]))
GR = dict(bambu=(['GUR', 'GUL', 'GUB', 'GUF', 'PRE'], ['PRES']), lecheria=(['VAB', 'VAK', 'VAS', 'VAF', 'QUE'], ['LAC']), tilapia=(['TIL'], []),
          carnes_venta=(['CEC', 'POC', 'GAC', 'PV', 'CHA', 'MAN', 'CER', 'POL', 'GAL'], ['FRIO', 'SALA', 'MOL2', 'TOS', 'FAE', 'MOL', 'BOD']))
for esc in ('central_sin', 'central_bosque', 'prudente_sin'):
    e, b = esc.split('_'); escenario(e, b == 'bosque'); pl = out[esc]['plan']; base_ = reg_plan(pl); ab = {}
    for g, (acts, fx) in GR.items():
        p2 = copy.deepcopy(pl)
        for a in acts: p2['b'][a] = [0.0]*ND
        for k in fx: p2['fix'][k] = None
        ab[g] = base_ - reg_plan(p2)
    extra['abl_' + esc] = dict(base=base_, **ab); print(esc, round(base_), {g: round(v) for g, v in ab.items()}, flush=True)
    o = out[esc]; d = simular(pl, detalle=True); y = 20
    print('   prod', {p: round(float(d['prod'][p][y])) for p in ('leche', 'queso', 'ganado', 'cana', 'canap', 'tilapia', 'cerdo', 'pollo', 'huevo', 'chac', 'mani', 'cacao', 'miel')},
          'v1', {p: round(float(d['v1'][p][y])) for p in ('queso', 'tilapia', 'cerdo', 'pollo')}, 'v2', {p: round(float(d['v2'][p][y])) for p in ('queso', 'tilapia', 'cana', 'canap', 'cerdo')}, flush=True)
    print('   inv', [round((a+c)/1000) for a, c in zip(o['R']['inversion'][:10], o['R']['reposicion'][:10])], 'estres', {k: round(v[0]) for k, v in o['estres'].items()}, flush=True)
# precio de equilibrio para el 60 %
for fp in (1.03, 1.05, 1.07):
    escenario('central', False)
    for p in DIR: PROD[p]['s1'] = (P0[p][0], P0[p][1]*fp)
    pl = redondear(optimizar(modelo(5e6, pv=40, tlim=120))); o = informe(pl)
    extra[f'central_sin_fp{fp}'] = dict(regimen=o['regimen'], cob=o['cob'], pv=o['pv'], ventas=o['ventas_reg'], pico=o['K']['max_capital'], inv10=o['K']['inv_10a'], jorc=o['jorc_reg'])
    print('fp', fp, round(o['regimen']), round(o['cob']*100, 1), 'PV', o['pv'], 'ventas', round(o['ventas_reg']), 'pico', round(o['K']['max_capital']), 'inv10', round(o['K']['inv_10a']), flush=True)
    json.dump(extra, open('res_v7b.json', 'w'), indent=1)
json.dump(extra, open('res_v7b.json', 'w'), indent=1)
