import sys, json, os
f = sys.argv[1]; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
RES_ = json.load(open(f)); spec = RES_["spec"]
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']; KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
esc = dict(spec.get('esc', {})); esc['comercial'] = True
escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=AVI[spec.get('avi', 'conv')], **esc)
com18.P18.update(spec.get('p18', {})); C17.P.update(spec.get('c17', {}))
pl = RES_["plan"]; d = simular(pl, detalle=True); R = d['R']
V = pl['com']['ventas']
for y in (1, 3, 6, 10, 15):
    o = d['com'][y]
    plan_ing = {}
    for k, v in V.items():
        p, c, l = k.split('|'); q = v[min(y, len(v)-1)]
        if q > 0: plan_ing[p] = plan_ing.get(p, 0) + q
    sold = {}
    for (p, c, l), q in o['x'].items(): sold[p] = sold.get(p, 0) + q
    print(2027+y, 'ventas', round(R['ventas'][y]), 'costos', round(R['costos'][y]), 'mo', round(R['mo_contratada'][y]), 'com_costo', round(R['com_costo'][y]), 'com_pers', round(R['com_personal'][y]), 'inv', round(R['inversion'][y]), 'caja', round(R['caja_unidad'][y]))
    print('   plan vs vendido', {p: (round(plan_ing[p]), round(sold.get(p, 0))) for p in plan_ing if plan_ing[p] > 50})
    print('   sin vender', {p: round(v) for p, v in o['sin_vender'].items() if v > 50}, 'pers', o['personal'], 'loc', o['locales'], 'cam', o['camiones'])
print('---- canales 2037')
y = 10; o = d['com'][y]
pc = {}
for k, v in V.items():
    p, c, l = k.split('|'); q = v[min(y, len(v)-1)]
    if q > 0 and p in ('pollo', 'cerdo', 'tilapia', 'queso', 'chp', 'tomate', 'naranja'): pc[(p, c, l)] = round(q)
print(' plan', pc)
print(' sim ', {k: round(v) for k, v in o['x'].items() if k[0] in ('pollo', 'cerdo', 'tilapia', 'queso', 'chp')})
print(' sim costos', {k: round(v) for k, v in o['costos'].items()}, 'cpers', {k: round(v) for k, v in o['costo_personal'].items()})
import comercial17 as C17
o2 = C17._resolver(10, {'tomate': 4000.0, 'naranja': 4000.0}, C17.Estado(), PROD, S6.COM17['M'], S6.COM17['pc'])
print(' prueba huerta', {k: round(v) for k, v in o2['x'].items()}, o2['objetivo'], o2['estado'][:60])
print(' cap tomate', {(c, l): round(C17.capacidad('tomate', c, l, S6.COM17['pc'], 99)) for c in ('LOC', 'MIN', 'INS') for l in ('JIP', 'PAJ')})
